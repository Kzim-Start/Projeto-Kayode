import streamlit as st
import banco as b

st.set_page_config(page_title='Kayode', layout='wide')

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

nome = st.sidebar.radio('Menu', list(telas))
st.title('Kayode - ' + nome)
campos, acoes, consultas = telas[nome]

if acoes:
    with st.form(nome):
        entradas = [st.text_input(campo).strip() for campo in campos]
        for rotulo, funcao in acoes:
            if st.form_submit_button(rotulo):
                try:
                    st.success(funcao(*entradas) or 'Operação realizada!')
                except Exception as erro:
                    st.error(str(erro))

try:
    for sql in consultas:
        colunas, registros = b.consultar(sql)
        st.dataframe([dict(zip(colunas, linha)) for linha in registros])
except Exception as erro:
    st.error(str(erro))
