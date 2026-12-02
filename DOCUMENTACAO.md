# Documentação - Kayode Web

## Diagrama ER completo

[![Diagrama ER completo do Kayode](docs/Kayode_Diagrama_ER.svg)](docs/Kayode_Diagrama_ER.svg)

[Abrir em tamanho completo](docs/Kayode_Diagrama_ER.svg) · [Baixar PDF](docs/Kayode_Diagrama_ER.pdf) · [Fonte editável em Mermaid](docs/Kayode_Diagrama_ER.mmd)

### Legenda e cardinalidades

- **PK:** chave primária. Os campos `id` são obrigatórios e usam `AUTO_INCREMENT`.
- **FK:** chave estrangeira; o mapa abaixo indica a tabela e a coluna referenciadas.
- **UK:** restrição de unicidade. Em `parceiro`, a UK é o par **(nome, tipo)**; nenhum desses campos é único isoladamente.
- **PK/FK:** o campo participa da chave primária composta e também é uma chave estrangeira.
- **`||`:** exatamente um. **`o{`:** zero ou muitos.
- Na imagem, as linhas conectam as tabelas e os símbolos nas pontas indicam a cardinalidade. As relações identificadoras podem ser reconhecidas pelos campos **PK/FK** da tabela filha.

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
