<a href="https://classroom.github.com/online_ide?assignment_repo_id=99999999&assignment_repo_type=AssignmentRepo"><img src="https://classroom.github.com/assets/open-in-vscode-2e0aaae1b6195c2367325f4f02e2d04e9abb55f0b24a779b69b11b9e10269abc.svg" width="200"/></a> <a href="https://classroom.github.com/open-in-codespaces?assignment_repo_id=99999999"><img src="https://classroom.github.com/assets/launch-codespace-2972f46106e565e64193e422d61a12cf1da4916b45550586e14ef0a7c637dd04.svg" width="250"/></a>

---

# Características de Repositórios Populares + Setup do Kanban

> Estudo empírico das características dos 1.000 repositórios open-source mais estrelados do GitHub, com coleta feita por script próprio sobre a API GraphQL e acompanhamento do trabalho em GitHub Projects (v2).

<table>
	<tr>
		<td width="800px">
			<div align="justify">
				Projeto desenvolvido para o Lab 01 da disciplina de Laboratório de Experimentação de Software, evoluído ao longo de três sprints. A solução entrega um pipeline completo de mineração de repositórios: cliente GraphQL escrito sobre a biblioteca padrão do Python, paginação com checkpoint retomável, derivação das métricas das sete questões de pesquisa, exportação para CSV versionado, camada de validação de qualidade dos dados e exportação de snapshots do quadro Kanban para compor a série histórica dos Labs 04 e 05.
			</div>
		</td>
		<td>
			<div>
				<img src="https://joaopauloaramuni.github.io/image/logo_ES_vertical.png" alt="Logo do Projeto" width="120px"/>
			</div>
		</td>
	</tr>
</table>

---

## Status do Projeto

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![GraphQL](https://img.shields.io/badge/GraphQL-API%20v4-E10098?style=for-the-badge&logo=graphql&logoColor=white)
![pytest](https://img.shields.io/badge/pytest-70%20testes-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/GitHub%20Actions-CI%20%2B%20Snapshot-2088FF?style=for-the-badge&logo=githubactions&logoColor=white)
![Dependências](https://img.shields.io/badge/Dependências-Zero%20na%20coleta-success?style=for-the-badge)

| Sprint | Lab | Status |
|---|---|---|
| Sprint 1 | Lab01S01 | Concluída — Partes A e B |
| Sprint 1 (Parte C) | Lab01S01 | **Pendente — Henrique** |
| Sprint 2 | Lab01S02 | Não iniciada |
| Sprint 3 | Lab01S03 | Não iniciada |
| Relatório Final | — | Rascunho (v0.1) |

> **Parte C (RQ05 + RQ06) — não implementada por decisão de divisão de trabalho.**
> É a entrega individual do Henrique nesta sprint, especificada passo a passo em
> [docs/TAREFA-HENRIQUE.md](docs/TAREFA-HENRIQUE.md). O pipeline roda de ponta a ponta
> mesmo assim: as colunas da RQ05/RQ06 saem vazias e a validação reporta a lacuna
> explicitamente, em vez de falhar em silêncio.

---

## Índice

- [Links Úteis](#links-úteis)
- [Sobre o Projeto](#sobre-o-projeto)
- [Questões de Pesquisa](#questões-de-pesquisa)
- [Tecnologias Utilizadas](#tecnologias-utilizadas)
- [Arquitetura](#arquitetura)
- [Metodologia de Coleta](#metodologia-de-coleta)
- [Divisão do Trabalho](#divisão-do-trabalho)
- [Instalação e Execução](#instalação-e-execução)
- [Estrutura de Pastas](#estrutura-de-pastas)
- [Resultados Preliminares](#resultados-preliminares)
- [Testes](#testes)
- [Escopo Bônus](#escopo-bônus)
- [Configuração do Processo](#configuração-do-processo)
- [Documentações Utilizadas](#documentações-utilizadas)
- [Autores](#autores)

---

## Links Úteis

- **Repositório:** https://github.com/Gabriel200481/01---LABORATORIO-01---Repositorios-populares-Setup-do-Kanban.md
- **GitHub Projects (v2):** https://github.com/users/Gabriel200481/projects/1
- **Relatório:** [docs/relatorio.md](docs/relatorio.md)
- **Configuração do processo (colunas e WIP):** [docs/processo.md](docs/processo.md)
- **Fonte de "linguagens mais populares" (RQ05):** [docs/linguagens-populares.md](docs/linguagens-populares.md)
- **Tarefa da Parte C (Henrique):** [docs/TAREFA-HENRIQUE.md](docs/TAREFA-HENRIQUE.md)
- **Dataset coletado (100 repositórios):** [data/processed/repos_100.csv](data/processed/repos_100.csv)
- **API consultada:** https://docs.github.com/en/graphql

---

## Sobre o Projeto

O laboratório investiga o que caracteriza os sistemas open-source mais populares do GitHub — medindo popularidade por número de estrelas — em seis dimensões: maturidade, contribuição externa, frequência de releases, frequência de atualização, linguagem primária e taxa de fechamento de issues.

A coleta é feita por script próprio do grupo sobre a API GraphQL v4 do GitHub. O enunciado proíbe bibliotecas de terceiros que consultem a API, então todo o acesso à rede passa por `urllib.request` da biblioteca padrão do Python — não há PyGithub, gql ou requests em nenhum ponto do caminho da coleta.

Contexto: disciplina Laboratório de Experimentação de Software (PUC Minas), 6º período, com evolução incremental por sprints e acompanhamento do trabalho em quadro Kanban (GitHub Projects v2).

---

## Questões de Pesquisa

| RQ | Pergunta | Métrica | Parte | Status |
|---|---|---|---|---|
| **RQ01** | Sistemas populares são maduros/antigos? | idade do repositório | A | Concluída |
| **RQ02** | Recebem muita contribuição externa? | total de pull requests aceitas | A | Concluída |
| **RQ03** | Lançam releases com frequência? | total de releases | B | Concluída |
| **RQ04** | São atualizados com frequência? | tempo até a última atualização | B | Concluída |
| **RQ05** | São escritos nas linguagens mais populares? | linguagem primária | C | **Pendente** |
| **RQ06** | Possuem alto percentual de issues fechadas? | issues fechadas ÷ total de issues | C | **Pendente** |
| **RQ07** | Linguagens populares recebem mais contribuição, releases e atualizações? | cruzamento das RQ02–04 por linguagem | — | Sprint 3 |

---

## Tecnologias Utilizadas

### Coleta de dados

| Tecnologia | Versão | Uso |
|---|---|---|
| Python | 3.10+ | Linguagem |
| `urllib.request` | stdlib | Cliente HTTP da API GraphQL |
| `json` | stdlib | Serialização das requisições e respostas |
| `csv` | stdlib | Escrita e leitura do dataset |
| `argparse` | stdlib | Interface de linha de comando |
| GitHub GraphQL API | v4 | Fonte dos dados |

> **Zero dependências na coleta.** É uma exigência do enunciado, não uma escolha estética: nenhuma biblioteca de terceiros pode consultar a API do GitHub.

### Desenvolvimento e automação

| Tecnologia | Versão | Uso |
|---|---|---|
| pytest | 8.3.4 | Suíte de testes (70 testes, sem tocar na rede) |
| GitHub Actions | — | CI e snapshot semanal automático do board |
| GitHub CLI (`gh`) | — | Autenticação alternativa ao arquivo `.env` |

### Análise (Sprint 3)

| Tecnologia | Versão | Uso |
|---|---|---|
| pandas | 2.2.3 | Agregações por RQ e cruzamento da RQ07 |
| matplotlib | 3.10.0 | Gráficos das sete RQs |

---

## Arquitetura

Pipeline em camadas com separação entre acesso à rede, derivação de métricas e persistência:

```
GitHub GraphQL API v4
        │  HTTPS + Bearer token
        ▼
graphql_client.py      (retry, backoff exponencial, rate limit, resposta parcial)
        │
queries.py             (query montada em blocos, um por integrante)
        │
collect_repos.py       (paginação por cursor + checkpoint em data/raw/)
        │
metrics.py             (funções puras: nó cru -> linha do CSV)
        │
validation.py          (schema, duplicatas, ausentes, domínios, censura)
        │
csv_writer.py          (schema fixo, encoding UTF-8, newline compatível)
        │
        ▼
data/processed/*.csv   (versionado no repositório)
```

Fluxo paralelo, para a Parte 2 do enunciado:

```
GitHub Projects v2  ──▶  snapshot_project.py  ──▶  data/snapshots/*.csv
                                                   (série histórica dos Labs 04/05)
```

### Decisões de projeto

| Decisão | Motivo |
|---|---|
| Funções de métrica **puras**, recebendo a data de coleta como parâmetro | Reprocessar o JSON bruto produz o mesmo CSV byte a byte, independentemente de quando |
| Query montada por **blocos nomeados por integrante** | Cada um mexe só no seu trecho — evita conflito de merge e deixa a autoria explícita na revisão |
| Páginas cruas gravadas **antes** do processamento | Coleta interrompida retoma de onde parou, sem refazer requisições |
| Ausência de campo vira `None`, **nunca `0`** | Zero é dado legítimo (44% dos repositórios têm mesmo 0 releases); confundir os dois contaminaria as medianas |
| Validação separada da coleta | Roda no CI sem gastar requisições da API |

---

## Metodologia de Coleta

### Recorte

- **Consulta:** `search(query: "stars:>100 sort:stars-desc", type: REPOSITORY)`
- **Sprint 1:** 100 repositórios · **Sprint 2:** 1.000 repositórios (teto do `search` do GitHub, que coincide com o alvo do enunciado)
- **Data da coleta:** registrada em cada linha do CSV, na coluna `data_coleta`

### Decisões metodológicas

1. **"PR aceita" = PR com merge.** Contamos apenas `MERGED`, não `CLOSED`. Um PR fechado sem merge foi rejeitado, e contá-lo mediria volume de propostas, não de contribuição aceita.
2. **RQ04 usa `pushedAt`, não `updatedAt`.** O `updatedAt` muda com eventos de metadado — uma estrela nova, uma edição de descrição. Um repositório sem commits há três anos exibiria `updatedAt` de ontem só por continuar recebendo estrelas.
3. **Ausência ≠ zero.** Campo não devolvido pela API vira célula vazia, nunca `0`.
4. **RQ06 com zero issues é indefinida.** Razão `NULL`, não `0.0` nem `1.0`, e o repositório é excluído da mediana da RQ06.

### Limitações conhecidas

| Limitação | Impacto |
|---|---|
| **Censura à direita em `releases.totalCount`** — a API satura em 1.000 | 4 dos 100 repositórios estão no teto; a RQ03 é discutida por mediana, nunca por máximo |
| **Teto de 1.000 resultados no `search`** | Coincide com o alvo do enunciado, mas impede extensão além dos 1.000 mais estrelados |
| **Corte temporal único** | "Releases" é acumulado histórico, não taxa; deve ser lido junto com a RQ04 |
| **Estrelas como proxy de popularidade** | Medem visibilidade, não uso: há listas curadas e materiais de estudo no topo |

Detalhamento completo em [docs/relatorio.md](docs/relatorio.md).

---

## Divisão do Trabalho

O enunciado pede que as RQs sejam distribuídas entre os integrantes, cada um com sua própria Issue, para viabilizar desenvolvimento individual semanal.

| Parte | RQs | Responsável | Issues | Status |
|---|---|---|---|---|
| **A** | RQ01 (idade) + RQ02 (PRs aceitas) | Gabriel | #2, #3 | Concluída |
| **B** | RQ03 (releases) + RQ04 (última atualização) | Gabriel | #4, #5 | Concluída |
| **C** | RQ05 (linguagem) + RQ06 (issues fechadas) | **Henrique** | #6, #7 | **Pendente** |

> Os números das Issues são preenchidos após a execução de `scripts/setup_projeto.py`.

---

## Instalação e Execução

### Pré-requisitos

- Python 3.10 ou superior
- Um token do GitHub (ou o GitHub CLI autenticado)

Nenhuma instalação de dependência é necessária para a coleta — ela usa apenas a biblioteca padrão.

### Variáveis de Ambiente

Copie o arquivo de exemplo e preencha o token:

```bash
cp .env.example .env
```

```env
GITHUB_TOKEN=ghp_seu_token_aqui
```

Escopos necessários no token:

| Escopo | Para quê |
|---|---|
| `public_repo` | Leitura dos repositórios públicos (Parte 1) |
| `project`, `read:project` | Leitura e escrita do GitHub Projects v2 (Parte 2) |

> **Alternativa sem `.env`:** se você usa o GitHub CLI, os scripts caem automaticamente para `gh auth token`. Nesse caso, rode uma vez:
> ```bash
> gh auth refresh -s project,read:project
> ```

### Executar a coleta

```bash
python src/collect_repos.py                  # 100 repositórios  (Lab01S01)
python src/collect_repos.py --limit 1000     # 1000 repositórios (Lab01S02)
```

A paginação já está implementada, então a Sprint 2 não exige código novo — apenas o `--limit`. Saída em `data/processed/repos_<n>.csv`.

| Flag | Para quê |
|---|---|
| `--limit N` | Quantidade de repositórios a coletar |
| `--page-size N` | Repositórios por requisição (padrão 10) |
| `--fresh` | Ignora o cache e refaz todas as requisições |
| `--no-validate` | Pula o relatório de qualidade dos dados |
| `--output CAMINHO` | Escolhe onde gravar o CSV |

> **Sobre o `--page-size`:** o `search` do GitHub estoura o tempo interno dele e devolve HTTP 502 quando se pede muitos nós com conexões aninhadas. Medido nesta coleta: com 25 por página, a 4ª página falhou em 5 tentativas seguidas; com 10, passou de primeira. Por isso o padrão é 10.

Cada página crua é gravada em `data/raw/` antes de ser processada — foi assim que a coleta se recuperou do 502 sem refazer as três primeiras páginas.

### Validar o dataset

```bash
python src/validate_dataset.py data/processed/repos_100.csv --esperado 100
```

### Exportar o snapshot do board

```bash
python src/snapshot_project.py --login Gabriel200481 --numero 1 --sprint Lab01S01
```

Saída em `data/snapshots/snapshot_<sprint>_<data>.csv`.

### Criar as Issues e o Project

```bash
python scripts/setup_projeto.py --dry-run          # confere sem escrever nada
python scripts/setup_projeto.py --somente-issues   # cria labels e Issues
python scripts/setup_projeto.py --somente-project  # cria o Project e os cartões
```

---

## Estrutura de Pastas

```text
.
├── src/
│   ├── lab01/                        # Pacote principal
│   │   ├── graphql_client.py         # Cliente HTTP próprio (stdlib): retry, backoff, rate limit
│   │   ├── queries.py                # Queries GraphQL, montadas em blocos por integrante
│   │   ├── metrics.py                # Derivação das métricas das RQs (funções puras)
│   │   ├── validation.py             # Regras de qualidade do dataset          [bônus]
│   │   ├── csv_writer.py             # Leitura e escrita do CSV
│   │   └── config.py                 # Descoberta do token e constantes
│   ├── collect_repos.py              # CLI da coleta (Parte 1)
│   ├── snapshot_project.py           # CLI do snapshot do board (Parte 2, item 6)
│   └── validate_dataset.py           # CLI da validação                        [bônus]
│
├── scripts/
│   └── setup_projeto.py              # Cria labels, Issues, Project v2 e colunas
│
├── tests/                            # 70 testes, sem tocar na rede
│   ├── conftest.py                   # Fixtures compartilhadas
│   ├── test_metrics.py               # Derivação das métricas (Partes A e B)
│   ├── test_validation.py            # Regras de qualidade                     [bônus]
│   ├── test_graphql_client.py        # Retry, erros fatais, resposta parcial
│   └── test_pipeline.py              # Query montada, paginação, escrita do CSV
│
├── data/
│   ├── raw/                          # Páginas cruas da API (não versionado)
│   ├── processed/                    # CSVs finais (versionados)
│   └── snapshots/                    # Série histórica do board (versionada)
│
├── docs/
│   ├── relatorio.md                  # Hipóteses, metodologia, resultados, discussão
│   ├── processo.md                   # GitHub Projects, colunas e política de WIP
│   ├── linguagens-populares.md       # Fonte de referência da RQ05 (Octoverse)
│   ├── TAREFA-HENRIQUE.md            # Passo a passo da Parte C
│   └── img/                          # Print do board para o relatório final
│
├── .github/workflows/
│   ├── ci.yml                        # Testes + validação a cada push          [bônus]
│   └── snapshot.yml                  # Snapshot semanal automático do board    [bônus]
│
├── .env.example                      # Modelo de configuração do token
├── requirements.txt                  # Apenas pytest (a coleta não tem dependências)
├── pyproject.toml                    # Configuração do pytest
└── README.md
```

---

## Resultados Preliminares

Coleta de **100 repositórios** (Lab01S01). Faixa de estrelas da amostra: **109.127 a 539.474** (mediana 163.092).

| RQ | Métrica | Mín | Q1 | **Mediana** | Q3 | Máx |
|---|---|---|---|---|---|---|
| RQ01 | idade (anos) | 0,37 | 3,20 | **8,27** | 11,69 | 16,96 |
| RQ02 | PRs aceitas | 0 | 241 | **1.253,5** | 7.088 | 73.426 |
| RQ03 | total de releases | 0 | 0 | **11** | 163,5 | ≥1.000 |
| RQ04 | dias desde o último push | 0,00 | 0,09 | **0,53** | 15,43 | 779,34 |
| RQ05 | linguagem primária | — | — | *pendente* | — | — |
| RQ06 | razão de issues fechadas | — | — | *pendente* | — | — |

### Destaques

- **RQ01 — a idade é bimodal.** A mediana de 8,27 anos esconde duas populações: 40 repositórios têm 10 anos ou mais e 36 têm menos de 5. O mais antigo é `ohmyzsh/ohmyzsh` (16,96 anos); o mais novo, `ultraworkers/claw-code`, entrou no top 100 mundial em cerca de 4 meses.
- **RQ02 — dispersão extrema.** Q1 = 241 e Q3 = 7.088, uma diferença de quase 30× dentro do intervalo interquartil. O máximo é `rust-lang/rust`, com 73.426 PRs aceitas. Três repositórios têm **zero** PRs aceitas apesar de estarem entre os 100 mais estrelados do mundo.
- **RQ03 — a maioria não faz release.** **44 dos 100 têm zero releases** e metade tem 10 ou menos. A distribuição é fortemente bimodal.
- **RQ04 — atividade altíssima.** 56 dos 100 receberam push nas últimas 24 horas e 81 no último mês. Nenhum repositório da amostra está arquivado.

> Estes números validam o pipeline e calibram as hipóteses. Os resultados finais serão recalculados sobre os 1.000 repositórios na Sprint 2. Discussão hipótese × resultado em [docs/relatorio.md](docs/relatorio.md).

---

## Testes

Suíte com **70 testes**, todos executando sem acesso à rede — as respostas da API são simuladas, o que torna a suíte determinística e utilizável no CI.

```bash
pip install -r requirements.txt
python -m pytest
```

| Arquivo | Cobre |
|---|---|
| `test_metrics.py` | Derivação das RQ01–RQ04, casos de campo ausente, pureza das funções |
| `test_graphql_client.py` | Retry em 502, erro fatal em 401, resposta parcial, captura do rate limit |
| `test_pipeline.py` | Query montada, avanço do cursor, checkpoint, escrita do CSV |
| `test_validation.py` | Todas as regras de qualidade, por severidade |

Alguns testes travam decisões metodológicas para que ninguém as desfaça sem perceber:

- `test_rq04_usa_pushed_at_e_nao_updated_at` — um repositório parado há anos com metadado recente não pode parecer ativo.
- `test_paginacao_travada_e_detectada` — cursor não avançado devolve a mesma página sem nenhum erro de HTTP.
- `test_campo_ausente_vira_none_e_nao_zero` — ausência não pode ser confundida com zero.

---

## Escopo Bônus

Trabalho adicional, **não exigido pela Sprint 1 nem pelas sprints seguintes**.

### Bônus do Gabriel — implementado

#### 1. Snapshot automático do board via GitHub Actions

Workflow agendado ([`.github/workflows/snapshot.yml`](.github/workflows/snapshot.yml)) que exporta os itens do Project para CSV toda segunda-feira e commita o resultado.

O enunciado exige o snapshot manual ao fim de cada sprint e afirma que a série acumulada é a base de dados dos Labs 04 e 05. Como o Projects v2 **não guarda histórico de mudança de coluna consultável pela API**, só é possível perguntar em que coluna um item está *agora* — e não há como reconstruir o passado depois. Uma semana esquecida vira um buraco permanente na série. Automatizar remove a dependência de alguém lembrar.

O script também verifica a política de WIP a cada execução, já que o Projects v2 não impõe limite nativamente:

```
[AVISO] 4 itens em Doing — o limite de WIP acordado é 3.
```

#### 2. Camada de validação de qualidade dos dados

Módulo [`src/lab01/validation.py`](src/lab01/validation.py) com regras por severidade (ERRO / AVISO / INFO), executado no CLI, no CI e nos testes.

A Sprint 2 cobra validação de consistência em 1.000 repositórios — distribuição, outliers, valores ausentes — e o enunciado prevê desconto por dados inconsistentes. Conferir 1.000 linhas × 16 colunas no olho não escala.

| Regra | Detecta |
|---|---|
| `schema` | Colunas ausentes ou inesperadas |
| `contagem` | Déficit em relação ao alvo da sprint |
| `duplicatas` | **Paginação travada** — cursor não avançado repete a mesma página sem erro de HTTP |
| `ausentes` | Percentual de células vazias por coluna, com severidade por criticidade |
| `domínio` | Valores impossíveis: idade negativa, razão fora de [0,1], data no futuro, `issues_fechadas > total_issues` |
| `censura` | Saturação de `releases.totalCount` no teto de 1.000 da API |
| `ordenação` | Quebra na ordem decrescente de estrelas |
| `distribuição` | Medianas, mínimos e máximos por RQ |

#### 3. Achado metodológico: censura à direita em `releases.totalCount`

Durante a coleta, quatro repositórios (`vercel/next.js`, `electron/electron`, `langchain-ai/langchain`, `ggml-org/llama.cpp`) apareceram com **exatamente 1.000 releases**. Não é coincidência: a API satura esse contador em 1.000, e o valor real é ≥ 1.000.

Sem identificar isso, o máximo da RQ03 seria reportado como se fosse o valor verdadeiro. A limitação está documentada na metodologia do relatório e é sinalizada automaticamente pela regra `censura` a cada coleta.

#### 4. Robustez da coleta

| Recurso | Por quê |
|---|---|
| Retry com backoff exponencial e *jitter* | O `search` do GitHub devolve 502 com frequência; a 4ª página falhou 5 vezes seguidas com `--page-size 25` |
| Respeito ao cabeçalho `Retry-After` | Rate limit secundário do GitHub |
| Distinção entre erro transitório e fatal | Repetir um 401 só queima tempo — o problema é o token |
| Aproveitamento de resposta parcial | A busca às vezes devolve dados úteis junto com erros por nó |
| Checkpoint das páginas cruas | Coleta interrompida retoma sem refazer requisições |

---

### Bônus do Henrique — a definir

> Seção reservada para o escopo adicional do Henrique nesta sprint, a ser preenchida por ele.
>
> **Pré-requisito:** concluir antes a Parte C (RQ05 + RQ06), descrita em [docs/TAREFA-HENRIQUE.md](docs/TAREFA-HENRIQUE.md) — o bônus é escopo *além* do exigido, não substituto dele.
>
> Sugestões de bônus que se apoiam no que a Parte C já vai produzir, caso queira uma ideia de partida:
>
> - **Normalização de linguagens.** A linguagem primária vem crua da API, e nomes como `Jupyter Notebook`, `Vim Script` ou `Shell` precisam de uma decisão explícita de agrupamento antes do cruzamento da RQ07. Uma tabela de normalização documentada evitaria discussão na Sprint 3.
> - **Categorização "software × não-software".** Os resultados da Sprint 1 sugerem que boa parte do topo é lista curada e material de estudo, sem linguagem, sem PRs e sem releases. Um critério objetivo para separar as duas populações fortaleceria a discussão de todas as RQs.
> - **Análise de licenças.** Qual licença domina os repositórios populares? É uma RQ extra de baixo custo, já que o campo `licenseInfo` sai na mesma query.
>
> Documente aqui o que escolher, no mesmo formato do bônus acima: **o que foi feito**, **por que não era exigido** e **qual problema resolve**.

---

## Configuração do Processo

Documentação completa em **[docs/processo.md](docs/processo.md)**.

### Colunas do board (campo Status)

`Backlog` → `To Do` → `Doing` → `Review` → `Done`

| Coluna | Significado | Critério para sair |
|---|---|---|
| **Backlog** | Tarefa identificada, ainda não priorizada | Entrou no escopo da sprint atual |
| **To Do** | Priorizada para a sprint, não iniciada | Alguém assumiu e começou |
| **Doing** | Em desenvolvimento agora | Código pronto e PR aberto |
| **Review** | Aguardando revisão de outro integrante | Revisão aprovada e merge feito |
| **Done** | Mergeado na `main` e validado | — |

### Limite de WIP na coluna Doing: 3

O número sai do tamanho do time, não de um chute:

1. **Um item ativo por pessoa.** O trio tem 3 integrantes e o enunciado exige desenvolvimento individual semanal. O quarto cartão em Doing significa necessariamente que alguém está com duas tarefas abertas — exatamente o que o limite existe para impedir.
2. **Troca de contexto custa caro em tarefa curta.** As tarefas do Lab01 são de poucas horas; fatiá-las custa mais em recontexto do que se ganha em paralelismo.
3. **Torna o bloqueio visível.** Quem trava não abre outro cartão — o board para, e um board parado é um sinal explícito.

**Por que não 2:** forçaria pareamento constante, e as partes A, B e C são independentes por construção.
**Por que não 5:** com um time de 3, o limite nunca seria atingido. Um limite que nunca aperta não é uma política.

### Rastreabilidade commit → Issue

Todo commit referencia o número da Issue correspondente:

```
#12 implementa consulta GraphQL para as RQ01 e RQ02
```

> O enunciado é explícito: **commits sem essa referência não são considerados na avaliação**, mesmo estando no repositório.

### Cartões = Issues

Nenhum *draft issue*. Todo cartão é uma Issue de verdade, com Assignee preenchido. Draft issues não têm número, não aparecem no histórico do repositório e não podem ser referenciadas por commit — o que quebraria a rastreabilidade usada na correção.

---

## Documentações Utilizadas

- GitHub GraphQL API v4: https://docs.github.com/en/graphql
- GraphQL Explorer (validação de queries): https://docs.github.com/en/graphql/overview/explorer
- GitHub Projects v2 (API): https://docs.github.com/en/issues/planning-and-tracking-with-projects/automating-your-project/using-the-api-to-manage-projects
- Rate limits da API GraphQL: https://docs.github.com/en/graphql/overview/resource-limitations
- GitHub Octoverse (fonte da RQ05): https://github.blog/news-insights/octoverse/
- Python `urllib.request`: https://docs.python.org/3/library/urllib.request.html
- pytest: https://docs.pytest.org/
- GitHub Actions: https://docs.github.com/en/actions

---

## Autores

| Nome | GitHub | LinkedIn | E-mail |
|---|---|---|---|
| Gabriel Afonso Infante Vieira | [Gabriel200481](https://github.com/Gabriel200481) | [gabrielvieira2004](https://www.linkedin.com/in/gabrielvieira2004/) | gabrielvieira200481@gmail.com |
| Henrique | *(preencher)* | *(preencher)* | *(preencher)* |

**Professor:** Danilo Maia

---

## Agradecimentos

- Engenharia de Software — PUC Minas
- Comunidade open-source, cujos repositórios são o objeto de estudo deste laboratório

---

## Licença

Este projeto é distribuído sob a Licença MIT.
