"""Teste de integração: execute somente com um banco de testes."""
import os
from uuid import uuid4
import banco as b
from streamlit.testing.v1 import AppTest

assert os.getenv('KAYODE_TEST') == '1', 'Use exclusivamente um banco de testes.'
sufixo = uuid4().hex[:8]
doador, destino = 'Horta ' + sufixo, 'Cozinha ' + sufixo
alimento, receita = 'Arroz ' + sufixo, 'Marmita ' + sufixo

def consultar_id(tabela, nome):
    return b.consultar(f'SELECT id FROM {tabela} WHERE nome=%s', (nome,))[1][0][0]

def deve_falhar(funcao, *args):
    try:
        funcao(*args)
    except ValueError:
        return
    raise AssertionError('A operação deveria falhar.')

b.parceiro(doador, 'Doador')
b.parceiro(destino, 'Destino')
id_doador = consultar_id('parceiro', doador)
id_destino = consultar_id('parceiro', destino)
b.doar(id_doador, alimento, '1000', 'Pontes e Lacerda', '')
id_alimento = consultar_id('alimento', alimento)
id_lote = b.consultar('SELECT id FROM lote WHERE alimento_id=%s', (id_alimento,))[1][0][0]
b.receber(id_lote, '1000')
b.receita(receita, alimento + ':100')
id_receita = consultar_id('receita', receita)
assert '10 marmitas possíveis' in b.planejar(id_receita, 6)
deve_falhar(b.produzir, id_receita, 11)
assert b.consultar('SELECT saldo_g FROM lote WHERE id=%s', (id_lote,))[1][0][0] == 1000
b.produzir(id_receita, 6)
assert b.consultar('SELECT saldo_g FROM lote WHERE id=%s', (id_lote,))[1][0][0] == 400
id_producao = b.consultar('SELECT id FROM producao WHERE receita_id=%s', (id_receita,))[1][0][0]
b.entregar(id_producao, id_destino, 4)
deve_falhar(b.entregar, id_producao, id_destino, 3)
b.entregar(id_producao, id_destino, 2)
assert b.consultar('SELECT SUM(quantidade) FROM entrega WHERE producao_id=%s', (id_producao,))[1][0][0] == 6

at = AppTest.from_file('app.py', default_timeout=30).run()
assert not at.exception and not at.error
for nome in ['Parceiros', 'Doações', 'Recebimento', 'Estoque', 'Receitas', 'Produção', 'Distribuição', 'Banco']:
    at.radio[0].set_value(nome).run()
    assert not at.exception and not at.error, nome
    assert at.dataframe, nome
for tabela in ['parceiro', 'alimento', 'lote', 'receita', 'ingrediente', 'producao', 'consumo', 'entrega']:
    at.selectbox[0].set_value(tabela).run()
    assert not at.exception and not at.error and at.dataframe, tabela
print('Fluxo MySQL, rollback, distribuição, oito telas e oito tabelas: OK')
