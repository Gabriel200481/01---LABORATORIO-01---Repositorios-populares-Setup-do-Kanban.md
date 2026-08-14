"""Testes do cliente GraphQL — retry, erros e rate limit, sem tocar na rede."""

from __future__ import annotations

import io
import json
import urllib.error

import pytest
from lab01 import graphql_client
from lab01.graphql_client import GitHubGraphQLClient, GraphQLError


class RespostaFalsa(io.BytesIO):
    """Imita o context manager devolvido por urlopen."""

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


def _resposta(corpo: dict) -> RespostaFalsa:
    return RespostaFalsa(json.dumps(corpo).encode("utf-8"))


@pytest.fixture
def cliente():
    return GitHubGraphQLClient(token="token-de-teste", max_retries=3, verbose=False)


@pytest.fixture(autouse=True)
def sem_espera(monkeypatch):
    """Neutraliza o backoff para os testes rodarem instantaneamente."""
    monkeypatch.setattr(graphql_client.time, "sleep", lambda _: None)


class TestExecucaoBemSucedida:
    def test_devolve_o_bloco_data(self, cliente, monkeypatch):
        monkeypatch.setattr(
            graphql_client.urllib.request,
            "urlopen",
            lambda *a, **k: _resposta({"data": {"search": {"repositoryCount": 7}}}),
        )
        assert cliente.execute("query {}")["search"]["repositoryCount"] == 7

    def test_captura_o_rate_limit(self, cliente, monkeypatch):
        monkeypatch.setattr(
            graphql_client.urllib.request,
            "urlopen",
            lambda *a, **k: _resposta(
                {"data": {"rateLimit": {"cost": 1, "remaining": 4999, "resetAt": "2026-08-13T13:00:00Z"}}}
            ),
        )
        cliente.execute("query {}")
        assert cliente.last_rate_limit.remaining == 4999
        assert cliente.last_rate_limit.cost == 1


class TestRetry:
    def test_502_e_repetido_e_depois_da_certo(self, cliente, monkeypatch):
        tentativas = {"n": 0}

        def urlopen_falso(*args, **kwargs):
            tentativas["n"] += 1
            if tentativas["n"] < 3:
                raise urllib.error.HTTPError(
                    "url", 502, "Bad Gateway", {}, io.BytesIO(b"")
                )
            return _resposta({"data": {"ok": True}})

        monkeypatch.setattr(graphql_client.urllib.request, "urlopen", urlopen_falso)
        assert cliente.execute("query {}") == {"ok": True}
        assert tentativas["n"] == 3

    def test_timeout_no_corpo_e_repetido(self, cliente, monkeypatch):
        tentativas = {"n": 0}

        def urlopen_falso(*args, **kwargs):
            tentativas["n"] += 1
            if tentativas["n"] == 1:
                return _resposta({"errors": [{"type": "TIMEOUT", "message": "timeout"}]})
            return _resposta({"data": {"ok": True}})

        monkeypatch.setattr(graphql_client.urllib.request, "urlopen", urlopen_falso)
        assert cliente.execute("query {}") == {"ok": True}

    def test_desiste_apos_o_maximo_de_tentativas(self, cliente, monkeypatch):
        def sempre_502(*args, **kwargs):
            raise urllib.error.HTTPError("url", 502, "Bad Gateway", {}, io.BytesIO(b""))

        monkeypatch.setattr(graphql_client.urllib.request, "urlopen", sempre_502)
        with pytest.raises(GraphQLError, match="após 3 tentativas"):
            cliente.execute("query {}")


class TestErrosFatais:
    def test_401_nao_e_repetido(self, cliente, monkeypatch):
        """Token inválido: insistir só queima tempo."""
        tentativas = {"n": 0}

        def urlopen_falso(*args, **kwargs):
            tentativas["n"] += 1
            raise urllib.error.HTTPError(
                "url", 401, "Unauthorized", {}, io.BytesIO(b"Bad credentials")
            )

        monkeypatch.setattr(graphql_client.urllib.request, "urlopen", urlopen_falso)
        with pytest.raises(GraphQLError, match="HTTP 401"):
            cliente.execute("query {}")
        assert tentativas["n"] == 1

    def test_erro_permanente_sem_dados_levanta(self, cliente, monkeypatch):
        monkeypatch.setattr(
            graphql_client.urllib.request,
            "urlopen",
            lambda *a, **k: _resposta(
                {"errors": [{"type": "NOT_FOUND", "message": "Could not resolve to a User"}]}
            ),
        )
        with pytest.raises(GraphQLError, match="Could not resolve"):
            cliente.execute("query {}")

    def test_resposta_parcial_e_aproveitada(self, cliente, monkeypatch):
        """A busca às vezes devolve dados úteis junto com erros por nó."""
        monkeypatch.setattr(
            graphql_client.urllib.request,
            "urlopen",
            lambda *a, **k: _resposta(
                {
                    "data": {"search": {"nodes": [{"nameWithOwner": "a/b"}]}},
                    "errors": [{"type": "FORBIDDEN", "message": "um nó inacessível"}],
                }
            ),
        )
        dados = cliente.execute("query {}")
        assert dados["search"]["nodes"][0]["nameWithOwner"] == "a/b"
