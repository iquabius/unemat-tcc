#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""nota-no-latexdiff.py — tira do caminho do latexdiff o argumento opcional
das notas para o orientador (\\notamudou e \\notapergunta, no
texto/latex/tcc.tex), para a nota cuja opção mudou ([acima=...], [inline])
sair com as marcas dentro dela.

    bin/nota-no-latexdiff.py antes VELHO NOVO   reescreve os .tex das duas pastas
    latexdiff --append-safecmd='TCC[a-z]+|pergunta' \\
        --append-context2cmd='nota(?:mudou|pergunta)' ... |
        bin/nota-no-latexdiff.py depois >latexdiff.tex

O latexdiff 1.4.0 divide a nota mudada na abertura, até a chave do
argumento, nas palavras e na chave que fecha. Com a opção dentro da
abertura, a opção mudada faz duas aberturas diferentes: a velha vai para um
comentário %DIFDELCMD, e o bloco acrescentado abre fora da nota nova e fecha
dentro dela. Com as notas desligadas (o [disable] da versão entregue), o
\\DIFaddend some com o argumento, e o bin/anotar-latexdiff.py não fecha a
mudança.

O passo "antes" leva a opção para o começo do argumento, num comando
seguro: \\notamudou[acima=1cm]{X} vira \\notamudou{\\TCCnotaopc{acima=1cm}X}.
Os espaços e os comentários que o TeX pula antes da chave saem, e a abertura
fica igual nos dois lados: o cruzamento da opção não tem de onde sair.

A chave que fecha tem outro: o latexdiff pode juntar o trecho igual de menos
de três palavras ou sinais à última mudança antes dele (MINWORDSBLOCK), que
pode ser a nota, e a palavra igual colada à chave a faz diferente da do outro
lado. O passo "antes" põe depois da chave o \\NOTAfim{..}, um comando que o
latexdiff não conhece e por isso não junta, e o "depois" o tira.

Na reescrita pesada, o latexdiff pode casar outros trechos e deixar as duas
aberturas sem par. Para esse caso, o passo "depois" parte, na chave da nota,
o bloco que a cruza (\\DIFaddend antes dela e \\DIFaddbegin depois): as
marcas de bloco não são grupos, e cada nota fica com as suas fechadas.

O passo "depois" devolve a opção nova à nota: tirado o que é apagado, o
\\TCCnotaopc vem logo depois da abertura da nota dele, e o velho, num bloco
apagado, some; a opção que mudou não sai marcada. Na nota que o latexdiff
comentou inteira, a opção volta dentro do comentário.
"""
import re
import sys
from pathlib import Path

import saida_do_latexdiff as sd

OPCAO = r"\\TCCnotaopc(?=\{)"
NOTA = re.compile(r"\\nota(?:mudou|pergunta)(?![A-Za-z@])")
# A nota, com a opção colada à chave dela, ou a opção que uma marca do
# latexdiff separou da nota.
DEVOLVER = re.compile(rf"(?P<nota>{NOTA.pattern})(?P<colada>\{{{OPCAO})?|{OPCAO}")
# O que o TeX pula entre o nome, a opção e o argumento da nota: espaços, com
# uma quebra de linha, e comentários.
PULO = re.compile(r"(?:[ \t]*%[^\n]*\n)*[ \t]*(?:\n[ \t]*(?!\n))?(?:%[^\n]*\n[ \t]*)*")
FIM = re.compile(r"\\NOTAfim\{[a-z]*\}")
COMENTARIO = re.compile(r"(?<!\\)%[^\n]*\n[ \t]*")
# O lugar de onde a opção saiu, para apagar a marca que só tinha ela, e o
# bloco que só tinha essa marca, com o espaço que o TeX pula depois dele.
VAGA = "\0"
BLOCO_VAGO = re.compile(
    r"\\DIF(add|del)begin(?:FL)? \\DIF\1(?:FL)?\{\0\}\\DIF\1end(?:FL)? ?"
    r"|\\DIF(?:add|del)(?:FL)?\{\0\}|\0")
# A parte vazia de um bloco partido, marcada pela VAGA.
BLOCO_PARTIDO = re.compile(r"\\DIF(add|del)begin(?:FL)? \0\0?\\DIF\1end(?:FL)? ?|\0")
# No bloco, o CUSTOMDIFCMD do bin/latexdiff-tcc.sh troca a sigla da opção.
SIGLA = re.compile(r"\\ADD(?=[gG]ls(?:pl)?(?![A-Za-z]))")


def trocar(texto, trocas):
    """O texto com cada (início, fim, o que entra) de trocas, que não se
    sobrepõem; as de mesmo início e fim saem na ordem da lista."""
    saida, pos = [], 0
    for inicio, fim, novo in sorted(trocas, key=lambda t: t[:2]):
        saida += [texto[pos:inicio], novo]
        pos = fim
    return "".join(saida) + texto[pos:]


def achar(texto):
    """Cada nota que o TeX lê: o achado do nome, o lugar da chave do
    argumento e o fim dele, e a opção como \\TCCnotaopc{..}."""
    leitura = sd.ler(texto, desde=0)
    for m in NOTA.finditer(texto):
        if not leitura.comando(m.start()):
            continue
        chave = abre = PULO.match(texto, m.end()).end()
        opcao = ""
        if texto.startswith("[", abre):
            if (fim := leitura.fim_do_par(abre, "]")) is None:
                continue
            opcao = "\\TCCnotaopc{" + COMENTARIO.sub("", texto[abre + 1:fim - 1]) + "}"
            chave = PULO.match(texto, fim).end()
        if not texto.startswith("{", chave) or (fim := leitura.fim_do_par(chave)) is None:
            continue
        yield m, chave, fim, opcao



def marcar(texto):
    """Leva a opção de cada nota que o TeX lê para o começo do argumento
    dela, sem os comentários de dentro da opção, que o TeX não lê e o
    latexdiff leria como código, tira o que o TeX pula antes da chave e põe
    o fim depois da que fecha."""
    trocas = []
    for m, chave, fim, opcao in achar(texto):
        trocas += [(m.end(), chave + 1, "{" + opcao), (fim, fim, "\\NOTAfim{}")]
    return trocar(texto, trocas)


def devolver(texto):
    """Devolve a opção colada à chave da nota, também na comentada, e põe a
    que uma marca separou dela na nota viva de antes, se não está num bloco
    apagado; a apagada e o fim da nota somem."""
    leitura = sd.ler(texto) or sd.ler(texto, desde=0)
    trocas = []
    nota = None  # o fim do nome da última nota viva
    for m in DEVOLVER.finditer(texto):
        if m["nota"] and leitura.comando(m.start()):
            nota = m.end("nota")
        if m["nota"] and not m["colada"]:
            continue
        fim = leitura.fim_do_par(m.end())
        if fim is None:
            continue
        opcao = "[" + SIGLA.sub(r"\\", texto[m.end() + 1:fim - 1]) + "]"
        if m["colada"]:
            trocas.append((m.end("nota"), fim, opcao + "{"))
            continue
        bloco = leitura.bloco_em(m.start())
        if (nota is not None and leitura.comando(m.start())
                and (bloco is None or bloco.lado == "add")):
            trocas.append((nota, nota, opcao))
        trocas.append((m.start(), fim, VAGA))
    return partir(FIM.sub("", BLOCO_VAGO.sub("", trocar(texto, trocas))))


def partir(texto):
    """Parte na chave da nota viva o bloco que a cruza; a parte que fica
    vazia some."""
    leitura = sd.ler(texto) or sd.ler(texto, desde=0)
    trocas = []
    for m in NOTA.finditer(texto):
        if not leitura.comando(m.start()):
            continue
        abre = m.end()
        if texto.startswith("[", abre):
            abre = leitura.fim_do_par(abre, "]", apagado=False) or abre
        if not texto.startswith("{", abre):
            continue
        fim = leitura.fim_do_par(abre, apagado=False)
        if fim is None or leitura.bloco_em(m.start()) == leitura.bloco_em(fim - 1):
            continue
        # Depois da marca, o TeX pula o fim da linha, que separa palavras:
        # ela vai para depois dele, salvo antes de uma linha em branco.
        volta = fim + bool(re.match(r"\n[ \t]*[^\s]", texto[fim:]))
        for antes, depois, k in ((m.start(), abre + 1, m.start()),
                                 (fim - 1, volta, fim - 1)):
            if (bloco := leitura.bloco_em(k)) is not None:
                fl = "FL" if bloco.fl else ""
                trocas += [(antes, antes, f"{VAGA}\\DIF{bloco.lado}end{fl} "),
                           (depois, depois, f"\\DIF{bloco.lado}begin{fl} {VAGA}")]
    return BLOCO_PARTIDO.sub("", trocar(texto, trocas))


def main():
    if len(sys.argv) == 4 and sys.argv[1] == "antes":
        lados = [{arq: arq.read_text(encoding="utf-8", errors="surrogateescape")
                  for arq in sorted(Path(pasta).rglob("*.tex"))} for pasta in sys.argv[2:]]
        for lado in lados:
            for arq, texto in lado.items():
                novo = marcar(texto)
                if novo != texto:
                    arq.write_text(novo, encoding="utf-8", errors="surrogateescape")
    elif sys.argv[1:] == ["depois"]:
        sys.stdout.write(devolver(sys.stdin.read()))
    else:
        sys.exit("uso: nota-no-latexdiff.py antes VELHO NOVO "
                 "| nota-no-latexdiff.py depois <latexdiff.tex")


if __name__ == "__main__":
    main()
