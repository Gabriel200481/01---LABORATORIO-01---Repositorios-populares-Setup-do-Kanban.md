# Relatório — Características de repositórios populares no GitHub

**Disciplina:** Laboratório de Experimentação de Software — 6º período
**Professor:** Danilo Maia
**Grupo:** Gabriel, Henrique
**Versão:** v0.1 — fechamento da Lab01S01

> **Estado deste documento.** Versão da S01, com hipóteses formuladas e
> resultados preliminares sobre **100 repositórios**. As RQ05 e RQ06 estão
> pendentes (Parte C) e a RQ07 depende da RQ05. A versão da S02 refaz todos os
> números sobre **1000 repositórios** — os valores abaixo servem para validar
> o pipeline e calibrar as hipóteses, não como resultado final.

---

## 1. Introdução e hipóteses informais

O objetivo é caracterizar os repositórios open-source mais populares do
GitHub — medindo popularidade por número de estrelas — em seis dimensões:
maturidade, contribuição externa, frequência de releases, frequência de
atualização, linguagem e taxa de fechamento de issues.

As hipóteses abaixo foram registradas **antes** de olhar os dados coletados.
Isso é deliberado: hipótese escrita depois do resultado não é hipótese, e a
discussão da seção 5 perde o sentido.

### H1 (RQ01) — Sistemas populares são maduros/antigos

**Esperamos que sim**, com mediana entre 7 e 10 anos. Acumular centenas de
milhares de estrelas exige tempo de exposição: cada estrela é um evento
individual, e mesmo um projeto de crescimento explosivo leva anos para chegar
ao topo. Esperamos poucos repositórios com menos de 3 anos.

### H2 (RQ02) — Sistemas populares recebem muita contribuição externa

**Esperamos que sim**, com mediana na casa dos milhares de PRs aceitas, mas com
**dispersão altíssima** — muito maior que a da idade. A intuição é que
"popular" e "recebe contribuição" medem coisas diferentes: um framework como o
Rust ou o React tem milhares de contribuidores, enquanto uma lista curada de
links tem muitas estrelas e quase nenhum PR. Esperamos que a média fique bem
acima da mediana.

### H3 (RQ03) — Sistemas populares lançam releases com frequência

**Esperamos que sim**, com mediana na casa das dezenas. Software maduro e muito
usado tende a versionar formalmente, porque quem depende dele precisa de
versões fixáveis.

### H4 (RQ04) — Sistemas populares são atualizados com frequência

**Esperamos que sim, fortemente** — mediana de poucos dias desde o último
push. É a hipótese em que temos mais confiança: projetos no topo do ranking de
estrelas têm times ativos e um fluxo constante de issues e PRs.

### H5 (RQ05) — Sistemas populares usam as linguagens mais populares

**Esperamos que sim, mas parcialmente.** A maioria deve estar no top 10 do
Octoverse, com concentração em JavaScript, TypeScript e Python. Ressalva: entre
os mais estrelados há muitos repositórios que não são software (listas
curadas, materiais de estudo), que não têm linguagem primária e não deveriam
ser classificados como "outras linguagens".

### H6 (RQ06) — Sistemas populares têm alto percentual de issues fechadas

**Esperamos que sim**, com razão mediana acima de 0,80. Projetos populares
recebem muitas issues e precisam de triagem ativa para não afogar; esperamos
ver o efeito da automação de fechamento (bots de stale) inflando essa taxa.

### H7 (RQ07) — Linguagens populares recebem mais contribuição, mais releases e mais atualização

**Esperamos uma diferença, mas modesta.** A linguagem provavelmente importa
menos que a natureza do projeto (biblioteca × aplicação × material didático).
Se houver efeito, deve aparecer mais em releases — ecossistemas com gerenciador
de pacotes maduro (npm, cargo, PyPI) empurram o versionamento formal.

---

## 2. Metodologia de coleta

### Fonte e recorte

- **API:** GitHub GraphQL v4, consumida por script próprio do grupo
  (`src/lab01/graphql_client.py`), escrito sobre `urllib.request` da biblioteca
  padrão do Python. Nenhuma biblioteca de terceiros de acesso à API do GitHub
  foi usada, conforme a restrição do enunciado.
- **Consulta:** `search(query: "stars:>100 sort:stars-desc", type: REPOSITORY)`.
- **Recorte S01:** os 100 repositórios com mais estrelas.
  **Recorte S02:** os 1000 primeiros — o teto do `search` do GitHub, que
  coincide com o alvo do laboratório.
- **Data da coleta:** 2026-08-14 (UTC), registrada em cada linha do CSV na
  coluna `data_coleta`.

### Métricas

| RQ | Coluna no CSV | Como é obtida |
|---|---|---|
| RQ01 | `idade_anos` | `(data_coleta − createdAt)` em dias ÷ 365,25 |
| RQ02 | `pull_requests_aceitas` | `pullRequests(states: MERGED).totalCount` |
| RQ03 | `total_releases` | `releases.totalCount` |
| RQ04 | `dias_desde_ultimo_push` | `(data_coleta − pushedAt)` em dias |
| RQ05 | `linguagem_primaria` | *(Parte C — pendente)* |
| RQ06 | `razao_issues_fechadas` | *(Parte C — pendente)* |

### Decisões metodológicas

Quatro escolhas afetam os números e precisam estar explícitas:

1. **"PR aceita" = PR com merge.** Contamos apenas `MERGED`, não `CLOSED`. Um
   PR fechado sem merge foi rejeitado ou abandonado, e contá-lo mediria volume
   de propostas, não de contribuição aceita.

2. **RQ04 usa `pushedAt`, não `updatedAt`.** O campo `updatedAt` é alterado por
   eventos de metadado — uma estrela nova, uma edição de descrição, uma label.
   Um repositório sem commits há três anos exibe `updatedAt` de ontem
   simplesmente por continuar recebendo estrelas. Usar `updatedAt` faria a RQ04
   medir popularidade residual em vez de atividade de desenvolvimento.
   `updatedAt` é coletado assim mesmo, como coluna de apoio.

3. **Ausência ≠ zero.** Quando a API não devolve um campo, a célula sai vazia,
   nunca como `0`. Zero é um valor legítimo (44 dos 100 repositórios têm mesmo
   0 releases); tratar ausência como zero contaminaria as medianas.

4. **RQ06 com zero issues é indefinida.** Repositórios com `total_issues = 0`
   têm razão `NULL`, não `0.0` nem `1.0`, e são excluídos da mediana da RQ06.

### Limitações conhecidas

- **Censura à direita em `releases.totalCount`.** A API satura esse contador em
  **1000**: repositórios com mais releases são reportados como exatamente 1000.
  Quatro dos 100 coletados (`vercel/next.js`, `electron/electron`,
  `langchain-ai/langchain`, `ggml-org/llama.cpp`) estão nesse teto, e o valor
  real é ≥ 1000. Por isso a RQ03 é discutida por **mediana**, não por média nem
  por máximo, e a validação sinaliza automaticamente os casos saturados.
- **Teto de 1000 resultados no `search`.** É o limite da API e coincide com o
  alvo do laboratório, então não restringe o estudo — mas impede qualquer
  extensão para além dos 1000 mais estrelados sem mudar a estratégia de busca.
- **Corte temporal único.** Todas as métricas são um retrato de um instante.
  "Releases" é um acumulado histórico, não uma taxa; um projeto com 200
  releases pode estar parado há dois anos. A RQ03 mede volume acumulado, e isso
  deve ser lido junto com a RQ04.
- **Estrelas como proxy de popularidade.** É o critério do enunciado, mas
  estrelas medem visibilidade, não uso: entre os 100 mais estrelados há listas
  de links e materiais de estudo que não são software executável.

### Reprodutibilidade

Cada página crua da API é gravada em `data/raw/` antes do processamento, e a
derivação das métricas é feita por funções puras que recebem a data de coleta
como parâmetro. Reprocessar o JSON bruto produz byte a byte o mesmo CSV,
independentemente de quando isso for feito.

---

## 3. Resultados preliminares (n = 100, Lab01S01)

Faixa de estrelas da amostra: **109.127 a 539.474** (mediana 163.092).

| RQ | Métrica | Mín | Q1 | **Mediana** | Q3 | Máx |
|---|---|---|---|---|---|---|
| RQ01 | idade (anos) | 0,37 | 3,20 | **8,27** | 11,69 | 16,96 |
| RQ02 | PRs aceitas | 0 | 241 | **1.253,5** | 7.088 | 73.426 |
| RQ03 | total de releases | 0 | 0 | **11** | 163,5 | ≥1.000 |
| RQ04 | dias desde o último push | 0,00 | 0,09 | **0,53** | 15,43 | 779,34 |
| RQ05 | linguagem primária | — | — | *pendente* | — | — |
| RQ06 | razão de issues fechadas | — | — | *pendente* | — | — |

### Distribuições notáveis

**RQ01 — a idade é bimodal.** A mediana de 8,27 anos esconde duas populações:
40 repositórios têm 10 anos ou mais e 36 têm menos de 5. O mais antigo é
`ohmyzsh/ohmyzsh` (16,96 anos); o mais novo, `ultraworkers/claw-code`, tem
0,37 ano — cerca de 4 meses para entrar no top 100 mundial de estrelas.

**RQ02 — dispersão extrema.** Q1 = 241 e Q3 = 7.088: uma diferença de quase 30×
dentro do intervalo interquartil. O máximo é `rust-lang/rust`, com 73.426 PRs
aceitas. Três repositórios têm **zero** PRs aceitas apesar de estarem entre os
100 mais estrelados do mundo.

**RQ03 — a maioria não faz release.** **44 dos 100 repositórios têm zero
releases** e metade tem 10 ou menos. A mediana de 11 é enganosa se lida
isoladamente: a distribuição é fortemente bimodal, com um grupo que não
versiona nada e outro que versiona intensamente (Q3 = 163,5).

**RQ04 — atividade altíssima.** 56 dos 100 receberam push nas últimas 24 horas
e 81 no último mês. O outlier é `jlevy/the-art-of-command-line`, parado há 779
dias — coerente com ser um documento, não software. Nenhum repositório da
amostra está arquivado.

---

## 4. Análise e visualização

*A cargo da Lab01S03 — gráficos por RQ e o cruzamento por linguagem da RQ07.*

---

## 5. Discussão: hipótese × resultado

*Preenchimento final na S02/S03, sobre os 1000 repositórios. Registro
preliminar do que os 100 já indicam:*

| Hipótese | Situação preliminar (n=100) |
|---|---|
| **H1** — maduros, mediana 7–10 anos | **Compatível na mediana** (8,27), mas a hipótese errou a *forma*: previmos poucos repositórios novos e encontramos 36 com menos de 5 anos. A população é bimodal, não concentrada. |
| **H2** — muitas PRs, dispersão altíssima | **Confirmada, inclusive na dispersão.** Mediana de 1.253,5 e amplitude interquartil de ~30×, como previsto. |
| **H3** — releases frequentes, mediana nas dezenas | **Contrariada.** A mediana (11) fica na borda inferior do previsto, e 44% dos repositórios não fazem release nenhuma. A hipótese assumiu que "popular" implica "versionado formalmente" — o que ignora que boa parte do topo não é software distribuível. |
| **H4** — atualização frequente | **Fortemente confirmada.** Mediana de 0,53 dia; 56% com push nas últimas 24h. |
| **H5** — linguagens populares | *pendente da Parte C* |
| **H6** — alto percentual de issues fechadas | *pendente da Parte C* |
| **H7** — efeito da linguagem | *pendente da RQ05* |

**Fio condutor que já aparece:** as hipóteses erraram sistematicamente na mesma
direção — todas assumiram que os repositórios mais estrelados são *projetos de
software em desenvolvimento ativo*. As RQ01 e RQ03 mostram que uma fração
grande do topo é outra coisa: listas curadas, materiais de estudo e
documentação, que acumulam estrelas sem PRs, sem releases e às vezes sem
linguagem. Essa é a hipótese a testar explicitamente na S02, quando os 1000
repositórios derem base para separar as duas populações.

---

## 6. Configuração do processo

Ver **[processo.md](processo.md)** para a descrição completa: estrutura do
GitHub Projects (v2), colunas do board, política de limite de WIP e sua
justificativa, e o mecanismo de snapshots de fechamento de sprint.

- **Repositório:** <https://github.com/Gabriel200481/01---LABORATORIO-01---Repositorios-populares-Setup-do-Kanban.md>
- **GitHub Projects (v2):** <https://github.com/users/Gabriel200481/projects/1>
- **Print do board:** `docs/img/board-final.png` *(anexar ao final do Lab01)*

Resumo: colunas `Backlog → To Do → Doing → Review → Done`, com **limite de WIP
igual a 3 em Doing** — um item ativo por integrante, verificado
automaticamente a cada snapshot.

---

## 7. Referências

- **Fonte de "linguagens mais populares" (RQ05/RQ07):** GitHub Octoverse.
  A escolha e sua justificativa estão em
  **[linguagens-populares.md](linguagens-populares.md)**, e a mesma referência
  é mantida em todo o laboratório, conforme o enunciado.
- **Documentação da API:** GitHub GraphQL API v4 —
  <https://docs.github.com/en/graphql>
