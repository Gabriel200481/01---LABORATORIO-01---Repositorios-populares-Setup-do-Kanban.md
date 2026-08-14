"""Descoberta do token de acesso e constantes de configuração."""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

GITHUB_GRAPHQL_URL = "https://api.github.com/graphql"

# Raiz do repositório (este arquivo fica em <raiz>/src/lab01/config.py).
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_RAW = PROJECT_ROOT / "data" / "raw"
DATA_PROCESSED = PROJECT_ROOT / "data" / "processed"

# Página da busca. 10 é deliberadamente conservador: o `search` do GitHub
# estoura o tempo interno dele e devolve 502 quando se pede muitos nós
# contendo várias conexões aninhadas (pullRequests, releases, issues) de uma
# vez. Medido na prática nesta coleta: com 25 por página, a 4ª página falhou
# em 5 tentativas seguidas; com 10, passou de primeira. Cada requisição custa
# 1 ponto do rate limit (5.000/hora), então 100 requisições para os 1000
# repositórios da S02 cabem folgadamente.
DEFAULT_PAGE_SIZE = 10

# `releases.totalCount` satura em 1000 na API — repositórios com mais que isso
# são reportados como exatamente 1000. É censura à direita, não o valor real,
# e precisa ser declarado na metodologia do relatório (RQ03).
LIMITE_CENSURA_RELEASES = 1000

# A busca do GitHub nunca devolve mais de 1000 resultados por query — que é
# exatamente o alvo do laboratório.
MAX_SEARCH_RESULTS = 1000


class TokenNotFoundError(RuntimeError):
    """Nenhuma fonte de token utilizável foi encontrada."""


def _read_dotenv(path: Path) -> dict[str, str]:
    """Parser mínimo de .env (evita depender de python-dotenv)."""
    values: dict[str, str] = {}
    if not path.is_file():
        return values
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        values[key.strip()] = value.strip().strip("\"'")
    return values


def _token_from_gh_cli() -> str | None:
    """Último recurso: pede o token ao GitHub CLI, se ele estiver instalado."""
    gh = shutil.which("gh")
    if gh is None:
        return None
    try:
        result = subprocess.run(
            [gh, "auth", "token"],
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    token = result.stdout.strip()
    return token if result.returncode == 0 and token else None


def get_token() -> str:
    """Resolve o token na ordem: variável de ambiente -> .env -> gh CLI.

    A variável de ambiente vem primeiro para que o CI (que injeta um segredo)
    sempre vença um .env esquecido na máquina de alguém.
    """
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if token:
        return token

    token = _read_dotenv(PROJECT_ROOT / ".env").get("GITHUB_TOKEN", "").strip()
    if token and not token.startswith("ghp_cole"):
        return token

    token = _token_from_gh_cli()
    if token:
        return token

    raise TokenNotFoundError(
        "Nenhum token do GitHub encontrado.\n"
        "Escolha uma das opções:\n"
        "  1. copie .env.example para .env e preencha GITHUB_TOKEN;\n"
        "  2. defina a variável de ambiente GITHUB_TOKEN;\n"
        "  3. instale o GitHub CLI e rode `gh auth login`."
    )
