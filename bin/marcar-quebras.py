#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""marcar-quebras.py — põe um pilcrow (¶) na cor das mudanças onde o
latexdiff inseriu ou removeu uma quebra de parágrafo, e tira do PDF a
quebra removida.

    latexdiff ... | bin/marcar-quebras.py PICTUREENV >latexdiff.tex

O latexdiff troca a primeira linha em branco de cada sequência delas pelo
token \\PAR, que entra na comparação como comando, e o tira no fim
(latexdiff 1.4.0, sub postprocess, "remove all \\PAR tokens"): o \\PAR
apagado sai comentado, "%DIFDELCMD < " seguido de uma linha em branco e
de "%DIFDELCMD < %%%",
dentro do bloco \\DIFdelbegin...\\DIFdelend; o inserido sai como linha em
branco dentro do bloco \\DIFaddbegin...\\DIFaddend. Os dois quebram o
parágrafo no PDF, e nenhum dos dois ganha marca.

Os dois rastros têm em comum a linha em branco dentro de um bloco, e é só
ela que este filtro procura: fora dos ambientes literais (abaixo) e do
comment, o VERBATIMENV padrão do latexdiff, que o TCC não usa, o \\PAR,
com as linhas em branco que vêm junto dele, é a única fonte de linha em
branco num bloco. Ele põe, antes da primeira linha em branco de cada
sequência delas (o LaTeX lê a sequência como uma quebra só),
\\ifhmode\\DIFadd{\\P}\\fi ou \\ifhmode\\DIFdel{\\P}\\ \\fi (QUEBRA), também
nos blocos FL dos floats, porque o estilo de floats FLOATSAFE define
\\DIFaddFL como \\DIFadd: o ¶ sai na marca do texto acrescentado na
quebra inserida, no fim do parágrafo que ela fecha, e na do apagado na
removida, como as palavras (no LuaLaTeX, o fundo verde e o vermelho; no
pdflatex, azul e sublinhado, vermelho e riscado). Na removida, cada linha
em branco da sequência vira um "%", que não quebra nada, e o parágrafo
continua: o ¶ fica entre a última palavra
do parágrafo de antes e a primeira do de depois, no mesmo parágrafo, sem
quebra. Assim as quebras de parágrafo do texto corrido no PDF são as do
texto novo, nas duas direções. O \\ifhmode cala o ¶ onde a linha em
branco não fecha parágrafo algum, depois de um título, de uma tabela
ou de uma lista, em que o TeX está em modo vertical e o ¶ sairia
sozinho numa linha. As linhas em branco fora
dos blocos e tudo antes
do \\begin{document}, onde o preâmbulo do latexdiff define os próprios
comandos, ficam como estão, e as de dentro de um ambiente do
PICTUREENV que o bin/latexdiff-tcc.sh passa (a listagem minted, a figura
tikzpicture ou picture, o DIFnomarkup) ou de um ambiente literal da
leitura do bin/saida_do_latexdiff.py (o verbatim, o lstlisting, os do
fancyvrb) não ganham
¶, porque nele a linha em branco é texto do código, ou nada, entre dois
caminhos da figura, onde o ¶ quebraria o TikZ. Vale para o ambiente do
PICTUREENV inserido inteiro e para o apagado inteiro, cujas linhas o
latexdiff comenta uma a uma com "%DIFDELCMD < "; a em branco sai como um
"%DIFDELCMD < " vazio seguido de uma linha crua. No apagado, essa linha
crua seria um \\par, que quebra o parágrafo se o TeX estiver num, e vira
outro "%DIFDELCMD < " vazio: o bin/figura-no-latexdiff.py tira esse
prefixo de cada linha para mostrar a figura velha, e o corpo dela sai
igual ao que saía sem este filtro.
O \\begin e o \\end de um deles depois de um "%" que abre
comentário não contam, no texto e nas linhas da listagem ou da figura
apagada; contam os que o latexdiff comenta com "%DIFDELCMD < ", os da
listagem ou da figura apagada. A marca de bloco conta só fora de
comentário e de literal, e o bloco é o da leitura: a marca que abre
seguida da que fecha.

Por que um filtro (decisão de 2026-10-08, tarefa tcc-vgl): nenhuma opção
do latexdiff marca a quebra no lugar dela, porque o \\PAR nunca entra em
\\DIFadd nem em \\DIFdel, e o estilo CULINECHBAR (--type=CULINECHBAR) só
põe barra nesses dois comandos (testado em 2026-10-08); o subtipo MARGIN
marca na margem o começo de cada bloco fora dos floats, com o tipo dele
(a[ ou d[, e m[ no ambiente literal mudado), e o fim, com um ], sem
dizer que a mudança é uma quebra.
Uma palavra invisível no fim de
cada parágrafo dos .tex de entrada usaria só o comportamento documentado
do latexdiff, mas pediria uma cópia das duas árvores de .tex antes de cada
latexdiff, porque o --flatten lê os \\input do disco; desde 2026-10-10, o
bin/latexdiff-tcc.sh faz essa cópia, que vai ao passo "antes" do realce
e, desde 2026-10-15, também ao dos comandos de fonte, e esse custo
deixou de existir sem que a escolha do filtro fosse revista. O custo: o
filtro
depende da forma dos dois rastros, um detalhe interno do latexdiff que o
bin/test_marcar_quebras.py fixa com trechos da saída do 1.4.0 e outros
construídos sobre o rastro dela; uma versão
que mudar o rastro pode deixar de marcar e de fundir, sem erro.

Por que fundir os parágrafos da quebra removida (decisão do autor de
2026-11-11): até então a linha em branco ficava, com o ¶ no fim do
parágrafo de antes, e a frase que passou a fechar um parágrafo saía no PDF
como um parágrafo próprio, com o ¶ na linha de cima ou na página
anterior. Com a fusão, o parágrafo apagado inteiro sai na marca do apagado
dentro do vizinho, junto do ¶ que os separava, quando o latexdiff apaga uma das duas
quebras dele e mantém a outra.
"""
import re
import sys

import saida_do_latexdiff as sd

# De cada bloco, o ¶ que entra antes da sequência de linhas em branco e o
# que fica no lugar de cada uma delas (None: a própria linha). O ¶ da
# quebra removida leva o espaço que o separa da palavra seguinte, no mesmo
# parágrafo: o TeX não lê como espaço o fim da linha depois do \fi nem o
# espaço depois do \DIFdelend. O espaço de antes dele vem, na saída do
# latexdiff 1.4.0, do fim da última linha de texto antes do \PAR: fora do
# bloco, ou dentro do \DIFdel, quando o latexdiff a apaga junto.
QUEBRA = {"add": ("\\ifhmode\\DIFadd{\\P}\\fi\n", None),
          "del": ("\\ifhmode\\DIFdel{\\P}\\ \\fi\n", "%\n")}


def ambientes_literais(picturenv):
    """O \\begin e o \\end dos ambientes em que a linha em branco é texto,
    ou nada: os do PICTUREENV, a regex que o bin/latexdiff-tcc.sh passa
    (a linha PICT=), e os do VERBATIMLINEENV padrão do latexdiff 1.4.0
    (lstlisting e verbatim, latexdiff --show-config). Este filtro lê pela
    leitura do bin/saida_do_latexdiff.py; a regex fica para o
    bin/movida-no-latexdiff.py, que ainda a usa pelo
    bin/figura-no-latexdiff.py."""
    return re.compile(r"\\(begin|end)\{(?:%s|verbatim\*?|lstlisting)\}" % picturenv)


def marcar(tex, picturenv):
    """O .tex com os marcadores de quebra de parágrafo; picturenv é a regex
    do PICTUREENV. O bloco de cada linha em branco, o literal e o ambiente
    do PICTUREENV em volta dela vêm da leitura do
    bin/saida_do_latexdiff.py."""
    leitura = sd.ler(tex)
    if leitura is None:
        return tex
    quadros = leitura.ambientes(picturenv)

    def protegida(k):  # o literal ou o ambiente do PICTUREENV em volta de k
        return leitura.literal_em(k) or next(
            (a for a in quadros if a.inicio <= k < a.fim), None)

    k = leitura.desde
    saida = [tex[:k]]
    branca = False  # se a linha anterior era em branco: a sequência é uma quebra só
    for linha in re.findall(r"[^\n]*\n|[^\n]+\Z", tex[k:]):
        inicio, k = k, k + len(linha)
        if linha.strip():
            branca = False
            saida.append(linha)
            continue
        bloco = leitura.bloco_em(inicio)
        ambiente = protegida(inicio)
        if bloco and not ambiente:
            marca, troca = QUEBRA[bloco.lado]
            if not branca:
                saida.append(marca)
            linha = troca or linha
        elif bloco and bloco.lado == "del" and ambiente.apagado:
            linha = "%DIFDELCMD < \n"
        branca = True
        saida.append(linha)
    return "".join(saida)


def main():
    if len(sys.argv) != 2:
        sys.exit("uso: marcar-quebras.py PICTUREENV <latexdiff.tex >saida.tex")
    tex = sys.stdin.buffer.read().decode("utf-8", "surrogateescape")
    saida = marcar(tex, sys.argv[1])
    sys.stdout.buffer.write(saida.encode("utf-8", "surrogateescape"))


if __name__ == "__main__":
    main()
