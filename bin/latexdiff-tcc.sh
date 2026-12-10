#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
# latexdiff-tcc.sh — o latexdiff --flatten com as opções do TCC, o mesmo no
# latexdiff ao vivo (bin/latexdiff-ao-vivo.sh) e no latexdiff entre marcos
# (bin/gerar-versao.sh). Roda no host (TeX Live).
#
#   uso:  bin/latexdiff-tcc.sh VELHO.tex NOVO.tex [MOTOR] >latexdiff.tex
#
# MOTOR é o pdflatex (o padrão) ou o lualatex, aquele em que quem chama
# compila o PDF: o bin/tabela-no-latexdiff.py e o
# bin/figura-no-latexdiff.py conferem nele as tabelas e as figuras.
#
# --flatten resolve os \input pelo diretório de cada tcc.tex;
# --packages=biblatex, porque a classe carrega o biblatex e o latexdiff não a
# lê; o PICTUREENV deixa o minted e o tikzpicture fora da marcação: sem o
# tikzpicture na lista, o latexdiff marca dentro do nó da figura, o que na
# figura da cadeia parou o pdflatex ("A node must have a (possibly empty)
# label text", pesquisa de 2026-10-24); com ele, a figura velha sai
# comentada e a nova inteira, e o bin/figura-no-latexdiff.py mostra as duas
# (abaixo). O git latexdiff do readme.org repete o --packages, o
# --append-textcmd, o --append-context2cmd e o PICTUREENV, sem as
# siglas, as figuras, as listagens, a troca da forma antiga da linha da
# fonte pelo \fonte, o ¶ das quebras com a fusão da removida, os
# marcadores do realce, a troca dos comandos de fonte e das aspas, a
# opção das notas fora da abertura e o nome do par de cada nota, a marca
# dos verbetes do glossário e das referências que saem ou entram, o
# \pergunta seguro, o nome do rótulo que
# saiu no \ref apagado e os espaços em volta das marcas; lá, o
# --exclude-safecmd=realce deixa o \realce fora do \DIFadd, e o trecho que
# só ganhou o realce sai apagado e reescrito.
#
# Espaços em volta das marcas: o MAXCHANGESLETTER=0 desliga a marca por
# letra do latexdiff, que perde o espaço depois da palavra ("deixama
# antiga"), e o bin/espaco-no-latexdiff.py a refaz guardando o espaço e
# separa da palavra de antes o trecho apagado que colou nela
# ("preçoscria").
#
# Siglas do glossaries (ADR 0027, L5): o latexdiff não sabe compor \gls,
# \glspl, \Gls e \Glspl dentro do \DIFdel e os comentava, e a sigla sumia do
# texto apagado. Como comandos seguros, iriam para dentro do \sout e do
# \uwave, onde quebram a divisão das linhas, e o \gls apagado gastaria a
# primeira ocorrência, que a versão nova perderia. O CUSTOMDIFCMD os troca
# por \DELgls... no texto apagado e \ADDgls... no acrescentado, definidos no
# fim do preâmbulo: o apagado mostra a forma curta, na marca do \DIFdel
# (riscada no pdflatex, no fundo vermelho no LuaLaTeX), sem gastar a
# primeira ocorrência; o acrescentado é o próprio \gls, que define e gasta
# a primeira ocorrência, na marca do \DIFaddsigla (abaixo) e sem a onda do
# \uwave, que não deixaria a definição se dividir entre linhas. Sem a linha do
# \begin{document} na saída, o script falha, em vez de deixar o \DELgls
# indefinido para o TeX. O argumento opcional de opções passa ao \gls
# acrescentado; o de inserção depois do rótulo (\gls{pr}[s]) não é tratado
# e sairia como texto, mas a exportação do org-ref não o produz.
#
# Fundo das mudanças: compilado no LuaLaTeX (bin/latexdiff-ao-vivo.sh, e o
# bin/gerar-versao.sh quando a classe do marco compila nele), o \DIFadd e o
# \DIFdel saem com o texto em preto sobre o fundo verde e o vermelho do
# \highLight do lua-ul, como na comparação do Cursor, e a sigla
# acrescentada (\DIFaddsigla), no mesmo verde. O \highLight aceita citação
# e sigla dentro; o \hl do soul, no pdflatex, não. No
# pdflatex, o \ifLuaTeX deixa as marcas do estilo UNDERLINE do latexdiff, o
# único que este script usa (o azul ondulado e o vermelho riscado), e a
# sigla acrescentada só em azul. Os tons claros servem ao glossário
# (bin/glossario-no-latexdiff.py), que marca a descrição inteira no claro e
# as palavras mudadas no forte.
#
# Realce das notas para o orientador (\realce, no texto/latex/tcc.tex): o latexdiff
# marcaria o trecho que só ganhou o realce como apagado e reescrito, e o
# levaria para dentro do \DIFadd, onde, no pdflatex, o \hl não compila. O
# bin/realce-no-latexdiff.py troca o \realce por dois marcadores nas cópias dos
# .tex, em VELHO e NOVO, antes do latexdiff, e o devolve depois, onde o
# trecho saiu sem marca. As cópias são dos .tex dos diretórios dos dois
# tcc.tex, onde o --flatten resolve os \input, sem os auxiliares aux-*/ do
# bin/gerar-versao.sh, que outra versão pode estar compilando ao mesmo tempo.
#
# Listagens: o minted que mudou saía duas vezes, a velha num comentário,
# que o PDF não mostra, e a nova igual a uma que não mudou. O
# bin/listagem-no-latexdiff.py troca o par por uma listagem só, linha a
# linha, com o número de antes e o de depois (variante escolhida pelo autor
# em 2026-11-14), tira do comentário a listagem apagada que ele sabe
# pintar, na moldura do float apagado, como a figura apagada, e marca a
# nova sem par que ele sabe pintar na moldura do float novo. Vem antes das
# figuras, para a compilação delas pegar o .tex com as listagens.
#
# Par lado a lado que se forma ou se desfaz: quando duas listagens viram
# as colunas de um Código só (o ladoalado do texto/latex/src_code.sty),
# a fonte da primeira e a legenda da segunda saíam apagadas dentro da
# coluna (a), e no contrário o título das colunas sumia no comentário.
# O bin/par-no-latexdiff.py, logo depois das listagens, de que lê as
# marcas, leva a legenda apagada para baixo da legenda nova e tira a
# fonte apagada, quando ela é escrita igual à do par no .tex e a
# legenda nova fecha antes do bloco acrescentado do par (senão, ou com
# outra linha apagada entre as listagens, o bloco fica),
# marca o título novo da coluna e dá à coluna cujo código já existia a
# aba "listagem antes na largura toda"; no contrário, devolve apagado o
# título da coluna cujo código já existia e dá a aba "listagem antes na
# coluna (a)" ou "(b)" (escolha do autor em 2026-11-19). Vem antes do
# bin/marcar-quebras.py, para o ¶ do bloco que ele tira não sair.
#
# Tabelas: a tabela inteira nova saía igual a uma que não mudou, e a
# apagada, no comentário, com as palavras das células soltas no texto. O
# bin/tabela-no-latexdiff.py põe o tabular da nova na moldura verde,
# "tabela nova", e tira o da apagada do comentário, na vermelha, "tabela
# apagada". Também antes das figuras, pelo mesmo motivo das listagens.
# Como o filtro das figuras, ele compila o .tex no MOTOR, com os mesmos
# diretórios: se o .tex com as tabelas não compila e o .tex sem elas
# compila, deixa como o latexdiff a deixou a tabela que não compila
# sozinha (uma apagada que usa um \newcolumntype que saiu do preâmbulo).
#
# O bin/listagem-no-latexdiff.py e o bin/tabela-no-latexdiff.py recebem
# o diretório do VELHO.tex (--velho), sem as mudanças dos passos
# "antes", e leem nele, pelo \label do float, o que o comentário do
# latexdiff perde da versão velha: as linhas vazias
# seguidas da listagem apagada e da velha do par, que ele junta numa,
# e, da tabela apagada, o tabular com um %DIFAUXCMD dentro, que ele
# deixa no comentário; o que o envolvia não volta. O
# bin/par-no-latexdiff.py recebe o diretório do VELHO.tex e o do NOVO.tex
# (--velho e --novo) e lê neles, pelo \label, a fonte da listagem que
# virou coluna e a do par, que ele compara: na saída, o latexdiff põe em
# volta do texto apagado formas que a comparação teria de desfazer. Os
# outros filtros não procuram o float no .tex: o que eles decidem é o
# que mudou, que só a comparação tem
# (docs/processo/decisoes-dos-filtros-do-latexdiff.md); o
# do glossário lê os dois glossario.tex inteiros (abaixo).
#
# A moldura do float novo ou apagado (figura, tabela, listagem sem par) é
# uma só, a MOLDURA do bin/figura-no-latexdiff.py: a linha tracejada das
# linhas mudadas da listagem, verde no novo e vermelha no apagado, e a
# folga (escolhas do autor em 2026-11-16; a da listagem, em
# 2026-11-18), que na listagem sem par é a de 3pt do fundo do minted
# mais a borda dele, com o rótulo numa aba da cor da moldura na margem
# direita (na coluna da esquerda de um par lado a lado, na esquerda),
# que flutua sempre; no float novo, a moldura também flutua,
# e na listagem ocupa o lugar do fundo e da borda do minted, e a
# ilustração toma a mesma altura que sem o latexdiff. Cada filtro a
# desenha na largura da linha; na figura, centrada no desenho, e mais
# larga quando o desenho mais a folga dos dois lados passa da linha; na
# tabela, mais larga quando o tabular passa dela.
#
# Figuras TikZ: sem marca dentro do tikzpicture, a figura que mudou saía no
# PDF igual a uma que não mudou. O bin/figura-no-latexdiff.py mostra a
# velha na moldura vermelha, "antes", e a nova na verde, "depois", com as
# palavras dos nós que saíram e entraram pintadas, só na cor; a figura
# inteira nova ganha a moldura da nova, e a apagada sai do comentário, na
# vermelha (as duas figuras, escolha do autor de 2026-10-29, entre quatro
# protótipos; a moldura, de 2026-11-16). Ele é o último que compila, para
# compilar no MOTOR o .tex inteiro, com o que os filtros anteriores puseram
# (depois dele, só entram o \DIFmovida, o \DIFmovidalegenda e o
# \DIFmovidafim, às vezes com um \par): se não compila, a figura
# pintada que não compila sai sem pintura e a velha que nem assim
# compila fica no comentário, e, se o .tex ainda falha, ele sai como
# sem o filtro; o .tex que não compila nem sem as figuras marcadas (o
# texto não aprovado no meio de uma edição) sai com elas. Recebe
# daqui o PICTUREENV, que não usa (a figura de dentro de uma listagem
# fica como está porque a listagem é literal na leitura do
# bin/saida_do_latexdiff.py), e os diretórios em que compila: o do NOVO.tex, que tem a classe e
# o ../fig das imagens (no latexdiff ao vivo, por um link), e o texto/latex/
# deste repositório, como reserva.
#
# Ilustração movida: a figura, a listagem ou a tabela que mudou de lugar
# sai dos três filtros acima apagada num lugar e nova noutro. O
# bin/movida-no-latexdiff.py, depois do filtro das figuras, casa as duas
# pelo \label do float (na coluna de um Código lado a lado, pelo rótulo
# do \colunadecodigo) e troca o rótulo das abas, que abre com o tipo:
# "figura / movida / p/ a p. N" no lugar velho, "figura / movida / da
# p. N" no novo, ou "figura / movida / nesta p." com os dois na mesma
# página, cada aba com o link ao outro lugar (escolhas do autor em
# 2026-11-16), e, quando o lugar velho é um float apagado inteiro, põe
# nele a legenda com o nome e o número do novo e, depois da ilustração,
# o espaço de um float; na coluna e no float que continua, só as abas
# mudam. Ele vem depois dos três porque lê as marcas que eles deixam, e
# depois do bin/marcar-quebras.py, cujo ¶ ele pula ao procurar a linha
# em branco em volta do bloco apagado e ao pôr o espaço depois da
# ilustração; não compila o .tex, e o \DIFmovida, o \DIFmovidalegenda e
# o \DIFmovidafim que ele põe ficam fora da conferência das figuras.
#
# Quebra de parágrafo inserida ou removida: o latexdiff a trata como comando
# e não a marca. O bin/marcar-quebras.py, antes do filtro das figuras, põe
# um ¶ na cor da mudança onde a quebra entrou ou saiu, e pula as listagens
# e as figuras: recebe daqui o PICTUREENV, a que junta os literais da
# leitura do bin/saida_do_latexdiff.py. A quebra inserida continua quebrando o parágrafo, e a
# removida sai do PDF, com o ¶ no meio do parágrafo juntado; depois de um
# título, de uma tabela ou de uma lista, o \ifhmode cala o ¶.
#
# Glossário pós-textual e lista de siglas (ADR 0047 e ADR 0027): eles
# entram pelo \loadglsentries do preâmbulo, que o --flatten não expande, e
# o latexdiff não marca no PDF o que muda no preâmbulo; o TeX lia o
# glossario.tex e o siglas.tex do diretório em que compila, e o verbete
# mudado saía sem marca. O bin/glossario-no-latexdiff.py põe no lugar de
# cada linha os verbetes do arquivo do lado de NOVO, com a
# descrição mudada inteira duas vezes, a velha no fundo vermelho claro e a
# nova no verde claro, com as palavras mudadas no tom forte (no pdflatex,
# a velha em vermelho e a nova em azul), e com o título do verbete que
# entra ou sai inteiro no tom forte, quando ele tem o text e o sort. Ele
# lê os dois arquivos dos diretórios de VELHO e NOVO, e não das cópias do
# temporário, porque nelas o \emph e o \realce já foram trocados, e a troca
# só se desfaz no que sai do latexdiff.
#
# Lista de referências: o biblatex a monta na compilação, e a citação
# apagada, dentro do \DIFdel, conta como as outras; a referência cuja
# última citação saiu continuava na lista sem marca. O
# bin/bibliografia-no-latexdiff.py compara as chaves citadas nos dois
# lados, nos .tex originais de VELHO e NOVO, e pinta a referência que só
# o velho cita no fundo vermelho forte e a que só o novo cita no verde
# forte (no pdflatex, em vermelho e em azul), salvo com o \nocite{*} num
# dos lados, quando nenhuma se marca. As chaves que saíram vão também a
# um \nocite no preâmbulo: a citação apagada que o latexdiff põe num
# comentário %DIFDELCMD, como o \nocite apagado, não chega ao biblatex.
# A marca não passa pelo \DIFfundo, como o realce das listagens: o
# biblatex monta a referência aos pedaços, e o filtro usa a forma de
# declaração do \highLight, que vale até o fim do grupo da referência.
#
# Comandos de fonte (\emph, \textbf, \textit, \texttt): o latexdiff os
# divide como comandos de texto e pode casar a abertura de um \emph apagado
# com a de outro acrescentado parágrafos adiante, com um \par dentro do
# argumento, que não compila. O bin/fonte-no-latexdiff.py, antes do latexdiff,
# troca o termo simples por \TCCemph{termo}, um comando seguro que o
# latexdiff não divide (--append-safecmd), e depois devolve o nome.
#
# Rótulo trocado (\label na legenda de uma listagem, por exemplo): o
# latexdiff comenta o \label apagado, e o \ref do trecho apagado, que
# aponta para o rótulo velho, saía "??" ao lado do número novo. Dentro do
# \DIFdel (e do \DIFdelFL, que o chama), o \ref vale o \DIFrefapagado,
# definido no fim do preâmbulo: o rótulo que o .aux define dá o número, e
# o que falta, o nome do rótulo, em fonte de máquina de escrever. Quem
# decide se o rótulo existe é o LaTeX, e não um filtro do texto, que teria
# de separar o LaTeX ativo do literal (\verb, listagens, \label partido
# entre linhas); o que está num ambiente literal nunca chega a executar o
# \ref. Na primeira passada, sem o .aux, todo \ref apagado sai com o nome,
# como o \ref de fora sai "??". O \label velho reativado daria o número da
# legenda em que o latexdiff o comentou, que pode ser a de outro objeto.
# Fora do texto apagado, o \ref indefinido continua "??".
#
# Perguntas de pesquisa (\pergunta{p1}{QP}{enunciado}, ADR 0046): como
# comando que o latexdiff não conhece, a pergunta apagada ia para um
# comentário %DIFDELCMD, linha por linha, e o \glspl do enunciado, trocado
# pelo \DELglspl, saía do comentário com a chave do fim, que o TeX não
# fechava ("Too many }'s"). Declarado seguro (--append-safecmd), o
# \pergunta entra inteiro no \DIFdel e no \DIFadd: o enunciado que mudou
# sai como o rótulo apagado, com o balão do velho, e o acrescentado, com
# o do novo. No balão, uma string do PDF, o \DELgls... e o \ADDgls... fazem
# o que o \gls... correspondente faz ali; sem isso, o hyperref tiraria o
# comando ("Token not allowed in a PDF string"), e o balão mostraria o
# rótulo (dc) no lugar da sigla. A classe só redefine ali o \gls e o
# \glspl (\pdfstringdefDisableCommands), e o \Gls e o \Glspl continuam
# dando o rótulo, com ou sem o latexdiff.
#
# Linha da fonte (\fonte{...} da unemat-comp.cls): como comando que o
# latexdiff não conhece, a fonte velha ia para um comentário %DIFDELCMD e
# sumia do PDF, e só a nova aparecia, sem marca. Declarado comando de texto
# (--append-textcmd), ele fica fora da marca, e o argumento sai com as
# palavras apagadas e acrescentadas, como o texto corrido.
#
# Aspas (\enquote, do csquotes): pelo mesmo motivo, a citação que mudou
# ia inteira, a velha, para um comentário %DIFDELCMD, e a nova saía sem
# marca. Como comando de texto, a abertura de uma citação apagada pode
# casar com a de outra acrescentada, como no \emph. O
# bin/fonte-no-latexdiff.py troca as duas pontas do \enquote por marcas
# seguras sem argumento de texto, e as palavras da citação entram no
# latexdiff como texto corrido, no corpo e nas notas.
#
# Notas para o orientador (\notamudou e \notapergunta, no
# texto/latex/tcc.tex): pelo mesmo motivo, a nota que mudou por dentro ia
# inteira, a velha, para um comentário %DIFDELCMD, e a nova saía inteira e
# sem marca (a nota das rodadas da introdução, em 2026-11-24). Declaradas
# --append-context2cmd, elas ficam fora da marca, e as palavras mudadas
# do argumento saem marcadas dentro delas, na margem e no corpo
# ([inline]), como no \fonte, e a nota nova inteira sai com o texto do
# argumento marcado como o do corpo (o texto de um comando que o latexdiff
# não conhece, como o \linktexto, fica sem marca nos dois); a diferença é a
# nota apagada inteira, que continua no comentário, salvo a que tem sigla
# (abaixo). Como comando de texto, ela se executaria e, sem o
# bin/nota-no-latexdiff.py (abaixo), a apagada que abre um assunto
# ([list,prepend,caption=...]) entraria na lista de assuntos, e a que abre
# um assunto e trocou de cor entraria nela duas vezes. A nota apagada com
# uma sigla não fica toda no comentário: o CUSTOMDIFCMD o fecha no \gls, e
# o resto sai no texto, com uma chave solta (as notas do texto não têm
# sigla). O latexdiff casa as notas de um trecho mudado pelo nome do
# comando, e as palavras da apagada saíam apagadas dentro de outra nota,
# como a colada a ela: o bin/nota-no-latexdiff.py dá a cada nota, nos dois
# lados, um nome que só ela, as cópias dela e o par dela têm (o par: a
# velha e a nova do mesmo comando com pelo menos metade das palavras da
# mais curta na outra, na mesma ordem), e a apagada sem par nem cópia no
# lado novo não casa com nada. A nota reescrita quase por inteiro sai como
# apagada e nova.
# O \notaproxima fica de fora: ele não sai no PDF.
#
# Quando o argumento opcional da nota muda (o [acima=...], o [inline]),
# as duas aberturas diferentes cruzavam as marcas do latexdiff com a
# chave da nota. O bin/nota-no-latexdiff.py, antes do latexdiff, leva a
# opção para o começo do argumento, e a abertura fica igual nos dois
# lados; depois, a devolve. A opção mudada não sai marcada. Ele põe
# também, até o "depois", um comando logo após a chave que fecha a nota,
# à qual o latexdiff juntaria a palavra igual que vem depois dela.
set -euo pipefail
MOTOR=${3:-pdflatex}
case "$#:$MOTOR" in
  [23]:pdflatex | [23]:lualatex) ;;
  *) echo "uso: $0 VELHO.tex NOVO.tex [pdflatex|lualatex] >latexdiff.tex" >&2; exit 2 ;;
esac

# O bin/anotar-latexdiff.py lê o PICTUREENV desta linha, na forma
# PICT='PICTUREENV=...', para não pôr âncora dentro desses ambientes nem
# contar as palavras deles; o bin/figura-no-latexdiff.py, o
# bin/marcar-quebras.py e o bin/movida-no-latexdiff.py o recebem no pipe.
PICT='PICTUREENV=(?:picture|DIFnomarkup|minted|tikzpicture)[\w\d*@]*'
SIGLAS='CUSTOMDIFCMD=[gG]ls(?:pl)?(?![a-zA-Z])'

BIN=$(cd "$(dirname "$0")" && pwd)
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
copiar() {  # os .tex do diretório de $1 em $2, com os subdiretórios
  mkdir -p "$2"
  (cd "$(dirname "$1")" &&
    find . -path './aux-*' -prune -o -name '*.tex' -exec cp --parents -t "$2" {} +)
}
copiar "$1" "$TMP/velho"
copiar "$2" "$TMP/novo"
# A linha da fonte que o bin/listagens-org.el escrevia antes do \fonte,
# sozinha na linha, passa ao \fonte com o mesmo texto: o .tex exportado
# antes dele e o exportado depois dizem a mesma fonte, e a diferença de
# forma junta a fonte ao bloco do minted mudado, e o
# bin/listagem-no-latexdiff.py deixa de casar o par. Entre duas versões de
# antes do \fonte, a classe não o define, e o preâmbulo ganha (no awk
# abaixo) um \fonte que imprime a forma antiga. A troca vale só para a
# linha seguida de um \end{listing} ou de um \end{listing*}, onde o
# exportador a punha: na saída dele, o \end{minted} vem antes, e a linha
# que uma listagem mostra como código fica como está. O script não
# reconhece os ambientes literais: o código que mostre a linha seguida de
# um \end{listing} também se troca.
find "$TMP" -name '*.tex' -exec perl -0777 -i -pe '
    s/^\{\\centering\\small Fonte: (.*)\\par\}\n(?=\\end\{listing\*?\})/\\fonte{$1}\n/mg' {} +
# De dentro do temporário, para o erro dar o arquivo como ./velho/... ou
# ./novo/...: o lado do latexdiff, e depois dele o caminho a partir do tcc.tex.
(cd "$TMP" && find . -name '*.tex' -exec "$BIN/realce-no-latexdiff.py" antes {} +)
"$BIN/nota-no-latexdiff.py" antes "$TMP/velho" "$TMP/novo"
find "$TMP" -name '*.tex' -exec "$BIN/fonte-no-latexdiff.py" antes {} +
"$BIN/rodape-no-latexdiff.py" antes "$TMP/velho" "$TMP/novo"

comparar() {
  latexdiff --flatten --packages=biblatex --config="$PICT" --config="$SIGLAS" \
      --config=MAXCHANGESLETTER=0 --append-safecmd='TCC[a-z]+|pergunta' \
      --append-textcmd=fonte --append-context2cmd='nota(?:mudou|pergunta)(?:TCC[a-z]+)?' \
      "$TMP/velho/$(basename "$1")" "$TMP/novo/$(basename "$2")" >"$TMP/saida.tex"
}
# A nota de rodapé aberta que o latexdiff não casou volta ao \footnote, e a
# comparação se refaz, até ele casar todas as abertas
# (bin/rodape-no-latexdiff.py); cada volta fecha pelo menos uma.
comparar "$@"
soltas=$("$BIN/rodape-no-latexdiff.py" soltas <"$TMP/saida.tex")
while [ -n "$soltas" ]; do
  "$BIN/rodape-no-latexdiff.py" fechar "$soltas" "$TMP/velho" "$TMP/novo"
  comparar "$@"
  soltas=$("$BIN/rodape-no-latexdiff.py" soltas <"$TMP/saida.tex")
done

"$BIN/espaco-no-latexdiff.py" <"$TMP/saida.tex" |
  "$BIN/nota-no-latexdiff.py" depois |
  "$BIN/rodape-no-latexdiff.py" depois |
  "$BIN/fonte-no-latexdiff.py" depois |
  "$BIN/realce-no-latexdiff.py" depois |
  awk '/^\\begin\{document\}/ && !feito {
    print "%DIF FONTE DE ANTES DO \\fonte (bin/latexdiff-tcc.sh)"
    print "\\providecommand{\\fonte}[1]{{\\centering\\small Fonte: #1\\par}}"
    print "%DIF FIM DA FONTE"
    print "%DIF FUNDO NO LUALATEX (bin/latexdiff-tcc.sh)"
    print "\\usepackage{iftex}"
    print "\\ifLuaTeX"
    # O xcolor antes do luacolor: carregado depois, pelo tikz da moldura
    # dos filtros (a MOLDURA do bin/figura-no-latexdiff.py) num documento
    # que não o tem, ele muda a cor que o \highLight lê, e o LuaLaTeX para
    # na primeira marca, com um erro do lua-ul.
    print "\\usepackage{xcolor}"
    print "\\usepackage{luacolor,lua-ul}"
    # No modelo rgb, que o color do preâmbulo do latexdiff também conhece:
    # FDE4E4, F4A6A6, E2F5DF e 9EDB95, em HTML.
    print "\\definecolor{DIFdelclaro}{rgb}{0.992,0.894,0.894}"
    print "\\definecolor{DIFdelforte}{rgb}{0.957,0.651,0.651}"
    print "\\definecolor{DIFaddclaro}{rgb}{0.886,0.961,0.875}"
    print "\\definecolor{DIFaddforte}{rgb}{0.620,0.859,0.584}"
    # O fundo de todas as marcas, também as do glossário: a cor e o texto.
    print "\\providecommand{\\DIFfundo}[2]{{\\protect\\highLight[#1]{#2}}}"
    # \protected, como o \DIFdel do bloco da referência apagada: o
    # \MakeUppercase do título do \chapter da classe, no corpo e no
    # sumário, expandiria o \DIFadd e poria em maiúsculas o nome da cor
    # (DIFADDFORTE, que o xcolor não conhece). Sem expandir, ele põe em
    # maiúsculas só o texto marcado. \long, como o \renewcommand de antes:
    # o título de uma coluna do par lado a lado, marcado inteiro pelo
    # bin/par-no-latexdiff.py, pode ter um \par.
    print "\\protected\\long\\def\\DIFadd#1{\\DIFfundo{DIFaddforte}{#1}}"
    print "\\renewcommand{\\DIFdel}[1]{\\DIFfundo{DIFdelforte}{#1}}"
    print "\\providecommand{\\DIFaddsigla}[1]{\\DIFfundo{DIFaddforte}{#1}}"
    print "\\else"
    print "\\providecommand{\\DIFaddsigla}[1]{{\\protect\\color{blue}#1}}"
    print "\\fi"
    print "%DIF FIM DO FUNDO"
    # Depois do fundo, que redefine o \DIFdel no LuaLaTeX. Pelo \protected,
    # a legenda apagada vai assim ao .lof; o \DeclareRobustCommand deixaria
    # um comando interno, que o do bin/anotar-latexdiff.py, de mesmo nome,
    # redefine, e o \DIFdel chamaria a si mesmo. O \ifx guarda o \ref de
    # antes só no \DIFdel de fora, para o aninhado não ligar o \ref a ele
    # mesmo. O \DIFrefapagado também é \protected: a página que sai no
    # começo de um parágrafo aberto pelo \DIFdel sai dentro do grupo
    # dele, e o \write da legenda com um \ref, que o TeX expande na
    # saída da página, chamaria o \@ifstar, que não executa ali: na v0.13
    # contra a v0.12, o TeX parava no \@item da lista em volta.
    print "%DIF REFERENCIA APAGADA (bin/latexdiff-tcc.sh)"
    print "\\makeatletter"
    print "\\protected\\def\\DIFrefapagado{\\@ifstar{\\DIFref@apagado*}{\\DIFref@apagado{}}}"
    print "\\providecommand*{\\DIFref@apagado}[2]{%"
    print "  \\@ifundefined{r@#2}{\\texttt{\\detokenize{#2}}}{\\DIFref@ativo#1{#2}}}"
    print "\\let\\DIFdel@semref\\DIFdel"
    print "\\protected\\def\\DIFdel#1{{\\ifx\\ref\\DIFrefapagado\\else"
    print "  \\let\\DIFref@ativo\\ref\\let\\ref\\DIFrefapagado\\fi\\DIFdel@semref{#1}}}"
    print "\\makeatother"
    print "%DIF FIM DA REFERENCIA APAGADA"
    print "%DIF SIGLAS DO GLOSSARIES (bin/latexdiff-tcc.sh)"
    print "\\providecommand{\\ADDgls}[2][]{\\DIFaddsigla{\\gls[#1]{#2}}}"
    print "\\providecommand{\\ADDglspl}[2][]{\\DIFaddsigla{\\glspl[#1]{#2}}}"
    print "\\providecommand{\\ADDGls}[2][]{\\DIFaddsigla{\\Gls[#1]{#2}}}"
    print "\\providecommand{\\ADDGlspl}[2][]{\\DIFaddsigla{\\Glspl[#1]{#2}}}"
    # O \DIFglsusou do bin/glossario-no-latexdiff.py põe na lista o verbete
    # que saiu inteiro e que o texto apagado usava.
    print "\\providecommand{\\DIFglsusou}[1]{}"
    print "\\providecommand{\\DELgls}[2][]{\\DIFdel{\\glsentrytext{#2}}\\DIFglsusou{#2}}"
    print "\\providecommand{\\DELglspl}[2][]{\\DIFdel{\\glsentryplural{#2}}\\DIFglsusou{#2}}"
    print "\\providecommand{\\DELGls}[2][]{\\DIFdel{\\Glsentrytext{#2}}\\DIFglsusou{#2}}"
    print "\\providecommand{\\DELGlspl}[2][]{\\DIFdel{\\Glsentryplural{#2}}\\DIFglsusou{#2}}"
    # No balão do \pergunta, uma string do PDF, como o \gls... de lá.
    print "\\ifdefined\\pdfstringdefDisableCommands\\pdfstringdefDisableCommands{%"
    print "  \\def\\ADDgls{\\gls}\\def\\ADDglspl{\\glspl}\\def\\ADDGls{\\Gls}\\def\\ADDGlspl{\\Glspl}%"
    print "  \\def\\DELgls{\\gls}\\def\\DELglspl{\\glspl}\\def\\DELGls{\\Gls}\\def\\DELGlspl{\\Glspl}%"
    # Os sinais do csquotes que o bin/fonte-no-latexdiff.py põe, que o
    # csquotes não define nas strings do PDF.
    print "  \\def\\textooquote{\\textquotedblleft}\\def\\textcoquote{\\textquotedblright}%"
    print "  \\def\\textoiquote{\\textquoteleft}\\def\\textciquote{\\textquoteright}}\\fi"
    print "%DIF FIM DAS SIGLAS"
    feito = 1
  }
  { print }
  END { if (!feito) { print "latexdiff-tcc.sh: sem \\begin{document} na saída do latexdiff" > "/dev/stderr"; exit 1 } }' |
  "$BIN/glossario-no-latexdiff.py" "$(dirname "$1")/glossario.tex" \
    "$(dirname "$2")/glossario.tex" "$(dirname "$1")/siglas.tex" \
    "$(dirname "$2")/siglas.tex" |
  "$BIN/bibliografia-no-latexdiff.py" "$1" "$2" |
  "$BIN/listagem-no-latexdiff.py" --velho="$(cd "$(dirname "$1")" && pwd)" |
  "$BIN/par-no-latexdiff.py" --velho="$(cd "$(dirname "$1")" && pwd)" \
    --novo="$(cd "$(dirname "$2")" && pwd)" |
  "$BIN/tabela-no-latexdiff.py" --motor="$MOTOR" \
    --velho="$(cd "$(dirname "$1")" && pwd)" \
    "$(cd "$(dirname "$2")" && pwd)" "$BIN/../texto/latex" |
  "$BIN/marcar-quebras.py" "${PICT#PICTUREENV=}" |
  "$BIN/figura-no-latexdiff.py" --motor="$MOTOR" "${PICT#PICTUREENV=}" \
    "$(cd "$(dirname "$2")" && pwd)" "$BIN/../texto/latex" |
  "$BIN/movida-no-latexdiff.py" "${PICT#PICTUREENV=}"
