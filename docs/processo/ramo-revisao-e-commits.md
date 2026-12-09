# Ramo, revisão e commits no TCC

Referência. Siga estes procedimentos ao trabalhar numa worktree, revisar
um ramo ou preparar um commit no TCC. As seções "Tarefas" e "Texto"
citadas aqui ficam no [AGENTS.md da raiz](../../AGENTS.md), e lá também
ficam as regras de "Commits" que valem fora da hora do commit, como
"Quem escreve commita". Cada comando roda onde o passo ou o parágrafo
dele diz, na worktree ou no checkout principal, e os caminhos relativos
partem da raiz desse lugar.

## Código: ramo, revisão, merge

O texto fica no ramo principal (`main`) do checkout principal, com a revisão de
`texto/AGENTS.md`. Todo o resto que muda código, ferramenta ou instrução
de agente chega ao ramo principal por um ramo revisado (decisão de 07/10/2026,
revista em 14/10/2026, a mesma dos dotfiles). O que foi enviado é
registro e não se reescreve, e o que está no ramo principal só na mensagem,
antes do push e com o aprovo do autor (seção "Commits"); o ramo ainda
não mesclado é provisório, e a história dele se condensa antes do merge
(passo 5).

1. **Worktree em ramo próprio**, a partir do ramo principal, criada pela sessão
   aberta no checkout principal:
   `git worktree add -b <tarefa> .claude/worktrees/<tarefa> main`, e
   logo depois a ferramenta `EnterWorktree` com `path` nela. Daí até o
   `ExitWorktree` do passo 6, o Claude Code prende a sessão à worktree:
   recusa o Edit e o Write no checkout principal e o git apontado para
   ele (`-C`, `cd`, `GIT_DIR`). A escrita em `tmp/` do checkout
   principal, como o dev log, pede o `ExitWorktree` com `keep` e a volta
   pelo `EnterWorktree` com o mesmo `path`. A sessão que o app desktop
   abre já dentro de uma worktree tem outra guarda, sem chave do
   `settings.json` que a solte (o `worktree.bgIsolation` vale só para as
   sessões em segundo plano). Medido em 12/11/2026, numa sessão assim:
   o Write no checkout principal é recusado (o Edit não se testou), o
   `ExitWorktree` responde que não há sessão do `EnterWorktree` para
   encerrar, e o git apontado ao checkout principal pelo `-C` passa,
   com o `status` e com um `merge --ff-only`, também com a ponta lida
   por `$(git rev-parse ...)`, que não tinha o que avançar. Nessa
   sessão, cada comando que o passo 6 roda no checkout principal leva
   o `git -C <checkout principal>`, e o fast-forward é o `git -C
   <checkout principal> merge --ff-only "$(git rev-parse HEAD)"`, com a
   ponta lida na própria worktree, sem o `ExitWorktree`; o Write
   recusado deixa de fora a escrita em `tmp/` do checkout principal,
   como o dev log; e a remoção da worktree, no fim do passo 6, fica
   para depois de a sessão terminar, porque a sessão roda dentro dela,
   e o `git branch -d` vai com ela. Uma tarefa por ramo, com um nome
   que a diga. A worktree usa o banco do `bd` do checkout principal
   (seção "Tarefas").
   Nunca `git switch -c` no checkout principal: o ramo ali desvia para
   ele os commits das outras sessões e do Emacs, como o ADR que caiu num
   ramo em 17/10/2026. Antes de criar um ramo, confira `pwd` e `git
   worktree list`, sem confiar no pedido: em 24/10/2026, um pedido disse
   que a sessão rodava numa worktree, e ela estava no checkout
   principal. O `claude-revisao-guarda` recusa ao Claude Code, e ao
   Codex Desktop com os hooks da camada privada instalados e aprovados
   no cliente, as formas diretas de tirar do `main` o HEAD do checkout
   principal: `git switch` e `git checkout` para um ramo novo, outro
   ramo ou um commit, `git rebase <base> <ramo>` (também com `--root`),
   `git stash branch` e `gh pr checkout`, também pelo `-C`, pelo `cd` ou
   pelo `env -C` vindos de outro diretório; a volta ao `main`, a
   restauração de arquivos e tudo numa worktree passam, e o que ele não
   vê está no `pacotes/bin/readme.md` dos dotfiles públicos, seção "O
   checkout principal fica no ramo principal" (decisão do autor de
   12/11/2026).
   Se o autor pedir o ramo ali, avise do risco antes, e quem troca o
   checkout para ele é o autor; se aparecer no ramo um commit alheio,
   diga a ele na hora.
2. **Primeira versão commitada** assim que roda e as conferências passam
   (as capturas de `interfaces-graficas/AGENTS.md`, os testes de `bin/`).
   Na mudança de comportamento sob o TDD, vem antes o commit do teste
   vermelho de propósito, o único que sai com um teste falhando
   (`docs/processo/laco-de-operacao.md`, seção "A força").
   `GIT_REVISAO_BASE=$(git merge-base main HEAD)
   bin/testes-da-revisao.py` roda só as que o ramo pede, contando o que
   ainda não foi commitado, com a escolha do passo 5; com `--mostrar`, só
   diz quais.
3. **Revisão do ramo inteiro.** Quando o ramo muda código (os caminhos de
   `.config/revisao`: ele mesmo, `bin/`, scripts, `interfaces-graficas/` menos
   capturas, `.org` e `.md`, o `.dir-locals.el` e o `.tool-versions`), rode a skill
   `revisao-rigorosa` sobre `$(git merge-base main HEAD)...HEAD`. Ramo só de
   instrução ou documentação de ferramenta (`AGENTS.md`, `readme.org`)
   dispensa a revisão, mas não o ramo. ADR, nota de `docs/` e tarefa
   seguem o trabalho que as gera: com o texto, no ramo principal; com o código,
   no ramo. O lote de ADRs e notas, vários commits de documentação
   seguidos que não acompanham o texto (vários ADRs alinhados a uma
   decisão, por exemplo), vai num ramo numa worktree, como um ramo só de
   instrução, e cada pedaço chega ao ramo principal por fast-forward
   assim que a checagem de fatos abaixo dá pronto, para o ramo principal
   andar logo (decisão de 08/11/2026). Em todo ramo, com código ou sem, as mensagens de `git log
   $(git merge-base main HEAD)..HEAD` passam pela checagem de fatos da
   skill `checagem-de-fatos` (cartucho
   `cartuchos-de-fatos/mensagem-de-commit.md` da `mensagem-de-commit`): na
   `revisao-rigorosa`, é o eixo Fatos; no ramo só de instrução, o subagente
   do cartucho sozinho. Cada sha citado e o que ele fez, caminho e o que
   diz, regra citada do `AGENTS.md` e o verbo dela, número, data, "só
   comentário" se conferem na árvore, e o achado bloqueante se conserta
   no passo 4,
   porque no ramo o conserto é de graça, e a mensagem que chega ao
   ramo principal só se reescreve pela regra da seção "Commits" (decisão de
   17/10/2026, revista em 26/10/2026).
4. **Cada achado bloqueante vira um conserto** no ramo: `git commit
   --fixup=<commit que ele corrige>`, ou commit novo quando ele não
   corrige um commit só. Na mudança sob o TDD, o conserto que pede um
   teste novo vira um par novo no fim do ramo, pela regra do par
   (`docs/processo/laco-de-operacao.md`, seção "A força"): o commit do
   teste, vermelho de propósito, com a prova da falha (seção "A prova
   do vermelho" do cartucho), e logo depois o do código, com o resumo
   verde. Vale para o achado num par que já existe e num commit sem
   par. O par novo não entra por `--fixup` no par antigo nem no commit
   consertado, e a condensação não o move: o commit consertado fica
   com o defeito na história do ramo, custo que o autor aceitou para
   não reescrever o par antigo nem mover commits num rebase com editor
   (decisão de 06/12/2026). No par novo, este processo prevalece sobre a
   `revisao-rigorosa`: sobre o passo 7 dela, que poria o teste desse
   conserto no commit do teste, e sobre o remédio do item (c) do eixo
   História, que dobraria o par novo no commit consertado; o pedido do
   eixo História leva essa exceção, com o que a seção "A força" do
   cartucho diz que a História aceita (decisão de 06/12/2026). Revise
   de novo até o veredito **Pronto para o merge**. O achado não
   bloqueante vai ao autor, que decide o destino dele (passo 6 da
   `revisao-rigorosa`).
5. **Condense o ramo e marque a ponta** (passo 7 da `revisao-rigorosa`):
   cada conserto feito por `--fixup` entra no commit que ele corrige
   (o par novo do passo 4 fica onde está), e a série fica com uma
   mudança lógica por commit, com as mensagens escritas a partir da
   árvore (skill `mensagem-de-commit`), sem as passadas da revisão. O
   commit do teste vermelho de propósito e o do código que o faz passar
   ficam separados e seguidos (`docs/processo/laco-de-operacao.md`,
   seção "A força"):

   ```sh
   # na worktree
   revisada=$(git rev-parse HEAD)
   GIT_SEQUENCE_EDITOR=: git rebase -i --autosquash "$(git merge-base main HEAD)"
   git diff "$revisada" HEAD   # tem de sair vazio
   ```

   O `--autosquash` não move o commit comum: o par novo do passo 4
   fica onde foi criado, depois do commit consertado. A série refeita
   à mão (juntar, dividir, reescrever mensagens, sem mover o par novo)
   passa pelo mesmo `git diff` vazio. Com a árvore igual à revisada,
   só os eixos História e Fatos da `revisao-rigorosa` rodam de novo,
   sobre a série nova (no ramo só de instrução, só o Fatos); com outra
   árvore, a revisão do ramo inteiro. A condensação reescreve as
   mensagens a partir da árvore, e o rebase pode mudar os shas dos
   commits da série que elas citam. A mensagem que o rebase grava
   sem um `git commit` no comando (a do `reword`, a do `squash` e a
   do `fixup -C` de um `amend!`) não passa pelo hook que confere as
   mensagens no `git commit`; o `git commit --amend -F` numa parada do
   rebase passa. Então `git revisao pronto` na ponta nova, na worktree
   e sem código mudado fora do commit, nem especificação quando o ramo
   a confere (os `.md` de `interfaces-graficas/openspec/`, que o
   `.config/revisao` não conta como código). Ele roda antes o
   `bin/testes-da-revisao.py` (a linha `teste:` do `.config/revisao`),
   que confere as mensagens da série (`bin/conferir-commit.py --serie`:
   as regras mecânicas e os shas, caminhos, tarefas e ADRs citados) e
   escolhe, pelos arquivos que o ramo muda, a `unittest` da pasta
   mudada, o teste de conformidade e as capturas das interfaces mudadas, a
   especificação, a formatação, o lint e os termos nos comentários
   (`interfaces-graficas/AGENTS.md`, "Termos nos comentários"), e dá à
   worktree o `npm ci` que falta; se ele falha, a ponta fica sem marca.
   Achado bloqueante que o autor decide deixar de pé, ou teste que não dá para
   rodar: `git revisao excecao -m "<motivo do autor>"`, que só o autor
   decide. Nenhum commit `fixup!` chega ao ramo principal, e o que já está
   nele só se reescreve pela regra da seção "Commits".
6. **Merge**, a cargo do autor quando o Codex conduz o trabalho. O Codex
   entrega o ramo com o relatório e a ponta marcada depois do veredito
   favorável e dos testes. O merge é montado na worktree e levado ao ramo principal por fast-forward,
   porque o índice do checkout principal pode guardar o texto não
   aprovado e o `git merge --no-ff` recusa índice com mudança (o fast-forward o
   preserva, testado em 07/10/2026). O fast-forward roda no checkout
   principal, depois do `ExitWorktree` com `keep`: de outra worktree, o
   git recusa avançar o ramo principal que está em uso nele (`git branch -f` e
   `git push .`, testados em 23/10/2026). Na sessão que o app abre já
   dentro da worktree, os comandos do checkout principal (o
   fast-forward, o `git revisao pendente` e os do `.beads/issues.jsonl`
   no primeiro item abaixo) vão pelo `-C`, sem o `ExitWorktree` nem a
   volta pelo `EnterWorktree`, e a remoção do fim da receita segue o
   passo 1:

   ```sh
   # na worktree
   git switch --detach main
   git merge --ff-only <tarefa> ||
       git merge --no-ff -m "Mescla o ramo <tarefa>: <o que o ramo traz>" <tarefa>
   # ExitWorktree com keep: a sessão volta ao checkout principal
   git merge --ff-only "$(git -C .claude/worktrees/<tarefa> rev-parse HEAD)"
   git revisao pendente   # tem de dizer "nada pendente"
   git worktree remove .claude/worktrees/<tarefa>
   git branch -d <tarefa>
   ```

   - O fast-forward recusa quando um arquivo que o ramo muda está
     modificado no checkout principal, mesmo com o conteúdo igual. O
     `.beads/issues.jsonl` cai sempre nisso, porque o `bd` exporta para
     lá. As tarefas do ramo já estão nos commits dele (seção "Tarefas");
     o que difere no checkout principal, fora do índice, é exportação do
     banco, que continua lá. Se o jsonl estiver no índice (`git diff
     --cached --quiet -- .beads/issues.jsonl` falha), ele pode ser de um
     commit que espera o autor: pare e pergunte. Se não, restaure-o com `git
     checkout HEAD -- .beads/issues.jsonl` e faça o fast-forward; o
     próximo `bd` o regrava.
     Qualquer outro arquivo modificado lá é do autor: pare e pergunte.
   - Conflito no `.beads/issues.jsonl` ou em código durante o `--no-ff`:
     nunca se commita o `bd export`, e o código da resolução passa pela
     `revisao-rigorosa`; os comandos estão em
     `docs/processo/casos-raros-do-merge.md`.
   - Se o ramo principal andou entre o merge na worktree e o fast-forward ("Not
     possible to fast-forward"), volte à worktree com o `EnterWorktree`
     e refaça o passo desde o `git switch --detach main`.
   - Se `git log --oneline main..<tarefa>` listar commits além dos do
     ramo, não faça o merge (`git merge --abort`, se ele já começou): a
     mesma nota traz o cherry-pick que leva só os do ramo.
   - O ramo não mexe em `texto/`, salvo `texto/AGENTS.md` e o link
     `texto/CLAUDE.md`, que são instrução de agente, e o LaTeX que
     compila o texto (`texto/latex/`, `texto/latexmkrc` e
     `texto/requirements.txt`); se mexer em outra coisa ali, pare e
     pergunte ao autor.
   - Commit marcado reescrito com a mesma árvore e as mesmas árvores dos
     pais (uma mensagem refeita) herda a marca. O que
     muda algum arquivo, nele ou no pai, como o reaplicado sobre um
     ramo principal que andou, a perde: revise de novo e marque com `git revisao
     pronto`, ou, se o autor decidir, `git revisao excecao -m` dizendo o
     que mudou.
7. **O push é do autor.** O agente não faz push.

Portões: o pre-push (`git-revisao`, hook global do pacote `git` dos
dotfiles públicos) recusa commit de código no ramo principal sem a marca que o cubra; a
marca é uma nota local em `refs/notes/revisao`, que não vai para o GitHub.
O pre-commit do mesmo pacote identifica a sessão do agente pelo
ambiente e recusa o commit de código no ramo principal; o
git não o chama em `cherry-pick`, `revert` nem `am`, e o que eles
levarem ao ramo principal só o pre-push pega. O guarda de revisão
(`claude-revisao-guarda`, dos dotfiles públicos) roda no Claude Code e,
no Codex Desktop, pelo adaptador da camada privada instalado e aprovado
no cliente. O guarda recusa as formas diretas de pular os hooks (`--no-verify`,
`core.hooksPath`, `hook.*`, a configuração global trocada pelo
ambiente), escrever as notas da revisão à mão e o merge pelo GitHub.
Para `git revisao excecao`, o Claude pede confirmação ao autor. O
Codex recusa o comando e orienta o autor a executá-lo no terminal.
Os demais hooks têm regras próprias. Siga a mensagem de cada um e nunca os pule.

O hook `bin/notas-antes-do-git.py` (Claude Code, Codex e Cursor) recusa
uma vez por sessão, e no Claude Code de novo depois de cada
compactação, o `git merge`, o `git pull`, o `git cherry-pick`, o
`git rebase`, o `git tag` que cria e o `bd dolt`, `sync`, `init` e
`import`, com a nota de `docs/processo/` do comando na razão da recusa:
leia a nota e rode o comando de novo.

No Codex Desktop, a configuração dos hooks do projeto vem do
`.codex/hooks.json` do checkout principal, inclusive nas sessões
abertas numa worktree. Cada comando confere se o registro do HEAD da
worktree contém o caminho do seu script e, nesse caso, executa a cópia
em `bin/` da própria worktree. Uma revisão anterior à adoção dos hooks
continua acessível. Se o ramo registrava apenas o lembrete das notas,
ele continua recebendo esse lembrete. A atualização do ramo traz as
demais conferências. Para testar uma configuração antes do merge, abra
um clone local descartável
com esse ramo no checkout principal. Revise e aprove no cliente os
comandos de hook novos ou alterados. A aprovação dos hooks é local a
quem usa o projeto.

## Commits

Mensagens em português, no imperativo, sem prefixo, explicando o problema
antes da solução (skill `mensagem-de-commit`). Quando o Codex conduz o
trabalho, o autor fecha a tarefa depois de receber o resultado. Nos
demais casos, o commit que resolve a tarefa a fecha. Cada commit leva
só as próprias tarefas (`bin/juntar-tarefas.py --so`, seção "Tarefas").
O que altera uma implementação inclui as capturas (`interfaces-graficas/AGENTS.md`). Com
outra sessão no mesmo checkout, prepare só os próprios arquivos, por
índice temporário (`GIT_INDEX_FILE`) se o índice compartilhado tiver
mudanças alheias. No checkout principal, todo commit nomeia os arquivos
(`git commit -- <arquivos>`), porque o índice pode guardar o texto não
aprovado, salvo o commit por índice temporário montado do `HEAD`, que
não pega esse índice (`bin/dividir-texto.py`, para um grupo de trechos
do texto).

O commit por índice temporário avança o HEAD sem tocar o índice
compartilhado: a versão que este já guardava do arquivo fica, e o `git
diff --cached` a mostra como a remoção preparada das linhas que acabaram
de entrar ("MM" no `git status`). Um `git commit` sem caminhos gravaria
essa remoção. Antes de tratar uma mudança no índice como de outra
sessão, compare o blob preparado (`git rev-parse :<arquivo>`) com o
mesmo arquivo nos commits anteriores (`git rev-parse <sha>:<arquivo>`):
se bater com um HEAD antigo, provavelmente é resto do índice
temporário, e sai com `git restore --staged <arquivo>`, com o aprovo do
autor. Em 07/11/2026,
duas sessões preservaram assim no índice uma remoção do
`acervo/procedencia.tsv` que ninguém fez.

O commit que nomeia os arquivos grava cada um inteiro, como está na
árvore na hora do commit, e não como estava na conferência: o que o
autor ou outra sessão escreveu no mesmo arquivo nesse meio-tempo entra
junto. Logo antes do `git commit`, o agente confere de novo `git diff
--stat HEAD -- <arquivos>` e para se vier mais do que a mudança
conferida; com o autor ou outra sessão trabalhando no mesmo checkout,
commita por índice temporário, montado do `HEAD` com o patch conferido
(`git apply --cached`), que não pega o que mudou depois. Em 01/11/2026,
um commit do agente por caminho levou do `texto/refs.bib` uma entrada
que outra sessão acrescentou depois da conferência, e saiu refeito por
amend, com o aprovo do autor.

Antes de cada commit, o agente carrega a skill `mensagem-de-commit` e
confere o commit pelos critérios do eixo História da `revisao-rigorosa`: uma
mudança lógica por commit, com mover, renomear ou reformatar num commit
próprio quando esconderia a mudança, e a costura curta que segue a troca
de nome junto dela (a reformatação feita por uma ferramenta vai sozinha
quando muda tantos arquivos que a saída do `git diff` não deixa ver a
outra mudança, e a que muda poucos pode ir no commit da mudança que a
pede, porque o commit à parte só serve para deixar ver a mudança,
decisão do autor de 07/12/2026; o que entra no `.git-blame-ignore-revs`,
o commit em que nenhuma linha mudada tem autoria a preservar, o
`readme.org` diz; no texto, uma mudança lógica é uma decisão do autor
ou um grupo do mesmo elo, e a carona vai num commit próprio); nada que
um commit seguinte corrija (o que corrige um commit do ramo entra nele:
`--amend` no último, `--fixup` nos outros, que o passo 5 de "Código:
ramo, revisão, merge" condensa), salvo o commit do teste vermelho de
propósito do TDD, que o commit seguinte deixa verde
(`docs/processo/laco-de-operacao.md`, seção "A força"), e o commit
consertado pelo par novo do conserto sob o TDD que pede teste novo, no
fim do ramo (passo 4); a mensagem diz o problema, o porquê e como foi
conferida, sem descrever a mudança;
nenhum banner de IA no assunto nem no corpo, só o trailer
`Co-Authored-By`.
Antes de mostrar a mensagem, confere cada fato dela pelo comando que o
prova, com a saída na mão e sem subagente (skill `checagem-de-fatos`,
cartucho `cartuchos-de-fatos/mensagem-de-commit.md` da
`mensagem-de-commit`, primeiro momento): `git show <sha>` para
o commit citado e o que ele fez, `git show HEAD:<caminho>` ou
`:<caminho>` para o que um arquivo diz e o verbo da regra citada, `bd
show` para a tarefa, o arquivo em `docs/adr/` para o ADR, a saída do
teste para o número de verificações, o `author` e o `date` da entrada
do `texto/refs.bib` e o `texto/fontes/<chave>.org` para a fonte citada
por autor e ano. O corpo da tarefa e o pedido da sessão não provam
nada: o nome de autor, a página e o sha que vêm deles se conferem na
fonte, como os outros. O assunto se relê sozinho, como sai no `git log
--oneline`, e é falso quando diz mais do que o commit fez ("Tira as
oito DCs" pelo commit que tira a frase que as excluía).

O commit feito direto no ramo principal (o texto, as tarefas) não passa pela
revisão de um ramo, e a conferência do agente que escreveu a mensagem é
cega para o erro que ele mesmo trouxe, como o nome de autor copiado de
uma tarefa (26/10/2026). Antes dele, um subagente read-only, sem o
contexto da sessão, confere a mensagem proposta contra a mudança
preparada (cartucho `cartuchos-de-fatos/mensagem-de-commit.md` da
`mensagem-de-commit`, momento 1b, com a
instrução de subagente dele) e devolve os achados, que o agente conserta
antes de mostrar a mensagem; no commit do texto, a mensagem vai ao autor
junto do `git diff`, no mesmo aprovo.

Esse é o momento em que o conserto é de graça. Depois do commit, no
ramo, o passo 4 de "Código: ramo, revisão, merge"; no ramo principal, o
commit ainda não enviado (`git log origin/main..main`) se conserta
só na mensagem e com o aprovo do autor (decisão de 26/10/2026), sem
levar o texto não aprovado do índice nem da árvore:

- a ponta: `git commit --amend --only -F <arquivo>`, que troca só a
  mensagem;
- um commit anterior: o rebase numa worktree destacada no ramo principal,
  que muda as mensagens e mantém as árvores
  (`docs/processo/casos-raros-do-merge.md`).

O conserto que só faz um artefato seguir as convenções do projeto, de
formatação ou de redação, sai direto, e o agente o conta depois numa
linha: o corpo requebrado em 72 colunas, o termo trocado pelo do
`GLOSSARY.md`, a frase refeita pela regra do `AGENTS.md`, e também a
mensagem do commit do ramo principal ainda não enviado, cujo aprovo já
está dado para esse conserto (decisão de 07/11/2026). Pedem o aprovo o
que muda um fato ou uma decisão e a frase do `texto/*.org` (ADR 0023);
o commit enviado continua sem reescrita (parágrafo abaixo). A largura
de uma linha se conta por caracteres, e não pelo `awk`, que pode contar
bytes e acusar a letra acentuada como coluna a mais.

O commit enviado não se reescreve: o erro fica como errata na próxima
mensagem que tocar o assunto. Toda sessão que trabalha no ramo principal anota
a ponta ao começar (`git rev-parse main`) e, antes de cada commit,
confere que ela continua na história
(`git merge-base --is-ancestor <ponta anotada> main`). Se não
continua, o ramo principal foi reescrito: ela relê o `git log`, troca os shas
que a mensagem cita e anota a ponta nova. O ramo que saiu da história de
antes da reescrita chega à nova pelo cherry-pick de
`docs/processo/casos-raros-do-merge.md`, que leva só os
commits dele; o merge traria de volta os commits reescritos.

Sha de um commit do mesmo ramo muda no rebase do passo 5: cite o assunto
entre aspas ao lado dele. No commit de código, ferramenta ou instrução
de agente, o agente mostra a mensagem e commita na mesma resposta, sem a
confirmação que a skill pede: a revisão do ramo e o push, que é do
autor, já são os pontos de parada, e a skill, exigida em toda sessão,
travaria a sessão autônoma a cada commit. O commit do registro e o
de uma decisão já tomada também saem sem ela (`AGENTS.md`, "Quem
escreve commita"). O commit do texto continua esperando o aprovo do autor
(`texto/AGENTS.md`).

O hook `bin/conferir-commit.py` roda antes do Bash do Codex
(`.codex/hooks.json`) e antes do Bash e do terminal do app do Claude
(`.claude/settings.json`). Ele recusa o `git commit` do agente e o
`git merge` com a mensagem no comando (`-m` ou `-F`, e as formas
longas `--message` e `--file`), também com `--no-commit`, quando a
skill não está no contexto da sessão e quando a mensagem quebra uma
regra mecânica ou, vinda do `-m` ou do `-F`, não se lê do comando (o
`git commit -F <arquivo>` vai então num comando próprio, ou a
mensagem vai por heredoc, com o delimitador entre aspas), e o `git
commit` cuja linha nova de `acervo/procedencia.tsv` falha (seção
"Texto"); o docstring dele é a lista das regras e do que passa sem
conferência. Três formas passam por ele: o caminho de exemplo se
escreve com `<chave>`; o commit de outro ramo, pelo assunto; e a
fonte fora do `refs.bib` cujo primeiro autor tem outra entrada no
mesmo ano, sem o parêntese
("Salvaneschi e Mezini, de 2014"). `bin/conferir-commit.py --serie
<base>..<ponta>` confere o mesmo nas mensagens já commitadas, e o
`testes-da-revisao.py` o roda em todo ramo quando recebe a base no
`GIT_REVISAO_BASE`, que o `git revisao pronto` dá; sem ela, roda os
testes de tudo, sem as mensagens. O resto do eixo História e
os fatos que pedem leitura (o verbo da regra, a atribuição, o número)
ficam com o agente e com a `revisao-rigorosa` do ramo. Testes: `python3
bin/testes-paralelos.py`, que reparte as classes (ou o módulo com
setUpModule ou tearDownModule) entre processos (o
`python3 -m unittest discover -s bin -p 'test_*.py'` roda os mesmos em
série, em uns 10 minutos); os scripts da skill `escrita-academica`, com
`-s .agents/skills/escrita-academica/tests`.
