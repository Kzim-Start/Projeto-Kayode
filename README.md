# Projeto Kayode

Sistema web em Python (Streamlit + MySQL) para doações de alimentos, estoque, produção e distribuição de marmitas em Pontes e Lacerda.

## Executar no Windows 64 bits

Com Python 3.10+ instalado, dê dois cliques em **INICIAR.bat**. Não é necessário criar config.ini, instalar Workbench ou executar banco.sql manualmente.

Ou, no terminal da pasta do projeto:

```bash
python -m pip install -r requirements.txt
python iniciar.py
```

O iniciador baixa o MySQL Community Server oficial (cerca de 268 MB) na primeira execução, prepara o banco privado e abre o navegador. Precisa de internet na primeira execução, espaço em disco e Microsoft Visual C++ Redistributable 2019 ou posterior. Nas próximas execuções reutiliza o banco e os dados de `.kayode/`. Não apague essa pasta; ela contém os dados e a senha gerada automaticamente. Não envie essa pasta ao GitHub.

- Sistema: http://localhost:8501
- Painel: http://localhost:8501/?tela=Banco
- MySQL privado: 127.0.0.1:3307

Mantenha o terminal aberto durante o uso. Ctrl+C encerra o servidor. O sistema usa HTTP local, não é hospedagem HTTPS pública.

## MySQL externo (opcional)

Para usar um MySQL já instalado (inclusive Linux/macOS), defina as variáveis de ambiente MYSQL_HOST, MYSQL_PORT, MYSQL_USER e MYSQL_PASSWORD. O usuário precisa de permissão para criar o banco kayode e suas tabelas. O modo portátil não altera nem migra o banco de uma instalação anterior. config.exemplo.ini é apenas referência histórica, não é mais necessário.

## Telas
Parceiros, Doações, Recebimento, Estoque, Receitas, Produção e Distribuição e Banco (consulta às oito tabelas). Selecione os registros pelo nome, informe pesos inteiros em gramas e use os detalhes opcionais quando necessário. O recebimento e a distribuição sugerem automaticamente a quantidade integral. Na receita, selecione os ingredientes e informe suas porções.

## Arquivos
- `app.py`: interface web e navegação.
- `banco.py`: conexão, consultas e regras de negócio.
- `banco.sql`: estrutura MySQL.
- `iniciar.py` e `INICIAR.bat`: inicialização automática.
- `mysql_local.py`: prepara o servidor MySQL privado.
- `config.exemplo.ini`: referência antiga, não é usado automaticamente.
- `requirements.txt`: dependências.
- `.streamlit/config.toml`: tema e porta HTTP local.
- `test_kayode.py`: teste de integração (somente em banco de testes).
- [DOCUMENTACAO.md](DOCUMENTACAO.md): diagrama ER e tutorial.

Projeto acadêmico para execução local, sem autenticação de usuários.
A versão desktop original permanece na branch `backup-original`.
