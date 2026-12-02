# Projeto Kayode — versão simples

O sistema usa Tkinter e MySQL. A sequência de uso está no README.md.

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

## Exemplo

1. Cadastre um doador e um destino.
2. Registre 5000 g de arroz, 3000 g de feijão e 4000 g de abóbora.
3. Confirme os pesos no recebimento.
4. Cadastre a receita com arroz:50,feijão:30,abóbora:80.
5. Calcule 80 marmitas: serão possíveis 50, e faltarão 2400 g de abóbora.
6. Receba mais 2400 g de abóbora e produza 80 marmitas.
7. Registre a entrega das marmitas ao destino.

A produção considera somente lotes recebidos e válidos. O menor rendimento entre os ingredientes determina a capacidade. Transações garantem a reversão das alterações caso não haja estoque suficiente.
