# Casos raros do merge e da reescrita do ramo principal

Referência. Os passos que `docs/processo/ramo-revisao-e-commits.md` só
aponta, porque fazem falta uma vez em muitas: o conflito no merge, o ramo que
traz commits a mais e a reescrita de mensagem no ramo principal.

## Conflito durante o `--no-ff`

O conflito no `.beads/issues.jsonl` durante o `--no-ff` se resolve
tarefa por tarefa, e não commitando o `bd export`, que levaria ao
ramo principal as tarefas de outras sessões. O export entra só como `--banco`,
para decidir a tarefa que mudou dos dois lados (fica o lado igual ao
banco, que é o mais novo); o script lê o resto do índice do merge:

```sh
bd export -o .beads/issues.jsonl &&
    bin/juntar-tarefas.py --banco .beads/issues.jsonl \
        :1:.beads/issues.jsonl :2:.beads/issues.jsonl \
        :3:.beads/issues.jsonl -o .beads/issues.jsonl &&
    git add .beads/issues.jsonl
```

Confira no stderr que só entram as tarefas do ramo e conclua o merge;
para refazer, `git checkout -m .beads/issues.jsonl` volta ao
conflito. A tarefa que mudou dos dois lados sem lado igual ao banco o
script recusa e lista: pergunte ao autor qual fica e repita com
`--nosso <id>` (o ramo principal) ou `--deles <id>` (o ramo).

Resolvido o conflito, o merge se conclui com `git commit -m "Mescla o
ramo <ramo>: ..."`, e nunca com `git commit --no-edit`: a limpeza
padrão da mensagem (o repositório não muda o `commit.cleanup`) deixa
nela o bloco `# Conflicts:` com os arquivos, como no merge do ramo
reescrita-dos-adrs em 26/10/2026. Antes de levar o merge ao ramo
principal, confira `git log -1 --format=%B`: na worktree, o conserto
ainda é de graça.

Conflito em código é código novo que ninguém revisou. Concluído o
merge, ainda na worktree, rode a `revisao-rigorosa` sobre a resolução
(`git show --remerge-diff HEAD`, que refaz a mesclagem e mostra cada
arquivo que teve conflito contra os marcadores, inclusive o trecho que
ficou inteiro com um dos lados). O `git show --cc HEAD` omite esse
trecho, e com ele a mudança que o outro lado perdeu. Só marque o merge
com `git revisao pronto` com o "Pronto para o merge" dela; senão, pare
e pergunte ao autor. Antes do `git commit`, o HEAD ainda é o último
commit do ramo principal, e o mesmo comando ainda não mostra a
resolução.

## Ramo com commits além dos dele

Se `git log --oneline main..<tarefa>` listar commits além dos do
ramo, o merge os levaria ao ramo principal, com conflito em arquivos que o
ramo não muda, como os de `texto/`. Não faça o merge (`git merge
--abort`, se ele já começou). Ache a `<base>`, o commit de onde o
ramo saiu, na última linha do reflog dele (`<base> branch: Created
from <o ramo de origem>`), confira que os arquivos do ramo não mudaram no
ramo principal desde ela, reaplique só os commits do ramo e leve-os por
fast-forward:

```sh
# na worktree
git reflog show --format='%h %gs' <tarefa> | tail -1
git diff <base> main -- $(git diff --name-only <base> <tarefa>)  # vazio
git switch --detach main
git cherry-pick <base>..<tarefa>
git branch -f <tarefa> HEAD
# ExitWorktree com keep: a sessão volta ao checkout principal
git merge --ff-only "$(git -C .claude/worktrees/<tarefa> rev-parse HEAD)"
```

Na sessão que o app abre já dentro da worktree, o `ExitWorktree` não
faz nada, e o último comando é o `git -C <checkout principal> merge
--ff-only "$(git rev-parse HEAD)"`, com a ponta lida na própria
worktree (`docs/processo/ramo-revisao-e-commits.md`, passo 1 de
"Código: ramo, revisão, merge").

Se o `git diff` não sair vazio, o cherry-pick pode dar conflito. Da
seção "Conflito durante o `--no-ff`" vale a receita do
`.beads/issues.jsonl`, porque o índice do cherry-pick tem os mesmos três
estágios: o `:2:` é o ramo principal com os commits já reaplicados
(`--nosso`), e o `:3:`, o commit do ramo (`--deles`). O resto muda. O
commit se conclui com `git cherry-pick --continue`, que mantém a
mensagem do commit do ramo, e não com `git commit -m "Mescla o ramo
..."`; o commit reaplicado tem um pai só, e o `--remerge-diff`, que
refaz uma mesclagem, não se aplica: a resolução se lê no `git show`
dele, que a mostra como a mudança sobre o novo pai (conferido em
12/11/2026, com o git 2.56.0). Ela é código novo que ninguém revisou,
e a série reaplicada passa de novo pela `revisao-rigorosa`. Os commits
reaplicados ganham sha novo sobre outro pai, e a marca de revisão não os
acompanha
(`docs/processo/ramo-revisao-e-commits.md`, passo 6 de "Código: ramo,
revisão, merge", último item).

## Reescrita de um commit anterior no ramo principal

A reescrita muda os shas debaixo das outras sessões do checkout
principal: antes dela, o agente pergunta ao autor se há outra sessão
aberta ali, para que ele a avise.

Ela é um rebase numa worktree destacada no ramo principal, que muda as
mensagens e mantém as árvores, e o ramo principal vai à ponta nova com o valor
antigo, que recusa a troca se outra sessão commitou no meio:

```sh
git worktree add --detach .claude/worktrees/reescrita main
velha=$(git rev-parse main)
# na worktree: rebase -i com reword
git diff "$velha" <ponta nova>   # tem de sair vazio
bin/conferir-commit.py --serie origin/main..<ponta nova>
git update-ref refs/heads/main <ponta nova> "$velha"
git worktree remove .claude/worktrees/reescrita
```

Depois da reescrita, o sha velho se procura no `bd`, em `docs/` e no
`.git-blame-ignore-revs`, e o motivo de fechamento, a nota ou a linha
que o cita passa ao novo.
