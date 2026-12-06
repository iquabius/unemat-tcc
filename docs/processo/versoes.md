# Versões: o marco, a mensagem e os PDFs

Referência. O que o agente segue ao marcar uma versão; a decisão está
no ADR 0024.

Cada marco ganha uma tag anotada `v0.N` (ADR 0024). A primeira linha da
mensagem é o nome do marco. Desde a `v0.11`, o resto se escreve para
quem lê o PDF sem abrir o repositório, o orientador: um parágrafo de
abertura com o que a versão traz a quem lê o texto, que o corpo da
release põe no alto, e depois um parágrafo curto por mudança, cada um
num item de "O que mudou", com o fato primeiro e o ADR, quando houver,
no fim; cada parágrafo numa linha. A mensagem não leva a linha "O que
mudou", que o corpo da release e o resumo do PDF do latexdiff já põem
como título. A data é
a do commit: `GIT_COMMITTER_DATE="$(git log -1 --format=%cI <commit>)"
git tag -a v0.N -F <mensagem> <commit>`. O próximo marco sai quando o
autor o nomeia, e não quando uma fase fecha (ADR 0024). `git tag
-n1 --sort=v:refname` lista os marcos. Push de tag e release só a pedido
do autor.

Os três PDFs de uma versão (o texto, o do latexdiff e, quando alguma
página mudou, o mesmo só com o resumo, as páginas alteradas e as da
bibliografia) saem do `bin/gerar-versao.sh <tag>` quando há uma tag
anterior, que é a base do latexdiff, ou uma base dada como segundo
argumento; sem nenhuma das duas, sai só o PDF do texto. A release sai como
rascunho do `bin/preparar-release.sh <tag>`, que atualiza a que já
existe e deixa a publicada publicada, salvo a que ainda tem os PDFs de
nome antigo (`diff-*`), que ele recusa; publicar é do autor. Até a banca aceitar o trabalho, a capa diz "U Boneque" no lugar do
ano, sempre assim, no gênero neutro: o `\ano` do `texto/latex/tcc.tex` e o
`PREFIXO` do `gerar-versao.sh`.
