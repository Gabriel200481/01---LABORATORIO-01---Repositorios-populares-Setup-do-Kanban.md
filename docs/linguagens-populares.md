# Fonte de referência para "linguagens mais populares" (RQ05 e RQ07)

O enunciado exige definir e referenciar explicitamente a fonte usada para
"linguagens mais populares", **mantendo a mesma referência ao longo de todo o
laboratório**. Este documento fixa essa escolha.

## Fonte adotada

**GitHub Octoverse** — relatório anual do próprio GitHub sobre atividade na
plataforma.

- Site: <https://github.blog/news-insights/octoverse/>
- Edição usada: **Octoverse 2024**
- Critério do ranking: número de desenvolvedores únicos que contribuíram com
  código em cada linguagem, em repositórios públicos e privados, no período do
  relatório.

## Por que o Octoverse e não o TIOBE ou o GitHut

A escolha não é neutra e muda o resultado da RQ05, então vale registrar o
motivo.

| Fonte | Mede o quê | Adequação aqui |
|---|---|---|
| **Octoverse** | atividade real de desenvolvedores **no GitHub** | **escolhida** — mesma população dos dados coletados |
| TIOBE | volume de buscas em motores de busca | mede interesse/menção, não uso; população diferente |
| GitHut | uso no GitHub, via GitHub Archive | adequado, mas de manutenção irregular |

O ponto decisivo é a **coerência de população**: nossos dados vêm do GitHub, e
o Octoverse mede popularidade dentro do GitHub. Usar o TIOBE compararia uma
amostra do GitHub contra um ranking de buscas na web, e qualquer divergência na
RQ05 ficaria ambígua — seria uma característica dos repositórios populares ou
apenas o descasamento entre as duas populações? Com o Octoverse essa
ambiguidade não existe.

Vale registrar a limitação que isso impõe: como o Octoverse mede popularidade
*no GitHub*, a RQ05 fica parcialmente circular — estamos perguntando se os
repositórios mais estrelados do GitHub usam as linguagens mais usadas no
GitHub. Isso deve ser dito na discussão da RQ05; a pergunta continua válida
(nada garante que o topo do ranking de estrelas espelhe a base de usuários),
mas não é uma comparação entre fontes independentes.

## Ranking utilizado

Top 10 do Octoverse 2024, na ordem publicada:

| Posição | Linguagem |
|---|---|
| 1 | Python |
| 2 | JavaScript |
| 3 | TypeScript |
| 4 | Java |
| 5 | C# |
| 6 | C++ |
| 7 | PHP |
| 8 | Shell |
| 9 | C |
| 10 | Go |

O destaque da edição de 2024 foi Python ultrapassar JavaScript no topo,
movimento atribuído principalmente ao crescimento de projetos de dados e
aprendizado de máquina.

> **A conferir antes da entrega final:** confirme esta lista e a posição de
> cada linguagem diretamente no relatório publicado, e verifique se já saiu
> uma edição mais recente do Octoverse. Se sair, **não troque a fonte no meio
> do laboratório** — o enunciado pede a mesma referência do início ao fim.
> Registre a edição usada e a data de consulta na tabela abaixo.

## Registro de consulta

| Campo | Valor |
|---|---|
| Edição do relatório | Octoverse 2024 |
| URL consultada | <https://github.blog/news-insights/octoverse/> |
| Data da consulta | *(preencher ao confirmar)* |

## Como o ranking é usado

- **RQ05:** classifica-se cada repositório coletado como estando ou não entre
  as 10 linguagens da tabela acima; reporta-se a contagem por linguagem e o
  percentual dentro do top 10. Repositórios sem linguagem primária definida
  (listas curadas como `awesome` e `public-apis`, frequentes no topo por
  estrelas) formam uma categoria própria — "sem linguagem" — e não são
  diluídos como "outras".
- **RQ07:** as medianas de PRs aceitas, releases e dias desde o último push
  são calculadas por linguagem, e a comparação principal é
  *top 10 do Octoverse* × *demais linguagens*.
