#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""tabela-no-latexdiff.py — põe na moldura do float a tabela nova e a apagada.

    latexdiff ... | bin/tabela-no-latexdiff.py [--motor=pdflatex|lualatex] \\
        [--velho=DIR] [DIR...] >latexdiff.tex

O latexdiff marca a tabela que muda célula a célula, mas a tabela inteira
nova sai como uma tabela que não mudou, só com as palavras marcadas pelo
\\DIFaddFL, e a apagada sai em comentários %DIFDELCMD <: no PDF, sobram a
legenda e as palavras das células, soltas no texto. Este filtro põe o
tabular da nova na moldura do float novo, "tabela nova", e tira o da
apagada do comentário, com as palavras no \\DIFdelFL que o latexdiff
deixou, na moldura do float apagado, "tabela apagada", onde estava, fora
do float, como a figura apagada do bin/figura-no-latexdiff.py. A moldura
usa a MOLDURA desse filtro, a mesma da figura e da listagem sem par (a
linha tracejada, as cores e a aba do rótulo na margem direita, com a
folga da figura, 0,4pt menor que a da listagem sem par, que soma a linha
do quadro do minted), desenhada aqui na largura da linha, ou na da
tabela, se ela for mais larga, com a folga em cima e embaixo (escolhas
do autor em 2026-11-16). Na nova, a moldura flutua por cima do
tabular, e a tabela toma a mesma altura que sem o latexdiff; a apagada,
fora do float, abre o lugar da folga (pedido do autor de 2026-11-16).

A tabela nova é o tabular, tabular* ou tabularx cujo \\begin é comando
(pela leitura do bin/saida_do_latexdiff.py: não é comentário, código
apagado, código em linha nem exemplo num ambiente literal) e que está
inteiro num bloco
acrescentado: a marca antes do \\begin é um \\DIFaddbegin (com ou sem o
FL), e a primeira depois dele, o \\DIFaddend, vem depois do \\end. A
apagada é o mesmo tabular em comentários %DIFDELCMD <, inteiro num bloco
apagado; volta tirando o prefixo de cada linha, e as palavras ficam no
\\DIFdelFL, salvo a com %DIFAUXCMD (abaixo). A tabela que só mudou
algumas células fica como veio.

O custo: o filtro lê o rastro do latexdiff 1.4.0, como os outros. A
apagada com uma linha %DIFAUXCMD dentro do tabular (o comando de texto
que o latexdiff abre de novo fora do comentário, como o \\textbf de uma
célula) não sai tirando o prefixo, que deixaria as chaves
desequilibradas. O tabular aninhado em outro se acha pelo \\end do mesmo
nível. O que envolvia o tabular (um \\resizebox, um \\small antes) não
volta na apagada: achá-lo no .tex velho pediria ler os argumentos de
cada comando como o TeX os lê.

Com o --velho=DIR, o diretório do .tex velho, que o
bin/latexdiff-tcc.sh passa, o filtro procura lá o float da apagada com
%DIFAUXCMD pelo \\label dele (o rotulo_do_float() e o float_na_fonte()
do bin/saida_do_latexdiff.py) e, se o float tem um tabular só, do mesmo
ambiente e com a primeira linha igual à do comentário, a apagada sai
inteira de lá, sem as palavras no \\DIFdelFL. Sem o --velho, sem um
float de rótulo único no .tex velho ou com outro tabular, ela fica no
comentário, com um aviso no stderr.

A apagada volta com o preâmbulo da versão nova, e o que saiu dele (um
\\newcolumntype, um comando) pode deixá-la sem compilar; a nova, na
moldura, vira argumento de comando, e um \\verb numa célula não compila
ali. Por isso, como o bin/figura-no-latexdiff.py, o filtro compila o .tex
com as tabelas no motor do --motor (o pdflatex, se ele falta), com os
DIR no TEXINPUTS, pelo compilador() daquele filtro. Se não compila e o
.tex sem elas compila, cada tabela num documento só com ela, e o .tex
com as que passaram, de novo; a que não compila fica como o latexdiff a
deixou, com um aviso no stderr, e, se as que passaram ainda não
compilam juntas, o .tex sai como veio. O .tex que não compila nem sem
elas sai com elas, porque o erro é de outro lugar; sem o motor, nada se
confere, e o .tex sai como veio. São uns 4,3 s no pdflatex (a medida daquele filtro,
de 2026-10-29) a cada .tex com tabela inteira nova ou apagada, e mais
quando a compilação falha.
"""
import re
import sys

import saida_do_latexdiff as sd


DOCUMENTO = re.compile(r"(?m)^\\begin\{document\}")
AMBIENTE = r"tabular\*?|tabularx"
NOVA = re.compile(r"\\begin\{(%s)\}" % AMBIENTE)
# O \begin comentado, desde o prefixo do comentário; o que vem antes dele
# na mesma linha (o \DIFdelbegin, o espaço) fica fora.
APAGADA = re.compile(r"(?m)%%DIFDELCMD < [ \t]*\\begin\{(%s)\}" % AMBIENTE)
PREFIXO = "%DIFDELCMD < "

PREAMBULO = r"""%DIF TABELAS (bin/tabela-no-latexdiff.py)
\newsavebox\DIFmolduracaixa
\newdimen\DIFmolduratm \newdimen\DIFmolduratx
% A moldura da tabela inteira nova ou apagada: o tabular centrado na
% linha, como no \centering do float, e a moldura por cima dele, sem
% ocupar lugar (overlay), para a tabela nova tomar a mesma altura que
% sem o latexdiff; a apagada, fora do float (\ifDIFmolduraflutua falso),
% abre em cima e embaixo o lugar da folga. A moldura
% vai na largura da linha, ou na da tabela, se ela for mais larga,
% centrada nela, com a folga em cima e embaixo, e a linha tracejada por
% dentro. A origem do desenho é o fim do tabular, na linha de base.
\newcommand{\DIFmolduradatabela}[3]{%
  \sbox\DIFmolduracaixa{#3}%
  \par
  \ifDIFmolduraflutua\else
    \vspace{\DIFmolduraesp}%
  \fi
  \noindent\makebox[\linewidth]{\usebox\DIFmolduracaixa%
    \DIFmolduratm=\dimexpr\wd\DIFmolduracaixa/2\relax%
    \ifdim\DIFmolduratm<.5\linewidth \DIFmolduratm=.5\linewidth\fi%
    \DIFmolduratx=\dimexpr\DIFmolduratm-\wd\DIFmolduracaixa/2\relax%
    \begin{tikzpicture}[overlay, baseline=0pt]
      \draw[DIFmoldura, color=#1]
        ({\DIFmolduraespessura/2-\wd\DIFmolduracaixa-\DIFmolduratx},{\DIFmolduraespessura/2-\dp\DIFmolduracaixa-\DIFmolduraesp})
        rectangle ({\DIFmolduratx-\DIFmolduraespessura/2},{\ht\DIFmolduracaixa+\DIFmolduraesp-\DIFmolduraespessura/2});
      \DIFmolduraaba{({\DIFmolduratx},{\ht\DIFmolduracaixa+\DIFmolduraesp})}{#1}{#2}
    \end{tikzpicture}}\par
  \ifDIFmolduraflutua\else\vspace{\DIFmolduraesp}\fi}
%DIF FIM DAS TABELAS
"""


def moldura(cor, rotulo, tabular, flutua=True):
    """A tabela na moldura; a apagada, fora do float, com flutua=False."""
    chamada = f"\\DIFmolduradatabela{{{cor}}}{{{rotulo}}}{{%\n{tabular}}}"
    if flutua:
        return chamada + "%\n"
    return "{\\DIFmolduraflutuafalse" + chamada + "}%\n"


def restaurar(linhas):
    """As linhas comentadas sem o prefixo do latexdiff, ou None se uma
    delas tem um %DIFAUXCMD."""
    if any("%DIFAUXCMD" in linha for linha in linhas):
        return None
    return [linha.replace(PREFIXO, "", 1) for linha in linhas]


def da_fonte(primeira, nome, velho, leitura, k):
    """O tabular apagado de k como está no .tex velho, do \\begin ao fim
    do \\end, ou None, quando não dá para achá-lo lá. O tabular está num float com
    um \\label só, e o .tex velho, em velho, tem um float só com ele
    (rotulo_do_float() e float_na_fonte() do bin/saida_do_latexdiff.py),
    com um tabular só, do mesmo ambiente, cuja primeira linha é a do
    comentário (primeira, com o prefixo do latexdiff)."""
    if velho is None:
        return None
    rotulo = sd.rotulo_do_float(leitura, k)
    achado = rotulo and sd.float_na_fonte(velho, rotulo)
    if not achado:
        return None
    tabulares = [a for a in achado.ambientes(AMBIENTE) if not a.apagado]
    if len(tabulares) != 1 or tabulares[0].nome != nome:
        return None
    tabular = tabulares[0]
    linha = achado.tex[tabular.inicio:].split("\n", 1)[0]
    if linha.strip() != primeira.removeprefix(PREFIXO).strip():
        return None
    return achado.tex[tabular.inicio:tabular.fim]


def tabelas(tex, compila, velho=None):
    """O .tex com as tabelas inteiras novas e apagadas na moldura, e o
    preâmbulo delas, se houver alguma; compila é a do compilador() do
    bin/figura-no-latexdiff.py, e velho, o diretório do .tex velho, de
    onde vem a apagada com %DIFAUXCMD (da_fonte())."""
    inicio = DOCUMENTO.search(tex)
    if not inicio:
        return tex
    k = inicio.start()
    corpo = tex[k:]
    leitura = sd.ler(corpo, desde=0)
    fins = {a.inicio: a.fim for a in leitura.ambientes(AMBIENTE, apagado=False)}
    apagados = {a.inicio: a for a in leitura.ambientes(AMBIENTE) if a.apagado}
    trocas = []  # (início, fim, texto novo)

    for m in NOVA.finditer(corpo):
        if not leitura.comando(m.start()):
            continue
        fim = fins.get(m.start())
        if fim is not None and leitura.dentro(m.start(), fim, "add"):
            trocas.append((m.start(), fim, moldura(
                "DIFmolduranova", "tabela nova", corpo[m.start():fim])))

    for m in APAGADA.finditer(corpo):
        if not leitura.comeca(m.start(), *sd.COMENTARIOS):
            continue
        # As linhas do \begin ao \end comentado do mesmo nível: a primeira a
        # partir dele, e a última inteira. As sem o prefixo (as palavras no
        # \DIFdelFL) vão junto, e só o código comentado conta o nível.
        ambiente = apagados.get(m.end() - len("\\begin{%s}" % m[1]))
        if ambiente is None:
            continue
        fim = corpo.find("\n", ambiente.fim)
        fim = len(corpo) if fim < 0 else fim
        linhas = corpo[m.start():fim].split("\n")
        regex = re.compile(r"\\(begin|end)\{%s\}" % re.escape(m[1]))
        if not leitura.dentro(m.start(), fim, "del"):
            continue
        # O que vem depois do último \end do ambiente, na última linha,
        # volta ao comentário.
        ultima = linhas[-1]
        corte = [x for x in regex.finditer(ultima) if x[1] == "end"][-1].end()
        resto = ultima[corte:]
        linhas[-1] = ultima[:corte]
        restauradas = restaurar(linhas)
        if restauradas is not None:
            tabular = "\n".join(restauradas)
        elif (fonte := da_fonte(linhas[0], m[1], velho, leitura, m.start())):
            tabular = fonte
        else:
            print("tabela-no-latexdiff.py: tabela apagada com %DIFAUXCMD; "
                  f"fica no comentário: {linhas[0][:60]}", file=sys.stderr)
            continue
        texto = moldura("DIFmolduraapagada", "tabela apagada", tabular, flutua=False)
        if resto.strip():
            texto += PREFIXO + resto
        trocas.append((m.start(), fim, texto.rstrip("\n")))

    if not trocas:
        return tex
    trocas.sort()
    figura = sd.script("figura-no-latexdiff")
    preambulo = tex[:k] + figura.MOLDURA + PREAMBULO

    def documento(aceitas):  # o .tex com as tabelas aceitas na moldura
        partes, feito = [], 0
        for a, b, texto in aceitas:
            if a < feito:
                continue
            partes += [corpo[feito:a], texto]
            feito = b
        return preambulo + "".join(partes) + corpo[feito:]

    def testavel(texto):  # com a \difancora, como o filtro das figuras
        i = DOCUMENTO.search(texto).start()
        return texto[:i] + figura.DIFANCORA + texto[i:]

    def sozinha(texto):  # o documento só com a tabela
        return testavel(preambulo + "\\begin{document}\n" + texto
                        + "\n\\end{document}\n")

    # Primeiro, o .tex com todas as tabelas. Se não compila e o .tex sem
    # elas compila, cada tabela num documento só com ela, e o .tex com as
    # que passaram, de novo. O .tex que não compila nem sem elas sai com
    # elas, porque o erro é de outro lugar.
    compilou = compila(testavel(documento(trocas)))
    if compilou is None:  # sem o motor, nada se confere: sai como veio
        return tex
    if compilou or not compila(testavel(tex)):
        return documento(trocas)
    aceitas = []
    for troca in trocas:
        if compila(sozinha(troca[2])):
            aceitas.append(troca)
        else:
            print("tabela-no-latexdiff.py: não compila; fica como o latexdiff a "
                  "deixou: " + corpo[troca[0]:troca[1]].split("\n")[0][:80],
                  file=sys.stderr)
    if aceitas and compila(testavel(documento(aceitas))):
        return documento(aceitas)
    print("tabela-no-latexdiff.py: o .tex não compila com as tabelas; sai sem "
          "elas", file=sys.stderr)
    return tex


def main():
    args = sys.argv[1:]
    figura = sd.script("figura-no-latexdiff")
    motor = "pdflatex"
    if args and args[0].startswith("--motor="):
        motor = args.pop(0).removeprefix("--motor=")
    velho = None
    if args and args[0].startswith("--velho="):
        velho = args.pop(0).removeprefix("--velho=")
    if motor not in figura.MOTORES:
        sys.exit("uso: tabela-no-latexdiff.py [--motor=pdflatex|lualatex] "
                 "[--velho=DIR] [DIR...] <latexdiff.tex >saida.tex")
    tex = sys.stdin.buffer.read().decode("utf-8", "surrogateescape")
    try:
        saida = tabelas(tex, figura.compilador(args, motor), velho)
    except Exception as erro:  # o filtro com defeito não derruba o latexdiff
        print("tabela-no-latexdiff.py: %r; as tabelas saem como o latexdiff "
              "as deixou" % erro, file=sys.stderr)
        saida = tex
    sys.stdout.buffer.write(saida.encode("utf-8", "surrogateescape"))


if __name__ == "__main__":
    main()
