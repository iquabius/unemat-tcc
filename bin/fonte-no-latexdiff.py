#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""fonte-no-latexdiff.py — leva à saída do latexdiff os comandos de fonte
(\\emph, \\textbf, \\textit, \\texttt) com o termo inteiro dentro da marca da
mudança, e as aspas (\\enquote, do csquotes) com as palavras mudadas marcadas.

    bin/fonte-no-latexdiff.py antes ARQ.tex...     reescreve os .tex no lugar
    latexdiff --append-safecmd='TCC[a-z]+' ... | bin/fonte-no-latexdiff.py depois >latexdiff.tex

Como comandos de texto, o latexdiff 1.4.0 divide \\emph{termo} em \\emph{, as
palavras e }, e pode casar a abertura de um \\emph apagado com a de outro
acrescentado parágrafos adiante: o argumento passa a cobrir o texto apagado
entre os dois, e o \\par dentro dele não compila ("Paragraph ended before
\\text@command was complete"). O --exclude-textcmd não serve: com o ulem, o
latexdiff tira o \\emph e os \\text.. dos comandos seguros, e o termo apagado
sumiria num comentário %DIFDELCMD.

O passo "antes" troca \\emph{termo} por \\TCCemph{termo}, um comando que o
latexdiff não divide e, declarado seguro, põe inteiro dentro do \\DIFadd ou
do \\DIFdel; o termo trocado sai apagado e reescrito inteiro. Só troca o
argumento sem barra invertida nem chave: um \\footnote dentro do \\DIFdel não
compila, e o \\cite e o \\gls perderiam o tratamento do latexdiff. Esses
ficam comandos de texto, sujeitos ao casamento, que só se dá entre dois
deles.

O passo "depois" devolve o nome. Dentro de um bloco mudado
(\\DIFaddbegin...\\DIFaddend, \\DIFdelbegin...\\DIFdelend), o termo sai um
comando por palavra, \\emph{Programação} \\emph{Funcional}: o \\sout e o
\\uwave do ulem compõem cada grupo numa caixa que não quebra, e o termo de
várias palavras sairia pela margem. Fora dos blocos, no texto que não
mudou, o termo volta como estava, e também o termo com um comentário
dentro: o partido entre linhas num comentário %DIFDELCMD do latexdiff,
como o de uma nota para o orientador apagada.

O \\enquote{X} não é comando que o latexdiff conheça, e a citação que mudou
saía sem marca; como comando de texto, teria o casamento acima. O passo
"antes" troca as pontas do que o TeX lê, o \\enquote sem estrela seguido da
chave (com espaços no meio, sem comentário), por duas marcas seguras sem
argumento de texto, \\TCCabreaspas{o}X\\TCCfechaaspas{o} ({i}, nas aspas
de dentro de outras): X entra no latexdiff como texto corrido, e não há
grupo que ele possa abrir numa citação e fechar noutra. O passo "depois"
devolve o
\\enquote de fora, com os de dentro dele, que saiu fora dos blocos e sem
marca; nos outros, põe os sinais do próprio csquotes (\\textooquote,
\\textcoquote e, dentro, \\textoiquote e \\textciquote), no estilo do
documento e sem grupo. Os de dentro valem em qualquer profundidade, também
numa nota de rodapé da citação, onde o csquotes volta às de fora.

Como no texto corrido, o latexdiff escolhe onde cortar entre trechos
iguais: a citação apagada colada a outra que fica, que começa pelas mesmas
palavras, pode sair riscada da primeira palavra diferente até o começo
igual da outra, com as aspas do meio: \\enquote{a b} \\enquote{a c} que
perde a primeira sai "a [b" "a] c", com as mesmas letras na página.
"""
import re
import sys

import saida_do_latexdiff as sd

FONTE = re.compile(r"\\(emph|textbf|textit|texttt)\{([^{}\\]*)\}")
DEVOLVER = re.compile(r"\\TCC(?P<cmd>emph|textbf|textit|texttt)\{(?P<arg>[^{}\\]*)\}")

ENQUOTE = re.compile(r"\\enquote(?=\s*\{)")
# As aspas de fora, sem outras de fora e sem marca do latexdiff no meio, e o
# sinal solto de cada lado e nível.
ASPAS = re.compile(r"\\TCCabreaspas\{o\}((?:(?!\\TCCabreaspas\{o\}|\\DIF|%DIF).)*?)"
                   r"\\TCCfechaaspas\{o\}", re.S)
SINAL = re.compile(r"\\TCC(abre|fecha)aspas\{([oi])\}")


def marcar_aspas(texto):
    """Troca as pontas de cada \\enquote{X} que o TeX lê pelas duas marcas
    seguras; o de um comentário, o de um literal e o sem a chave que fecha
    ficam como estão."""
    leitura = sd.ler(texto, desde=0)
    trocas, fora = [], 0  # fora: o fim das aspas de fora
    for m in ENQUOTE.finditer(texto):
        if not leitura.comando(m.start()):
            continue
        abre = texto.index("{", m.end())
        fim = leitura.fim_do_par(abre)
        if fim is None:
            continue
        nivel = "i" if m.start() < fora else "o"
        fora = max(fora, fim)
        trocas += [(m.start(), abre + 1, f"\\TCCabreaspas{{{nivel}}}"),
                   (fim - 1, fim, f"\\TCCfechaaspas{{{nivel}}}")]
    saida, pos = [], 0
    for inicio, fim, novo in sorted(trocas):
        saida += [texto[pos:inicio], novo]
        pos = fim
    return "".join(saida) + texto[pos:]


def devolver_aspas(texto):
    """Devolve o \\enquote de fora, com os de dentro, que saiu fora dos
    blocos e sem marca; nos outros, o sinal."""
    leitura = sd.ler(texto) or sd.ler(texto, desde=0)

    def enquote(m):
        if leitura.bloco_em(m.start()):
            return m[0]
        miolo = SINAL.sub(lambda s: "\\enquote{" if s[1] == "abre" else "}", m[1])
        return "\\enquote{" + miolo + "}"

    def sinal(m):
        return f"\\text{'o' if m[1] == 'abre' else 'c'}{m[2]}quote{{}}"

    return SINAL.sub(sinal, ASPAS.sub(enquote, texto))


def marcar(texto):
    """Troca \\emph{termo}, de termo simples, por \\TCCemph{termo}, e os outros
    três; e as aspas."""
    return marcar_aspas(FONTE.sub(r"\\TCC\1{\2}", texto))


def devolver(texto):
    """Devolve o nome; dentro de bloco mudado, um comando por palavra, salvo
    no argumento com um %. O bloco é o da leitura do
    bin/saida_do_latexdiff.py, do corpo, ou do trecho inteiro, se ele não tem
    o \\begin{document}."""
    leitura = sd.ler(texto) or sd.ler(texto, desde=0)

    def troca(m):
        cmd, arg = m["cmd"], m["arg"]
        # O termo partido entre linhas dentro de um comentário do latexdiff
        # traz o %DIFDELCMD < da linha seguinte: dividido, o % iria para
        # uma linha ativa e esconderia a chave que fecha o comando.
        if leitura.bloco_em(m.start()) and "%" not in arg:
            arg = re.sub(r"\s+", lambda e: "}" + e[0] + "\\" + cmd + "{", arg)
        return "\\" + cmd + "{" + arg + "}"

    return devolver_aspas(DEVOLVER.sub(troca, texto))


def main():
    if len(sys.argv) > 2 and sys.argv[1] == "antes":
        for nome in sys.argv[2:]:
            with open(nome, encoding="utf-8", errors="surrogateescape") as f:
                texto = f.read()
            novo = marcar(texto)
            if novo != texto:
                with open(nome, "w", encoding="utf-8", errors="surrogateescape") as f:
                    f.write(novo)
    elif sys.argv[1:] == ["depois"]:
        sys.stdout.write(devolver(sys.stdin.read()))
    else:
        sys.exit("uso: fonte-no-latexdiff.py antes ARQ.tex... "
                 "| fonte-no-latexdiff.py depois <latexdiff.tex")


if __name__ == "__main__":
    main()
