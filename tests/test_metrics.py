"""Testes da derivação das métricas (Partes A e B)."""

from __future__ import annotations

from datetime import datetime, timezone

import pytest
from lab01.metrics import (
    COLUNAS_CSV,
    ErroDeParsing,
    extrair_metricas,
    extrair_todas,
    metricas_parte_a,
    metricas_parte_b,
    metricas_parte_c,
    parse_iso,
)


class TestParseIso:
    def test_converte_sufixo_z_para_utc(self):
        data = parse_iso("2014-12-24T17:49:19Z")
        assert data == datetime(2014, 12, 24, 17, 49, 19, tzinfo=timezone.utc)

    @pytest.mark.parametrize("valor", [None, "", 123, []])
    def test_valores_nao_textuais_viram_none(self, valor):
        assert parse_iso(valor) is None

    def test_texto_invalido_levanta_erro(self):
        with pytest.raises(ErroDeParsing):
            parse_iso("24/12/2014")


class TestParteA:
    """RQ01 (idade) e RQ02 (pull requests aceitas)."""

    def test_idade_em_anos(self, no_repositorio, referencia):
        resultado = metricas_parte_a(no_repositorio, referencia)
        # De 2014-12-24 a 2026-08-13 são ~11,64 anos.
        assert resultado["idade_anos"] == pytest.approx(11.64, abs=0.02)

    def test_pull_requests_aceitas_vem_do_total_count(self, no_repositorio, referencia):
        assert metricas_parte_a(no_repositorio, referencia)["pull_requests_aceitas"] == 24_500

    def test_campo_ausente_vira_none_e_nao_zero(self, referencia):
        # A distinção importa: 0 PRs aceitas é um dado; ausência não é.
        resultado = metricas_parte_a({}, referencia)
        assert resultado["idade_anos"] is None
        assert resultado["pull_requests_aceitas"] is None

    def test_repositorio_criado_hoje_tem_idade_praticamente_zero(self, referencia):
        no = {"createdAt": referencia.isoformat().replace("+00:00", "Z")}
        assert metricas_parte_a(no, referencia)["idade_anos"] == pytest.approx(0.0, abs=1e-6)


class TestParteB:
    """RQ03 (releases) e RQ04 (tempo até a última atualização)."""

    def test_total_de_releases(self, no_repositorio, referencia):
        assert metricas_parte_b(no_repositorio, referencia)["total_releases"] == 0

    def test_dias_desde_o_ultimo_push(self, no_repositorio, referencia):
        resultado = metricas_parte_b(no_repositorio, referencia)
        # 2026-08-11T09:15Z -> 2026-08-13T12:00Z = 2 dias e 2h45.
        assert resultado["dias_desde_ultimo_push"] == pytest.approx(2.1146, abs=0.001)

    def test_rq04_usa_pushed_at_e_nao_updated_at(self, referencia):
        """Um repositório morto com metadado recente não pode parecer ativo."""
        no = {
            "pushedAt": "2020-01-01T00:00:00Z",
            "updatedAt": "2026-08-13T00:00:00Z",
            "releases": {"totalCount": 3},
        }
        resultado = metricas_parte_b(no, referencia)
        assert resultado["dias_desde_ultimo_push"] > 2400
        assert resultado["data_ultima_atualizacao_metadados"] == "2026-08-13T00:00:00Z"

    def test_campos_ausentes_viram_none(self, referencia):
        resultado = metricas_parte_b({}, referencia)
        assert resultado["total_releases"] is None
        assert resultado["dias_desde_ultimo_push"] is None


class TestParteC:
    """RQ05 e RQ06 — responsabilidade do Henrique.

    Estes testes travam o *contrato* da função. Eles passam com a versão
    stub e continuam passando depois da implementação; os testes de valor
    ficam em tests/test_parte_c.py, que o Henrique escreve junto do código.
    """

    def test_devolve_as_quatro_chaves_esperadas(self, no_repositorio, referencia):
        resultado = metricas_parte_c(no_repositorio, referencia)
        assert set(resultado) == {
            "linguagem_primaria",
            "total_issues",
            "issues_fechadas",
            "razao_issues_fechadas",
        }


class TestExtracaoCompleta:
    def test_linha_tem_exatamente_as_colunas_do_schema(self, no_repositorio, referencia):
        linha = extrair_metricas(no_repositorio, referencia)
        assert list(linha.keys()) == COLUNAS_CSV

    def test_identificacao_preservada(self, no_repositorio, referencia):
        linha = extrair_metricas(no_repositorio, referencia)
        assert linha["nome_completo"] == "freeCodeCamp/freeCodeCamp"
        assert linha["estrelas"] == 405_000
        assert linha["arquivado"] is False

    def test_data_de_coleta_registrada_para_reprodutibilidade(self, no_repositorio, referencia):
        linha = extrair_metricas(no_repositorio, referencia)
        assert linha["data_coleta"] == referencia.isoformat()

    def test_nos_nulos_da_paginacao_sao_descartados(self, no_repositorio, referencia):
        # O `search` devolve null quando um repositório some durante a coleta.
        linhas = extrair_todas([no_repositorio, None, {}, no_repositorio], referencia)
        assert len(linhas) == 2

    def test_reprocessar_o_mesmo_no_produz_o_mesmo_resultado(self, no_repositorio, referencia):
        """Pureza: a função não pode consultar o relógio por conta própria."""
        assert extrair_metricas(no_repositorio, referencia) == extrair_metricas(
            no_repositorio, referencia
        )
