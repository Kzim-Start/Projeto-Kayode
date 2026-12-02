# Documentação - Kayode Web

## Diagrama ER

```mermaid
erDiagram
    parceiro ||--o{ lote : doa
    alimento ||--o{ lote : identifica
    receita ||--|{ ingrediente : contem
    alimento ||--o{ ingrediente : utiliza
    receita ||--o{ producao : gera
    producao ||--o{ consumo : registra
    lote ||--o{ consumo : fornece
    producao ||--o{ entrega : possibilita
    parceiro ||--o{ entrega : recebe
```

As colunas, chaves primárias e estrangeiras estão em `banco.sql` (esquema original).

## Tutorial
Antes de usar, execute o banco.sql no MySQL, configure o config.ini e instale as dependências. Inicie com `python -m streamlit run app.py --server.address 127.0.0.1`, abra http://localhost:8501 e escolha a tela pelo menu lateral.

1. Parceiros: cadastre Horta do Vale, tipo `Doador`, e Cozinha do Bairro, tipo `Destino`.
2. Doações: use o ID do doador na tabela. Cadastre arroz (5000 g), feijão (3000 g) e abóbora (4000 g). Informe retirada e validade futura em AAAA-MM-DD, ou deixe vazia se não houver rótulo.
3. Recebimento: informe o ID de cada lote e o peso recebido. Use 0 para recusar.
4. Estoque: consulte saldos e validade. Lotes vencidos não podem ser usados.
5. Receitas: cadastre `Marmita` com `arroz:50,feijão:30,abóbora:80`.
6. Produção: digite o ID da receita e meta 80. Calcule: 50 marmitas possíveis, faltam 2400 g de abóbora. Registre e receba mais 2400 g e calcule novamente; produza 80.
7. Distribuição: digite o ID da produção, o ID do destino e 80; registre a entrega.

O rendimento é o menor saldo de ingrediente dividido pela porção inteira necessária. A produção baixa lotes válidos por ordem de validade, em uma transação. A distribuição não permite ultrapassar o saldo produzido.
