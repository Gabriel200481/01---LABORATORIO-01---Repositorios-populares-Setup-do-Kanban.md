"""Testes da query montada, da paginação e da escrita do CSV."""

from __future__ import annotations

import collect_repos
from lab01 import queries
from lab01.csv_writer import escrever_csv, ler_csv
from lab01.metrics import COLUNAS_CSV


class TestQueryMontada:
    def test_chaves_balanceadas(self):
        query = queries.query_busca_repositorios()
        assert query.count("{") == query.count("}")

    def test_contem_os_campos_das_partes_a_e_b(self):
        query = queries.query_busca_repositorios()
        for campo in ("createdAt", "pullRequests(states: MERGED)", "releases", "pushedAt"):
            assert campo in query, f"campo {campo} sumiu da query"

    def test_declara_as_variaveis_de_paginacao(self):
        query = queries.query_busca_repositorios()
        assert "$cursor: String" in query
        assert "$pageSize: Int!" in query
        assert "hasNextPage" in query and "endCursor" in query

    def test_pede_o_rate_limit(self):
        assert "rateLimit" in queries.query_busca_repositorios()

    def test_filtro_ordena_por_estrelas_decrescente(self):
        assert queries.filtro_busca(100) == "stars:>100 sort:stars-desc"

    def test_query_do_project_aceita_usuario_e_organizacao(self):
        assert "user(login: $login)" in queries.query_itens_do_project("user")
        assert "organization(login: $login)" in queries.query_itens_do_project("organization")


class ClienteFalso:
    """Cliente de mentira que devolve páginas pré-programadas."""

    def __init__(self, paginas):
        self.paginas = paginas
        self.chamadas = []
        self.request_count = 0
        self.last_rate_limit = "n/a"

    def execute(self, query, variables=None):
        self.chamadas.append(dict(variables or {}))
        self.request_count += 1
        return {"search": self.paginas[len(self.chamadas) - 1]}


def _pagina(nomes, cursor, tem_proxima):
    return {
        "nodes": [
            {
                "nameWithOwner": nome,
                "stargazerCount": 1000,
                "createdAt": "2015-01-01T00:00:00Z",
                "pushedAt": "2026-08-01T00:00:00Z",
                "pullRequests": {"totalCount": 10},
                "releases": {"totalCount": 2},
            }
            for nome in nomes
        ],
        "pageInfo": {"hasNextPage": tem_proxima, "endCursor": cursor},
    }


class TestPaginacao:
    def test_junta_varias_paginas_ate_o_limite(self, tmp_path):
        cliente = ClienteFalso(
            [
                _pagina(["a/1", "a/2"], "cursor-1", True),
                _pagina(["a/3", "a/4"], "cursor-2", True),
            ]
        )
        nos = collect_repos.coletar(
            cliente, limite=4, tamanho_pagina=2, min_estrelas=100,
            raw_dir=tmp_path, reutilizar_cache=False,
        )
        assert [no["nameWithOwner"] for no in nos] == ["a/1", "a/2", "a/3", "a/4"]

    def test_cursor_avanca_entre_as_paginas(self, tmp_path):
        cliente = ClienteFalso(
            [_pagina(["a/1"], "cursor-1", True), _pagina(["a/2"], "cursor-2", True)]
        )
        collect_repos.coletar(
            cliente, limite=2, tamanho_pagina=1, min_estrelas=100,
            raw_dir=tmp_path, reutilizar_cache=False,
        )
        assert cliente.chamadas[0]["cursor"] is None
        assert cliente.chamadas[1]["cursor"] == "cursor-1"

    def test_para_quando_a_busca_acaba_antes_do_limite(self, tmp_path):
        cliente = ClienteFalso([_pagina(["a/1"], None, False)])
        nos = collect_repos.coletar(
            cliente, limite=50, tamanho_pagina=25, min_estrelas=100,
            raw_dir=tmp_path, reutilizar_cache=False,
        )
        assert len(nos) == 1
        assert cliente.request_count == 1

    def test_nunca_devolve_mais_que_o_limite(self, tmp_path):
        cliente = ClienteFalso([_pagina(["a/1", "a/2", "a/3"], "c", True)])
        nos = collect_repos.coletar(
            cliente, limite=2, tamanho_pagina=3, min_estrelas=100,
            raw_dir=tmp_path, reutilizar_cache=False,
        )
        assert len(nos) == 2

    def test_paginas_cruas_sao_gravadas_para_checkpoint(self, tmp_path):
        cliente = ClienteFalso([_pagina(["a/1"], None, False)])
        collect_repos.coletar(
            cliente, limite=1, tamanho_pagina=1, min_estrelas=100,
            raw_dir=tmp_path, reutilizar_cache=False,
        )
        assert (tmp_path / "pagina_001.json").is_file()

    def test_cache_evita_nova_requisicao(self, tmp_path):
        primeiro = ClienteFalso([_pagina(["a/1"], None, False)])
        collect_repos.coletar(
            primeiro, limite=1, tamanho_pagina=1, min_estrelas=100,
            raw_dir=tmp_path, reutilizar_cache=False,
        )
        segundo = ClienteFalso([])
        nos = collect_repos.coletar(
            segundo, limite=1, tamanho_pagina=1, min_estrelas=100,
            raw_dir=tmp_path, reutilizar_cache=True,
        )
        assert segundo.request_count == 0
        assert nos[0]["nameWithOwner"] == "a/1"


class TestCsv:
    def test_ida_e_volta_preserva_as_colunas(self, tmp_path):
        destino = tmp_path / "saida.csv"
        linhas = [{coluna: "" for coluna in COLUNAS_CSV} | {"nome_completo": "org/repo"}]
        assert escrever_csv(linhas, destino) == 1
        lidas = ler_csv(destino)
        assert list(lidas[0].keys()) == COLUNAS_CSV
        assert lidas[0]["nome_completo"] == "org/repo"

    def test_none_vira_celula_vazia(self, tmp_path):
        destino = tmp_path / "saida.csv"
        escrever_csv([{coluna: None for coluna in COLUNAS_CSV}], destino)
        assert ler_csv(destino)[0]["estrelas"] == ""

    def test_booleano_sai_minusculo(self, tmp_path):
        destino = tmp_path / "saida.csv"
        escrever_csv([{"arquivado": True, "nome_completo": "a/b"}], destino)
        assert ler_csv(destino)[0]["arquivado"] == "true"

    def test_sem_linha_em_branco_extra_no_windows(self, tmp_path):
        destino = tmp_path / "saida.csv"
        escrever_csv([{"nome_completo": "a/b"}, {"nome_completo": "c/d"}], destino)
        texto = destino.read_text(encoding="utf-8")
        assert "\r\r\n" not in texto
        assert len([l for l in texto.splitlines() if l.strip()]) == 3  # cabeçalho + 2
