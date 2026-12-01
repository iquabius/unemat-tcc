#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""rodape-no-latexdiff.py — abre ao latexdiff a nota de rodapé igual nos
dois lados, para a que mudou de lugar na frase não sair duas vezes, uma
acrescentada e outra apagada, com o mesmo texto.

    bin/rodape-no-latexdiff.py antes VELHO NOVO      marca as notas nas duas pastas
    latexdiff --append-safecmd='TCC[a-z]+|pergunta' ... >saida.tex
    bin/rodape-no-latexdiff.py soltas <saida.tex     os nomes que o latexdiff não casou
    bin/rodape-no-latexdiff.py fechar NOMES VELHO NOVO   devolve essas notas nas pastas
    (o latexdiff e o soltas de novo, até o soltas sair vazio)
    bin/rodape-no-latexdiff.py depois <saida.tex >latexdiff.tex

O latexdiff 1.4.0 compara o \\footnote{...} como um item só, do peso de
uma palavra. Na frase reescrita em que a nota troca de lugar com um
trecho igual, ele pode ficar com o trecho e marcar a nota apagada num lugar e
acrescentada no outro: o PDF do latexdiff ao vivo de 2026-12-01 mostrava
a nota da versão do navegador duas vezes, porque "mesmo
navegador\\footnote{..}" passou para antes de "e lhe entrega os eventos".

O passo "antes" lê as notas de rodapé dos dois lados e troca as pontas da
que tem cópia igual no outro (o argumento com os espaços em branco
normalizados, como o achar() diz) por
duas marcas seguras, \\TCCrodapeini{a}X\\TCCrodapefim{a}:
as palavras de X entram no latexdiff como texto corrido e pesam na
comparação como palavras. Cada nota aberta leva um nome, o mesmo da cópia dela no
outro lado, a k-ésima cópia de um lado com a k-ésima do outro, na ordem
dos arquivos. Ficam como estão a cópia que sobra de um lado, a nota com
argumento opcional ou com espaço antes da chave, a de um comentário e a
de um literal, a de dentro de outra nota aberta, e a depois de um
\\protect vivo do mesmo parágrafo (com espaços ou comentários no meio),
que a marca separaria do \\protect, como numa legenda. Como as aspas do
bin/fonte-no-latexdiff.py, as marcas não são grupo. O bin/latexdiff-tcc.sh
roda este passo depois do "antes" do bin/fonte-no-latexdiff.py, que dá às
aspas do \\enquote de dentro de outras um sinal diferente: a nota com
aspas que sai de dentro de outras aspas fica diferente da cópia dela no
outro lado e não forma par com ela.

A nota aberta só sai certa quando o latexdiff casa as duas marcas dela,
que ficam fora dos blocos mudados, sem \\DIF... nem %DIF entre elas:
a nota sai uma vez, sem marca. A marca que caiu num bloco mudado ou num
comentário pode ser a de uma nota que o latexdiff partiu entre os lados,
e as palavras de um lado podem ter entrado na nota do outro. O passo
"soltas" dá os nomes das notas que não saíram assim, e o "fechar" as
devolve ao \\footnote{...} nas duas pastas, para o bin/latexdiff-tcc.sh comparar de novo, com elas
fechadas, até não sobrar nenhuma: a nota fechada volta ao tratamento do
latexdiff, como antes deste filtro.

O passo "depois" para se ainda achar uma nota solta e, senão, devolve
cada marca ao \\footnote{ ou à chave que fecha.
"""
import re
import sys
from pathlib import Path

import saida_do_latexdiff as sd

FOOTNOTE = re.compile(r"\\footnote(?![A-Za-z@])")
CLASSE = re.compile(r"(?m)^[ \t]*(\\documentclass)(?![A-Za-z@])")
# Sem atravessar a linha em branco, o \par: o \protect de antes dela é de
# outro parágrafo.
PROTECT = re.compile(r"\\protect(?:[ \t]|(?:(?<!\\)%[^\n]*)?\r?\n(?![ \t]*\r?\n))*$")
MARCA = re.compile(r"\\TCCrodape(ini|fim)\{([a-z]+)\}")
DIF = re.compile(r"\\DIF[a-zA-Z]+|%DIF")  # as marcas do latexdiff
# Espaço, tabulação e quebra de linha: o inseparável (U+00A0) é outro
# caractere, e a nota que o troca por um espaço mudou.
ESPACO = re.compile(r"[ \t\r\n]+")
# A quebra que encerra um comentário conta na chave, como um \0 no fim
# do comentário: o
# texto da linha seguinte volta a valer, e "A%\nB" não é "A% B".
FIM_DO_COMENTARIO = re.compile(r"(?<!\\)(?:\\\\)*%[^\n]*(?=\n)")  # \\% comenta
PARAGRAFO = re.compile(r"\r?\n[ \t]*\r?\n[ \t\r\n]*")
ORIGINAL = {"ini": "\\footnote{", "fim": "}"}


def letras(n):
    """O nome de número n: a, b, ..., z, aa, ab..."""
    nome = ""
    while n >= 0:
        nome = chr(ord("a") + n % 26) + nome
        n = n // 26 - 1
    return nome


def corpo(texto):
    """A leitura do arquivo principal (o que tem um \\documentclass que o
    TeX lê como comando, no começo de uma linha, recuado ou não) do
    primeiro \\begin{document} no começo de uma linha, sem recuo, que o
    leitor do bin/saida_do_latexdiff.py lê como comando, ou, sem nenhum,
    do primeiro no começo de uma linha, e, sem nenhum no começo de uma
    linha, do começo do arquivo; a de um fragmento (o .tex do
    \\input), do começo, para o \\begin{document} de uma listagem não
    esconder as notas de antes dela."""
    inteira = sd.ler(texto, desde=0)
    if not any(inteira.comando(c.start(1)) for c in CLASSE.finditer(texto)):
        return inteira
    # O primeiro \begin{document} vivo, e não o de um comentário ou de uma
    # listagem do preâmbulo; sem nenhum (um literal aberto por engano no
    # preâmbulo o esconderia), o primeiro do texto.
    for d in sd.DOCUMENTO.finditer(texto):
        if inteira.comando(d.start()):
            return sd.ler(texto, desde=d.start())
    return sd.ler(texto) or inteira


def achar(texto):
    """Cada \\footnote{ do código vivo, com a chave colada e fechada e
    sem um \\protect vivo logo antes (só espaços ou comentários no meio,
    no mesmo parágrafo): o achado do nome, o
    fim do argumento e o
    argumento como as cópias se comparam. Na comparação, cada parágrafo
    (separado por linha em branco) tem os espaços, tabulações e quebras de
    linha seguidos como um espaço e sem os das pontas, salvo a quebra que
    encerra um comentário, que conta.
    No arquivo principal, só as do \\begin{document} em diante, como o
    "soltas" lê a saída do latexdiff (corpo())."""
    leitura = corpo(texto)
    for m in FOOTNOTE.finditer(texto):
        protect = PROTECT.search(texto, 0, m.start())
        if (not leitura.comando(m.start()) or not texto.startswith("{", m.end())
                or protect and leitura.comando(protect.start())):
            continue
        # O %DIF... da entrada é um comentário, e a chave dele não fecha a nota.
        if (fim := leitura.fim_do_par(m.end(), apagado=False)) is None:
            continue
        argumento = FIM_DO_COMENTARIO.sub(lambda c: c[0] + "\0",
                                          texto[m.end() + 1:fim - 1])
        # A linha em branco é o \par, que separa parágrafos dentro da nota.
        yield m, fim, "\n\n".join(ESPACO.sub(" ", p).strip(" ")
                                  for p in PARAGRAFO.split(argumento))


def nomes_das_copias(velhas, novas):
    """Os nomes das notas de cada lado, das listas de argumentos em ordem:
    a k-ésima cópia de um argumento num lado e a k-ésima no outro têm o
    mesmo nome; a que sobra fica sem nome (None)."""
    vistas, nomes, copias = ({}, {}), {}, ([], [])
    for lado, lista in enumerate((velhas, novas)):
        for argumento in lista:
            k = vistas[lado][argumento] = vistas[lado].get(argumento, 0) + 1
            copias[lado].append((argumento, k))
    return [[nomes.setdefault(c, letras(len(nomes)))
             if c[1] <= vistas[1 - lado].get(c[0], 0) else None
             for c in copias[lado]] for lado in (0, 1)]


def marcar(texto, nomes):
    """O texto com as pontas de cada nota com nome trocadas pelas duas
    marcas; nomes são os do lado, na ordem das notas do texto. A nota
    dentro de outra já aberta fica como está, dentro da de fora."""
    saida, pos = [], 0
    for (m, fim, _), nome in zip(list(achar(texto)), nomes):
        if nome is not None and m.start() >= pos:
            saida += [texto[pos:m.start()], f"\\TCCrodapeini{{{nome}}}",
                      texto[m.end() + 1:fim - 1], f"\\TCCrodapefim{{{nome}}}"]
            pos = fim
    return "".join(saida) + texto[pos:]


def soltas(texto):
    """Os nomes cujas marcas não são uma abertura seguida de um fim, as
    duas comandos vivos (e não texto de um literal) e fora dos blocos
    mudados, sem \\DIF... nem %DIF entre elas: a nota que fica aberta sai
    uma vez, sem marca. Fora dos blocos quer dizer com tantas marcas de
    abertura quanto de fim do latexdiff antes dela, o que pega também o
    bloco de fora de um aninhado, que o bin/saida_do_latexdiff.py não
    registra."""
    leitura = corpo(texto)
    vivas = [n for n in leitura.marcas if not n.apagado]
    vistas = {}
    for m in MARCA.finditer(texto):
        abertos = sum(1 if n.borda == "begin" else -1
                      for n in vivas if n.inicio < m.start())
        casada = leitura.comando(m.start()) and abertos == 0
        vistas.setdefault(m[2], []).append((m[1] if casada else "solta", m))
    return sorted(nome for nome, pontas in vistas.items()
                  if [p for p, _ in pontas] != ["ini", "fim"]
                  or DIF.search(texto, pontas[0][1].end(), pontas[1][1].start()))


def fechar(texto, nomes):
    """O .tex com as notas dos nomes devolvidas ao \\footnote{...}."""
    return MARCA.sub(lambda m: ORIGINAL[m[1]] if m[2] in nomes else m[0], texto)


def devolver(texto):
    """Devolve as marcas ao \\footnote{ e à chave que fecha. O nome solto,
    que o bin/latexdiff-tcc.sh não deixa chegar aqui, para o filtro: a
    marca dele num bloco pode devolver uma chave sem par."""
    if restantes := soltas(texto):
        sys.exit("rodape-no-latexdiff.py: notas que o latexdiff não casou: "
                 + " ".join(restantes))
    return MARCA.sub(lambda m: ORIGINAL[m[1]], texto)


def ler_pastas(pastas):
    return [{arq: arq.read_text(encoding="utf-8", errors="surrogateescape")
             for arq in sorted(Path(pasta).rglob("*.tex"))} for pasta in pastas]


def gravar(arq, texto, novo):
    if novo != texto:
        arq.write_text(novo, encoding="utf-8", errors="surrogateescape")


def main():
    args = sys.argv[1:]
    if len(args) == 3 and args[0] == "antes":
        lados = ler_pastas(args[1:])
        nomes = nomes_das_copias(*([a for texto in lado.values() for *_, a in achar(texto)]
                                   for lado in lados))
        for lado, nomes_do_lado in zip(lados, nomes):
            fila = iter(nomes_do_lado)  # na ordem dos arquivos, como o achar() os leu
            for arq, texto in lado.items():
                gravar(arq, texto, marcar(texto, [next(fila) for _ in achar(texto)]))
    elif len(args) == 4 and args[0] == "fechar":
        nomes = set(args[1].split())
        for lado in ler_pastas(args[2:]):
            for arq, texto in lado.items():
                gravar(arq, texto, fechar(texto, nomes))
    elif args in (["soltas"], ["depois"]):
        texto = sys.stdin.read()
        sys.stdout.write(" ".join(soltas(texto)) + "\n" if args[0] == "soltas"
                         else devolver(texto))
    else:
        sys.exit("uso: rodape-no-latexdiff.py antes VELHO NOVO | fechar NOMES VELHO NOVO"
                 " | soltas <latexdiff.tex | depois <latexdiff.tex")


if __name__ == "__main__":
    main()
