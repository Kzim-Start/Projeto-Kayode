import tkinter as tk
from tkinter import ttk, messagebox
import banco as b


def abrir(nome):
    for filho in pagina.winfo_children():
        filho.destroy()
    campos, acoes, consultas = telas[nome]
    ttk.Label(pagina, text=nome, font=('Arial', 18)).pack(pady=8)
    entradas = []
    for campo in campos:
        ttk.Label(pagina, text=campo).pack()
        entrada = ttk.Entry(pagina, width=45)
        entrada.pack(pady=2)
        entradas.append(entrada)

    def executar(funcao):
        try:
            resposta = funcao(*(e.get().strip() for e in entradas))
            messagebox.showinfo('Kayode', resposta or 'Operação realizada!')
            abrir(nome)
        except Exception as erro:
            messagebox.showerror('Erro', str(erro))

    for rotulo, funcao in acoes:
        ttk.Button(pagina, text=rotulo, command=lambda f=funcao: executar(f)).pack(pady=3)
    try:
        for sql in consultas:
            colunas, registros = b.consultar(sql)
            grade = ttk.Treeview(pagina, columns=colunas, show='headings', height=5)
            for coluna in colunas:
                grade.heading(coluna, text=coluna)
                grade.column(coluna, width=105)
            for registro in registros:
                grade.insert('', 'end', values=registro)
            grade.pack(fill='x', pady=5)
    except Exception as erro:
        messagebox.showerror('Banco de dados', str(erro))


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

janela = tk.Tk()
janela.title('Kayode - Pontes e Lacerda')
janela.geometry('1000x750')
menu = ttk.Frame(janela)
menu.pack(pady=5)
pagina = ttk.Frame(janela, padding=12)
pagina.pack(fill='both', expand=True)
for nome in telas:
    ttk.Button(menu, text=nome, command=lambda n=nome: abrir(n)).pack(side='left')
abrir('Parceiros')
janela.mainloop()
