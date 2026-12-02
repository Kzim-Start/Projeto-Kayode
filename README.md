# Projeto Kayode - versão simplificada

Sistema desktop em Python (Tkinter) e MySQL para doações, estoque, receitas, produção e distribuição de marmitas em Pontes e Lacerda.

## Executar
1. Execute `banco.sql` no MySQL Workbench (MySQL 8.0.16+).
2. Copie `config.exemplo.ini` para `config.ini` e informe os dados do MySQL.
3. No terminal da pasta, execute:

```bash
python -m pip install -r requirements.txt
python app.py
```

## Usar
Sete telas: Parceiros, Doações, Recebimento, Estoque, Receitas, Produção e Distribuição. Digite os IDs das tabelas, pesos inteiros em gramas, validade AAAA-MM-DD (opcional) e ingredientes como `arroz:50,feijão:30`. Consulte [DOCUMENTACAO.md](DOCUMENTACAO.md).

## Arquivos
- `app.py`: telas, campos, botões e tabelas.
- `banco.py`: conexão, consultas, gravações e regras de negócio.
- `banco.sql`: estrutura MySQL original.
- `config.exemplo.ini`: modelo da conexão.
- `requirements.txt`: dependência.

A versão original permanece na branch `backup-original`.
