"""Validação de qualidade do dataset coletado.  [BÔNUS]

Não foi pedida por nenhuma sprint. Existe porque o enunciado cobra, na S02,
"validar a consistência dos dados nos 1000 repositórios (distribuição,
outliers, valores ausentes)" e prevê desconto por dados inconsistentes —
fazer isso no olho, em 1000 linhas e 16 colunas, não escala.

As regras são puras (recebem as linhas, devolvem achados), então rodam tanto
no CLI quanto no CI quanto nos testes.

Severidades:
    ERRO   — o dataset está quebrado; o processo termina com código 1.
    AVISO  — provavelmente legítimo, mas precisa de uma frase no relatório.
    INFO   — estatística descritiva, sempre exibida.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Callable

from .metrics import COLUNAS_CSV, parse_iso

ERRO = "ERRO"
AVISO = "AVISO"
INFO = "INFO"

# Colunas que a Parte C (Henrique) ainda vai preencher. Enquanto estiverem
# nesta lista, ficarem vazias gera AVISO em vez de ERRO — a ausência é
# conhecida e rastreada, não uma falha silenciosa.
COLUNAS_PENDENTES_PARTE_C = (
    "linguagem_primaria",
    "total_issues",
    "issues_fechadas",
    "razao_issues_fechadas",
)

# Colunas que jamais podem faltar: sem elas o dataset não serve para nada.
COLUNAS_OBRIGATORIAS = ("nome_completo", "url", "estrelas", "data_criacao")


@dataclass(frozen=True)
class Achado:
    severidade: str
    regra: str
    mensagem: str

    def __str__(self) -> str:
        marca = {ERRO: "[ERRO] ", AVISO: "[AVISO]", INFO: "[INFO] "}[self.severidade]
        return f"{marca} {self.regra}: {self.mensagem}"


# --------------------------------------------------------------------------
# Helpers de coerção — o CSV lido de volta traz tudo como string.
# --------------------------------------------------------------------------
def _num(valor: Any) -> float | None:
    if valor is None or valor == "":
        return None
    try:
        return float(valor)
    except (TypeError, ValueError):
        return None


def _vazio(valor: Any) -> bool:
    return valor is None or (isinstance(valor, str) and not valor.strip())


def _mediana(valores: list[float]) -> float | None:
    if not valores:
        return None
    ordenados = sorted(valores)
    meio = len(ordenados) // 2
    if len(ordenados) % 2:
        return ordenados[meio]
    return (ordenados[meio - 1] + ordenados[meio]) / 2


# --------------------------------------------------------------------------
# Regras
# --------------------------------------------------------------------------
def regra_schema(linhas: list[dict[str, Any]]) -> list[Achado]:
    """Toda linha tem exatamente as colunas declaradas em COLUNAS_CSV."""
    if not linhas:
        return [Achado(ERRO, "schema", "o dataset está vazio")]

    esperadas = set(COLUNAS_CSV)
    achados = []
    faltando = esperadas - set(linhas[0].keys())
    sobrando = set(linhas[0].keys()) - esperadas
    if faltando:
        achados.append(Achado(ERRO, "schema", f"colunas ausentes: {sorted(faltando)}"))
    if sobrando:
        achados.append(Achado(AVISO, "schema", f"colunas inesperadas: {sorted(sobrando)}"))
    return achados


def regra_contagem(linhas: list[dict[str, Any]], esperado: int | None = None) -> list[Achado]:
    """A quantidade de repositórios bate com o alvo da sprint."""
    total = len(linhas)
    if esperado is None:
        return [Achado(INFO, "contagem", f"{total} repositórios no dataset")]
    if total != esperado:
        severidade = ERRO if total < esperado * 0.95 else AVISO
        return [
            Achado(
                severidade,
                "contagem",
                f"esperados {esperado} repositórios, encontrados {total}",
            )
        ]
    return [Achado(INFO, "contagem", f"{total} repositórios, como esperado")]


def regra_duplicatas(linhas: list[dict[str, Any]]) -> list[Achado]:
    """Nenhum repositório aparece duas vezes.

    Esta é a regra que pega o bug clássico de paginação: cursor não avançado
    faz a mesma página voltar N vezes sem nenhum erro de HTTP.
    """
    vistos: dict[str, int] = {}
    for linha in linhas:
        nome = str(linha.get("nome_completo") or "")
        vistos[nome] = vistos.get(nome, 0) + 1
    duplicados = {nome: n for nome, n in vistos.items() if n > 1 and nome}
    if duplicados:
        amostra = list(duplicados.items())[:5]
        return [
            Achado(
                ERRO,
                "duplicatas",
                f"{len(duplicados)} repositórios repetidos (ex.: {amostra}) "
                "— provável falha na paginação",
            )
        ]
    return [Achado(INFO, "duplicatas", "nenhum repositório repetido")]


def regra_valores_ausentes(linhas: list[dict[str, Any]]) -> list[Achado]:
    """Reporta o percentual de células vazias por coluna."""
    total = len(linhas)
    achados = []
    for coluna in COLUNAS_CSV:
        ausentes = sum(1 for linha in linhas if _vazio(linha.get(coluna)))
        if ausentes == 0:
            continue
        percentual = 100.0 * ausentes / total

        if coluna in COLUNAS_OBRIGATORIAS:
            severidade = ERRO
            nota = "coluna obrigatória"
        elif coluna in COLUNAS_PENDENTES_PARTE_C:
            severidade = AVISO
            nota = "Parte C pendente (Henrique) — ver docs/TAREFA-HENRIQUE.md"
        else:
            severidade = AVISO
            nota = "ausência legítima possível (ex.: repositório sem linguagem definida)"

        achados.append(
            Achado(
                severidade,
                "ausentes",
                f"{coluna}: {ausentes}/{total} vazios ({percentual:.1f}%) — {nota}",
            )
        )
    if not achados:
        achados.append(Achado(INFO, "ausentes", "nenhuma célula vazia"))
    return achados


def regra_dominios(linhas: list[dict[str, Any]], referencia: datetime) -> list[Achado]:
    """Cada métrica cai dentro do intervalo em que faz sentido."""
    achados: list[Achado] = []

    def checar(coluna: str, teste: Callable[[float], bool], descricao: str) -> None:
        ruins = [
            str(linha.get("nome_completo"))
            for linha in linhas
            if (valor := _num(linha.get(coluna))) is not None and not teste(valor)
        ]
        if ruins:
            achados.append(
                Achado(
                    ERRO,
                    "domínio",
                    f"{coluna}: {len(ruins)} valores fora do esperado ({descricao}); "
                    f"ex.: {ruins[:3]}",
                )
            )

    checar("estrelas", lambda v: v >= 0, "não negativo")
    checar("idade_anos", lambda v: 0 <= v <= 60, "entre 0 e 60 anos")
    checar("pull_requests_aceitas", lambda v: v >= 0, "não negativo")
    checar("total_releases", lambda v: v >= 0, "não negativo")
    checar("dias_desde_ultimo_push", lambda v: v >= 0, "não negativo (data não pode ser futura)")
    checar("razao_issues_fechadas", lambda v: 0.0 <= v <= 1.0, "entre 0 e 1")

    # Coerência entre colunas da RQ06: fechadas nunca excede o total.
    incoerentes = [
        str(linha.get("nome_completo"))
        for linha in linhas
        if (fechadas := _num(linha.get("issues_fechadas"))) is not None
        and (total := _num(linha.get("total_issues"))) is not None
        and fechadas > total
    ]
    if incoerentes:
        achados.append(
            Achado(
                ERRO,
                "domínio",
                f"issues_fechadas > total_issues em {len(incoerentes)} repositórios: "
                f"{incoerentes[:3]}",
            )
        )

    # Datas no futuro indicam relógio ou parsing errado.
    futuras = [
        str(linha.get("nome_completo"))
        for linha in linhas
        for coluna in ("data_criacao", "data_ultimo_push")
        if (data := parse_iso(linha.get(coluna))) is not None and data > referencia
    ]
    if futuras:
        achados.append(
            Achado(ERRO, "domínio", f"datas no futuro em: {sorted(set(futuras))[:3]}")
        )

    if not achados:
        achados.append(Achado(INFO, "domínio", "todas as métricas dentro do intervalo esperado"))
    return achados


def regra_ordenacao(linhas: list[dict[str, Any]]) -> list[Achado]:
    """As estrelas devem ser decrescentes — a busca foi feita com sort:stars-desc.

    Uma quebra aqui significa que as páginas foram concatenadas fora de ordem,
    o que invalidaria a premissa de "os N repositórios mais populares".
    """
    estrelas = [_num(linha.get("estrelas")) for linha in linhas]
    quebras = sum(
        1
        for anterior, atual in zip(estrelas, estrelas[1:])
        if anterior is not None and atual is not None and atual > anterior
    )
    if quebras:
        return [
            Achado(
                AVISO,
                "ordenação",
                f"{quebras} quebras na ordem decrescente de estrelas — verifique a "
                "concatenação das páginas (pequenas quebras podem vir de repositórios "
                "que ganharam estrelas durante a coleta)",
            )
        ]
    return [Achado(INFO, "ordenação", "estrelas em ordem decrescente")]


def regra_censura(linhas: list[dict[str, Any]]) -> list[Achado]:
    """Detecta saturação de `total_releases` no teto de 1000 da API.

    A API do GitHub reporta no máximo 1000 em `releases.totalCount`. Um
    repositório com 1500 releases aparece como 1000, exatamente igual a um
    com 1000 de verdade. Sem sinalizar isso, a mediana e sobretudo o máximo
    da RQ03 seriam apresentados como se fossem o valor real.
    """
    from .config import LIMITE_CENSURA_RELEASES as TETO

    censurados = [
        str(linha.get("nome_completo"))
        for linha in linhas
        if (valor := _num(linha.get("total_releases"))) is not None and valor >= TETO
    ]
    if not censurados:
        return [Achado(INFO, "censura", f"nenhum repositório no teto de {TETO} releases")]

    percentual = 100.0 * len(censurados) / len(linhas)
    return [
        Achado(
            AVISO,
            "censura",
            f"total_releases: {len(censurados)} repositórios ({percentual:.1f}%) saturados "
            f"no teto de {TETO} da API (ex.: {censurados[:3]}) — o valor real é >= {TETO}. "
            "Declare como censura à direita na metodologia da RQ03.",
        )
    ]


def regra_distribuicao(linhas: list[dict[str, Any]]) -> list[Achado]:
    """Medianas por RQ — são os números que vão direto para o relatório."""
    resumo = [
        ("RQ01 idade (anos)", "idade_anos"),
        ("RQ02 PRs aceitas", "pull_requests_aceitas"),
        ("RQ03 releases", "total_releases"),
        ("RQ04 dias desde o último push", "dias_desde_ultimo_push"),
        ("RQ06 razão de issues fechadas", "razao_issues_fechadas"),
    ]
    achados = []
    for rotulo, coluna in resumo:
        valores = [v for linha in linhas if (v := _num(linha.get(coluna))) is not None]
        mediana = _mediana(valores)
        if mediana is None:
            achados.append(Achado(AVISO, "distribuição", f"{rotulo}: sem dados"))
        else:
            achados.append(
                Achado(
                    INFO,
                    "distribuição",
                    f"{rotulo}: mediana={mediana:,.2f} "
                    f"(min={min(valores):,.2f}, max={max(valores):,.2f}, n={len(valores)})",
                )
            )
    return achados


# --------------------------------------------------------------------------
# Orquestração
# --------------------------------------------------------------------------
def validar(
    linhas: list[dict[str, Any]],
    *,
    esperado: int | None = None,
    referencia: datetime | None = None,
) -> list[Achado]:
    """Roda todas as regras e devolve os achados em ordem de severidade."""
    referencia = referencia or datetime.now(timezone.utc)

    achados = regra_schema(linhas)
    if any(a.severidade == ERRO and a.regra == "schema" for a in achados):
        # Sem schema válido as demais regras só produziriam ruído.
        return achados

    achados += regra_contagem(linhas, esperado)
    achados += regra_duplicatas(linhas)
    achados += regra_valores_ausentes(linhas)
    achados += regra_dominios(linhas, referencia)
    achados += regra_censura(linhas)
    achados += regra_ordenacao(linhas)
    achados += regra_distribuicao(linhas)

    ordem = {ERRO: 0, AVISO: 1, INFO: 2}
    return sorted(achados, key=lambda a: ordem[a.severidade])


def tem_erros(achados: list[Achado]) -> bool:
    return any(achado.severidade == ERRO for achado in achados)


def imprimir_relatorio(achados: list[Achado]) -> None:
    contagem = {ERRO: 0, AVISO: 0, INFO: 0}
    print("\n=== Relatório de qualidade dos dados ===")
    for achado in achados:
        contagem[achado.severidade] += 1
        print(f"  {achado}")
    print(
        f"\n  Resumo: {contagem[ERRO]} erro(s), "
        f"{contagem[AVISO]} aviso(s), {contagem[INFO]} informativo(s)."
    )
