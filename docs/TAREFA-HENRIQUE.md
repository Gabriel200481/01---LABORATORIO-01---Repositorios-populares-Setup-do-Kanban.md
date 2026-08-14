# Parte C — RQ05 e RQ06

**Responsável:** Henrique
**Issues:** #6 (RQ05 — linguagem primária) e #7 (RQ06 — razão de issues fechadas)
*(confirme os números após rodar `scripts/setup_projeto.py`)*

A infraestrutura toda já está pronta: cliente GraphQL, paginação, escrita do
CSV, validação e testes. Falta a sua parte, que são **dois campos na query e
uma função**. O resto do pipeline não precisa de nenhuma alteração.

O código roda hoje sem a sua parte — as colunas da RQ05/RQ06 saem vazias e a
validação avisa que estão pendentes. Quando você terminar, elas se preenchem
sozinhas.

---

## Passo 1 — Ler o que já existe

Antes de escrever qualquer coisa, olhe como a Parte A e a Parte B foram
feitas. Você vai espelhar exatamente esse formato:

- `src/lab01/queries.py` → `CAMPOS_PARTE_A` e `CAMPOS_PARTE_B`
- `src/lab01/metrics.py` → `metricas_parte_a()` e `metricas_parte_b()`
- `tests/test_metrics.py` → `TestParteA` e `TestParteB`

---

## Passo 2 — Adicionar os campos na query

Arquivo: `src/lab01/queries.py`, constante `CAMPOS_PARTE_C` (hoje está vazia).

Você precisa de três coisas do GitHub:

| RQ | O que precisa | Onde está na API |
|---|---|---|
| RQ05 | a linguagem primária | `primaryLanguage { name }` |
| RQ06 | total de issues | `issues { totalCount }` |
| RQ06 | issues fechadas | `issues(states: CLOSED) { totalCount }` |

**Atenção — o detalhe que quebra:** você vai pedir `issues` duas vezes no
mesmo nó, com argumentos diferentes. GraphQL não permite dois campos com o
mesmo nome sem distingui-los; a resposta teria a chave `issues` duplicada e
uma sobrescreveria a outra. A solução é dar um **alias** a cada uma:

```graphql
        totalIssues: issues {
          totalCount
        }
        issuesFechadas: issues(states: CLOSED) {
          totalCount
        }
```

Com alias, a resposta vem como `{"totalIssues": {...}, "issuesFechadas": {...}}`,
e é por esses nomes que você lê no passo seguinte.

Mantenha a indentação de 8 espaços usada nos outros blocos — a query é montada
por concatenação de texto em `query_busca_repositorios()`.

Para conferir se a query ficou válida antes de gastar requisições, use o
explorador oficial: <https://docs.github.com/en/graphql/overview/explorer>

---

## Passo 3 — Implementar a derivação

Arquivo: `src/lab01/metrics.py`, função `metricas_parte_c()`.

Ela recebe o nó cru e devolve um dicionário com **exatamente estas quatro
chaves** (o contrato já está no docstring da função):

```python
{
    "linguagem_primaria": ...,
    "total_issues": ...,
    "issues_fechadas": ...,
    "razao_issues_fechadas": ...,
}
```

Use o helper `_total_count(no, "totalIssues")` que já existe no arquivo — ele
lê `no["totalIssues"]["totalCount"]` tolerando ausência e nulo.

Para a linguagem, lembre que `primaryLanguage` vem como `None` em repositórios
sem linguagem detectada (listas curadas como `awesome`, `public-apis` e
`free-programming-books` estão entre os 100 mais estrelados e caem nesse caso).
Ou seja: `no.get("primaryLanguage")` pode ser `None`, e aí `["name"]` estoura.

### Os dois casos de borda que os testes vão cobrar

1. **`total_issues == 0`** → a razão é **indefinida**, não `0.0` nem `1.0`.
   Devolva `None`. Dividir por zero aqui é o erro clássico da RQ06, e
   preencher com `0.0` afundaria a mediana com repositórios que simplesmente
   nunca receberam issues.

2. **Campo ausente na resposta** → devolva `None`, nunca `0`.
   Zero é um dado legítimo (um repo pode ter mesmo 0 issues fechadas);
   ausência não é. A convenção vale para o arquivo inteiro.

Arredonde a razão com `round(valor, 4)`, como a Parte A faz com a idade.

---

## Passo 4 — Escrever os testes

Crie `tests/test_parte_c.py`. Os testes de *contrato* já existem em
`TestParteC` (em `tests/test_metrics.py`); os seus são os de **valor**.

Cubra no mínimo:

```python
def test_le_a_linguagem_primaria(...)          # {"primaryLanguage": {"name": "Python"}} -> "Python"
def test_repositorio_sem_linguagem(...)        # {"primaryLanguage": None} -> None
def test_razao_calculada(...)                  # 180 de 200 -> 0.9
def test_zero_issues_devolve_none(...)         # total 0 -> None, NÃO 0.0
def test_campos_ausentes_viram_none(...)       # {} -> tudo None
def test_todas_fechadas(...)                   # 50 de 50 -> 1.0
```

Rode com:

```bash
python -m pytest tests/test_parte_c.py -v
```

---

## Passo 5 — Validar numa amostra pequena

O enunciado pede validação em 5–10 repositórios antes de integrar. Não gaste
requisições à toa:

```bash
python src/collect_repos.py --limit 10 --output data/processed/amostra_parte_c.csv --fresh
```

Abra o CSV e confira **na mão, no site do GitHub**, que a linguagem e a
contagem de issues de 2 ou 3 repositórios batem com o que foi coletado. Esse
conferimento manual é o que o enunciado chama de "validação rápida".

Depois rode a coleta cheia e a validação:

```bash
python src/collect_repos.py --limit 100 --fresh
python src/validate_dataset.py data/processed/repos_100.csv --esperado 100
```

Os quatro `[AVISO] ... Parte C pendente` devem sumir do relatório, e a linha
`RQ06 razão de issues fechadas` deve passar a mostrar uma mediana.

---

## Passo 6 — Limpar o rastro da pendência

Quando estiver tudo funcionando:

1. Em `src/lab01/validation.py`, esvazie a tupla `COLUNAS_PENDENTES_PARTE_C`
   (deixe `()`), para que colunas vazias voltem a ser tratadas com o rigor
   normal.
2. Em `README.md`, remova o bloco de citação "Status da Parte C".
3. Em `docs/relatorio.md`, preencha as medianas da RQ05/RQ06 na tabela de
   resultados e escreva a discussão hipótese × resultado das duas.

---

## Passo 7 — Commitar

**Referencie o número da Issue em todo commit** — o professor corrige a partir
do board e commits sem referência não são considerados:

```bash
git commit -m "#6 adiciona linguagem primaria na query e na extracao (RQ05)"
git commit -m "#7 calcula razao de issues fechadas com tratamento de divisao por zero (RQ06)"
```

Mova o card para **Review** no board quando abrir o PR, e só para **Done**
depois do merge.

---

## Bônus (opcional, depois da Parte C)

Há uma seção **"Bônus do Henrique"** reservada no [README](../README.md), com
três sugestões de escopo adicional que se apoiam no que a Parte C já produz.
O bônus é escopo *além* do exigido — faça a Parte C primeiro.

Documente o que escolher no mesmo formato do bônus do Gabriel: **o que foi
feito**, **por que não era exigido** e **qual problema resolve**.

---

## Se travar

- A query não valida → cole no explorador GraphQL e veja a mensagem exata.
- HTTP 502 → é o timeout do `search`, não é você. Use `--page-size 5`.
- HTTP 401 → token vencido; rode `gh auth login` ou refaça o `.env`.
- Os testes não acham `lab01` → rode `python -m pytest` da raiz do repositório,
  não de dentro de `tests/`.
