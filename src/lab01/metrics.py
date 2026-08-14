"""Derivação das métricas das RQs a partir dos nós crus da API.

Separado do cliente de rede de propósito: estas funções são puras, recebem
dicionários e devolvem dicionários, o que as torna testáveis sem tocar na
rede (ver tests/test_metrics.py).

Convenção de valores ausentes: quando a API não devolve o campo, a métrica
sai como `None` e vira célula vazia no CSV. Nunca usamos 0 como substituto —
zero é um valor legítimo (um repositório pode ter mesmo 0 releases) e
confundir os dois estragaria as medianas da análise.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

DIAS_POR_ANO = 365.25

# Ordem das colunas do CSV. É a fonte da verdade do schema: a validação e os
# testes conferem contra esta lista.
COLUNAS_CSV = [
    # Identificação
    "nome_completo",
    "url",
    "estrelas",
    "arquivado",
    # RQ01 — sistemas populares são maduros/antigos?
    "data_criacao",
    "idade_anos",
    # RQ02 — recebem muita contribuição externa?
    "pull_requests_aceitas",
    # RQ03 — lançam releases com frequência?
    "total_releases",
    # RQ04 — são atualizados com frequência?
    "data_ultimo_push",
    "dias_desde_ultimo_push",
    "data_ultima_atualizacao_metadados",
    # RQ05 — são escritos nas linguagens mais populares?
    "linguagem_primaria",
    # RQ06 — alto percentual de issues fechadas?
    "total_issues",
    "issues_fechadas",
    "razao_issues_fechadas",
    # Rastreabilidade
    "data_coleta",
]


class ErroDeParsing(ValueError):
    """Um campo veio em formato inesperado."""


# --------------------------------------------------------------------------
# Utilitários de data
# --------------------------------------------------------------------------
def parse_iso(valor: Any) -> datetime | None:
    """Converte um timestamp ISO-8601 do GitHub em datetime com timezone.

    O GitHub devolve o sufixo `Z`, que `fromisoformat` só aceita a partir do
    Python 3.11; trocamos por `+00:00` para não depender da versão.
    """
    if not valor or not isinstance(valor, str):
        return None
    texto = valor.strip()
    if texto.endswith("Z"):
        texto = texto[:-1] + "+00:00"
    try:
        data = datetime.fromisoformat(texto)
    except ValueError as exc:
        raise ErroDeParsing(f"Timestamp inválido: {valor!r}") from exc
    if data.tzinfo is None:
        data = data.replace(tzinfo=timezone.utc)
    return data


def _dias_entre(inicio: datetime | None, fim: datetime) -> float | None:
    if inicio is None:
        return None
    return (fim - inicio).total_seconds() / 86400.0


def _total_count(no: dict[str, Any], chave: str) -> int | None:
    """Lê `no[chave]["totalCount"]` tolerando ausência e nulo."""
    bloco = no.get(chave)
    if not isinstance(bloco, dict):
        return None
    valor = bloco.get("totalCount")
    return int(valor) if isinstance(valor, int) else None


# --------------------------------------------------------------------------
# PARTE A — RQ01 e RQ02
# --------------------------------------------------------------------------
def metricas_parte_a(no: dict[str, Any], referencia: datetime) -> dict[str, Any]:
    """RQ01 (idade) e RQ02 (pull requests aceitas).

    `referencia` é a data da coleta. Passá-la explicitamente — em vez de
    chamar datetime.now() aqui dentro — mantém a função pura e faz com que
    reprocessar o mesmo JSON bruto amanhã produza exatamente o mesmo CSV.
    """
    criado_em = parse_iso(no.get("createdAt"))
    dias_de_vida = _dias_entre(criado_em, referencia)

    return {
        "data_criacao": no.get("createdAt") or None,
        "idade_anos": round(dias_de_vida / DIAS_POR_ANO, 3) if dias_de_vida is not None else None,
        "pull_requests_aceitas": _total_count(no, "pullRequests"),
    }


# --------------------------------------------------------------------------
# PARTE B — RQ03 e RQ04
# --------------------------------------------------------------------------
def metricas_parte_b(no: dict[str, Any], referencia: datetime) -> dict[str, Any]:
    """RQ03 (total de releases) e RQ04 (tempo até a última atualização).

    Para RQ04 medimos a partir de `pushedAt`. `updatedAt` também é exportado,
    mas apenas como coluna de apoio: ele é alterado por eventos de metadado
    (nova estrela, edição de descrição), então um repositório abandonado há
    anos pode exibir updatedAt de ontem.
    """
    empurrado_em = parse_iso(no.get("pushedAt"))
    dias_desde_push = _dias_entre(empurrado_em, referencia)

    return {
        "total_releases": _total_count(no, "releases"),
        "data_ultimo_push": no.get("pushedAt") or None,
        "dias_desde_ultimo_push": round(dias_desde_push, 3) if dias_desde_push is not None else None,
        "data_ultima_atualizacao_metadados": no.get("updatedAt") or None,
    }


# --------------------------------------------------------------------------
# PARTE C — RQ05 e RQ06.  >>> RESPONSÁVEL: HENRIQUE <<<
# --------------------------------------------------------------------------
def metricas_parte_c(no: dict[str, Any], referencia: datetime) -> dict[str, Any]:
    """RQ05 (linguagem primária) e RQ06 (razão de issues fechadas).

    NÃO IMPLEMENTADA — ver docs/TAREFA-HENRIQUE.md.

    O contrato desta função é o formato de retorno abaixo; enquanto ele for
    respeitado, nada mais no pipeline precisa mudar. Devolver None em todas
    as chaves é um estado válido e conhecido: o CSV sai com as colunas
    vazias e src/lab01/validation.py reporta a lacuna explicitamente.

    Atenção ao caso de borda da RQ06: repositórios com total_issues == 0.
    A razão é indefinida (divisão por zero), não 0.0 nem 1.0 — devolva None
    e trate esses repositórios como ausentes na mediana da RQ06.
    """
    return {
        "linguagem_primaria": None,
        "total_issues": None,
        "issues_fechadas": None,
        "razao_issues_fechadas": None,
    }


# --------------------------------------------------------------------------
# Composição
# --------------------------------------------------------------------------
def extrair_metricas(no: dict[str, Any], referencia: datetime) -> dict[str, Any]:
    """Converte um nó cru de Repository em uma linha do CSV."""
    linha: dict[str, Any] = {
        "nome_completo": no.get("nameWithOwner"),
        "url": no.get("url"),
        "estrelas": no.get("stargazerCount"),
        "arquivado": no.get("isArchived"),
        "data_coleta": referencia.isoformat(),
    }
    linha.update(metricas_parte_a(no, referencia))
    linha.update(metricas_parte_b(no, referencia))
    linha.update(metricas_parte_c(no, referencia))

    # Garante que toda coluna declarada existe, mesmo que como vazia.
    return {coluna: linha.get(coluna) for coluna in COLUNAS_CSV}


def extrair_todas(nos: list[dict[str, Any]], referencia: datetime) -> list[dict[str, Any]]:
    """Aplica `extrair_metricas` a uma lista de nós, ignorando nós nulos.

    O `search` do GitHub ocasionalmente devolve `null` dentro de `nodes`
    quando um repositório é removido durante a paginação.
    """
    return [extrair_metricas(no, referencia) for no in nos if isinstance(no, dict) and no]
