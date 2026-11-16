#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""tabela-no-latexdiff.py — põe na moldura do float a tabela nova e a apagada.

    latexdiff ... | bin/tabela-no-latexdiff.py [--motor=pdflatex|lualatex] \\
        [DIR...] >latexdiff.tex

O latexdiff marca a tabela que muda célula a célula, mas a tabela inteira
nova sai como uma tabela que não mudou, só com as palavras marcadas pelo
\\DIFaddFL, e a apagada sai em comentários %DIFDELCMD <: no PDF, sobram a
legenda e as palavras das células, soltas no texto. Este filtro põe o
tabular da nova na moldura do float novo, "tabela nova", e tira o da
apagada do comentário, com as palavras no \\DIFdelFL que o latexdiff
deixou, na moldura do float apagado, "tabela apagada", onde estava, fora
do float, como a figura apagada do bin/figura-no-latexdiff.py. A moldura
usa a MOLDURA desse filtro, a mesma da figura e da listagem sem par (a
linha tracejada, as cores, a folga e a aba do rótulo na margem direita),
desenhada aqui na largura da linha, ou na da tabela, se ela
for mais larga, com a folga em cima e embaixo (escolhas do autor em
2026-11-16). Na nova, a moldura flutua por cima do tabular, e a tabela
toma a mesma altura que sem o latexdiff; a apagada, fora do float, abre
o lugar da folga (pedido do autor de 2026-11-16).

A tabela nova é o tabular, tabular* ou tabularx cujo \\begin é comando
(pela varredura do bin/listagem-no-latexdiff.py: não é comentário, código
em linha nem exemplo num ambiente literal) e que está inteiro num bloco
acrescentado: a marca antes do \\begin é um \\DIFaddbegin (com ou sem o
FL), e a primeira depois dele, o \\DIFaddend, vem depois do \\end. A
apagada é o mesmo tabular em comentários %DIFDELCMD <, inteiro num bloco
apagado; volta tirando o prefixo de cada linha, e as palavras ficam no
\\DIFdelFL. A tabela que só mudou algumas células fica como veio.

O custo: o filtro lê o rastro do latexdiff 1.4.0, como os outros. A
apagada com uma linha %DIFAUXCMD dentro do tabular (o comando de texto
que o latexdiff abre de novo fora do comentário, como uma \\caption) fica
no comentário, com um aviso no stderr: tirar o prefixo deixaria as
chaves desequilibradas. O tabular aninhado em outro se acha pelo \\end do
mesmo nível. O que envolvia o tabular (um \\resizebox, um \\small antes)
não volta na apagada.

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
import bisect
import importlib.util
import re
import sys
from pathlib import Path

BIN = Path(__file__).resolve().parent

DOCUMENTO = re.compile(r"(?m)^\\begin\{document\}")
AMBIENTE = r"tabular\*?|tabularx"
NOVA = re.compile(r"\\begin\{(%s)\}" % AMBIENTE)
# O \begin comentado, desde o prefixo do comentário; o que vem antes dele
# na mesma linha (o \DIFdelbegin, o espaço) fica fora.
APAGADA = re.compile(r"(?m)%%DIFDELCMD < [ \t]*\\begin\{(%s)\}" % AMBIENTE)
MARCA = re.compile(r"\\DIF(add|del)(begin|end)(?:FL)?(?![A-Za-z])")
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
        ({.15pt-\wd\DIFmolduracaixa-\DIFmolduratx},{.15pt-\dp\DIFmolduracaixa-\DIFmolduraesp})
        rectangle ({\DIFmolduratx-.15pt},{\ht\DIFmolduracaixa+\DIFmolduraesp-.15pt});
      \DIFmolduraaba{({\DIFmolduratx},{\ht\DIFmolduracaixa+\DIFmolduraesp})}{#1}{#2}
    \end{tikzpicture}}\par
  \ifDIFmolduraflutua\else\vspace{\DIFmolduraesp}\fi}
%DIF FIM DAS TABELAS
"""


def modulo(nome, arquivo):
    spec = importlib.util.spec_from_file_location(nome, BIN / arquivo)
    carregado = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(carregado)
    return carregado


def marcas(corpo, comandos):
    """As marcas de bloco que começam num comando, em ordem: (posição,
    "add" ou "del", "begin" ou "end")."""
    return [(m.start(), m[1], m[2]) for m in MARCA.finditer(corpo)
            if m.start() in comandos]


def dentro(lista, tipo, inicio, fim):
    """Se de inicio a fim está inteiro num bloco do tipo ("add" ou "del"):
    a marca antes de inicio abre esse bloco, e a primeira depois dele o
    fecha, depois de fim."""
    k = bisect.bisect_left(lista, (inicio,))
    return (0 < k < len(lista) and lista[k - 1][1:] == (tipo, "begin")
            and lista[k][1:] == (tipo, "end") and lista[k][0] >= fim)


def fim_do_ambiente(texto, ambiente, k, comandos=None):
    """Onde acaba o \\end{ambiente} do mesmo nível do \\begin que acaba
    em k, ou None. Com comandos, só contam o \\begin e o \\end que começam
    num deles."""
    regex = re.compile(r"\\(begin|end)\{%s\}" % re.escape(ambiente))
    nivel = 1
    for m in regex.finditer(texto, k):
        if comandos is not None and m.start() not in comandos:
            continue
        nivel += 1 if m[1] == "begin" else -1
        if nivel == 0:
            return m.end()
    return None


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


def tabelas(tex, compila):
    """O .tex com as tabelas inteiras novas e apagadas na moldura, e o
    preâmbulo delas, se houver alguma; compila é a do compilador() do
    bin/figura-no-latexdiff.py."""
    inicio = DOCUMENTO.search(tex)
    if not inicio:
        return tex
    listagem = modulo("listagem_no_latexdiff", "listagem-no-latexdiff.py")
    k = inicio.start()
    corpo = tex[k:]
    _, comentarios, comandos = listagem.varrer(corpo)
    lista = marcas(corpo, comandos)
    trocas = []  # (início, fim, texto novo)

    for m in NOVA.finditer(corpo):
        if m.start() not in comandos:
            continue
        fim = fim_do_ambiente(corpo, m[1], m.end(), comandos)
        if fim is not None and dentro(lista, "add", m.start(), fim):
            trocas.append((m.start(), fim, moldura(
                "DIFmolduranova", "tabela nova", corpo[m.start():fim])))

    for m in APAGADA.finditer(corpo):
        if m.start() not in comentarios:
            continue
        # As linhas do \begin ao \end comentado do mesmo nível: a primeira a
        # partir dele, e a última inteira. As sem o prefixo (as palavras no
        # \DIFdelFL) vão junto, e só o código comentado conta o nível.
        inicio_linha = m.start()
        fim_linha = corpo.find("\n", m.end())
        linhas = [corpo[inicio_linha:fim_linha if fim_linha >= 0 else len(corpo)]]
        nivel, ambiente = 1, m[1]
        regex = re.compile(r"\\(begin|end)\{%s\}" % re.escape(ambiente))
        nivel -= sum(1 if x[1] == "end" else -1
                     for x in regex.finditer(linhas[0], len(m[0])))
        while nivel > 0 and fim_linha >= 0:
            proxima = corpo.find("\n", fim_linha + 1)
            linha = corpo[fim_linha + 1:proxima if proxima >= 0 else len(corpo)]
            if PREFIXO in linha:
                codigo = linha.split(PREFIXO, 1)[1]
                nivel += sum(1 if x[1] == "begin" else -1
                             for x in regex.finditer(codigo))
            linhas.append(linha)
            fim_linha = proxima
        if nivel > 0:
            continue
        fim = (fim_linha if fim_linha >= 0 else len(corpo))
        if not dentro(lista, "del", m.start(), fim):
            continue
        restauradas = restaurar(linhas)
        if restauradas is None:
            print("tabela-no-latexdiff.py: tabela apagada com %DIFAUXCMD; "
                  f"fica no comentário: {linhas[0][:60]}", file=sys.stderr)
            continue
        # O que vem depois do último \end do ambiente, na última linha,
        # volta ao comentário.
        ultima = restauradas[-1]
        corte = [x for x in regex.finditer(ultima) if x[1] == "end"][-1].end()
        resto = ultima[corte:]
        restauradas[-1] = ultima[:corte]
        texto = moldura("DIFmolduraapagada", "tabela apagada", "\n".join(restauradas),
                     flutua=False)
        if resto.strip():
            texto += PREFIXO + resto
        trocas.append((m.start(), fim, texto.rstrip("\n")))

    if not trocas:
        return tex
    trocas.sort()
    figura = modulo("figura_no_latexdiff", "figura-no-latexdiff.py")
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
    figura = modulo("figura_no_latexdiff", "figura-no-latexdiff.py")
    motor = "pdflatex"
    if args and args[0].startswith("--motor="):
        motor = args.pop(0).removeprefix("--motor=")
    if motor not in figura.MOTORES:
        sys.exit("uso: tabela-no-latexdiff.py [--motor=pdflatex|lualatex] [DIR...]"
                 " <latexdiff.tex >saida.tex")
    tex = sys.stdin.buffer.read().decode("utf-8", "surrogateescape")
    try:
        saida = tabelas(tex, figura.compilador(args, motor))
    except Exception as erro:  # o filtro com defeito não derruba o latexdiff
        print("tabela-no-latexdiff.py: %r; as tabelas saem como o latexdiff "
              "as deixou" % erro, file=sys.stderr)
        saida = tex
    sys.stdout.buffer.write(saida.encode("utf-8", "surrogateescape"))


if __name__ == "__main__":
    main()
