"""Testes da camada de validação de qualidade dos dados.  [BÔNUS]"""

from __future__ import annotations

from datetime import datetime, timezone

import pytest
from lab01.metrics import COLUNAS_CSV
from lab01.validation import (
    ERRO,
    regra_censura,
    regra_contagem,
    regra_dominios,
    regra_duplicatas,
    regra_ordenacao,
    regra_schema,
    regra_valores_ausentes,
    tem_erros,
    validar,
)

REFERENCIA = datetime(2026, 8, 13, 12, 0, 0, tzinfo=timezone.utc)


def linha_valida(**sobrescritas):
    base = {coluna: "" for coluna in COLUNAS_CSV}
    base.update(
        {
            "nome_completo": "org/repo",
            "url": "https://github.com/org/repo",
            "estrelas": "1000",
            "arquivado": "false",
            "data_criacao": "2015-01-01T00:00:00Z",
            "idade_anos": "11.6",
            "pull_requests_aceitas": "500",
            "total_releases": "12",
            "data_ultimo_push": "2026-08-01T00:00:00Z",
            "dias_desde_ultimo_push": "12.5",
            "linguagem_primaria": "Python",
            "total_issues": "200",
            "issues_fechadas": "180",
            "razao_issues_fechadas": "0.9",
            "data_coleta": REFERENCIA.isoformat(),
        }
    )
    base.update(sobrescritas)
    return base


def severidades(achados, regra):
    return [a.severidade for a in achados if a.regra == regra]


class TestSchema:
    def test_dataset_vazio_e_erro(self):
        assert tem_erros(regra_schema([]))

    def test_coluna_faltando_e_erro(self):
        incompleta = linha_valida()
        del incompleta["estrelas"]
        assert ERRO in severidades(regra_schema([incompleta]), "schema")

    def test_schema_correto_nao_gera_achado(self):
        assert regra_schema([linha_valida()]) == []


class TestContagem:
    def test_quantidade_exata_passa(self):
        achados = regra_contagem([linha_valida()] * 100, esperado=100)
        assert not tem_erros(achados)

    def test_deficit_pequeno_e_apenas_aviso(self):
        # 98 de 100: repositórios podem sumir durante a coleta.
        achados = regra_contagem([linha_valida()] * 98, esperado=100)
        assert not tem_erros(achados)

    def test_deficit_grande_e_erro(self):
        achados = regra_contagem([linha_valida()] * 40, esperado=100)
        assert tem_erros(achados)


class TestDuplicatas:
    def test_paginacao_travada_e_detectada(self):
        """Cursor não avançado devolve a mesma página — sem erro de HTTP."""
        linhas = [linha_valida(nome_completo="org/a")] * 3
        assert tem_erros(regra_duplicatas(linhas))

    def test_nomes_distintos_passam(self):
        linhas = [linha_valida(nome_completo=f"org/r{i}") for i in range(5)]
        assert not tem_erros(regra_duplicatas(linhas))


class TestDominios:
    @pytest.mark.parametrize(
        "campo,valor",
        [
            ("estrelas", "-5"),
            ("idade_anos", "-1"),
            ("idade_anos", "120"),
            ("total_releases", "-2"),
            ("dias_desde_ultimo_push", "-3"),
            ("razao_issues_fechadas", "1.4"),
            ("razao_issues_fechadas", "-0.1"),
        ],
    )
    def test_valores_impossiveis_sao_erro(self, campo, valor):
        achados = regra_dominios([linha_valida(**{campo: valor})], REFERENCIA)
        assert tem_erros(achados), f"{campo}={valor} deveria ser rejeitado"

    def test_issues_fechadas_nao_pode_exceder_o_total(self):
        linha = linha_valida(total_issues="10", issues_fechadas="50")
        assert tem_erros(regra_dominios([linha], REFERENCIA))

    def test_data_no_futuro_e_erro(self):
        linha = linha_valida(data_criacao="2030-01-01T00:00:00Z")
        assert tem_erros(regra_dominios([linha], REFERENCIA))

    def test_linha_saudavel_nao_gera_erro(self):
        assert not tem_erros(regra_dominios([linha_valida()], REFERENCIA))


class TestOrdenacao:
    def test_estrelas_decrescentes_passam(self):
        linhas = [linha_valida(estrelas=str(e)) for e in (900, 800, 700)]
        assert not tem_erros(regra_ordenacao(linhas))

    def test_ordem_quebrada_gera_aviso_e_nao_erro(self):
        # Repositórios ganham estrelas durante a coleta; isso não invalida o dado.
        linhas = [linha_valida(estrelas=str(e)) for e in (700, 900, 800)]
        achados = regra_ordenacao(linhas)
        assert not tem_erros(achados)
        assert "ordenação" in achados[0].regra


class TestCensura:
    """A API satura releases.totalCount em 1000; isso precisa aparecer."""

    def test_teto_de_1000_releases_gera_aviso(self):
        linhas = [linha_valida(nome_completo="vercel/next.js", total_releases="1000")]
        achados = regra_censura(linhas)
        assert not tem_erros(achados)
        assert "censura à direita" in achados[0].mensagem

    def test_valores_abaixo_do_teto_nao_alarmam(self):
        achados = regra_censura([linha_valida(total_releases="999")])
        assert "nenhum repositório no teto" in achados[0].mensagem


class TestValoresAusentes:
    def test_coluna_obrigatoria_vazia_e_erro(self):
        assert tem_erros(regra_valores_ausentes([linha_valida(nome_completo="")]))

    def test_parte_c_pendente_e_aviso_e_nao_erro(self):
        """O pipeline precisa rodar antes de o Henrique entregar a parte dele."""
        linha = linha_valida(
            linguagem_primaria="", total_issues="", issues_fechadas="", razao_issues_fechadas=""
        )
        achados = regra_valores_ausentes([linha])
        assert not tem_erros(achados)
        assert any("Parte C" in a.mensagem for a in achados)


class TestIntegracao:
    def test_dataset_saudavel_passa_inteiro(self):
        linhas = [
            linha_valida(nome_completo=f"org/r{i}", estrelas=str(1000 - i)) for i in range(100)
        ]
        achados = validar(linhas, esperado=100, referencia=REFERENCIA)
        assert not tem_erros(achados)

    def test_erros_aparecem_antes_dos_avisos(self):
        linhas = [linha_valida(estrelas="-1")]
        achados = validar(linhas, referencia=REFERENCIA)
        assert achados[0].severidade == ERRO
