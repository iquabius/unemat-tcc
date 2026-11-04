# Casos raros do merge

Referência. Os passos que o `AGENTS.md` só aponta, porque fazem falta
uma vez em muitas: o conflito no merge e o ramo que traz commits a mais.

## Conflito durante o `--no-ff`

O conflito no `.beads/issues.jsonl` durante o `--no-ff` se resolve
tarefa por tarefa, e não commitando o `bd export`, que levaria ao
`master` as tarefas de outras sessões. O export entra só como `--banco`,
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
`--nosso <id>` (o `master`) ou `--deles <id>` (o ramo). Conflito em
código é código novo que ninguém revisou: rode a `revisao-rigorosa`
sobre a resolução (`git show --cc HEAD`) e só marque o merge com `git
revisao pronto` com o "Pronto para o merge" dela; senão, pare e
pergunte ao autor.

## Ramo com commits além dos dele

Se `git log --oneline master..<tarefa>` listar commits além dos do
ramo, o merge os levaria ao `master`, com conflito em arquivos que o
ramo não muda, como os de `texto/`. Não faça o merge (`git merge
--abort`, se ele já começou). Ache a `<base>`, o commit de onde o
ramo saiu, na última linha do reflog dele (`<base> branch: Created
from master`), confira que os arquivos do ramo não mudaram no
`master` desde ela, reaplique só os commits do ramo e leve-os por
fast-forward:

```sh
# na worktree
git reflog show --format='%h %gs' <tarefa> | tail -1
git diff <base> master -- $(git diff --name-only <base> <tarefa>)  # vazio
git switch --detach master
git cherry-pick <base>..<tarefa>
git branch -f <tarefa> HEAD
# ExitWorktree com keep: a sessão volta ao checkout principal
git merge --ff-only "$(git -C .claude/worktrees/<tarefa> rev-parse HEAD)"
```

Se o `git diff` não sair vazio, o cherry-pick pode dar conflito, que
se resolve como na seção "Conflito durante o `--no-ff`". Os commits
reaplicados ganham sha novo sobre outro pai, e a marca de revisão não os
acompanha
(`AGENTS.md`, passo 6 de "Código: ramo, revisão, merge", último item).
