#!/usr/bin/env python3
"""marcar-quebras.py — põe um pilcrow (¶) na cor das mudanças onde o
latexdiff inseriu ou removeu uma quebra de parágrafo.

    latexdiff ... | bin/marcar-quebras.py PICTUREENV >latexdiff.tex

O latexdiff troca a primeira linha em branco de cada bloco pelo token
\\PAR, que entra na comparação como comando, e o tira no fim (latexdiff 1.4.0,
sub postprocess, "remove all \\PAR tokens"): o \\PAR apagado sai comentado,
"%DIFDELCMD < " seguido de uma linha em branco e de "%DIFDELCMD < %%%",
dentro do bloco \\DIFdelbegin...\\DIFdelend; o inserido sai como linha em
branco dentro do bloco \\DIFaddbegin...\\DIFaddend. Os dois quebram o
parágrafo no PDF, e nenhum dos dois ganha marca.

Os dois rastros têm em comum a linha em branco dentro de um bloco, e é só
ela que este filtro procura: o \\PAR é a única fonte de linha em branco
num bloco. Ele põe, antes da primeira linha em branco de cada sequência
delas (o LaTeX lê a sequência como uma quebra só),
\\ifhmode\\DIFadd{\\P}\\fi ou \\ifhmode\\DIFdel{\\P}\\fi, também nos blocos FL
dos floats, porque o estilo UNDERLINE define \\DIFaddFL como \\DIFadd: o ¶
sai no fim do parágrafo que a quebra fecha, azul e sublinhado na quebra
inserida, vermelho e riscado na removida, como as palavras. O \\ifhmode o
cala onde a linha em branco não fecha parágrafo algum, depois de um título,
de uma tabela ou de uma lista, em que o TeX está em modo vertical e o ¶
sairia sozinho numa linha. As linhas em branco fora dos blocos e tudo antes
do \\begin{document}, onde o preâmbulo do latexdiff define os próprios
comandos, ficam como estão, e também as de dentro de um ambiente do
PICTUREENV que o bin/latexdiff-tcc.sh passa (a listagem minted, a figura
tikzpicture ou picture), de um verbatim ou de um lstlisting, em que a
linha em branco é texto do código, ou nada, entre dois caminhos da
figura, onde o ¶ quebraria o TikZ: a inserida inteira, e a apagada
inteira, cujas linhas o latexdiff comenta uma a uma com "%DIFDELCMD < ",
menos a em branco, que sai crua entre elas. Esses ambientes não se
aninham aqui (um minted dentro de um DIFnomarkup perderia a proteção no
\\end{minted}); o TCC usa o minted e o tikzpicture. O \\begin e
o \\end de um deles depois de um "%" que abre comentário não contam, no
texto e nas linhas da listagem ou da figura apagada (o filtro lê assim
também o % do código do minted); contam os que o latexdiff comenta
com "%DIFDELCMD < ", os da listagem ou da figura apagada.

Por que um filtro (decisão de 2026-10-08, tarefa tcc-vgl): nenhuma opção
do latexdiff marca a quebra, porque o \\PAR nunca entra em \\DIFadd nem em
\\DIFdel, e o estilo CHANGEBAR (--type=CULINECHBAR) só põe barra nesses
dois comandos (testado em 2026-10-08). Uma palavra invisível no fim de
cada parágrafo dos .tex de entrada usaria só o comportamento documentado
do latexdiff, mas pediria uma cópia das duas árvores de .tex antes de cada
latexdiff, porque o --flatten lê os \\input do disco. Fundir no PDF os
parágrafos cuja quebra saiu, com o ¶ no meio, mostraria a paginação nova,
mas deixaria o parágrafo apagado dentro do novo, assimétrico com a quebra
inserida, que já sai pela paginação nova. O custo: o filtro depende da forma
dos dois rastros, um detalhe interno do latexdiff que o
bin/test_marcar_quebras.py fixa com trechos da saída do 1.4.0; uma versão
que mudar o rastro deixa de marcar, sem erro.
"""
import re
import sys

BLOCO = re.compile(r"\\DIF(add|del)(begin|end)(?:FL)?(?![A-Za-z])")
# O % que abre um comentário: o que vem depois de um número par de barras
# (nenhuma, ou o \\ da quebra de linha), e não o \%.
COMENTARIO = re.compile(r"(?:^|[^\\])(?:\\\\)*%")


def ambientes_literais(picturenv):
    """O \\begin e o \\end dos ambientes em que a linha em branco é texto,
    ou nada: os do PICTUREENV, a regex que o bin/latexdiff-tcc.sh passa
    (a linha PICT=), e os do VERBATIMLINEENV padrão do latexdiff 1.4.0
    (lstlisting e verbatim, latexdiff --show-config)."""
    return re.compile(r"\\(begin|end)\{(?:%s|verbatim\*?|lstlisting)\}" % picturenv)


def marcar(linhas, ambientes):
    """Gera as linhas do .tex com os marcadores de quebra de parágrafo; a
    regex ambientes é a de ambientes_literais()."""
    corpo = False
    aberto = None  # "add" ou "del": o bloco em que a linha anterior terminou
    branca = False  # se a linha anterior era em branco: a sequência é uma quebra só
    literal = False  # dentro de um ambiente em que a linha em branco é texto
    for linha in linhas:
        if not corpo:
            corpo = linha.startswith("\\begin{document}")
        elif not linha.strip():
            if aberto and not branca and not literal:
                yield f"\\ifhmode\\DIF{aberto}{{\\P}}\\fi\n"
            branca = True
        else:
            branca = False
            for m in BLOCO.finditer(linha):
                aberto = m.group(1) if m.group(2) == "begin" else None
            for m in ambientes.finditer(linha):
                antes = linha[:m.start()]
                # o % depois do último prefixo: no texto, ou numa linha da
                # listagem ou da figura apagada
                if COMENTARIO.search(antes.rsplit("%DIFDELCMD < ", 1)[-1]):
                    continue  # num comentário: não abre nem fecha nada
                literal = m.group(1) == "begin"
        yield linha


def main():
    if len(sys.argv) != 2:
        sys.exit("uso: marcar-quebras.py PICTUREENV <latexdiff.tex >saida.tex")
    sys.stdout.writelines(marcar(sys.stdin, ambientes_literais(sys.argv[1])))


if __name__ == "__main__":
    main()
