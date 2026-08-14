"""Exporta os itens do GitHub Projects (v2) e seu status atual para CSV.

Atende a Parte 2, item 6 do enunciado. Reaproveita o mesmo cliente GraphQL
escrito para a Parte 1 — é a mesma API, só muda a query.

Por que isso existe: o Projects v2 não expõe, via API, o histórico de
mudanças de coluna. Rodando este script ao fim de cada sprint e versionando
o CSV, a série de snapshots passa a ser esse histórico — que é a base de
dados prevista para os Labs 04 e 05.

Uso:
    python src/snapshot_project.py --login Gabriel200481 --numero 1
    python src/snapshot_project.py --login minha-org --dono organization --numero 1
"""

from __future__ import annotations

import argparse
import csv
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from lab01 import config, queries  # noqa: E402
from lab01.graphql_client import GitHubGraphQLClient, GraphQLError  # noqa: E402

COLUNAS_SNAPSHOT = [
    "data_snapshot",
    "sprint",
    "item_id",
    "tipo",
    "issue_numero",
    "titulo",
    "status",
    "estado_issue",
    "assignees",
    "labels",
    "criado_em",
    "fechado_em",
    "atualizado_em",
    "url",
]


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Exporta os itens do GitHub Projects v2 para CSV.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--login", required=True, help="dono do Project (usuário ou organização)")
    parser.add_argument("--numero", type=int, required=True, help="número do Project (visível na URL)")
    parser.add_argument(
        "--dono", choices=("user", "organization"), default="user",
        help="tipo do dono do Project",
    )
    parser.add_argument(
        "--sprint", default="Lab01S01",
        help="rótulo da sprint gravado em cada linha do snapshot",
    )
    parser.add_argument("--output", type=Path, default=None, help="caminho do CSV de saída")
    parser.add_argument("--page-size", type=int, default=50, help="itens por requisição")
    return parser.parse_args(argv)


def _valores_dos_campos(item: dict[str, Any]) -> dict[str, Any]:
    """Achata `fieldValues` em um dicionário {nome do campo: valor}.

    O Projects v2 devolve os campos como uma lista heterogênea de unions;
    cada tipo guarda o valor em uma chave diferente (`name`, `text`,
    `number`), por isso a varredura pelas três.
    """
    resultado: dict[str, Any] = {}
    bloco = item.get("fieldValues") or {}
    for no in bloco.get("nodes") or []:
        if not isinstance(no, dict):
            continue
        campo = no.get("field") or {}
        nome_campo = campo.get("name")
        if not nome_campo:
            continue
        for chave in ("name", "text", "number"):
            if chave in no and no[chave] is not None:
                resultado[nome_campo] = no[chave]
                break
    return resultado


def _achatar_item(item: dict[str, Any], *, agora: str, sprint: str) -> dict[str, Any]:
    conteudo = item.get("content") or {}
    campos = _valores_dos_campos(item)

    assignees = [
        no.get("login")
        for no in ((conteudo.get("assignees") or {}).get("nodes") or [])
        if isinstance(no, dict)
    ]
    labels = [
        no.get("name")
        for no in ((conteudo.get("labels") or {}).get("nodes") or [])
        if isinstance(no, dict)
    ]

    return {
        "data_snapshot": agora,
        "sprint": sprint,
        "item_id": item.get("id"),
        "tipo": item.get("type"),
        "issue_numero": conteudo.get("number"),
        "titulo": conteudo.get("title") or campos.get("Title"),
        "status": campos.get("Status"),
        "estado_issue": conteudo.get("state"),
        "assignees": ";".join(a for a in assignees if a),
        "labels": ";".join(l for l in labels if l),
        "criado_em": conteudo.get("createdAt") or item.get("createdAt"),
        "fechado_em": conteudo.get("closedAt"),
        "atualizado_em": item.get("updatedAt"),
        "url": conteudo.get("url"),
    }


def baixar_itens(
    cliente: GitHubGraphQLClient, *, login: str, numero: int, dono: str, tamanho_pagina: int
) -> tuple[list[dict[str, Any]], str]:
    query = queries.query_itens_do_project(dono)
    itens: list[dict[str, Any]] = []
    cursor: str | None = None
    titulo = ""

    while True:
        dados = cliente.execute(
            query,
            {"login": login, "numero": numero, "pageSize": tamanho_pagina, "cursor": cursor},
        )
        raiz = dados.get(dono)
        if not raiz:
            raise GraphQLError(f"{dono} '{login}' não encontrado ou sem permissão de leitura.")
        projeto = raiz.get("projectV2")
        if not projeto:
            raise GraphQLError(
                f"Project número {numero} não encontrado em '{login}'. "
                "Confira o número na URL do Project e se o token tem o escopo `project`."
            )
        titulo = projeto.get("title") or ""
        bloco = projeto.get("items") or {}
        itens.extend(no for no in (bloco.get("nodes") or []) if no)

        info = bloco.get("pageInfo") or {}
        cursor = info.get("endCursor")
        if not info.get("hasNextPage") or not cursor:
            break

    return itens, titulo


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    agora = datetime.now(timezone.utc)
    carimbo = agora.strftime("%Y-%m-%d")

    saida = args.output or (
        config.PROJECT_ROOT / "data" / "snapshots" / f"snapshot_{args.sprint}_{carimbo}.csv"
    )

    print("=== Snapshot do GitHub Projects v2 ===")
    print(f"  dono ....... {args.dono} '{args.login}'")
    print(f"  project .... #{args.numero}")
    print(f"  sprint ..... {args.sprint}")

    try:
        cliente = GitHubGraphQLClient()
        itens, titulo = baixar_itens(
            cliente,
            login=args.login,
            numero=args.numero,
            dono=args.dono,
            tamanho_pagina=args.page_size,
        )
    except config.TokenNotFoundError as exc:
        print(f"[ERRO] {exc}", file=sys.stderr)
        return 2
    except GraphQLError as exc:
        print(f"[ERRO] {exc}", file=sys.stderr)
        return 1

    linhas = [_achatar_item(item, agora=agora.isoformat(), sprint=args.sprint) for item in itens]

    saida.parent.mkdir(parents=True, exist_ok=True)
    with saida.open("w", encoding="utf-8", newline="") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=COLUNAS_SNAPSHOT, extrasaction="ignore")
        escritor.writeheader()
        for linha in linhas:
            escritor.writerow({c: ("" if linha.get(c) is None else linha[c]) for c in COLUNAS_SNAPSHOT})

    por_status: dict[str, int] = {}
    for linha in linhas:
        chave = str(linha.get("status") or "(sem status)")
        por_status[chave] = por_status.get(chave, 0) + 1

    print(f"\n  Project: {titulo}")
    print(f"  {len(linhas)} itens gravados em {saida}")
    print("\n  Distribuição por coluna:")
    for status, quantidade in sorted(por_status.items(), key=lambda kv: -kv[1]):
        print(f"    {status:<12} {quantidade}")

    # A política de WIP existe para ser conferida; conferir na mão nunca acontece.
    em_doing = por_status.get("Doing", 0)
    if em_doing > 3:
        print(f"\n  [AVISO] {em_doing} itens em Doing — o limite de WIP acordado é 3.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
