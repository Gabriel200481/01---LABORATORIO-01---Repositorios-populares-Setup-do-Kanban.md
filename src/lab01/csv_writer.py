"""Escrita e leitura do CSV de resultados."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Any, Iterable

from .metrics import COLUNAS_CSV


def escrever_csv(linhas: Iterable[dict[str, Any]], destino: Path) -> int:
    """Grava as linhas no CSV usando COLUNAS_CSV como schema.

    `newline=""` é obrigatório no Windows: sem ele o módulo csv gera \\r\\r\\n
    e o arquivo abre com uma linha em branco entre cada registro.
    Booleanos viram "true"/"false" minúsculos para não sair o "True" do
    Python, que confunde a leitura em R/pandas.
    """
    destino.parent.mkdir(parents=True, exist_ok=True)
    total = 0
    with destino.open("w", encoding="utf-8", newline="") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=COLUNAS_CSV, extrasaction="ignore")
        escritor.writeheader()
        for linha in linhas:
            escritor.writerow({coluna: _formatar(linha.get(coluna)) for coluna in COLUNAS_CSV})
            total += 1
    return total


def ler_csv(origem: Path) -> list[dict[str, str]]:
    """Lê o CSV de volta como lista de dicionários de strings."""
    with origem.open("r", encoding="utf-8", newline="") as arquivo:
        return list(csv.DictReader(arquivo))


def _formatar(valor: Any) -> Any:
    if valor is None:
        return ""
    if isinstance(valor, bool):
        return "true" if valor else "false"
    return valor
