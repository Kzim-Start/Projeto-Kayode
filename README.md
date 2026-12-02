# Projeto Kayode

Sistema web em Python (Streamlit + MySQL) para doações de alimentos, estoque, produção e distribuição de marmitas em Pontes e Lacerda.

## Executar
1. Execute `banco.sql` no MySQL Workbench (MySQL 8.0.16+).
2. Copie `config.exemplo.ini` para `config.ini` e informe os dados do MySQL.
3. No terminal da pasta do projeto:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.address 127.0.0.1
```

Abra http://localhost:8501 no navegador. O MySQL utiliza a porta 3306 por padrão.

## Telas
Parceiros, Doações, Recebimento, Estoque, Receitas, Produção e Distribuição. Use os IDs exibidos nas tabelas, pesos inteiros em gramas, validade AAAA-MM-DD (opcional) e ingredientes como `arroz:50,feijão:30`.

## Arquivos
- `app.py`: interface web e navegação.
- `banco.py`: conexão, consultas e regras de negócio.
- `banco.sql`: estrutura MySQL.
- `config.exemplo.ini`: modelo de conexão.
- `requirements.txt`: dependências.
- [DOCUMENTACAO.md](DOCUMENTACAO.md): diagrama ER e tutorial.

Projeto acadêmico para execução local, sem autenticação de usuários.
A versão desktop original permanece na branch `backup-original`.
