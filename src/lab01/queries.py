"""Queries GraphQL do laboratório.

A query de busca é montada a partir de blocos de campos, um por integrante.
Isso existe por um motivo prático: cada integrante mexe apenas no seu bloco,
o que evita conflito de merge no mesmo trecho de arquivo e deixa explícito,
na revisão, quem é responsável por qual métrica.

Mapa RQ -> campo:
    RQ01  idade do repositório .................. createdAt
    RQ02  pull requests aceitas ................. pullRequests(states: MERGED)
    RQ03  total de releases ..................... releases.totalCount
    RQ04  tempo até a última atualização ........ pushedAt
    RQ05  linguagem primária .................... (Parte C)
    RQ06  razão de issues fechadas .............. (Parte C)
"""

from __future__ import annotations

# --------------------------------------------------------------------------
# Campos de identificação — comuns a todas as RQs.
# --------------------------------------------------------------------------
CAMPOS_IDENTIFICACAO = """
        nameWithOwner
        url
        stargazerCount
        isArchived
"""

# --------------------------------------------------------------------------
# PARTE A — RQ01 e RQ02.
# --------------------------------------------------------------------------
# RQ01: a idade é derivada de createdAt; a API não expõe "idade" pronta.
# RQ02: "pull requests aceitas" == PRs efetivamente mescladas (MERGED).
#       PRs fechadas sem merge (CLOSED) foram rejeitadas e não contam.
CAMPOS_PARTE_A = """
        createdAt
        pullRequests(states: MERGED) {
          totalCount
        }
"""

# --------------------------------------------------------------------------
# PARTE B — RQ03 e RQ04.
# --------------------------------------------------------------------------
# RQ03: releases.totalCount conta todas as releases publicadas.
# RQ04: usamos pushedAt (último push de código), não updatedAt — updatedAt
#       muda com eventos de metadado (estrela, label, descrição) e
#       superestimaria a "atualização" do sistema. updatedAt vem junto só
#       para permitir a comparação na discussão do relatório.
CAMPOS_PARTE_B = """
        pushedAt
        updatedAt
        releases {
          totalCount
        }
"""

# --------------------------------------------------------------------------
# PARTE C — RQ05 e RQ06.  >>> RESPONSÁVEL: HENRIQUE <<<
# --------------------------------------------------------------------------
# Este bloco está intencionalmente vazio. Preencha-o seguindo o passo a passo
# de docs/TAREFA-HENRIQUE.md. Enquanto estiver vazio, o pipeline roda normal-
# mente e as colunas linguagem_primaria / razao_issues_fechadas saem vazias,
# e a validação acusa a lacuna em vez de falhar silenciosamente.
#
# Você precisa de dois campos:
#   RQ05 -> a linguagem primária do repositório
#   RQ06 -> o total de issues e o total de issues fechadas
CAMPOS_PARTE_C = """
"""

# --------------------------------------------------------------------------
# Montagem da query.
# --------------------------------------------------------------------------
_TEMPLATE_BUSCA = """
query BuscaRepositoriosPopulares($queryString: String!, $pageSize: Int!, $cursor: String) {
  rateLimit {
    cost
    remaining
    resetAt
  }
  search(query: $queryString, type: REPOSITORY, first: $pageSize, after: $cursor) {
    repositoryCount
    pageInfo {
      hasNextPage
      endCursor
    }
    nodes {
      ... on Repository {
%(identificacao)s%(parte_a)s%(parte_b)s%(parte_c)s      }
    }
  }
}
"""


def query_busca_repositorios() -> str:
    """Devolve a query de busca já montada com os blocos de todos."""
    return _TEMPLATE_BUSCA % {
        "identificacao": CAMPOS_IDENTIFICACAO,
        "parte_a": CAMPOS_PARTE_A,
        "parte_b": CAMPOS_PARTE_B,
        "parte_c": CAMPOS_PARTE_C,
    }


def filtro_busca(min_estrelas: int = 100) -> str:
    """String de busca do GitHub: repositórios ordenados por estrelas.

    `sort:stars-desc` garante que a primeira página traz os mais estrelados.
    O piso de estrelas apenas reduz o espaço de busca; ele não influencia o
    topo do ranking, que é o que o laboratório pede.
    """
    return f"stars:>{min_estrelas} sort:stars-desc"


# --------------------------------------------------------------------------
# Parte 2, item 6 — snapshot dos itens do GitHub Projects (v2).
# --------------------------------------------------------------------------
_TEMPLATE_ITENS_DO_PROJECT = """
query ItensDoProject($login: String!, $numero: Int!, $pageSize: Int!, $cursor: String) {
  rateLimit {
    cost
    remaining
    resetAt
  }
  %(dono)s(login: $login) {
    projectV2(number: $numero) {
      title
      url
      items(first: $pageSize, after: $cursor) {
        totalCount
        pageInfo {
          hasNextPage
          endCursor
        }
        nodes {
          id
          type
          createdAt
          updatedAt
          fieldValues(first: 20) {
            nodes {
              ... on ProjectV2ItemFieldSingleSelectValue {
                name
                field {
                  ... on ProjectV2SingleSelectField {
                    name
                  }
                }
              }
              ... on ProjectV2ItemFieldTextValue {
                text
                field {
                  ... on ProjectV2FieldCommon {
                    name
                  }
                }
              }
              ... on ProjectV2ItemFieldNumberValue {
                number
                field {
                  ... on ProjectV2FieldCommon {
                    name
                  }
                }
              }
            }
          }
          content {
            ... on Issue {
              number
              title
              state
              createdAt
              closedAt
              url
              assignees(first: 5) {
                nodes {
                  login
                }
              }
              labels(first: 10) {
                nodes {
                  name
                }
              }
            }
          }
        }
      }
    }
  }
}
"""


def query_itens_do_project(dono: str = "user") -> str:
    """Query do snapshot do Project v2.

    `dono` é "user" ou "organization": um Project v2 pende de um dos dois e a
    API expõe raízes diferentes para cada caso.
    """
    if dono not in {"user", "organization"}:
        raise ValueError("dono deve ser 'user' ou 'organization'")
    return _TEMPLATE_ITENS_DO_PROJECT % {"dono": dono}
