import streamlit as st
import pandas as pd
import banco as b

st.set_page_config(page_title='Kayode | Rede solidária', page_icon='🌱', layout='wide')
icones = {'Parceiros': '🤝', 'Doações': '🥕', 'Recebimento': '📥', 'Estoque': '📦',
          'Receitas': '📋', 'Produção': '🍲', 'Distribuição': '🚚', 'Banco': '🗃️'}
tabelas = ['parceiro', 'alimento', 'lote', 'receita', 'ingrediente', 'producao', 'consumo', 'entrega']

def consultar(sql):
    return b.consultar(sql)[1]

def mostrar(sql):
    colunas, registros = b.consultar(sql)
    st.dataframe(pd.DataFrame(registros, columns=colunas), hide_index=True)

def escolher(rotulo, registros):
    opcoes = {linha[1]: linha for linha in registros}
    escolha = st.selectbox(rotulo, list(opcoes))
    if escolha is None:
        st.info('Nenhum registro disponível. Cadastre os dados na etapa anterior.')
    return opcoes.get(escolha)

def salvar(funcao, *args):
    try:
        funcao(*args)
        st.session_state.aviso = 'Operação realizada!'
        st.rerun()
    except Exception as erro:
        st.error(str(erro))

st.sidebar.title('🌱 KAYODE')
st.sidebar.caption('Rede solidária • Pontes e Lacerda')
if 'tela' not in st.session_state:
    inicial = st.query_params.get('tela', 'Parceiros')
    st.session_state.tela = inicial if inicial in icones else 'Parceiros'
tela = st.sidebar.radio('Navegação', list(icones), key='tela', format_func=lambda n: icones[n] + ' ' + n)
if st.query_params.get('tela') != tela:
    st.query_params['tela'] = tela
st.sidebar.caption('Alimentos que viram oportunidades.')
st.caption('KAYODE / REDE DE COMBATE AO DESPERDÍCIO')
st.title(icones[tela] + ' ' + tela)
if 'aviso' in st.session_state:
    st.success(st.session_state.pop('aviso'))

try:
    if tela == 'Parceiros':
        nome = st.text_input('Nome')
        tipo = st.selectbox('Tipo', ['Doador', 'Destino'])
        if st.button('Cadastrar', type='primary'):
            salvar(b.parceiro, nome.strip(), tipo)
        mostrar('SELECT id,nome,tipo FROM parceiro')

    elif tela == 'Doações':
        doador = escolher('Doador', consultar("SELECT id,nome FROM parceiro WHERE tipo='Doador' ORDER BY nome"))
        alimento = st.text_input('Alimento')
        peso = st.number_input('Quantidade em gramas', min_value=1, value=1000, step=100)
        with st.expander('Detalhes opcionais: retirada e validade'):
            retirada = st.text_input('Local de retirada')
            validade = st.date_input('Validade', value=None, min_value=None, format='DD/MM/YYYY')
        if st.button('Registrar', type='primary', disabled=doador is None):
            salvar(b.doar, doador[0], alimento.strip(), peso, retirada.strip() or 'Não informada', validade.isoformat() if validade else '')
        mostrar('SELECT l.id,p.nome AS doador,a.nome AS alimento,l.oferecido_g,l.situacao FROM lote l JOIN parceiro p ON p.id=l.doador_id JOIN alimento a ON a.id=l.alimento_id')

    elif tela == 'Recebimento':
        lote = escolher('Doação pendente', consultar("SELECT l.id,CONCAT(a.nome,' • ',p.nome,' • ',l.oferecido_g,' g (#',l.id,')'),l.oferecido_g FROM lote l JOIN alimento a ON a.id=l.alimento_id JOIN parceiro p ON p.id=l.doador_id WHERE l.situacao='Pendente' ORDER BY l.id"))
        if lote:
            parcial = st.checkbox('Recebimento parcial')
            peso = st.number_input('Peso recebido (g)', min_value=1, max_value=lote[2], value=lote[2], key=f'peso_{lote[0]}') if parcial else lote[2]
            if st.button('Confirmar recebimento', type='primary'):
                salvar(b.receber, lote[0], peso)
            if st.button('Recusar'):
                salvar(b.receber, lote[0], 0)
        mostrar("SELECT l.id,a.nome,l.oferecido_g,l.validade,l.situacao FROM lote l JOIN alimento a ON a.id=l.alimento_id WHERE l.situacao='Pendente'")

    elif tela == 'Estoque':
        mostrar("SELECT a.nome,l.saldo_g,l.validade,CASE WHEN l.validade<CURRENT_DATE THEN 'Vencido' ELSE 'Disponível' END AS situacao FROM lote l JOIN alimento a ON a.id=l.alimento_id WHERE l.saldo_g>0")

    elif tela == 'Receitas':
        nome = st.text_input('Nome da receita')
        alimentos = [linha[0] for linha in consultar('SELECT nome FROM alimento ORDER BY nome')]
        ingredientes = st.multiselect('Ingredientes', alimentos)
        porcoes = {item: st.number_input(f'{item} por marmita (g)', min_value=1, value=50, key=f'porcao_{item}') for item in ingredientes}
        if st.button('Salvar receita', type='primary', disabled=not ingredientes):
            salvar(b.receita, nome.strip(), porcoes)
        mostrar('SELECT r.nome AS receita,a.nome AS alimento,i.gramas FROM receita r JOIN ingrediente i ON r.id=i.receita_id JOIN alimento a ON a.id=i.alimento_id')

    elif tela == 'Produção':
        receita = escolher('Receita', consultar('SELECT id,nome FROM receita ORDER BY nome'))
        quantidade = st.number_input('Quantidade de marmitas', min_value=1, value=10)
        if st.button('Calcular', disabled=receita is None):
            st.info(b.planejar(receita[0], quantidade))
        if st.button('Produzir', type='primary', disabled=receita is None):
            salvar(b.produzir, receita[0], quantidade)
        mostrar('SELECT p.id,r.nome,p.quantidade,p.dia FROM producao p JOIN receita r ON r.id=p.receita_id')

    elif tela == 'Distribuição':
        producao = escolher('Marmitas disponíveis', consultar("SELECT p.id,CONCAT(r.nome,' • ',p.dia,' (#',p.id,')'),p.quantidade-COALESCE(SUM(e.quantidade),0) AS saldo FROM producao p JOIN receita r ON r.id=p.receita_id LEFT JOIN entrega e ON e.producao_id=p.id GROUP BY p.id,r.nome,p.dia,p.quantidade HAVING saldo>0 ORDER BY p.id"))
        destino = escolher('Destino', consultar("SELECT id,nome FROM parceiro WHERE tipo='Destino' ORDER BY nome"))
        if producao and destino:
            saldo = int(producao[2])
            quantidade = st.number_input('Quantidade', min_value=1, max_value=saldo, value=saldo, key=f'entrega_{producao[0]}_{saldo}')
            if st.button('Entregar', type='primary'):
                salvar(b.entregar, producao[0], destino[0], quantidade)
        mostrar('SELECT e.id,p.nome AS destino,e.quantidade,e.dia FROM entrega e JOIN parceiro p ON p.id=e.destino_id')

    else:
        tabela = st.selectbox('Tabela MySQL', tabelas)
        mostrar(f'SELECT * FROM `{tabela}`')
except Exception as erro:
    st.error(str(erro))
