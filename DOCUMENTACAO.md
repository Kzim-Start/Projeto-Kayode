# Documentação - Kayode Web

## Diagrama ER completo

```mermaid
erDiagram
    direction TB
    parceiro ||..o{ lote : "doa (doador_id)"
    alimento ||..o{ lote : "identifica (alimento_id)"
    receita ||--o{ ingrediente : "contem (receita_id)"
    alimento ||--o{ ingrediente : "compoe (alimento_id)"
    receita ||..o{ producao : "gera (receita_id)"
    producao ||--o{ consumo : "registra (producao_id)"
    lote ||--o{ consumo : "fornece (lote_id)"
    producao ||..o{ entrega : "possibilita (producao_id)"
    parceiro ||..o{ entrega : "recebe (destino_id)"

    parceiro {
        INT id PK "AUTO_INCREMENT"
        VARCHAR(100) nome "NOT NULL; UK composta com tipo"
        ENUM tipo "NOT NULL; Doador ou Destino"
    }
    alimento {
        INT id PK "AUTO_INCREMENT"
        VARCHAR(100) nome UK "NOT NULL"
    }
    lote {
        INT id PK "AUTO_INCREMENT"
        INT doador_id FK "NOT NULL; parceiro.id"
        INT alimento_id FK "NOT NULL; alimento.id"
        VARCHAR(160) retirada "NOT NULL"
        DATE validade "NULL permitido"
        INT oferecido_g "NOT NULL; maior que zero"
        INT recebido_g "NOT NULL; DEFAULT 0"
        INT saldo_g "NOT NULL; DEFAULT 0"
        ENUM situacao "NOT NULL; DEFAULT Pendente"
    }
    receita {
        INT id PK "AUTO_INCREMENT"
        VARCHAR(100) nome UK "NOT NULL"
    }
    ingrediente {
        INT receita_id PK, FK "NOT NULL; receita.id"
        INT alimento_id PK, FK "NOT NULL; alimento.id"
        INT gramas "NOT NULL; maior que zero"
    }
    producao {
        INT id PK "AUTO_INCREMENT"
        INT receita_id FK "NOT NULL; receita.id"
        INT quantidade "NOT NULL; maior que zero"
        DATE dia "NOT NULL"
    }
    consumo {
        INT producao_id PK, FK "NOT NULL; producao.id"
        INT lote_id PK, FK "NOT NULL; lote.id"
        INT gramas "NOT NULL; maior que zero"
    }
    entrega {
        INT id PK "AUTO_INCREMENT"
        INT producao_id FK "NOT NULL; producao.id"
        INT destino_id FK "NOT NULL; parceiro.id"
        INT quantidade "NOT NULL; maior que zero"
        DATE dia "NOT NULL"
    }
```

### Legenda e cardinalidades

- **PK:** chave primária. Os campos `id` são obrigatórios e usam `AUTO_INCREMENT`.
- **FK:** chave estrangeira; o comentário do campo indica a tabela e a coluna referenciadas.
- **UK:** restrição de unicidade. Em `parceiro`, a UK é o par **(nome, tipo)**; nenhum desses campos é único isoladamente.
- **PK, FK:** o campo participa da chave primária composta e também é uma chave estrangeira.
- **`||`:** exatamente um. **`o{`:** zero ou muitos.
- Linhas contínuas indicam relações identificadoras: a FK faz parte da PK da tabela filha. Linhas tracejadas indicam as demais relações.

O diagrama representa as **8 tabelas, 31 colunas e 9 chaves estrangeiras** de `banco.sql`. As cardinalidades mínimas representam o esquema SQL: cada registro filho tem exatamente um pai por FK, mas o SQL permite um pai sem filhos. Na aplicação, uma receita deve ser cadastrada com ingredientes.

### Chaves compostas e relações N:N

| Tabela | Chave primária composta | Relação resolvida |
| --- | --- | --- |
| `ingrediente` | `(receita_id, alimento_id)` | Uma receita usa vários alimentos; um alimento pode estar em várias receitas. |
| `consumo` | `(producao_id, lote_id)` | Uma produção pode consumir vários lotes; um lote pode abastecer várias produções. |

### Mapa das chaves estrangeiras

| Tabela e coluna | Referência |
| --- | --- |
| `lote.doador_id` | `parceiro.id` |
| `lote.alimento_id` | `alimento.id` |
| `ingrediente.receita_id` | `receita.id` |
| `ingrediente.alimento_id` | `alimento.id` |
| `producao.receita_id` | `receita.id` |
| `consumo.producao_id` | `producao.id` |
| `consumo.lote_id` | `lote.id` |
| `entrega.producao_id` | `producao.id` |
| `entrega.destino_id` | `parceiro.id` |

### Regras definidas no SQL

- Todas as colunas são obrigatórias, exceto `lote.validade`.
- `parceiro.tipo`: `Doador` ou `Destino`.
- `lote.situacao`: `Pendente`, `Recebido` ou `Recusado`; padrão `Pendente`.
- `lote.recebido_g` e `lote.saldo_g` têm valor padrão `0`.
- `oferecido_g > 0`, `0 <= saldo_g <= recebido_g` e `0 <= recebido_g <= oferecido_g`.
- `ingrediente.gramas`, `consumo.gramas`, `producao.quantidade` e `entrega.quantidade` devem ser maiores que zero.
- `alimento.nome` e `receita.nome` são únicos. `parceiro` possui unicidade composta em `(nome, tipo)`.
- As tabelas usam InnoDB. As FKs não declaram ações de cascata em exclusões ou atualizações.

### Validações feitas pela aplicação

Em `banco.py`, o doador precisa ter tipo `Doador`, e o destinatário, tipo `Destino`. Receitas exigem ingredientes. A produção usa lotes recebidos, com saldo e não vencidos, priorizando a validade. Lotes sem validade informada são aceitos e ficam depois dos lotes com validade. A soma das entregas de uma produção não pode ultrapassar sua quantidade produzida.

Essas validações da aplicação não são todas garantidas por FKs ou CHECKs do SQL.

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
