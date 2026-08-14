"""Roda o relatório de qualidade sobre um CSV já coletado.  [BÔNUS]

Serve para revalidar o dataset sem gastar requisições na API — é o que roda
no CI a cada push e o que cada integrante usa para conferir a sua parte das
RQs antes de abrir o PR.

Uso:
    python src/validate_dataset.py data/processed/repos_100.csv
    python src/validate_dataset.py data/processed/repos_1000.csv --esperado 1000
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from lab01 import validation  # noqa: E402
from lab01.csv_writer import ler_csv  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Valida um CSV coletado pelo Lab01.")
    parser.add_argument("csv", type=Path, help="caminho do CSV a validar")
    parser.add_argument(
        "--esperado", type=int, default=None,
        help="quantidade de repositórios esperada (ex.: 100 na S01, 1000 na S02)",
    )
    parser.add_argument(
        "--permitir-avisos", action="store_true", default=True,
        help="não falha por avisos (padrão); erros sempre falham",
    )
    args = parser.parse_args(argv)

    if not args.csv.is_file():
        print(f"[ERRO] arquivo não encontrado: {args.csv}", file=sys.stderr)
        return 2

    linhas = ler_csv(args.csv)
    print(f"Validando {args.csv} ({len(linhas)} linhas)")

    achados = validation.validar(linhas, esperado=args.esperado)
    validation.imprimir_relatorio(achados)

    if validation.tem_erros(achados):
        print("\n[ERRO] Dataset reprovado na validação.", file=sys.stderr)
        return 1
    print("\nDataset aprovado.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
