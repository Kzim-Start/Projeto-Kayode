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
No Windows 64 bits, com Python instalado, dê dois cliques em `INICIAR.bat`. O script instala as bibliotecas, baixa o MySQL oficial se necessário, cria o banco e abre http://localhost:8501 automaticamente. A primeira execução exige internet e o Visual C++ Redistributable. Não é necessário criar config.ini nem executar SQL manualmente. Escolha a tela pelo menu lateral.

1. Parceiros: cadastre Horta do Vale como Doador e Cozinha do Bairro como Destino.
2. Doações: selecione Horta do Vale, informe o alimento e a quantidade. Cadastre arroz (5000 g), feijão (3000 g) e abóbora (4000 g). Retirada e validade estão nos detalhes opcionais; informe a validade quando conhecida.
3. Recebimento: selecione cada doação pendente e confirme o recebimento integral. Para receber menos, marque Recebimento parcial. Também é possível recusar.
4. Estoque: consulte os saldos atualizados automaticamente. Lotes vencidos não podem ser usados.
5. Receitas: informe Marmita, selecione arroz, feijão e abóbora e defina respectivamente 50, 30 e 80 g por marmita.
6. Produção: selecione Marmita, informe 80 e clique em Calcular: 50 marmitas possíveis, faltam 2400 g de abóbora. Registre e receba mais 2400 g, calcule novamente e produza 80.
7. Distribuição: selecione a produção e Cozinha do Bairro. A quantidade disponível é preenchida automaticamente; ajuste se necessário e clique em Entregar.
8. Banco: selecione qualquer uma das oito tabelas para consultar seus registros.

O rendimento é o menor saldo de ingrediente dividido pela porção inteira necessária. A produção baixa lotes válidos por ordem de validade, em uma transação. A distribuição não permite ultrapassar o saldo produzido.
