import streamlit as st
import banco as b
import pandas as pd

st.set_page_config(page_title='Kayode | Rede solidária', page_icon='🌱', layout='wide')

telas = {
    'Parceiros': (['Nome', 'Tipo (Doador ou Destino)'], [('Cadastrar', b.parceiro)],
                  ['SELECT id, nome, tipo FROM parceiro']),
    'Doações': (['ID do doador', 'Alimento', 'Peso em gramas', 'Retirada', 'Validade AAAA-MM-DD (opcional)'],
                [('Registrar', b.doar)],
                ["SELECT id, nome FROM parceiro WHERE tipo='Doador'",
                 'SELECT l.id, a.nome, l.oferecido_g, l.situacao FROM lote l JOIN alimento a ON a.id=l.alimento_id']),
    'Recebimento': (['ID do lote', 'Peso recebido em gramas (0 = recusar)'], [('Conferir', b.receber)],
                    ["SELECT l.id, a.nome, l.retirada, l.oferecido_g, l.validade FROM lote l JOIN alimento a ON a.id=l.alimento_id WHERE l.situacao='Pendente'"]),
    'Estoque': ([], [], ["SELECT l.id, a.nome, l.saldo_g, l.validade, CASE WHEN l.validade<CURRENT_DATE THEN 'Vencido' ELSE 'Disponível' END AS situacao FROM lote l JOIN alimento a ON a.id=l.alimento_id WHERE l.saldo_g>0"]),
    'Receitas': (['Nome da receita', 'Ingredientes (arroz:50,feijão:30)'], [('Salvar', b.receita)],
                 ['SELECT r.id, r.nome, a.nome AS alimento, i.gramas FROM receita r JOIN ingrediente i ON r.id=i.receita_id JOIN alimento a ON a.id=i.alimento_id']),
    'Produção': (['ID da receita', 'Meta de marmitas'], [('Calcular', b.planejar), ('Produzir', b.produzir)],
                 ['SELECT id, nome FROM receita']),
    'Distribuição': (['ID da produção', 'ID do destino', 'Quantidade'], [('Entregar', b.entregar)],
                     ['SELECT p.id, p.quantidade-COALESCE(SUM(e.quantidade),0) AS disponivel FROM producao p LEFT JOIN entrega e ON e.producao_id=p.id GROUP BY p.id,p.quantidade',
                      "SELECT id, nome FROM parceiro WHERE tipo='Destino'", 'SELECT id, producao_id, destino_id, quantidade FROM entrega'])
}

icones = {'Parceiros': '🤝', 'Doações': '🥕', 'Recebimento': '📥', 'Estoque': '📦',
          'Receitas': '📋', 'Produção': '🍲', 'Distribuição': '🚚', 'Banco': '🗃️'}
descricoes = {
    'Parceiros': 'Cadastre quem doa alimentos e quem recebe as marmitas.',
    'Doações': 'Registre alimentos oferecidos e organize a retirada.',
    'Recebimento': 'Confira o peso recebido ou recuse um lote.',
    'Estoque': 'Acompanhe os saldos em gramas e a validade dos alimentos.',
    'Receitas': 'Defina os ingredientes e a porção de cada marmita.',
    'Produção': 'Calcule o rendimento e registre a produção.',
    'Distribuição': 'Registre a entrega de marmitas aos destinos.',
    'Banco': 'Consulte os registros das oito tabelas do MySQL, sem alterá-los.'
}
tabelas = ['parceiro', 'alimento', 'lote', 'receita', 'ingrediente', 'producao', 'consumo', 'entrega']

st.sidebar.title('🌱 KAYODE')
st.sidebar.caption('Rede solidária • Pontes e Lacerda')
opcoes = list(telas) + ['Banco']
if 'tela' not in st.session_state:
    inicial = st.query_params.get('tela', 'Parceiros')
    st.session_state.tela = inicial if inicial in opcoes else 'Parceiros'
nome = st.sidebar.radio('Navegação', opcoes, key='tela', format_func=lambda n: icones[n] + '  ' + n)
if st.query_params.get('tela') != nome:
    st.query_params['tela'] = nome
st.sidebar.divider()
st.sidebar.caption('Alimentos que viram oportunidades.')
st.caption('KAYODE / REDE DE COMBATE AO DESPERDÍCIO')
st.title(icones[nome] + ' ' + nome)
st.write(descricoes[nome])
st.divider()

if nome == 'Banco':
    tabela = st.selectbox('Tabela MySQL', tabelas)
    campos, acoes, consultas = [], [], [f'SELECT * FROM `{tabela}`']
else:
    campos, acoes, consultas = telas[nome]

if acoes:
    with st.form(nome):
        entradas = [st.selectbox(campo, ['Doador', 'Destino']) if campo == 'Tipo (Doador ou Destino)'
                    else st.text_input(campo).strip() for campo in campos]
        for rotulo, funcao in acoes:
            if st.form_submit_button(rotulo, type='primary'):
                try:
                    st.success(funcao(*entradas) or 'Operação realizada!')
                except Exception as erro:
                    st.error(str(erro))

try:
    for sql in consultas:
        colunas, registros = b.consultar(sql)
        dados = pd.DataFrame(registros, columns=colunas)
        st.caption(f'{len(dados)} registro(s)')
        st.dataframe(dados, hide_index=True, use_container_width=True)
except Exception as erro:
    st.error('Não foi possível consultar o MySQL: ' + str(erro))
