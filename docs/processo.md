# Configuração do processo — GitHub Projects (v2)

Documento exigido pela Parte 2 do enunciado e referenciado pela seção
"Configuração do processo" do relatório final.

- **Repositório:** <https://github.com/Gabriel200481/01---LABORATORIO-01---Repositorios-populares-Setup-do-Kanban.md>
- **Project (v2):** <https://github.com/users/Gabriel200481/projects/1>

## Equipe

| Integrante | Parte | RQs | Login |
|---|---|---|---|
| Gabriel | A | RQ01, RQ02 | `Gabriel200481` |
| Gabriel | B | RQ03, RQ04 | `Gabriel200481` |
| Henrique | C | RQ05, RQ06 | *(preencher o login)* |

> A distribuição segue a divisão sugerida no enunciado (três partes, uma por
> integrante). As Partes A e B foram entregues na S01; a Parte C está
> especificada em [TAREFA-HENRIQUE.md](TAREFA-HENRIQUE.md) e é a entrega
> individual do Henrique nesta sprint.

## Colunas do board (campo Status)

O enunciado exige no mínimo `Backlog → To Do → Doing → Review → Done`. Usamos
exatamente essas cinco, sem inventar etapas:

| Coluna | Significado | Critério para sair |
|---|---|---|
| **Backlog** | tarefa identificada, ainda não priorizada para a sprint | entrou no escopo da sprint atual |
| **To Do** | priorizada para a sprint, ainda não iniciada | alguém assumiu e começou |
| **Doing** | em desenvolvimento agora | código pronto e PR aberto |
| **Review** | aguardando revisão de outro integrante | revisão aprovada e merge feito |
| **Done** | mergeado na `main` e validado | — |

Regra que sustenta o board: **um cartão só muda de coluna quando o trabalho
real muda de estado**, nunca retroativamente no fim da sprint. É o que o
enunciado cobra no item 5 da Parte 2, e é também o que dá sentido à série de
snapshots — um board preenchido de uma vez só no último dia produz uma série
histórica sem informação nenhuma.

## Limite de WIP na coluna Doing: **3**

### Justificativa

O número sai do tamanho do time e do modo de trabalho exigido pelo enunciado,
não de um chute:

1. **Um item ativo por pessoa.** O trio tem 3 integrantes e o enunciado exige
   desenvolvimento individual semanal, cada um em sua própria Issue. Com
   WIP = 3, cada integrante pode ter exatamente uma tarefa em andamento. O
   quarto cartão em Doing significa necessariamente que **alguém está com duas
   tarefas abertas ao mesmo tempo** — que é exatamente o comportamento que o
   limite existe para impedir.

2. **Troca de contexto custa caro em tarefa curta.** As tarefas do Lab01 são
   de poucas horas (uma query, uma função, um teste). Fatiar uma tarefa dessas
   em duas sessões porque outra foi aberta no meio custa mais em recontexto do
   que se ganha em paralelismo.

3. **Torna o bloqueio visível.** Quando alguém trava e não pode simplesmente
   abrir outro cartão, o board para — e um board parado é um sinal explícito
   para o grupo, em vez de um problema que se acumula em silêncio.

### Por que não 2 e por que não 5

- **2** forçaria dois integrantes a trabalharem na mesma tarefa boa parte do
  tempo. Faria sentido se o grupo praticasse pareamento, o que não é o caso
  aqui: as partes A, B e C são independentes por construção.
- **5** (ou sem limite) não restringe nada com um time de 3 — o limite nunca
  seria atingido e a política seria decorativa. Um limite que nunca aperta não
  é uma política.

### Como o limite é verificado

O Projects v2 **não impõe limite de WIP nativamente** — ele só exibe uma
contagem por coluna. A verificação é do grupo, e por isso está automatizada:
`src/snapshot_project.py` conta os itens em Doing a cada snapshot e emite um
aviso explícito quando passam de 3.

```
[AVISO] 4 itens em Doing — o limite de WIP acordado é 3.
```

Como o snapshot roda semanalmente no CI (`.github/workflows/snapshot.yml`), um
estouro de WIP aparece no log da execução mesmo que ninguém esteja olhando o
board naquele momento.

**Acordo do grupo:** ao encontrar Doing com 3 itens, ninguém puxa um novo
cartão. A ação correta é ajudar a destravar o que já está em andamento — a
prioridade é terminar, não começar.

## Cartões = Issues

Nenhum *draft issue*. Todo cartão é uma Issue de verdade do repositório, com
Assignee preenchido, conforme o item 2 da Parte 2. A razão prática é que draft
issues não têm número, não aparecem no histórico do repositório e não podem
ser referenciadas por commit — o que quebraria a rastreabilidade que o
professor usa para corrigir.

## Rastreabilidade commit → Issue

Todo commit referencia o número da Issue:

```
#12 implementa consulta GraphQL para as RQ01 e RQ02
```

O enunciado é explícito: **commits sem essa referência não são considerados na
avaliação**, mesmo estando no repositório.

## Snapshots de fechamento de sprint

Ao final de cada sprint:

```bash
python src/snapshot_project.py --login Gabriel200481 --numero 1 --sprint Lab01S01
```

O CSV vai para `data/snapshots/` e **é versionado**. A série acumulada é a
base de dados prevista para os Labs 04 e 05.

O motivo de existir essa série: o Projects v2 não expõe, via API, o histórico
de mudanças de coluna. Só é possível perguntar em que coluna um item está
**agora**. A sequência de snapshots reconstrói esse histórico — e, como não
dá para reconstruir o passado depois, uma semana esquecida vira um buraco
permanente na série. É por isso que o snapshot foi automatizado no CI
(`.github/workflows/snapshot.yml`, toda segunda-feira) em vez de depender de
alguém lembrar.

## Anexo do relatório final

O print do board ao final do laboratório, mostrando o fluxo completo e a
política de WIP em uso, deve ser salvo em `docs/img/board-final.png` e
referenciado na seção "Configuração do processo" do relatório.
