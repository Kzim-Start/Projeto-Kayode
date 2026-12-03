"""Inicie o Kayode com python iniciar.py."""
import os
import sys
import subprocess
import threading
import time
import urllib.request
import webbrowser
from pathlib import Path

def abrir():
    for _ in range(60):
        try:
            with urllib.request.urlopen('http://127.0.0.1:8501/_stcore/health', timeout=2):
                webbrowser.open('http://localhost:8501')
                return
        except OSError:
            time.sleep(1)

if __name__ == '__main__':
    os.chdir(Path(__file__).resolve().parent)
    try:
        import banco
        print('Preparando Kayode...', flush=True)
        cfg = banco.preparar()
        env = dict(os.environ, MYSQL_HOST=cfg['host'], MYSQL_PORT=str(cfg['port']),
                   MYSQL_USER=cfg['user'], MYSQL_PASSWORD=cfg['password'])
        threading.Thread(target=abrir, daemon=True).start()
        subprocess.run([sys.executable, '-m', 'streamlit', 'run', 'app.py',
                        '--server.address', '127.0.0.1', '--server.port', '8501'], env=env, check=True)
    except KeyboardInterrupt:
        pass
    except Exception as erro:
        print(f'Não foi possível iniciar: {erro}', file=sys.stderr)
        sys.exit(1)
