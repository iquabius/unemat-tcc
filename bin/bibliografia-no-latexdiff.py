#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""bibliografia-no-latexdiff.py — marca no latexdiff a referência que sai
do texto e a que entra.

    uso: latexdiff ... | bin/bibliografia-no-latexdiff.py VELHO.tex NOVO.tex

O biblatex monta a lista de referências na compilação, e o latexdiff não a
vê. A citação apagada fica em geral dentro do \\DIFdel, onde o biblatex
a conta como qualquer outra: a referência cuja última citação saiu continuava na
lista sem marca, como ammerlaan2015 no latexdiff ao vivo de 2026-12-06,
com as duas citações da subseção das limitações do capítulo da
comparação apagadas. A que entrava com a primeira citação também saía
sem marca.

Este filtro junta as chaves citadas em cada lado, do tcc.tex e dos
arquivos do \\input, do \\include e do \\loadglsentries (o glossário
também cita), com os comentários fora, e põe antes do
\\begin{document} da saída do latexdiff a lista das chaves que só o
VELHO.tex cita (saiu) e das que só o NOVO.tex cita (entrou). As que
saíram vão também a um \\nocite, no \\AtBeginDocument: a citação apagada
que o latexdiff põe num comentário %DIFDELCMD, como o \\nocite apagado,
não chega ao biblatex, e a referência sumiria da lista. Conta todo
comando com "cite", em minúsculas, no nome (\\cite, \\textcite,
\\parencite, \\nocite...), também dentro de um literal, com as chaves de
cada grupo e, nos \\cites, de todos os grupos. Um
\\AtEveryBibitem do biblatex pinta a referência marcada inteira: no
LuaLaTeX, no fundo do lua-ul, o vermelho forte e o verde forte do texto
apagado e do acrescentado (as cores DIFdelforte e DIFaddforte, do bloco
do bin/latexdiff-tcc.sh); no pdflatex, na cor, vermelha e azul, como o
texto. A marca chama o \\dif@abre do bin/anotar-latexdiff.py no começo da
referência e o \\dif@fecha no finentry, quando eles existem, para a página
dela contar entre as páginas com marca (a lista inteira já entra no PDF
só com as páginas alteradas, pelo \\difbiblio). Sem o finentry
(o \\xapptobibmacro falha), o \\dif@fecha sai logo depois do \\dif@abre, e
só a página em que a referência começa conta.

Comparar os dois lados, e não ler a saída do latexdiff, decide o que
mudou pela comparação que importa aqui: a chave que um lado cita e o
outro não. Na saída, a citação apagada pode estar no \\DIFdel, num
\\DIFdelbegin, num comentário %DIFDELCMD ou na legenda de um float
apagado, e a reescrita que tira uma citação e a põe noutro lugar pode
aparecer como apagada e acrescentada.

Fica de fora a referência cuja entrada mudou no .bib. No latexdiff ao
vivo, o .bib é só o da árvore, e a citação apagada cuja entrada saiu
dele o biblatex não acha; entre marcos, o bin/gerar-versao.sh junta o
.bib da base, e a entrada que saiu se marca. Com o \\nocite{*} num dos
lados, que cita todas as entradas, nenhuma referência se marca, com um
aviso no stderr. Sem chave que entrou ou saiu, ou sem a linha do
\\begin{document}, a saída é a entrada.
"""
import re
import sys
from pathlib import Path

COMENTARIO = re.compile(r"(?<!\\)((?:\\\\)*)%.*")
ARQUIVO = re.compile(r"\\(?:input|include|loadglsentries)\s*(?:\[[^\]]*\])?\s*\{([^}]+)\}")
CITACAO = re.compile(r"\\([A-Za-z]*cite[A-Za-z]*)\*?")


def sem_comentarios(texto):
    return "\n".join(COMENTARIO.sub(r"\1", linha) for linha in texto.splitlines())


def grupo(texto, i, abre, fecha):
    """O fim do grupo que abre em texto[i], com os aninhados, ou -1."""
    nivel = 0
    for j in range(i, len(texto)):
        if texto[j] == "\\":
            continue
        if texto[j] == abre and (j == 0 or texto[j - 1] != "\\"):
            nivel += 1
        elif texto[j] == fecha and texto[j - 1] != "\\":
            nivel -= 1
            if nivel == 0:
                return j
    return -1


def chaves(texto):
    """As chaves das citações do texto, já sem comentários."""
    achadas = set()
    for cmd in CITACAO.finditer(texto):
        varias = cmd[1].endswith("cites")
        i = cmd.end()
        while True:
            while i < len(texto) and texto[i] in " \t\n":
                i += 1
            if i < len(texto) and texto[i] in "[(":
                fim = grupo(texto, i, texto[i], "]" if texto[i] == "[" else ")")
            elif i < len(texto) and texto[i] == "{":
                fim = grupo(texto, i, "{", "}")
                if fim < 0:
                    break
                achadas.update(c.strip() for c in texto[i + 1:fim].split(",") if c.strip())
                i = fim + 1
                if varias:
                    continue
                break
            else:
                break
            if fim < 0:
                break
            i = fim + 1
    return achadas


def citadas(tcc):
    """As chaves citadas no tcc.tex e nos arquivos que ele inclui."""
    base = tcc.parent
    vistos, achadas = set(), set()
    pendentes = [tcc]
    while pendentes:
        arquivo = pendentes.pop()
        if arquivo in vistos or not arquivo.is_file():
            continue
        vistos.add(arquivo)
        texto = sem_comentarios(arquivo.read_text(encoding="utf-8", errors="replace"))
        achadas |= chaves(texto)
        for nome in ARQUIVO.findall(texto):
            caminho = (base / nome.strip()).resolve()
            pendentes.append(caminho if caminho.suffix == ".tex"
                             else caminho.with_name(caminho.name + ".tex"))
    return achadas


def bloco(saiu, entrou):
    # Tudo dentro do \@ifpackageloaded: sem o biblatex, que carrega o
    # etoolbox, o \csdef e o \ifcsdef podem faltar, e o documento que cita
    # sem lista de referências não tem o que marcar.
    linhas = ["%DIF BIBLIOGRAFIA (bin/bibliografia-no-latexdiff.py)",
              "\\makeatletter",
              "\\@ifpackageloaded{biblatex}{%"]
    linhas += ["  \\csdef{DIFbib@saiu@%s}{}%%" % c for c in sorted(saiu)]
    linhas += ["  \\csdef{DIFbib@entrou@%s}{}%%" % c for c in sorted(entrou)]
    # A citação apagada num comentário %DIFDELCMD (o \nocite apagado) não
    # chega ao biblatex, e a referência sumiria da lista sem marca.
    if saiu:
        linhas.append("  \\AtBeginDocument{\\nocite{%s}}%%" % ",".join(sorted(saiu)))
    linhas += [
        # A cor do lua-ul, ou a do texto no pdflatex, vale até o fim do
        # grupo que o biblatex abre em cada referência. O \DIFfundo do
        # bin/latexdiff-tcc.sh, que o \DIFadd, o \DIFdel e o glossário
        # usam, recebe o texto como argumento, e a referência o biblatex
        # monta aos pedaços: aqui vai a forma de declaração do
        # \highLight. O
        # \ifLuaTeX é o do bloco do fundo, que carrega o lua-ul.
        "  \\newcommand\\DIFbib@pinta[2]{\\ifLuaTeX"
        "\\@highLight[#1]\\else\\color{#2}\\fi",
        "    \\ifcsname dif@abre\\endcsname\\csname dif@abre\\endcsname"
        "\\DIFbib@abertatrue\\fi}",
        "  \\newif\\ifDIFbib@aberta",
        "  \\newcommand\\DIFbib@fecha{\\ifDIFbib@aberta\\DIFbib@abertafalse",
        "    \\csname dif@fecha\\endcsname\\fi}",
        "  \\AtEveryBibitem{\\DIFbib@abertafalse",
        "    \\ifcsdef{DIFbib@saiu@\\thefield{entrykey}}"
        "{\\DIFbib@pinta{DIFdelforte}{red}}{%",
        "    \\ifcsdef{DIFbib@entrou@\\thefield{entrykey}}"
        "{\\DIFbib@pinta{DIFaddforte}{blue}}{}}}",
        "  \\RequirePackage{xpatch}%",
        "  \\xapptobibmacro{finentry}{\\DIFbib@fecha}{}"
        "{\\AtEveryBibitem{\\DIFbib@fecha}}%",
        "}{}",
        "\\makeatother",
        "%DIF FIM DA BIBLIOGRAFIA",
    ]
    return "".join(linha + "\n" for linha in linhas)


def main():
    if len(sys.argv) != 3:
        sys.exit("uso: latexdiff ... | bibliografia-no-latexdiff.py VELHO.tex NOVO.tex")
    entrada = sys.stdin.read()
    velho, novo = (citadas(Path(a).resolve()) for a in sys.argv[1:])
    if "*" in velho or "*" in novo:
        print("bibliografia-no-latexdiff.py: \\nocite{*} num dos lados; "
              "a lista de referências fica sem marca", file=sys.stderr)
        sys.stdout.write(entrada)
        return
    saiu, entrou = velho - novo, novo - velho
    inicio = re.search(r"^\\begin\{document\}", entrada, re.M)
    if not (saiu or entrou) or not inicio:
        sys.stdout.write(entrada)
        return
    sys.stdout.write(entrada[:inicio.start()] + bloco(saiu, entrou)
                     + entrada[inicio.start():])


if __name__ == "__main__":
    main()
