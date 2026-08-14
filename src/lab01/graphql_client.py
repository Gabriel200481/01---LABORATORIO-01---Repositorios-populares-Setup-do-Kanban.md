"""Cliente GraphQL do grupo para a API do GitHub.

Escrito sobre a biblioteca padrão (`urllib.request`) porque o enunciado do
laboratório proíbe bibliotecas de terceiros que consultem a API do GitHub.

Responsabilidades:
  * montar e enviar a requisição POST com o token;
  * tratar erros transitórios (502/503/504 e timeouts) com backoff exponencial;
  * respeitar o rate limit secundário (cabeçalho `Retry-After`);
  * distinguir erro fatal de erro parcial devolvido no corpo da resposta.
"""

from __future__ import annotations

import json
import random
import time
import urllib.error
import urllib.request
from typing import Any

from . import config

# Erros de servidor que valem uma nova tentativa. O 502 é de longe o mais
# comum: o `search` do GitHub estoura o tempo interno dele e devolve 502 com
# um corpo GraphQL válido.
RETRIABLE_STATUS = frozenset({429, 500, 502, 503, 504})

USER_AGENT = "lab01-repositorios-populares (script proprio do grupo)"


class GraphQLError(RuntimeError):
    """A API respondeu 200 mas com erros no corpo, ou falhou de forma fatal."""


class RateLimitInfo:
    """Instantâneo do bloco `rateLimit` devolvido junto com a query."""

    __slots__ = ("cost", "remaining", "reset_at")

    def __init__(self, cost: int = 0, remaining: int = 0, reset_at: str = "") -> None:
        self.cost = cost
        self.remaining = remaining
        self.reset_at = reset_at

    def __str__(self) -> str:
        return f"custo={self.cost} restante={self.remaining} reset={self.reset_at}"


class GitHubGraphQLClient:
    """Cliente mínimo, síncrono e com retry para a API GraphQL do GitHub."""

    def __init__(
        self,
        token: str | None = None,
        *,
        max_retries: int = 5,
        timeout: int = 60,
        verbose: bool = True,
    ) -> None:
        self._token = token or config.get_token()
        self.max_retries = max_retries
        self.timeout = timeout
        self.verbose = verbose
        self.last_rate_limit = RateLimitInfo()
        self.request_count = 0

    # ------------------------------------------------------------------ #
    # API pública
    # ------------------------------------------------------------------ #
    def execute(self, query: str, variables: dict[str, Any] | None = None) -> dict[str, Any]:
        """Executa uma query e devolve o conteúdo de `data`.

        Levanta GraphQLError se todas as tentativas falharem ou se a resposta
        vier com erros e sem dados aproveitáveis.
        """
        payload = json.dumps(
            {"query": query, "variables": variables or {}}, ensure_ascii=False
        ).encode("utf-8")

        last_error: Exception | None = None

        for attempt in range(1, self.max_retries + 1):
            try:
                body = self._post(payload)
            except _RetriableHTTPError as exc:
                last_error = exc
                self._sleep_before_retry(attempt, exc.retry_after, str(exc))
                continue
            except urllib.error.HTTPError as exc:
                # 401/403/404 e afins: repetir não adianta, o problema é o token
                # ou a query.
                detail = exc.read().decode("utf-8", errors="replace")[:500]
                raise GraphQLError(
                    f"HTTP {exc.code} da API do GitHub: {detail}"
                ) from exc
            except (urllib.error.URLError, TimeoutError, OSError) as exc:
                last_error = exc
                self._sleep_before_retry(attempt, None, f"rede: {exc}")
                continue

            self.request_count += 1
            data = body.get("data")
            errors = body.get("errors")

            if errors:
                messages = "; ".join(
                    str(e.get("message", e)) for e in errors if isinstance(e, dict)
                )
                # `TIMEOUT`/`SERVICE_UNAVAILABLE` no corpo são transitórios: a
                # mesma query costuma passar na tentativa seguinte.
                if self._errors_are_retriable(errors) and attempt < self.max_retries:
                    last_error = GraphQLError(messages)
                    self._sleep_before_retry(attempt, None, f"erro GraphQL: {messages}")
                    continue
                if data is None:
                    raise GraphQLError(f"A API devolveu erros: {messages}")
                if self.verbose:
                    print(f"  [aviso] resposta parcial da API: {messages}")

            if data is None:
                raise GraphQLError("Resposta sem o campo `data`.")

            self._capture_rate_limit(data)
            return data

        raise GraphQLError(
            f"Falha após {self.max_retries} tentativas. Último erro: {last_error}"
        )

    # ------------------------------------------------------------------ #
    # Internos
    # ------------------------------------------------------------------ #
    def _post(self, payload: bytes) -> dict[str, Any]:
        request = urllib.request.Request(
            config.GITHUB_GRAPHQL_URL,
            data=payload,
            method="POST",
            headers={
                "Authorization": f"Bearer {self._token}",
                "Content-Type": "application/json",
                "Accept": "application/json",
                "User-Agent": USER_AGENT,
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            if exc.code in RETRIABLE_STATUS:
                retry_after = exc.headers.get("Retry-After") if exc.headers else None
                raise _RetriableHTTPError(
                    f"HTTP {exc.code}",
                    retry_after=int(retry_after) if retry_after and retry_after.isdigit() else None,
                ) from exc
            raise

    def _sleep_before_retry(self, attempt: int, retry_after: int | None, reason: str) -> None:
        """Backoff exponencial com jitter; honra `Retry-After` quando presente."""
        if retry_after is not None:
            delay = float(retry_after)
        else:
            delay = min(2.0**attempt, 60.0) + random.uniform(0, 1)
        if self.verbose:
            print(f"  [retry {attempt}/{self.max_retries}] {reason} — aguardando {delay:.1f}s")
        time.sleep(delay)

    @staticmethod
    def _errors_are_retriable(errors: list[dict[str, Any]]) -> bool:
        transient = {"TIMEOUT", "SERVICE_UNAVAILABLE", "INTERNAL", "RATE_LIMITED"}
        for error in errors:
            if not isinstance(error, dict):
                continue
            if str(error.get("type", "")).upper() in transient:
                return True
            if "timeout" in str(error.get("message", "")).lower():
                return True
        return False

    def _capture_rate_limit(self, data: dict[str, Any]) -> None:
        block = data.get("rateLimit")
        if isinstance(block, dict):
            self.last_rate_limit = RateLimitInfo(
                cost=int(block.get("cost") or 0),
                remaining=int(block.get("remaining") or 0),
                reset_at=str(block.get("resetAt") or ""),
            )


class _RetriableHTTPError(Exception):
    """Erro HTTP que vale a pena repetir."""

    def __init__(self, message: str, retry_after: int | None = None) -> None:
        super().__init__(message)
        self.retry_after = retry_after
