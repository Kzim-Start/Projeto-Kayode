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

Abra [o sistema](http://localhost:8501) ou [o painel do banco](http://localhost:8501/?tela=Banco) no navegador, após iniciar o aplicativo. O MySQL utiliza a porta 3306 por padrão. O painel HTTP é somente para consulta; não expõe a porta do MySQL nem requer um servidor separado.

## Telas
Parceiros, Doações, Recebimento, Estoque, Receitas, Produção e Distribuição e Banco (consulta às oito tabelas). Selecione os registros pelo nome, informe pesos inteiros em gramas e use os detalhes opcionais quando necessário. O recebimento e a distribuição sugerem automaticamente a quantidade integral. Na receita, selecione os ingredientes e informe suas porções.

## Arquivos
- `app.py`: interface web e navegação.
- `banco.py`: conexão, consultas e regras de negócio.
- `banco.sql`: estrutura MySQL.
- `config.exemplo.ini`: modelo de conexão.
- `requirements.txt`: dependências.
- `.streamlit/config.toml`: tema e porta HTTP local.
- `test_kayode.py`: teste de integração (somente em banco de testes).
- [DOCUMENTACAO.md](DOCUMENTACAO.md): diagrama ER e tutorial.

Projeto acadêmico para execução local, sem autenticação de usuários.
A versão desktop original permanece na branch `backup-original`.
