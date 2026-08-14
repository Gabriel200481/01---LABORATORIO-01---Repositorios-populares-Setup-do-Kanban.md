"""Cria as Issues, o GitHub Projects (v2), as colunas e adiciona os cartões.

Atende a Parte 2 do enunciado (itens 1 a 4). Usa o mesmo cliente GraphQL
escrito para a Parte 1 — a diferença é que aqui usamos mutations, não queries.

Uso:
    # 1. confira o que seria feito, sem escrever nada:
    python scripts/setup_projeto.py --dry-run

    # 2. crie as Issues (precisa do escopo `repo`):
    python scripts/setup_projeto.py --somente-issues

    # 3. crie o Project e adicione os cartões (precisa do escopo `project`):
    #    gh auth refresh -s project,read:project
    python scripts/setup_projeto.py --somente-project

    # ou tudo de uma vez:
    python scripts/setup_projeto.py

O script é idempotente: Issues com título já existente não são recriadas, e um
Project com o mesmo título é reaproveitado.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from lab01 import config  # noqa: E402
from lab01.graphql_client import GitHubGraphQLClient, GraphQLError  # noqa: E402

DONO = "Gabriel200481"
REPOSITORIO = "01---LABORATORIO-01---Repositorios-populares-Setup-do-Kanban.md"
TITULO_PROJECT = "Lab01 — Repositórios populares"

# Colunas exigidas pelo enunciado (mínimo Backlog -> To Do -> Doing -> Review -> Done).
COLUNAS = ["Backlog", "To Do", "Doing", "Review", "Done"]

LIMITE_WIP_DOING = 3

# --------------------------------------------------------------------------
# As Issues da sprint. `parte` vira label; `responsavel` vira Assignee.
# --------------------------------------------------------------------------
ISSUES = [
    {
        "titulo": "Estrutura do projeto e cliente GraphQL próprio",
        "corpo": (
            "Montar o esqueleto do repositório e escrever o cliente HTTP que consome a "
            "API GraphQL do GitHub usando apenas a biblioteca padrão do Python.\n\n"
            "O enunciado proíbe bibliotecas de terceiros que consultem a API do GitHub, "
            "então nada de PyGithub/gql/requests no caminho da coleta.\n\n"
            "**Critérios de aceite**\n"
            "- [ ] Cliente com retry e backoff exponencial para 502/timeout\n"
            "- [ ] Leitura do rate limit a cada requisição\n"
            "- [ ] Token resolvido via env, `.env` ou `gh auth token`\n"
        ),
        "labels": ["infra", "Lab01S01"],
        "responsavel": "Gabriel",
    },
    {
        "titulo": "RQ01 — idade do repositório",
        "corpo": (
            "Coletar `createdAt` e derivar a idade em anos na data da coleta.\n\n"
            "**Critérios de aceite**\n"
            "- [ ] Campo na query GraphQL\n"
            "- [ ] Derivação em `metricas_parte_a()`\n"
            "- [ ] Testes cobrindo campo ausente e repositório recém-criado\n"
            "- [ ] Validação manual em 5–10 repositórios\n"
        ),
        "labels": ["RQ", "parte-A", "Lab01S01"],
        "responsavel": "Gabriel",
    },
    {
        "titulo": "RQ02 — total de pull requests aceitas",
        "corpo": (
            "Coletar o total de PRs efetivamente mescladas.\n\n"
            "Decisão metodológica: 'aceita' == `MERGED`. PRs `CLOSED` sem merge foram "
            "rejeitadas e não contam como contribuição aceita.\n\n"
            "**Critérios de aceite**\n"
            "- [ ] `pullRequests(states: MERGED)` na query\n"
            "- [ ] Ausência do campo vira `None`, nunca `0`\n"
            "- [ ] Testes\n"
        ),
        "labels": ["RQ", "parte-A", "Lab01S01"],
        "responsavel": "Gabriel",
    },
    {
        "titulo": "RQ03 — total de releases",
        "corpo": (
            "Coletar `releases.totalCount`.\n\n"
            "**Atenção:** a API satura esse contador em 1000. Repositórios com mais "
            "releases aparecem como exatamente 1000 — é censura à direita e precisa "
            "ser declarado na metodologia do relatório.\n\n"
            "**Critérios de aceite**\n"
            "- [ ] Campo na query\n"
            "- [ ] Derivação em `metricas_parte_b()`\n"
            "- [ ] Regra de validação que sinaliza os casos saturados\n"
            "- [ ] Testes\n"
        ),
        "labels": ["RQ", "parte-B", "Lab01S01"],
        "responsavel": "Gabriel",
    },
    {
        "titulo": "RQ04 — tempo até a última atualização",
        "corpo": (
            "Medir dias desde a última atualização.\n\n"
            "Decisão metodológica: usar `pushedAt`, não `updatedAt`. O `updatedAt` muda "
            "com eventos de metadado (estrela nova, edição de descrição), então um "
            "repositório parado há anos pareceria ativo.\n\n"
            "**Critérios de aceite**\n"
            "- [ ] `pushedAt` e `updatedAt` na query\n"
            "- [ ] Teste provando que a métrica não usa `updatedAt`\n"
        ),
        "labels": ["RQ", "parte-B", "Lab01S01"],
        "responsavel": "Gabriel",
    },
    {
        "titulo": "RQ05 — linguagem primária",
        "corpo": (
            "Coletar a linguagem primária de cada repositório.\n\n"
            "**Passo a passo completo em `docs/TAREFA-HENRIQUE.md`.**\n\n"
            "Cuidado: `primaryLanguage` vem `None` em repositórios sem linguagem "
            "detectada (listas curadas como `awesome` e `public-apis` estão entre os "
            "100 mais estrelados e caem nesse caso).\n\n"
            "**Critérios de aceite**\n"
            "- [ ] Campo em `CAMPOS_PARTE_C`\n"
            "- [ ] Derivação em `metricas_parte_c()`\n"
            "- [ ] Teste do caso `primaryLanguage: None`\n"
            "- [ ] Validação manual em 5–10 repositórios\n"
        ),
        "labels": ["RQ", "parte-C", "Lab01S01"],
        "responsavel": "Henrique",
    },
    {
        "titulo": "RQ06 — razão entre issues fechadas e total de issues",
        "corpo": (
            "Coletar total de issues e issues fechadas, e calcular a razão.\n\n"
            "**Passo a passo completo em `docs/TAREFA-HENRIQUE.md`.**\n\n"
            "Dois pontos que quebram:\n"
            "1. Pedir `issues` duas vezes no mesmo nó exige **alias** em GraphQL.\n"
            "2. `total_issues == 0` torna a razão **indefinida** — devolva `None`, "
            "não `0.0` nem `1.0`.\n\n"
            "**Critérios de aceite**\n"
            "- [ ] Aliases na query\n"
            "- [ ] Divisão por zero tratada\n"
            "- [ ] Testes dos dois casos de borda\n"
        ),
        "labels": ["RQ", "parte-C", "Lab01S01"],
        "responsavel": "Henrique",
    },
    {
        "titulo": "Requisição automática e exportação para CSV",
        "corpo": (
            "CLI de coleta com paginação, checkpoint das páginas cruas e escrita do CSV.\n\n"
            "**Critérios de aceite**\n"
            "- [ ] `--limit` configurável (100 na S01, 1000 na S02)\n"
            "- [ ] Páginas cruas gravadas em `data/raw/` para retomada\n"
            "- [ ] CSV com schema fixo em `data/processed/`\n"
            "- [ ] Testes de paginação sem tocar na rede\n"
        ),
        "labels": ["infra", "Lab01S01"],
        "responsavel": "Gabriel",
    },
    {
        "titulo": "Setup do GitHub Projects (v2) com colunas e limite de WIP",
        "corpo": (
            "Criar o Project v2, as colunas e definir a política de WIP.\n\n"
            "**Critérios de aceite**\n"
            "- [ ] Colunas `Backlog → To Do → Doing → Review → Done`\n"
            "- [ ] Todos os cartões são Issues de verdade, com Assignee\n"
            f"- [ ] Limite de WIP em Doing definido e justificado (=" f"{LIMITE_WIP_DOING})\n"
            "- [ ] Justificativa documentada em `docs/processo.md`\n"
        ),
        "labels": ["processo", "Lab01S01"],
        "responsavel": "Gabriel",
    },
    {
        "titulo": "Relatório v0 — hipóteses informais e metodologia",
        "corpo": (
            "Primeira versão do relatório: hipóteses registradas **antes** de olhar os "
            "resultados, metodologia de coleta, decisões e limitações conhecidas.\n\n"
            "**Critérios de aceite**\n"
            "- [ ] Uma hipótese por RQ, escrita antes dos resultados\n"
            "- [ ] Decisões metodológicas justificadas\n"
            "- [ ] Fonte de 'linguagens mais populares' definida e referenciada\n"
        ),
        "labels": ["relatorio", "Lab01S01"],
        "responsavel": "Gabriel",
    },
    {
        "titulo": "[BÔNUS] Validação automática de qualidade dos dados",
        "corpo": (
            "Camada de validação do dataset: schema, duplicatas, valores ausentes, "
            "domínios, censura e distribuição — rodando no CLI e no CI.\n\n"
            "Não foi pedida por nenhuma sprint. Existe porque a S02 cobra validação de "
            "consistência em 1000 repositórios, e o enunciado prevê desconto por dados "
            "inconsistentes.\n\n"
            "**Critérios de aceite**\n"
            "- [ ] Regras separadas por severidade (ERRO/AVISO/INFO)\n"
            "- [ ] Detecção de paginação travada via duplicatas\n"
            "- [ ] Detecção da censura em 1000 releases\n"
            "- [ ] Suíte de testes cobrindo as regras\n"
        ),
        "labels": ["bonus", "Lab01S01"],
        "responsavel": "Gabriel",
    },
    {
        "titulo": "[BÔNUS] Snapshot automático do board via GitHub Actions",
        "corpo": (
            "Workflow semanal que exporta os itens do Project para CSV e commita.\n\n"
            "Não foi pedido por nenhuma sprint. O enunciado exige o snapshot manual ao "
            "fim de cada sprint e diz que a série acumulada é a base dos Labs 04 e 05. "
            "Como o Projects v2 não guarda histórico consultável, uma semana esquecida "
            "vira um buraco permanente — daí a automação.\n\n"
            "**Critérios de aceite**\n"
            "- [ ] `src/snapshot_project.py` com paginação dos itens\n"
            "- [ ] Workflow agendado semanalmente\n"
            "- [ ] Aviso automático quando Doing estoura o limite de WIP\n"
            "- [ ] Secret `PROJECT_TOKEN` documentado\n"
        ),
        "labels": ["bonus", "Lab01S01"],
        "responsavel": "Gabriel",
    },
]

LABELS = {
    "RQ": ("0E8A16", "Questão de pesquisa"),
    "infra": ("1D76DB", "Infraestrutura de coleta"),
    "processo": ("5319E7", "Kanban e processo"),
    "relatorio": ("D93F0B", "Documentação e relatório"),
    "bonus": ("FBCA04", "Escopo adicional, não exigido pelo enunciado"),
    "parte-A": ("C2E0C6", "RQ01 + RQ02"),
    "parte-B": ("C2E0C6", "RQ03 + RQ04"),
    "parte-C": ("C2E0C6", "RQ05 + RQ06"),
    "Lab01S01": ("BFD4F2", "Sprint 1"),
    "Lab01S02": ("BFD4F2", "Sprint 2"),
}

# --------------------------------------------------------------------------
# Mutations
# --------------------------------------------------------------------------
Q_REPO = """
query($dono: String!, $nome: String!) {
  repository(owner: $dono, name: $nome) {
    id
    issues(first: 100, states: [OPEN, CLOSED]) {
      nodes { id number title }
    }
    labels(first: 100) { nodes { id name } }
  }
  user(login: $dono) { id }
}
"""

M_CRIAR_LABEL = """
mutation($repoId: ID!, $nome: String!, $cor: String!, $descricao: String!) {
  createLabel(input: {repositoryId: $repoId, name: $nome, color: $cor, description: $descricao}) {
    label { id name }
  }
}
"""

M_CRIAR_ISSUE = """
mutation($repoId: ID!, $titulo: String!, $corpo: String!, $labelIds: [ID!], $assigneeIds: [ID!]) {
  createIssue(input: {
    repositoryId: $repoId, title: $titulo, body: $corpo,
    labelIds: $labelIds, assigneeIds: $assigneeIds
  }) {
    issue { id number title url }
  }
}
"""

Q_PROJECTS = """
query($login: String!) {
  user(login: $login) {
    projectsV2(first: 20) { nodes { id number title url } }
  }
}
"""

M_CRIAR_PROJECT = """
mutation($ownerId: ID!, $titulo: String!) {
  createProjectV2(input: {ownerId: $ownerId, title: $titulo}) {
    projectV2 { id number title url }
  }
}
"""

Q_CAMPOS_PROJECT = """
query($projectId: ID!) {
  node(id: $projectId) {
    ... on ProjectV2 {
      fields(first: 20) {
        nodes {
          ... on ProjectV2SingleSelectField {
            id
            name
            options { id name }
          }
        }
      }
    }
  }
}
"""

M_ATUALIZAR_COLUNAS = """
mutation($fieldId: ID!, $opcoes: [ProjectV2SingleSelectFieldOptionInput!]!) {
  updateProjectV2Field(input: {fieldId: $fieldId, singleSelectOptions: $opcoes}) {
    projectV2Field {
      ... on ProjectV2SingleSelectField { id name options { id name } }
    }
  }
}
"""

M_ADICIONAR_ITEM = """
mutation($projectId: ID!, $contentId: ID!) {
  addProjectV2ItemById(input: {projectId: $projectId, contentId: $contentId}) {
    item { id }
  }
}
"""


# --------------------------------------------------------------------------
def criar_labels(cliente, repo_id, existentes, *, dry_run):
    """Cria as labels que ainda não existem; devolve {nome: id}."""
    mapa = {no["name"]: no["id"] for no in existentes}
    for nome, (cor, descricao) in LABELS.items():
        if nome in mapa:
            continue
        if dry_run:
            print(f"    [dry-run] criaria label '{nome}'")
            continue
        try:
            dados = cliente.execute(
                M_CRIAR_LABEL,
                {"repoId": repo_id, "nome": nome, "cor": cor, "descricao": descricao},
            )
            mapa[nome] = dados["createLabel"]["label"]["id"]
            print(f"    label criada: {nome}")
        except GraphQLError as exc:
            print(f"    [aviso] não criou a label '{nome}': {exc}")
    return mapa


def criar_issues(cliente, repo_id, existentes, labels, assignee_id, *, dry_run):
    """Cria as Issues que ainda não existem (idempotente pelo título)."""
    titulos = {no["title"] for no in existentes}
    criadas = []

    for spec in ISSUES:
        if spec["titulo"] in titulos:
            print(f"    já existe: {spec['titulo']}")
            continue
        if dry_run:
            print(f"    [dry-run] criaria Issue: {spec['titulo']}  ({spec['responsavel']})")
            continue

        label_ids = [labels[n] for n in spec["labels"] if n in labels]
        # Só o Gabriel pode ser atribuído por este script: o login do Henrique
        # ainda não é conhecido. As Issues da parte-C saem sem Assignee de
        # propósito, para serem atribuídas a ele no board.
        assignees = [assignee_id] if spec["responsavel"] == "Gabriel" and assignee_id else []

        dados = cliente.execute(
            M_CRIAR_ISSUE,
            {
                "repoId": repo_id,
                "titulo": spec["titulo"],
                "corpo": spec["corpo"],
                "labelIds": label_ids,
                "assigneeIds": assignees,
            },
        )
        issue = dados["createIssue"]["issue"]
        criadas.append(issue)
        marca = "" if assignees else "  <-- ATRIBUIR AO HENRIQUE"
        print(f"    #{issue['number']:>2} {issue['title']}{marca}")

    return criadas


def configurar_project(cliente, owner_id, *, dry_run):
    """Cria (ou reaproveita) o Project e ajusta as colunas do campo Status."""
    dados = cliente.execute(Q_PROJECTS, {"login": DONO})
    existentes = (dados.get("user") or {}).get("projectsV2", {}).get("nodes") or []
    projeto = next((p for p in existentes if p["title"] == TITULO_PROJECT), None)

    if projeto:
        print(f"    Project já existe: {projeto['url']}")
    elif dry_run:
        print(f"    [dry-run] criaria o Project '{TITULO_PROJECT}'")
        return None
    else:
        dados = cliente.execute(M_CRIAR_PROJECT, {"ownerId": owner_id, "titulo": TITULO_PROJECT})
        projeto = dados["createProjectV2"]["projectV2"]
        print(f"    Project criado: {projeto['url']}")

    if dry_run:
        return projeto

    # O Project nasce com Status = Todo/In Progress/Done. Trocamos pelas cinco
    # colunas exigidas pelo enunciado.
    campos = cliente.execute(Q_CAMPOS_PROJECT, {"projectId": projeto["id"]})
    status = next(
        (
            c
            for c in ((campos.get("node") or {}).get("fields") or {}).get("nodes") or []
            if c and c.get("name") == "Status"
        ),
        None,
    )
    if not status:
        print("    [aviso] campo Status não encontrado — ajuste as colunas na interface.")
        return projeto

    atuais = [o["name"] for o in status.get("options") or []]
    if atuais == COLUNAS:
        print("    colunas já configuradas.")
        return projeto

    opcoes = [
        {
            "name": nome,
            "color": "GRAY",
            "description": f"WIP maximo {LIMITE_WIP_DOING}" if nome == "Doing" else "",
        }
        for nome in COLUNAS
    ]
    try:
        cliente.execute(M_ATUALIZAR_COLUNAS, {"fieldId": status["id"], "opcoes": opcoes})
        print(f"    colunas configuradas: {' -> '.join(COLUNAS)}")
    except GraphQLError as exc:
        print(f"    [aviso] não ajustou as colunas: {exc}")
        print("    Configure na interface: Settings > Status > edite as opções.")

    return projeto


def adicionar_ao_project(cliente, project_id, issues, *, dry_run):
    for issue in issues:
        if dry_run:
            print(f"    [dry-run] adicionaria #{issue['number']} ao Project")
            continue
        try:
            cliente.execute(M_ADICIONAR_ITEM, {"projectId": project_id, "contentId": issue["id"]})
            print(f"    #{issue['number']} adicionada ao board")
        except GraphQLError as exc:
            print(f"    [aviso] não adicionou #{issue['number']}: {exc}")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Configura Issues e GitHub Projects v2 do Lab01.")
    parser.add_argument("--dry-run", action="store_true", help="mostra o que faria, sem escrever")
    parser.add_argument("--somente-issues", action="store_true", help="só labels e Issues")
    parser.add_argument("--somente-project", action="store_true", help="só o Project e os cartões")
    args = parser.parse_args(argv)

    fazer_issues = not args.somente_project
    fazer_project = not args.somente_issues

    try:
        cliente = GitHubGraphQLClient()
    except config.TokenNotFoundError as exc:
        print(f"[ERRO] {exc}", file=sys.stderr)
        return 2

    print("=== Setup do Lab01 ===")
    if args.dry_run:
        print("    MODO DRY-RUN — nada será escrito.\n")

    try:
        dados = cliente.execute(Q_REPO, {"dono": DONO, "nome": REPOSITORIO})
    except GraphQLError as exc:
        print(f"[ERRO] não consegui ler o repositório: {exc}", file=sys.stderr)
        return 1

    repositorio = dados.get("repository")
    if not repositorio:
        print(f"[ERRO] repositório {DONO}/{REPOSITORIO} não encontrado.", file=sys.stderr)
        return 1

    repo_id = repositorio["id"]
    owner_id = (dados.get("user") or {}).get("id")
    issues_existentes = (repositorio.get("issues") or {}).get("nodes") or []
    labels_existentes = (repositorio.get("labels") or {}).get("nodes") or []

    criadas = []
    if fazer_issues:
        print("\n[1/3] Labels")
        labels = criar_labels(cliente, repo_id, labels_existentes, dry_run=args.dry_run)
        print("\n[2/3] Issues")
        criadas = criar_issues(
            cliente, repo_id, issues_existentes, labels, owner_id, dry_run=args.dry_run
        )

    if fazer_project:
        print("\n[3/3] GitHub Projects (v2)")
        try:
            projeto = configurar_project(cliente, owner_id, dry_run=args.dry_run)
        except GraphQLError as exc:
            print(f"    [ERRO] {exc}")
            print(
                "\n    Se a mensagem fala em escopo/permissão, rode:\n"
                "        gh auth refresh -s project,read:project\n"
                "    e execute de novo com --somente-project."
            )
            return 1

        if projeto and not args.dry_run:
            # Sem --somente-issues, `criadas` vem vazia: reaproveita as Issues
            # que já existem no repositório. `addProjectV2ItemById` é
            # idempotente — reenviar um item já presente devolve o mesmo id.
            todas = criadas or issues_existentes
            adicionar_ao_project(
                cliente, projeto["id"], [i for i in todas if i.get("id")], dry_run=args.dry_run
            )
            print(f"\n    Board: {projeto['url']}")

    print("\nPróximos passos manuais (a interface é mais rápida que a API aqui):")
    print("  1. Atribuir as Issues da parte-C ao Henrique (campo Assignee).")
    print(f"  2. Conferir o limite de WIP = {LIMITE_WIP_DOING} na coluna Doing.")
    print("  3. Mover os cartões conforme o trabalho real for avançando.")
    print("  4. Preencher a URL do Project em docs/processo.md e docs/relatorio.md.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
