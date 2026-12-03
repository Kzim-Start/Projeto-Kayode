"""MySQL privado do Kayode para Windows, sem instalação manual."""
import atexit
import hashlib
import os
import secrets
import socket
import subprocess
import time
import urllib.request
import zipfile
from pathlib import Path
import pymysql

VERSAO = '8.4.13.1'
ARQUIVO = f'mysql-{VERSAO}-winx64.zip'
MD5 = 'd05e97a33b1bb0f49d88f09447bc3f9c'
PASTA = Path(__file__).resolve().parent / '.kayode'
PORTA = 3307


def baixar_mysql():
    base = PASTA / ARQUIVO.removesuffix('.zip')
    executavel = base / 'bin' / 'mysqld.exe'
    if executavel.exists() and (base / 'share').is_dir():
        return base, executavel
    print('Baixando MySQL oficial (aproximadamente 268 MB)...', flush=True)
    zip_path = PASTA / ARQUIVO
    for url in [f'https://cdn.mysql.com/Downloads/MySQL-8.4/{ARQUIVO}',
                f'https://downloads.mysql.com/archives/get/p/23/file/{ARQUIVO}']:
        try:
            with urllib.request.urlopen(url, timeout=60) as origem, zip_path.open('wb') as destino:
                digest = hashlib.md5()
                while bloco := origem.read(1024 * 1024):
                    destino.write(bloco)
                    digest.update(bloco)
            if digest.hexdigest() != MD5:
                raise RuntimeError('Arquivo MySQL com checksum incorreto.')
            break
        except Exception as erro:
            ultimo = erro
    else:
        raise RuntimeError(f'Não foi possível baixar o MySQL: {ultimo}')
    with zipfile.ZipFile(zip_path) as pacote:
        pacote.extractall(PASTA)
    zip_path.unlink()
    if not executavel.exists():
        raise RuntimeError('Executável MySQL não encontrado após extração.')
    return base, executavel


def iniciar_mysql():
    if os.name != 'nt':
        raise RuntimeError('O modo automático portátil requer Windows 64 bits. Em outro sistema, use as variáveis MYSQL_HOST, MYSQL_USER e MYSQL_PASSWORD para conectar a um MySQL existente.')
    PASTA.mkdir(exist_ok=True)
    segredo = PASTA / 'senha'
    if not segredo.exists():
        segredo.write_text(secrets.token_hex(24), encoding='utf-8')
    senha = segredo.read_text(encoding='utf-8').strip()
    cfg = dict(host='127.0.0.1', port=PORTA, user='root', password=senha,
               charset='utf8mb4', connect_timeout=3)
    # Reutiliza apenas um servidor que aceita a senha privada deste projeto.
    try:
        with pymysql.connect(**cfg):
            return cfg
    except pymysql.MySQLError:
        pass
    with socket.socket() as sock:
        if sock.connect_ex(('127.0.0.1', PORTA)) == 0:
            raise RuntimeError(f'A porta {PORTA} está ocupada por outro servidor.')
    base, exe = baixar_mysql()
    dados = PASTA / 'dados'
    argumentos = [str(exe), '--no-defaults', f'--basedir={base}', f'--datadir={dados}']
    if not (dados / 'mysql').exists():
        print('Preparando banco de dados local...', flush=True)
        subprocess.run(argumentos + ['--initialize-insecure', '--console'], check=True)
    # O arquivo temporário define a senha antes de o servidor aceitar clientes.
    inicial = PASTA / 'inicial.sql'
    inicial.write_text("ALTER USER 'root'@'localhost' IDENTIFIED BY '" + senha + "';\n", encoding='utf-8')
    log = PASTA / 'mysql.log'
    with log.open('ab') as saida:
        processo = subprocess.Popen(argumentos + ['--console', '--bind-address=127.0.0.1',
            f'--port={PORTA}', '--mysqlx=OFF', f'--init-file={inicial}'],
            stdout=saida, stderr=subprocess.STDOUT)
    def parar():
        if processo.poll() is None:
            try:
                with pymysql.connect(**cfg) as db, db.cursor() as c:
                    c.execute('SHUTDOWN')
                processo.wait(timeout=15)
            except Exception:
                processo.terminate()
    atexit.register(parar)
    try:
        for _ in range(90):
            if processo.poll() is not None:
                raise RuntimeError(f'MySQL não iniciou. Consulte {log}. Verifique o Visual C++ Redistributable.')
            try:
                with pymysql.connect(**cfg):
                    return cfg
            except pymysql.MySQLError:
                time.sleep(1)
        raise RuntimeError(f'MySQL não respondeu. Consulte {log}.')
    except BaseException:
        parar()
        raise
    finally:
        inicial.unlink(missing_ok=True)
