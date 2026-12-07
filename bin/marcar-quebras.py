#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""marcar-quebras.py — põe um pilcrow (¶) na cor das mudanças onde o
latexdiff inseriu ou removeu uma quebra de parágrafo, e tira do PDF a
quebra removida; depois de parágrafos apagados inteiros que seguem um
parágrafo aberto, as quebras do PDF ficam onde o texto novo quebra,
salvo as exceções de abaixo.

    latexdiff ... | bin/marcar-quebras.py PICTUREENV >latexdiff.tex

O latexdiff troca a primeira linha em branco de cada sequência delas pelo
token \\PAR, que entra na comparação como comando, e o tira no fim
(latexdiff 1.4.0, sub postprocess, "remove all \\PAR tokens"): o \\PAR
apagado sai comentado, "%DIFDELCMD < " seguido de uma linha em branco e
de "%DIFDELCMD < %%%",
dentro do bloco \\DIFdelbegin...\\DIFdelend; o inserido sai como linha em
branco dentro do bloco \\DIFaddbegin...\\DIFaddend. Os dois quebram o
parágrafo no PDF, e nenhum dos dois ganha marca.

Os dois rastros têm em comum a linha em branco dentro de um bloco, e é
por ela que este filtro acha as quebras mudadas: fora dos ambientes literais (abaixo) e do
comment, o VERBATIMENV padrão do latexdiff, que o TCC não usa, o \\PAR,
com as linhas em branco que vêm junto dele, é a única fonte de linha em
branco num bloco. Ele põe, salvo na troca (abaixo), antes da primeira
linha em branco de cada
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
quebra (antes do apagado, quando, com um parágrafo aberto, a quebra que
fica vai para o fim dos parágrafos apagados inteiros, abaixo). Assim as quebras de parágrafo do texto corrido no PDF são as do
texto novo, nas duas direções. O \\ifhmode cala o ¶ onde a linha em
branco não fecha parágrafo algum, depois de um título, de uma tabela
ou de uma lista, em que o TeX está em modo vertical e o ¶ sairia
sozinho numa linha. As linhas em branco fora
dos blocos, menos a que o latexdiff mantém antes de parágrafos apagados
inteiros e as que são da mesma quebra que ela (abaixo), e
tudo antes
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

O vizinho é o de antes, quando há um parágrafo aberto (2026-12-06):
quando o latexdiff mantém a linha em branco de antes dos parágrafos
apagados inteiros e apaga as quebras deles, o primeiro texto da versão
nova depois dela só vem depois de quebras apagadas, e a
quebra_depois_do_bloco() leva a mantida para a última delas, para o
parágrafo seguinte abrir no PDF onde abre no texto novo, e não com o
apagado no começo dele. Quem decide é o TeX, pelo modo em que está na linha em branco
mantida: com um parágrafo aberto, o ¶ sai ali, e a última quebra
apagada é um \\par; depois de um título, de uma tabela ou de uma lista,
a linha em branco mantida dá o \\par dela, e o apagado se funde ao de
depois, com o ¶ na última quebra apagada. O float
apagado ao lado da linha em branco mantida a deixa como está, pelo
bin/movida-no-latexdiff.py (o docstring da função diz os outros casos).
"""
import dataclasses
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
    # As linhas em branco do texto, fora dos blocos e nos blocos, em
    # Branca, para a quebra_depois_do_bloco()
    brancas = []
    branca = False  # se a linha anterior era em branco: a sequência é uma quebra só
    for linha in re.findall(r"[^\n]*\n|[^\n]+\Z", tex[k:]):
        inicio, k = k, k + len(linha)
        if linha.strip():
            branca = False
            saida.append(linha)
            continue
        bloco = leitura.bloco_em(inicio)
        ambiente = protegida(inicio)
        marca = None
        if bloco and not ambiente:
            pilcrow, troca = QUEBRA[bloco.lado]
            if not branca:
                marca = len(saida)
                saida.append(pilcrow)
            linha = troca or linha
        elif bloco and bloco.lado == "del" and ambiente.apagado:
            linha = "%DIFDELCMD < \n"
        if not ambiente:
            brancas.append(Branca(inicio, k, bloco, len(saida), marca))
        branca = True
        saida.append(linha)
    quebra_depois_do_bloco(leitura, saida, brancas)
    return "".join(saida)


@dataclasses.dataclass(frozen=True)
class Branca:
    """Uma linha em branco do texto, fora de literal e de ambiente do
    PICTUREENV: inicio e fim no .tex; o bloco da leitura em que está
    (sd.Bloco, ou None fora deles); o índice dela na saída do marcar(); e o
    índice do ¶ que entrou antes dela, na primeira linha em branco da
    sequência num bloco (None nas outras)."""
    inicio: int
    fim: int
    bloco: object
    indice: int
    marca: object


# O que entra no lugar da linha em branco mantida (ANTES) e da última
# quebra apagada antes do texto da versão nova (FIM), para o TeX decidir:
# com um parágrafo aberto, o ¶ sai ali, e a quebra do fim é um \par; em
# modo vertical (depois de um título, de uma tabela ou de uma lista), sai
# ali o \par da linha em branco, que o \@doendpe do LaTeX espera depois de
# uma lista para devolver o recuo ao parágrafo seguinte, e a do fim é o ¶
# da quebra removida, como sem a troca. O \P aparece uma vez só, no \gdef, porque o
# bin/anotar-latexdiff.py conta os parágrafos que saíram pelos \P dos
# \DIFdel.
ANTES = ("\\gdef\\DIFquebrafim{\\ifhmode\\DIFdel{\\P}\\ \\fi}"
         "\\ifhmode\\DIFquebrafim\\global\\let\\DIFquebrafim\\par"
         "\\else\\par\\fi\n")
FIM = "\\DIFquebrafim\n"
FIM_DO_DOCUMENTO = re.compile(r"\\end\{document\}")


def quebra_depois_do_bloco(leitura, saida, brancas):
    """Leva a quebra que o latexdiff mantém antes dos parágrafos apagados
    inteiros para a última quebra apagada antes do texto da versão nova:
    onde uma linha em branco fora dos blocos vem seguida só de quebras
    apagadas (com o texto apagado, as marcas, os comentários e o código
    apagado no meio) até o primeiro texto da versão nova. Sem isso, a
    fusão da quebra apagada põe o texto apagado no começo do parágrafo
    seguinte, que no texto novo abre na linha em branco mantida, e o PDF
    tira dele o começo de parágrafo. Com isso, a linha em branco mantida
    vira o ANTES, e o ¶ da última quebra apagada, o FIM: num parágrafo
    aberto, o apagado sai no fim dele, depois do ¶, e o seguinte abre
    onde abre no texto novo; em modo vertical, o apagado se funde ao
    parágrafo seguinte, com o ¶ na última quebra apagada.

    O que não põe nada no PDF é transparente dos dois lados do apagado:
    as linhas em branco fora dos blocos entre as quais só há
    comentários, marcas e código apagado contam como uma quebra, como o
    TeX as lê, e também as que vêm depois de uma quebra apagada só
    com isso entre as duas, onde o latexdiff põe no fim do \\DIFdelend o
    comentário que fica e mantém a linha em branco depois dele; na versão
    nova, elas são da mesma quebra que a mantida. O ANTES vai na
    primeira, a que fecha o parágrafo aberto, e as outras saem: antes
    delas só há o fim de um comentário, de uma linha de código apagado
    ou de uma marca, depois do qual o TeX não lê espaço, e um "%" no
    lugar ficaria entre o \\DIFdelend e o \\DIFaddbegin que o
    bin/figura-no-latexdiff.py junta quando só há espaço entre os dois.
    Cada linha em branco entra numa troca só: a mantida que já entrou na
    troca de outra, entre dois apagados, não ganha outro ANTES.

    O \\end{document} não é texto da versão nova: o apagado no fim do
    documento não tem parágrafo seguinte a abrir. Fica como está a linha
    em branco que vem seguida de uma quebra inserida ou de outra linha em
    branco mantida antes do texto, com texto apagado entre ela e a quebra
    de antes, ou de uma quebra apagada num bloco FL,
    e a que tem um float apagado ao lado, sem texto da versão nova entre
    os dois: o bin/movida-no-latexdiff.py procura a linha em branco em
    volta do bloco apagado do float, como parágrafo novo. Muda saida no
    lugar."""
    tex = leitura.tex
    fim = [(m.start(), len(tex)) for m in FIM_DO_DOCUMENTO.finditer(tex, leitura.desde)
           if leitura.comeca(m.start(), "comando")][:1]

    def novo(a, b):  # se de a a b há texto da versão nova
        return leitura.tem_texto(a, b, pular=("del",), ignorar=fim)

    floats = [b for b in leitura.blocos if b.lado == "del" and any(
        b.dentro <= a.inicio < b.ate for a in leitura.ambientes(sd.FLOAT))]

    def perto_de_float(s):  # um float apagado ao lado, sem texto novo entre os dois
        return any(not novo(f.fim, s[0].inicio) if f.fim <= s[0].inicio
                   else not novo(s[-1].fim, f.inicio) for f in floats)

    def nada(a, b):  # se de a a b nada sai no PDF: comentários, marcas, código apagado
        return not leitura.tem_texto(a, b)

    # As linhas em branco seguidas, do mesmo bloco; fora dos blocos, também
    # as separadas só pelo que não sai no PDF, que o TeX lê como uma quebra só.
    sequencias = []
    for b in brancas:
        if sequencias and sequencias[-1][-1].bloco == b.bloco and (
                sequencias[-1][-1].fim == b.inicio or b.bloco is None
                and nada(sequencias[-1][-1].fim, b.inicio)):
            sequencias[-1].append(b)
        else:
            sequencias.append([b])
    # Cada sequência entra numa troca só: a que sai pula as sequências que
    # usou, e nenhuma delas volta a ser examinada como mantida.
    i = 0
    while i < len(sequencias):
        mantida, i = sequencias[i], i + 1
        if mantida[0].bloco is not None:
            continue
        # A última quebra apagada antes do texto novo, e as linhas mantidas
        # que vêm depois de uma quebra apagada só com o que não sai no PDF
        # entre as duas: na versão nova, elas são da mesma quebra que a mantida.
        ultima, juntas, k, usadas = None, [], mantida[-1].fim, i
        for n in range(i, len(sequencias)):
            s = sequencias[n]
            if novo(k, s[0].inicio):
                break
            if s[0].bloco is None and ultima is not None and nada(k, s[0].inicio):
                juntas += s
            elif s[0].bloco is None or s[0].bloco.lado != "del" or s[0].bloco.fl:
                ultima = None
                break
            else:
                ultima = s
            k, usadas = s[-1].fim, n + 1
        else:
            if not novo(k, len(tex)):
                ultima = None
        if ultima is None or ultima[0].marca is None or perto_de_float(mantida):
            continue
        for j, b in enumerate(mantida + juntas):
            saida[b.indice] = ANTES + QUEBRA["del"][1] if j == 0 else ""
        saida[ultima[0].marca] = FIM
        i = usadas


def main():
    if len(sys.argv) != 2:
        sys.exit("uso: marcar-quebras.py PICTUREENV <latexdiff.tex >saida.tex")
    tex = sys.stdin.buffer.read().decode("utf-8", "surrogateescape")
    saida = marcar(tex, sys.argv[1])
    sys.stdout.buffer.write(saida.encode("utf-8", "surrogateescape"))


if __name__ == "__main__":
    main()
