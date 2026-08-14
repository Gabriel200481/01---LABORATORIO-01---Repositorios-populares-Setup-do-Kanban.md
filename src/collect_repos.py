"""Coleta os repositórios mais populares do GitHub e exporta para CSV.

Uso:
    python src/collect_repos.py                 # 100 repositórios (Lab01S01)
    python src/collect_repos.py --limit 1000    # 1000 repositórios (Lab01S02)
    python src/collect_repos.py --limit 1000 --page-size 20 --output data/processed/repos_1000.csv

A paginação já está implementada aqui na S01: o alvo de 100 repositórios é
alcançado percorrendo 4 páginas de 25. Isso significa que a S02 não precisa
de código novo, só de `--limit 1000`.

Cada página crua é gravada em data/raw/ antes de ser processada. Se a coleta
cair no meio (rate limit, queda de rede), a execução seguinte reaproveita as
páginas já baixadas em vez de recomeçar do zero.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from lab01 import config, queries, validation  # noqa: E402
from lab01.csv_writer import escrever_csv  # noqa: E402
from lab01.graphql_client import GitHubGraphQLClient, GraphQLError  # noqa: E402
from lab01.metrics import extrair_todas  # noqa: E402


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Coleta métricas dos repositórios mais estrelados do GitHub.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "--limit", type=int, default=100,
        help="quantos repositórios coletar (a busca do GitHub limita a 1000)",
    )
    parser.add_argument(
        "--page-size", type=int, default=config.DEFAULT_PAGE_SIZE,
        help="repositórios por requisição; baixe se a API devolver timeout",
    )
    parser.add_argument(
        "--min-stars", type=int, default=100,
        help="piso de estrelas no filtro de busca",
    )
    parser.add_argument(
        "--output", type=Path, default=None,
        help="caminho do CSV (padrão: data/processed/repos_<limit>.csv)",
    )
    parser.add_argument(
        "--raw-dir", type=Path, default=None,
        help="diretório das páginas cruas (padrão: data/raw/)",
    )
    parser.add_argument(
        "--fresh", action="store_true",
        help="ignora as páginas já baixadas e refaz todas as requisições",
    )
    parser.add_argument(
        "--no-validate", action="store_true",
        help="pula o relatório de qualidade dos dados",
    )
    return parser.parse_args(argv)


def _caminho_pagina(raw_dir: Path, indice: int) -> Path:
    return raw_dir / f"pagina_{indice:03d}.json"


def coletar(
    cliente: GitHubGraphQLClient,
    *,
    limite: int,
    tamanho_pagina: int,
    min_estrelas: int,
    raw_dir: Path,
    reutilizar_cache: bool,
) -> list[dict[str, Any]]:
    """Percorre as páginas da busca até juntar `limite` repositórios."""
    if limite > config.MAX_SEARCH_RESULTS:
        print(
            f"[aviso] a busca do GitHub devolve no máximo "
            f"{config.MAX_SEARCH_RESULTS} resultados; limitando a esse valor."
        )
        limite = config.MAX_SEARCH_RESULTS

    query = queries.query_busca_repositorios()
    filtro = queries.filtro_busca(min_estrelas)
    raw_dir.mkdir(parents=True, exist_ok=True)

    nos: list[dict[str, Any]] = []
    cursor: str | None = None
    indice = 0

    while len(nos) < limite:
        indice += 1
        restantes = limite - len(nos)
        pagina_atual = min(tamanho_pagina, restantes)
        arquivo = _caminho_pagina(raw_dir, indice)

        bloco = None
        if reutilizar_cache and arquivo.is_file():
            try:
                bloco = json.loads(arquivo.read_text(encoding="utf-8"))
                print(f"  página {indice:>3}: reaproveitada de {arquivo.name}")
            except (json.JSONDecodeError, OSError):
                bloco = None  # cache corrompido: refaz a requisição

        if bloco is None:
            dados = cliente.execute(
                query,
                {"queryString": filtro, "pageSize": pagina_atual, "cursor": cursor},
            )
            bloco = dados.get("search") or {}
            arquivo.write_text(
                json.dumps(bloco, ensure_ascii=False, indent=1), encoding="utf-8"
            )
            print(
                f"  página {indice:>3}: +{len(bloco.get('nodes') or [])} repos "
                f"| rate limit {cliente.last_rate_limit}"
            )

        novos = [no for no in (bloco.get("nodes") or []) if no]
        nos.extend(novos)

        info = bloco.get("pageInfo") or {}
        cursor = info.get("endCursor")
        if not info.get("hasNextPage") or not cursor:
            print("  fim dos resultados da busca.")
            break
        if not novos:
            print("  página vazia — encerrando para não entrar em laço infinito.")
            break

    return nos[:limite]


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    saida = args.output or (config.DATA_PROCESSED / f"repos_{args.limit}.csv")
    raw_dir = args.raw_dir or config.DATA_RAW
    referencia = datetime.now(timezone.utc)

    print("=== Lab01 — coleta de repositórios populares ===")
    print(f"  alvo .............. {args.limit} repositórios")
    print(f"  página ............ {args.page_size} por requisição")
    print(f"  data da coleta .... {referencia.isoformat()}")
    print(f"  saída ............. {saida}")
    print()

    try:
        cliente = GitHubGraphQLClient()
    except config.TokenNotFoundError as exc:
        print(f"[ERRO] {exc}", file=sys.stderr)
        return 2

    try:
        nos = coletar(
            cliente,
            limite=args.limit,
            tamanho_pagina=args.page_size,
            min_estrelas=args.min_stars,
            raw_dir=raw_dir,
            reutilizar_cache=not args.fresh,
        )
    except GraphQLError as exc:
        print(f"\n[ERRO] a coleta falhou: {exc}", file=sys.stderr)
        return 1

    linhas = extrair_todas(nos, referencia)
    total = escrever_csv(linhas, saida)
    print(f"\n{total} repositórios gravados em {saida}")
    print(f"{cliente.request_count} requisições feitas à API.")

    if args.no_validate:
        return 0

    achados = validation.validar(linhas, esperado=args.limit, referencia=referencia)
    validation.imprimir_relatorio(achados)
    if validation.tem_erros(achados):
        print("\n[ERRO] O dataset tem problemas de qualidade — veja acima.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
