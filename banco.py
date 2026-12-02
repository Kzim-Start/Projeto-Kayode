from configparser import ConfigParser
from contextlib import contextmanager
from pathlib import Path
from datetime import date
import pymysql

@contextmanager
def transacao():
    config = ConfigParser(interpolation=None)
    config.read(Path(__file__).with_name("config.ini"), encoding="utf-8")
    d = config["mysql"]
    conexao = pymysql.connect(host=d["host"], port=d.getint("porta"), user=d["usuario"],
                              password=d["senha"], database=d["banco"], charset="utf8mb4")
    try:
        with conexao.cursor() as c:
            yield c
        conexao.commit()
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()

def consultar(sql, valores=()):
    with transacao() as c:
        c.execute(sql, valores)
        return c.fetchall()

def positivo(valor):
    n = int(valor)
    if not 0 < n <= 2147483647:
        raise ValueError("Informe um inteiro positivo válido.")
    return n

def parceiro(nome, tipo):
    if not nome or tipo not in ("Doador", "Destino"):
        raise ValueError("Informe nome e tipo Doador ou Destino.")
    with transacao() as c:
        c.execute("INSERT INTO parceiro (nome,tipo) VALUES (%s,%s)", (nome,tipo))

def id_alimento(c, nome):
    if not nome:
        raise ValueError("Informe o alimento.")
    c.execute("INSERT INTO alimento (nome) VALUES (%s) "
              "ON DUPLICATE KEY UPDATE id=LAST_INSERT_ID(id)", (nome,))
    return c.lastrowid

def oferecer(doador, alimento, peso, retirada, validade):
    dia = date.fromisoformat(validade) if validade else None
    if not retirada or (dia and dia < date.today()):
        raise ValueError("Confira a retirada e a validade.")
    with transacao() as c:
        codigo = id_alimento(c, alimento)
        c.execute("INSERT INTO lote (doador_id,alimento_id,oferecido_g,retirada,validade) "
                  "SELECT id,%s,%s,%s,%s FROM parceiro WHERE id=%s AND tipo='Doador'",
                  (codigo, positivo(peso), retirada, dia, positivo(doador)))
        if not c.rowcount:
            raise ValueError("ID de doador inválido.")

def conferir(lote, peso):
    peso = int(peso)
    if peso < 0:
        raise ValueError("Peso inválido.")
    with transacao() as c:
        c.execute("UPDATE lote SET recebido_g=%s, saldo_g=%s, situacao=%s "
                  "WHERE id=%s AND situacao='Pendente' AND oferecido_g>=%s "
                  "AND (%s=0 OR validade IS NULL OR validade>=CURRENT_DATE)",
                  (peso,peso,"Recebido" if peso else "Recusado",positivo(lote),peso,peso))
        if not c.rowcount:
            raise ValueError("Lote inválido, já conferido, vencido ou peso excessivo.")

def salvar_receita(nome, itens):
    if not nome or not itens:
        raise ValueError("Informe a receita e os ingredientes.")
    with transacao() as c:
        c.execute("INSERT INTO receita (nome) VALUES (%s)", (nome,))
        receita = c.lastrowid
        for item in itens.split(","):
            alimento, gramas = item.split(":")
            codigo = id_alimento(c, alimento.strip())
            c.execute("INSERT INTO ingrediente VALUES (%s,%s,%s)",
                      (receita,codigo,positivo(gramas)))

def planejar(receita):
    itens = consultar("SELECT a.nome,i.gramas,COALESCE(SUM(l.saldo_g),0) "
                      "FROM ingrediente i JOIN alimento a ON a.id=i.alimento_id "
                      "LEFT JOIN lote l ON l.alimento_id=a.id AND l.situacao='Recebido' "
                      "AND (l.validade IS NULL OR l.validade>=CURRENT_DATE) "
                      "WHERE i.receita_id=%s GROUP BY a.id,a.nome,i.gramas", (positivo(receita),))
    return min((int(s)//g for _,g,s in itens), default=0), itens

def produzir(receita, quantidade):
    receita, quantidade = positivo(receita), positivo(quantidade)
    with transacao() as c:
        c.execute("SELECT alimento_id,gramas FROM ingrediente WHERE receita_id=%s "
                  "ORDER BY alimento_id", (receita,))
        ingredientes = c.fetchall()
        if not ingredientes:
            raise ValueError("Receita inválida.")
        c.execute("INSERT INTO producao (receita_id,quantidade,dia) "
                  "VALUES (%s,%s,CURRENT_DATE)", (receita,quantidade))
        producao = c.lastrowid
        for alimento, gramas in ingredientes:
            falta = gramas * quantidade
            c.execute("SELECT id,saldo_g FROM lote WHERE alimento_id=%s AND saldo_g>0 "
                      "AND situacao='Recebido' AND (validade IS NULL OR validade>=CURRENT_DATE) "
                      "ORDER BY validade IS NULL,validade,id FOR UPDATE", (alimento,))
            for lote, saldo in c.fetchall():
                usado = min(falta,saldo)
                c.execute("UPDATE lote SET saldo_g=saldo_g-%s WHERE id=%s", (usado,lote))
                c.execute("INSERT INTO consumo VALUES (%s,%s,%s)", (producao,lote,usado))
                falta -= usado
                if falta == 0:
                    break
            if falta:
                raise ValueError("Estoque insuficiente.")

def entregar(producao, destino, quantidade):
    producao, destino, quantidade = map(positivo, (producao,destino,quantidade))
    with transacao() as c:
        c.execute("SELECT quantidade FROM producao WHERE id=%s FOR UPDATE", (producao,))
        registro = c.fetchone()
        if not registro:
            raise ValueError("Produção inválida.")
        c.execute("SELECT COALESCE(SUM(quantidade),0) FROM entrega WHERE producao_id=%s",
                  (producao,))
        if quantidade > registro[0] - c.fetchone()[0]:
            raise ValueError("Marmitas insuficientes.")
        c.execute("INSERT INTO entrega (producao_id,destino_id,quantidade,dia) "
                  "SELECT %s,id,%s,CURRENT_DATE FROM parceiro WHERE id=%s AND tipo='Destino'",
                  (producao,quantidade,destino))
        if not c.rowcount:
            raise ValueError("Destino inválido.")
