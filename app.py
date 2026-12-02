import tkinter as tk
from tkinter import ttk, messagebox
import banco

def abrir(funcao):
    for item in pagina.winfo_children():
        item.destroy()
    try:
        funcao()
    except Exception as erro:
        messagebox.showerror("Erro", str(erro))

def tabela(colunas, sql):
    grade = ttk.Treeview(pagina, columns=colunas, show="headings", height=6)
    for coluna in colunas:
        grade.heading(coluna, text=coluna)
        grade.column(coluna, width=130, stretch=True)
    for linha in banco.consultar(sql):
        grade.insert("", "end", values=linha)
    grade.pack(fill="both", expand=True, padx=10, pady=5)

def tela(titulo, campos, acoes, colunas, sql):
    tk.Label(pagina, text=titulo, font=("Arial", 16)).pack(pady=5)
    entradas = []
    for nome in campos:
        tk.Label(pagina, text=nome).pack()
        entrada = tk.Entry(pagina, width=45)
        entrada.pack()
        entradas.append(entrada)
    def executar(acao):
        try:
            acao(*(e.get().strip() for e in entradas))
            abrir(telas[titulo])
        except Exception as erro:
            messagebox.showerror("Erro", str(erro))
    for rotulo, acao in acoes:
        tk.Button(pagina, text=rotulo, command=lambda a=acao: executar(a)).pack(pady=2)
    tabela(colunas, sql)

def parceiros():
    tela("Parceiros", ["Nome", "Tipo (Doador ou Destino)"],
         [("Cadastrar", banco.parceiro)], ["ID", "Nome", "Tipo"],
         "SELECT id, nome, tipo FROM parceiro ORDER BY id")

def doacoes():
    tela("Doações", ["ID do doador", "Alimento", "Peso (g)",
         "Retirada", "Validade (AAAA-MM-DD ou vazio)"],
         [("Registrar", banco.oferecer)], ["ID", "Alimento", "Peso (g)", "Situação"],
         "SELECT l.id, a.nome, l.oferecido_g, l.situacao FROM lote l "
         "JOIN alimento a ON a.id=l.alimento_id ORDER BY l.id")

def recebimento():
    tela("Recebimento", ["ID do lote", "Peso aprovado (g; 0 para recusar)"],
         [("Confirmar", banco.conferir)], ["ID", "Alimento", "Peso (g)", "Validade"],
         "SELECT l.id, a.nome, l.oferecido_g, l.validade FROM lote l "
         "JOIN alimento a ON a.id=l.alimento_id WHERE l.situacao='Pendente'")

def estoque():
    tela("Estoque", [], [], ["ID", "Alimento", "Saldo (g)", "Validade", "Estado"],
         "SELECT l.id, a.nome, l.saldo_g, l.validade, "
         "CASE WHEN l.validade<CURRENT_DATE THEN 'Vencido' ELSE 'Disponível' END "
         "FROM lote l JOIN alimento a ON a.id=l.alimento_id WHERE l.saldo_g>0")

def receitas():
    tela("Receitas", ["Nome", "Ingredientes (arroz:50,feijão:30)"],
         [("Salvar", banco.salvar_receita)], ["ID", "Receita"],
         "SELECT id, nome FROM receita ORDER BY id")

def calcular(receita, meta):
    capacidade, itens = banco.planejar(receita)
    meta = banco.positivo(meta)
    mensagem = f"{capacidade} marmitas possíveis"
    for nome, gramas, saldo in itens:
        falta = max(0, meta * gramas - saldo)
        mensagem += f"\n{nome}: faltam {falta} g"
    messagebox.showinfo("Rendimento", mensagem)

def producao():
    tela("Produção", ["ID da receita", "Quantidade de marmitas"],
         [("Calcular", calcular), ("Produzir", banco.produzir)], ["ID", "Receita"],
         "SELECT id, nome FROM receita ORDER BY id")
    tabela(["ID produção", "Receita", "Quantidade"],
           "SELECT p.id, r.nome, p.quantidade FROM producao p "
           "JOIN receita r ON r.id=p.receita_id ORDER BY p.id")

def distribuicao():
    tela("Distribuição", ["ID da produção", "ID do destino", "Marmitas"],
         [("Entregar", banco.entregar)], ["ID", "Produção", "Destino", "Marmitas"],
         "SELECT e.id, e.producao_id, p.nome, e.quantidade FROM entrega e "
         "JOIN parceiro p ON p.id=e.destino_id ORDER BY e.id")
    tabela(["ID produção", "Marmitas restantes"],
           "SELECT p.id, p.quantidade-COALESCE(SUM(e.quantidade),0) FROM producao p "
           "LEFT JOIN entrega e ON e.producao_id=p.id GROUP BY p.id, p.quantidade")

janela = tk.Tk()
janela.title("Projeto Kayode")
janela.geometry("1000x850")
menu = tk.Frame(janela)
menu.pack(pady=8)
pagina = tk.Frame(janela)
pagina.pack(fill="both", expand=True)
telas = {"Parceiros": parceiros, "Doações": doacoes, "Recebimento": recebimento,
         "Estoque": estoque, "Receitas": receitas, "Produção": producao,
         "Distribuição": distribuicao}
for nome, funcao in telas.items():
    tk.Button(menu, text=nome, command=lambda f=funcao: abrir(f)).pack(side="left")
abrir(parceiros)
janela.mainloop()
