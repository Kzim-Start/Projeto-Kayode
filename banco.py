from contextlib import contextmanager
from functools import lru_cache
from pathlib import Path
from datetime import date
import os
import pymysql

PASTA = Path(__file__).resolve().parent

@lru_cache(maxsize=1)
def preparar():
    # O modo externo é opcional; o padrão é um MySQL privado automático.
    if os.getenv('MYSQL_HOST'):
        cfg = dict(host=os.environ['MYSQL_HOST'], port=int(os.getenv('MYSQL_PORT', '3306')),
                   user=os.getenv('MYSQL_USER', 'root'), password=os.getenv('MYSQL_PASSWORD', ''),
                   charset='utf8mb4', connect_timeout=5)
    else:
        from mysql_local import iniciar_mysql
        cfg = iniciar_mysql()
    with pymysql.connect(**cfg) as db, db.cursor() as cursor:
        for comando in (PASTA / 'banco.sql').read_text(encoding='utf-8').split(';'):
            if comando.strip():
                cursor.execute(comando)
        db.commit()
    return dict(cfg, database='kayode')


@contextmanager
def transacao():
    db = pymysql.connect(**preparar())
    try:
        with db.cursor() as cursor:
            yield cursor
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def consultar(sql, valores=()):
    with transacao() as c:
        c.execute(sql, valores)
        return tuple(d[0] for d in c.description), c.fetchall()


def gravar(sql, valores):
    with transacao() as c:
        c.execute(sql, valores)
        if c.rowcount != 1:
            raise ValueError('Registro inexistente ou dados inválidos.')


def numero(valor, minimo=1):
    n = int(valor)
    if not minimo <= n <= 2147483647:
        raise ValueError('Quantidade ou ID inválido.')
    return n


def parceiro(nome, tipo):
    if not nome or tipo not in ('Doador', 'Destino'):
        raise ValueError('Informe o nome e o tipo correto.')
    gravar('INSERT INTO parceiro (nome,tipo) VALUES (%s,%s)', (nome,tipo))


def alimento(c, nome):
    if not nome:
        raise ValueError('Informe o alimento.')
    c.execute('INSERT INTO alimento (nome) VALUES (%s) ON DUPLICATE KEY UPDATE id=LAST_INSERT_ID(id)', (nome,))
    return c.lastrowid


def doar(doador, nome, peso, retirada, validade):
    dia = date.fromisoformat(validade) if validade else None
    if not retirada or (dia and dia < date.today()):
        raise ValueError('Confira a retirada e a validade.')
    with transacao() as c:
        item = alimento(c, nome)
        c.execute("INSERT INTO lote (doador_id,alimento_id,oferecido_g,retirada,validade) SELECT id,%s,%s,%s,%s FROM parceiro WHERE id=%s AND tipo='Doador'", (item,numero(peso),retirada,dia,numero(doador)))
        if c.rowcount != 1:
            raise ValueError('Doador inválido.')


def receber(lote, peso):
    peso = numero(peso, 0)
    situacao = 'Recebido' if peso else 'Recusado'
    gravar("UPDATE lote SET recebido_g=%s,saldo_g=%s,situacao=%s WHERE id=%s AND situacao='Pendente' AND oferecido_g>=%s AND (%s=0 OR validade IS NULL OR validade>=CURRENT_DATE)", (peso,peso,situacao,numero(lote),peso,peso))


def receita(nome, ingredientes):
    if not nome or not ingredientes:
        raise ValueError('Preencha a receita e seus ingredientes.')
    with transacao() as c:
        c.execute('INSERT INTO receita (nome) VALUES (%s)', (nome,))
        id_receita = c.lastrowid
        itens = ingredientes.items() if isinstance(ingredientes, dict) else (item.split(':') for item in ingredientes.split(','))
        for nome, gramas in itens:
            c.execute('INSERT INTO ingrediente VALUES (%s,%s,%s)', (id_receita,alimento(c,nome.strip()),numero(gramas)))


def planejar(receita, meta):
    meta = numero(meta)
    sql = "SELECT a.nome,i.gramas,COALESCE(SUM(l.saldo_g),0) FROM ingrediente i JOIN alimento a ON a.id=i.alimento_id LEFT JOIN lote l ON l.alimento_id=a.id AND l.situacao='Recebido' AND (l.validade IS NULL OR l.validade>=CURRENT_DATE) WHERE i.receita_id=%s GROUP BY a.id,a.nome,i.gramas"
    _, itens = consultar(sql, (numero(receita),))
    if not itens:
        raise ValueError('Receita sem ingredientes ou inexistente.')
    total = min(int(saldo)//g for _,g,saldo in itens)
    faltas = [f'{nome}: {max(0,meta*g-int(saldo))} g' for nome,g,saldo in itens]
    return f'{total} marmitas possíveis. Falta para a meta:\n' + '\n'.join(faltas)


def produzir(receita, quantidade):
    receita, quantidade = numero(receita), numero(quantidade)
    with transacao() as c:
        c.execute('SELECT alimento_id,gramas FROM ingrediente WHERE receita_id=%s ORDER BY alimento_id', (receita,))
        itens = c.fetchall()
        if not itens:
            raise ValueError('Receita sem ingredientes ou inexistente.')
        c.execute('INSERT INTO producao (receita_id,quantidade,dia) VALUES (%s,%s,CURRENT_DATE)', (receita,quantidade))
        producao = c.lastrowid
        for item, gramas in itens:
            falta = gramas * quantidade
            c.execute("SELECT id,saldo_g FROM lote WHERE alimento_id=%s AND situacao='Recebido' AND saldo_g>0 AND (validade IS NULL OR validade>=CURRENT_DATE) ORDER BY validade IS NULL,validade,id FOR UPDATE", (item,))
            for lote, saldo in c.fetchall():
                usado = min(falta, saldo)
                c.execute('UPDATE lote SET saldo_g=saldo_g-%s WHERE id=%s', (usado,lote))
                c.execute('INSERT INTO consumo VALUES (%s,%s,%s)', (producao,lote,usado))
                falta -= usado
                if falta == 0:
                    break
            if falta:
                raise ValueError('Estoque insuficiente.')


def entregar(producao, destino, quantidade):
    producao, destino, quantidade = numero(producao), numero(destino), numero(quantidade)
    with transacao() as c:
        c.execute('SELECT quantidade FROM producao WHERE id=%s FOR UPDATE', (producao,))
        linha = c.fetchone()
        if not linha:
            raise ValueError('Produção inexistente.')
        c.execute('SELECT COALESCE(SUM(quantidade),0) FROM entrega WHERE producao_id=%s', (producao,))
        if quantidade > linha[0] - c.fetchone()[0]:
            raise ValueError('Quantidade acima do saldo.')
        c.execute("INSERT INTO entrega (producao_id,destino_id,quantidade,dia) SELECT %s,id,%s,CURRENT_DATE FROM parceiro WHERE id=%s AND tipo='Destino'", (producao,quantidade,destino))
        if c.rowcount != 1:
            raise ValueError('Destino inválido.')
