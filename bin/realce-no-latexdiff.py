#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""realce-no-latexdiff.py — leva o \\realce das notas para o orientador ao PDF do
latexdiff sem marcar como trocado o trecho que só ganhou o realce em volta.

    bin/realce-no-latexdiff.py antes ARQ.tex...     reescreve os .tex no lugar
    latexdiff ... | bin/realce-no-latexdiff.py depois >latexdiff.tex

O latexdiff compara \\realce{X} como um token só, diferente das palavras de
X: o trecho que ganha o realce sai apagado e reescrito. E o latexdiff 1.4.0
(sub add_safe_commands) põe o \\realce na lista de comandos seguros, porque
o texto/latex/tcc.tex o define como {#1} com o todonotes desligado, e o leva para
dentro do \\DIFadd: no pdflatex, um \\uwave do ulem, onde o \\hl do soul
não compila; no LuaLaTeX, um \\highLight do lua-ul.

O passo "antes" troca cada \\realce{X} por \\REALCEinicio{}X\\REALCEfim{}, nas
cópias dos .tex que o bin/latexdiff-tcc.sh passa ao latexdiff: as palavras
de X entram no latexdiff como palavras, e os marcadores, comandos que ele
não conhece, ficam fora do \\DIFadd. O \\realce num comentário fica. Um
\\realce dentro de outro, que o \\hl não aceita, fica dentro de X como está.

O passo "depois" devolve \\realce{X} quando X sai sem marca do latexdiff.
Quando uma palavra de X mudou, ou X tem um comentário, o trecho sai com as
marcas do latexdiff e sem o realce, e os marcadores somem: o \\hl não
aceita o \\DIFadd nem o comentário dentro. Também somem os marcadores de
um realce que saiu, que o latexdiff deixa comentados, e o realce que sai
não deixa marca. Com uma ou duas palavras em X, o latexdiff junta X aos
marcadores, que contam como mudança (MINWORDSBLOCK=3), e o trecho sai
como mudado.
"""
import re
import sys

import saida_do_latexdiff as sd

REALCE = re.compile(r"\\realce(?![A-Za-z@])\s*\{")
INICIO = r"\REALCEinicio{}"
FIM = r"\REALCEfim{}"
# Quando o realce é novo, o latexdiff põe os marcadores em blocos
# \DIFaddbegin...\DIFaddend próprios, colados em X: o \DIFaddend depois do
# marcador de início e o \DIFaddbegin antes do de fim ficam fora do
# \realce, onde estavam, com os espaços depois deles.
ESPACOS = re.compile(r"\s*")
ANTES_DO_FIM = re.compile(r"\\DIFaddbegin\s*\Z")
SOBRA = re.compile(r"\\REALCE(?:inicio|fim)\{\}")
# O marcador que sobra sai, e o {} dele fica quando ele vem depois do
# \DIFaddend ou do \DIFdelend que fecha a marca, na mesma linha ou na
# seguinte
# ("deixa\DIFaddbegin \DIFadd{m}\DIFaddend \REALCEfim{} a"): sem ele, o
# TeX pularia o espaço que vinha depois do marcador ("deixama"). O
# \DIFaddend escrito num literal, que a leitura do bin/saida_do_latexdiff.py
# não lê como marca, não leva o {}, que ali se imprimiria. Depois de
# outra palavra de controle, o marcador sai inteiro, {} incluído: o
# "\MakeUppercase\REALCEfim{}{teste}" volta a "\MakeUppercase{teste}", e
# o {} que ficasse tomaria o argumento. As barras antes do \DIF... vão aos
# pares, para o "\\" que termina a linha não contar como o começo dele.
# Ficam como limites, sem o {}: o \DIFaddendFL e o \DIFdelendFL das
# figuras e das tabelas flutuantes, e o comentário entre o \DIFaddend e
# o marcador ("\realce{um gato% nota" e "} a" na linha seguinte), em que
# o TeX perde o espaço depois da marca.
SOBRA_DEPOIS_DE_COMANDO = re.compile(
    r"(?P<comando>(?<!\\)(?:\\\\)*(?P<fim>\\DIF(?:add|del)end)[ \t]*\n?[ \t]*)?"
    + SOBRA.pattern)


class RealceSemPar(Exception):
    """\\realce sem a chave que fecha: n, o número da linha (de 1); linha, o
    texto dela a partir do \\realce."""

    def __init__(self, n, linha):
        super().__init__(n, linha)
        self.n, self.linha = n, linha


def pula(texto, i):
    """Índice depois do escape ou do comentário que começa em texto[i], ou i."""
    if texto[i] == "\\":
        return i + 2  # \{, \}, \% e \\ não contam
    if texto[i] == "%":
        fim = texto.find("\n", i)
        return len(texto) if fim < 0 else fim
    return i


def fecha(texto, i):
    """Índice da chave que fecha a aberta em texto[i - 1], ou None."""
    nivel = 1
    while i < len(texto):
        j = pula(texto, i)
        if j != i:
            i = j
            continue
        if texto[i] == "{":
            nivel += 1
        elif texto[i] == "}":
            nivel -= 1
            if nivel == 0:
                return i
        i += 1
    return None


def marcar(texto):
    """Troca cada \\realce{X} fora de comentário por \\REALCEinicio{}X\\REALCEfim{}."""
    partes, i, k = [], 0, 0  # i: início do que falta copiar; k: cursor
    while k < len(texto):
        m = REALCE.match(texto, k)
        if m is None:
            k = max(pula(texto, k), k + 1)
            continue
        fim = fecha(texto, m.end())
        if fim is None:
            n = texto.count("\n", 0, k) + 1
            linha = texto[k:].split("\n", 1)[0]
            raise RealceSemPar(n, linha)
        partes += [texto[i:k], INICIO, texto[m.end():fim], FIM]
        i = k = fim + 1
    partes.append(texto[i:])
    return "".join(partes)


def devolver(texto):
    """Devolve \\realce{X} onde X saiu sem marca do latexdiff e tira os
    outros marcadores. X é o que vai de um marcador de início ao de fim
    seguinte, sem outro marcador entre os dois; sai sem marca quando,
    pela leitura do bin/saida_do_latexdiff.py, não tem comentário, marca
    de bloco nem comando \\DIF..., fora o \\DIFaddend do começo e o
    \\DIFaddbegin do fim. O preâmbulo, onde o latexdiff também marca o
    \\title mudado, tem uma leitura própria, só dele: o \\begin{Verbatim}
    de uma definição não abre ali um literal que feche no corpo. Num
    literal, cujo conteúdo é texto e que a leitura não lê por dentro (o
    latexdiff compara o verbatim mudado linha a linha, com o %DIF < e o
    %DIF > dentro do DIFverbatim), \\realce{X} volta como o passo "antes"
    o achou."""
    leitura = ler(texto)

    def marca(k, borda):  # a marca \DIFadd<borda> sem FL que começa em k
        no = leitura(k).comeca(k, "marca")
        return no if no and no.lado == "add" and no.borda == borda and not no.fl else None

    def sem_marca(a, b):  # se de a a b, no mesmo trecho, nada é marca do latexdiff
        lida = leitura(a)
        if leitura(b) is not lida:
            return False
        no = lida.no_em(a)
        while no is not None and no.inicio < b:
            if no.tipo in sd.COMENTARIOS or no.tipo == "marca" or (
                    no.tipo == "comando" and no.nome.startswith(("DIF", "REALCE"))):
                return False
            no = lida.no_em(no.fim)
        return True

    # Cada marcador, com None fora de literal ou com o literal em que está,
    # que a leitura não lê por dentro; o de um comentário sai pelo SOBRA.
    marcadores = []
    for m in SOBRA.finditer(texto):
        no = leitura(m.start()).no_em(m.start())
        if no is not None and no.tipo == "comando" and no.inicio == m.start():
            marcadores.append((m, None))
        elif (literal := leitura(m.start()).literal_em(m.start())) is not None:
            marcadores.append((m, literal))
    partes, feito = [], 0
    for (ini, onde), (fim, onde_fim) in zip(marcadores, marcadores[1:]):
        if (ini[0], fim[0]) != (INICIO, FIM):
            continue
        if onde is not None or onde_fim is not None:
            # No literal, o \realce volta como o passo "antes" o achou.
            if onde == onde_fim:
                partes += [texto[feito:ini.start()], "\\realce{",
                           texto[ini.end():fim.start()], "}"]
                feito = fim.end()
            continue
        a, b = ini.end(), fim.start()
        if no := marca(a, "end"):
            a = ESPACOS.match(texto, no.fim).end()
        if (m := ANTES_DO_FIM.search(texto, a, b)) and marca(m.start(), "begin"):
            b = m.start()
        if not sem_marca(a, b):
            continue
        partes += [texto[feito:ini.start()], texto[ini.end():a], "\\realce{",
                   texto[a:b], "}", texto[b:fim.start()]]
        feito = fim.end()
    texto = "".join(partes) + texto[feito:]
    if not SOBRA.search(texto):
        return texto
    leitura_final = ler(texto)

    def sobra(m):  # o marcador que sobra, sem o {} fora de depois da marca
        if not m["comando"]:
            return ""
        k = m.start("fim")
        no = leitura_final(k).comeca(k, "marca")
        return m["comando"] + ("{}" if no and no.borda == "end" else "")
    return SOBRA_DEPOIS_DE_COMANDO.sub(sobra, texto)


def ler(texto):
    """A leitura do trecho, preâmbulo ou corpo, em que está cada índice:
    o preâmbulo tem uma leitura própria (o docstring do devolver)."""
    corpo = sd.ler(texto)
    if corpo is None:  # sem o \begin{document}, o trecho inteiro é corpo
        leituras = [sd.ler(texto, desde=0)]
    else:
        leituras = [sd.ler(texto[:corpo.desde], desde=0), corpo]
    return lambda k: leituras[-1] if k >= leituras[-1].desde else leituras[0]


def main():
    if len(sys.argv) > 2 and sys.argv[1] == "antes":
        for nome in sys.argv[2:]:
            with open(nome, encoding="utf-8", errors="surrogateescape") as f:
                texto = f.read()
            try:
                novo = marcar(texto)
            except RealceSemPar as erro:
                sys.exit(f"realce-no-latexdiff.py: {nome}:{erro.n}: "
                         f"\\realce sem a chave que fecha: {erro.linha!r}")
            if novo != texto:
                with open(nome, "w", encoding="utf-8", errors="surrogateescape") as f:
                    f.write(novo)
    elif sys.argv[1:] == ["depois"]:
        sys.stdout.write(devolver(sys.stdin.read()))
    else:
        sys.exit("uso: realce-no-latexdiff.py antes ARQ.tex... "
                 "| realce-no-latexdiff.py depois <latexdiff.tex")


if __name__ == "__main__":
    main()
