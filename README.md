# Projeto Kayode - versão simples

Python (Tkinter) + MySQL. Sete telas: parceiros, doações, recebimento, estoque, receitas, produção e distribuição.

## Executar

1. Execute banco.sql no MySQL Workbench (MySQL 8.0.16+).
2. Copie config.exemplo.ini para config.ini e configure seu MySQL.
3. No terminal da pasta:

```bash
python -m pip install -r requirements.txt
python app.py
```

## Uso

- Parceiros: cadastre um Doador e um Destino. Consulte seus IDs.
- Doações: informe ID do doador, alimento, peso em gramas, retirada e validade (AAAA-MM-DD ou vazio).
- Recebimento: informe ID do lote e peso aprovado em gramas (0 recusa).
- Estoque: consulte o saldo dos lotes.
- Receitas: informe nome e ingredientes como arroz:50,feijão:30 (gramas por marmita).
- Produção: informe ID da receita e quantidade; calcule ou produza.
- Distribuição: informe ID da produção, ID do destino e quantidade.

O banco de dados original foi mantido. O vídeo demonstracao.mp4 mostra a interface original, disponível na branch main.

## Arquivos

- app.py: interface e navegação.
- banco.py: conexão, consultas e regras.
- banco.sql: tabelas e relacionamentos.
- config.exemplo.ini: configuração de exemplo.
- requirements.txt: dependência PyMySQL.
