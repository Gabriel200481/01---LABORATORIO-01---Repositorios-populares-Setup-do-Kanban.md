"""Configuração comum dos testes: coloca src/ no sys.path e oferece fixtures."""

from __future__ import annotations

import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest

SRC = Path(__file__).resolve().parents[1] / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))


@pytest.fixture
def referencia() -> datetime:
    """Data de coleta fixa — mantém os testes determinísticos."""
    return datetime(2026, 8, 13, 12, 0, 0, tzinfo=timezone.utc)


@pytest.fixture
def no_repositorio() -> dict:
    """Nó de Repository como a API devolve, com os campos das Partes A e B."""
    return {
        "nameWithOwner": "freeCodeCamp/freeCodeCamp",
        "url": "https://github.com/freeCodeCamp/freeCodeCamp",
        "stargazerCount": 405_000,
        "isArchived": False,
        "createdAt": "2014-12-24T17:49:19Z",
        "pullRequests": {"totalCount": 24_500},
        "pushedAt": "2026-08-11T09:15:00Z",
        "updatedAt": "2026-08-13T06:00:00Z",
        "releases": {"totalCount": 0},
    }
