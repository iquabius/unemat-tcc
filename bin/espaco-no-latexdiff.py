#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""espaco-no-latexdiff.py — devolve à saída do latexdiff os espaços entre
palavras que o latexdiff 1.4.0 deixa de imprimir em volta de uma marca.

    latexdiff --config=MAXCHANGESLETTER=0 ... | bin/espaco-no-latexdiff.py >latexdiff.tex

O PDF do latexdiff ao vivo de 2026-11-28 imprimia "deixama antiga" e
"preçoscria" (o par de "deixa a antiga" com "deixam a antiga", e o de
"preços cria uma" com "preços, as duas versões criam uma"). São dois
defeitos do latexdiff, e não do texto nem dos outros filtros:

- A troca de uma palavra só por outra que difere dela por um trecho de
  letras a mais ou a menos sai marcada por letra (o MAXCHANGESLETTER do
  latexdiff, 1 por padrão). Ao separar as letras, o latexdiff perde o
  espaço que vinha depois da palavra, e a marca no fim dela fica
  seguida só de espaços (dois, em
  "deixa\\DIFaddbegin \\DIFadd{m}\\DIFaddend  a antiga"): o TeX pula
  os espaços depois de uma palavra de controle, e o "m" cola no "a". O
  conserto do próprio latexdiff (o {} depois da marca quando a troca
  termina em espaço) nunca casa, porque o espaço já se
  perdeu; e na saída não se sabe mais se havia espaço ou pontuação depois
  da palavra ("deixam." sai igual). Por isso o bin/latexdiff-tcc.sh roda
  o latexdiff com MAXCHANGESLETTER=0, e este filtro marca as letras ele
  mesmo: tiradas as letras iguais do começo e do fim das duas palavras,
  o meio que sobra tem de estar só numa delas, acrescentado ou tirado,
  e guarda o espaço que vinha depois da palavra nova, com {} antes dele
  quando a marca fecha a palavra.

- O espaço entre duas palavras fica com a palavra de antes. Quando a nova
  versão põe pontuação, um comando ou matemática logo depois dela
  ("preços,"), o latexdiff escreve a palavra como está na nova, sem
  espaço, e o trecho apagado que vem logo depois cola nela. Sem a marca
  por letra do latexdiff, um bloco apagado colado a uma letra latina,
  grega ou cirílica, cujo texto começa por uma delas, pode nascer
  assim, e o filtro o toma por isso: duas letras dessas sem espaço
  entre elas são uma palavra só para o latexdiff (um comentário logo
  depois da palavra, na nova, também o cola). O acento em comando com a
  letra sem chaves (\\'e, \\c c) conta como letra, dos dois lados. O
  acento com a letra entre chaves (\\'{e}, \\c{c}, \\c {c}) não conta,
  de nenhum dos lados: o
  latexdiff não o junta às letras vizinhas, e "caf\\'{e}" trocado por
  "caf," sai com o "\\'{e}" apagado logo depois do "caf", colado como
  estava. O filtro põe um espaço antes
  do bloco: "preços [cria ], as duas versões criam". Também o põe quando a
  letra do bloco vem dentro do \\emph ou de outro comando de fonte
  ("preços [\\texttt{map}]"), embora ali o texto velho pudesse vir
  colado de propósito ("super\\emph{mercado}" trocado por "super,"),
  caso raro no texto, contra o comum que o espaço conserta. Pela mesma
  razão, o põe depois do realce ("\\realce{gato} [cão]"): os marcadores
  do realce não imprimem nada, e "\\realce{gato}cão" trocado por
  "\\realce{gato}," também ganha o espaço. O mesmo vale para o bloco que
  vem depois do parêntese, do colchete ou das aspas que fecham ("''",
  "”", "»" e o fim do \\enquote, que o bin/fonte-no-latexdiff.py troca
  pelo \\TCCfechaaspas antes do latexdiff), ou da chave que fecha o
  argumento de um comando de fonte, de uma sigla (\\gls, \\glspl, \\Gls,
  \\Glspl), de uma citação (\\cite, \\textcite, \\parencite, \\autocite,
  as formas com s, \\citeauthor e \\citeyear) ou de uma referência
  (\\ref, \\autoref): "\\emph{framework}
  [cria ]", "(2020) [cria ]", "\\gls{pr} [cria ]", que no texto velho
  vinha depois de um espaço; a
  palavra colada ao fechamento, como o plural ("\\emph{a}s" trocado por
  "\\emph{a},"), ganha um espaço que não tinha.

  Fora esses, o resto fica colado, porque no texto velho também podia
  estar: o trecho que começa por pontuação, parêntese, aspas,
  algarismo, matemática, um comando que não seja de fonte ou o acento
  com chaves, e o que vem depois de uma palavra de controle
  ("\\ldots[x]", também com o {}), da chave de outro comando
  ("\\alvopergunta{p1}[Pergunta-se]", que abre o parágrafo), do acento
  com chaves, do colchete que abre ("{[}"), da aspa reta ('"'), que
  abre e fecha, do ’ e da aspa simples, que são também o apóstrofo
  ("d’água"), do "\\}", de um literal, de um algarismo ("2.5[kg]"), de
  um sinal (o "×") ou de um ideograma. Desses, o que perdeu o espaço
  sai colado, como antes do filtro ("Silva[(2020) ],").

  A regra decide pelos caracteres em volta da marca, e erra em formas
  raras do TeX, que ficam como limites, sem conserto:
  - o trecho apagado logo depois do "\\\\" ("Antes.\\\\ cria" trocado por
    "Antes.\\\\,") fica colado à quebra de linha;
  - o comando de fonte cuja letra vem depois de outra chave ou de um
    comentário ("\\emph{{cria}}") deixa o trecho colado;
  - o trecho apagado que começava por um comando, colado à palavra de
    antes ("preços\\relax cria", que imprime "preçoscria", e
    "preços\\LaTeX{}cria"), ganha o espaço, porque o latexdiff põe o
    comando numa linha %DIFDELCMD, que o filtro pula;
  - a palavra de controle com "@" ("\\foo@x", com o \\makeatletter) antes
    da marca conta como letra e ganha o espaço;
  - a letra de outro alfabeto que separa as palavras por espaço, como a
    hebraica, e o KELVIN SIGN e o OHM SIGN, cujo nome no Unicode não
    começa por LATIN nem GREEK, deixam o trecho colado, e também a
    letra com um acento combinante fora dos cinco blocos (U+0483) antes
    da marca;
  - o trecho apagado que começa pelo acento de letra sem chaves, que o
    latexdiff não junta às letras vizinhas ("pa\\c co" trocado por
    "pa,", em que o "\\c co" vinha colado de propósito), ganha o espaço;
  - o grupo a mais depois do argumento ("\\emph{a}{b}[cria]") e o
    argumento vazio ("\\emph{}[cria]") ganham o espaço, e o espaço entre
    o comando e o argumento ("\\cite {x}[cria]") deixa o trecho colado;
  - o comentário com a quebra de linha antes do trecho apagado ("café%
    nota" e "[cria]" na linha seguinte) deixa o trecho colado;
  - a busca acha a chave que abre a menos de 2000 caracteres da que
    fecha, e a barra do comando a até 200 caracteres da chave que abre:
    o argumento ou as opções da citação mais longos deixam o trecho
    colado;
  - o "\\\\emph{a}" (a quebra de linha e o texto "emph{a}") ganha o
    espaço como o \\emph, e a chave sem par num comentário ou num
    literal dentro do argumento desencontra a busca da chave que abre.

A marca por letra fica fora das figuras e das tabelas (as marcas FL),
onde o latexdiff também não a fazia, e fora do preâmbulo, que o filtro
não lê: o \\title mudado sai com a palavra inteira. As marcas num
comentário, num literal ou no código apagado não contam, pela leitura do
bin/saida_do_latexdiff.py, como nos outros filtros.

O ": o . No" da troca de ": o par" por ". No par" não é defeito: o trecho
apagado é ": o " e o novo ". No ", cada um com o espaço dele.
"""
import re
import sys
import unicodedata

import saida_do_latexdiff as sd

# Os acentos combinantes, dos cinco blocos do Unicode que os reúnem (de
# U+0300 a U+036F, os suplementos, os de símbolos e as metades). No Perl
# eles são \w, e o "é" decomposto não se parte.
COMBINANTE = "[" + "".join(chr(a) + "-" + chr(b) for a, b in (
    (0x300, 0x36F), (0x1AB0, 0x1AFF), (0x1DC0, 0x1DFF), (0x20D0, 0x20FF),
    (0xFE20, 0xFE2F))) + "]"
# A palavra, perto do $word do latexdiff: o \w do Python (letras,
# algarismos e o sublinhado; os ideogramas também, e o $word tem um ramo
# próprio para os Han, os hiragana e os katakana), hífen, asterisco e os
# acentos em comando (\'e). Cada unidade leva junto os acentos
# combinantes das cinco faixas que a seguem.
LETRA = r"""(?:[-\w*]|\\["'`~^][A-Za-z*])""" + COMBINANTE + "*"
PALAVRA = "(?:" + LETRA + ")+"
# O espaço depois da palavra, dentro da marca: o latexdiff guarda ali
# também os espaços do Unicode, como o inseparável (U+00A0) e o estreito
# (U+202F), e não o ~, que é um símbolo à parte para ele.
ESPACO = r"[^\S\n]*\n?[^\S\n]*"

TROCA = re.compile(
    r"\\DIFdelbegin \\DIFdel\{(?P<velha>" + PALAVRA + r")\s*\}"
    r"\\DIFdelend \\DIFaddbegin \\DIFadd\{(?P<nova>" + PALAVRA
    # O espaço depois do \DIFaddend falta antes de um comando, como o
    # \end{document} logo depois da troca.
    + r")(?P<espaco>" + ESPACO + r")\}(?P<fim>\\DIFaddend)(?![A-Za-z]) ?")

# O bloco apagado colado à palavra de antes: depois das aberturas do
# \DIFdel e dos comandos de fonte (os do LaTeX, entre eles os do
# COM_ARGUMENTO do bin/glossario-no-latexdiff.py, e os \TCCemph... do
# DEVOLVER do bin/fonte-no-latexdiff.py, que o test_espaco_no_latexdiff
# compara com esta lista), a primeira letra impressa.
FONTE = (r"\\(?:DIFdel(?:FL)?|emph"
         r"|text(?:bf|md|it|sl|up|sc|tt|sf|rm|normal)"
         r"|TCC(?:emph|textbf|textit|texttt))\{")
# O acento em comando com a letra sem chaves, logo depois ou depois de
# espaço: \'e, \c c. Os de letra (\c, \v, \u...) levam o espaço, que os
# separa de um comando como o \cite. O acento com a letra entre chaves
# (\'{e}, \c{c}) não conta como letra, de nenhum dos lados: o latexdiff
# não o junta às letras vizinhas, e o "caf\'{e}" trocado por "caf," sai
# com o "\'{e}" apagado logo depois do "caf", que ali vem colado.
ACENTO = r"""\\(?:["'`~^=.]\s*|[cvuHrkdbt]\s+)[A-Za-z]"""
# O que fecha uma palavra impressa antes da marca: o parêntese, o
# colchete e as aspas que fecham, e a chave do argumento de um comando de
# fonte, do \enquote (o \TCCfechaaspas que o bin/fonte-no-latexdiff.py
# põe no lugar do fim dele), de uma sigla, de uma citação ou de uma
# referência ("\emph{framework}", "\gls{pr}", "\cite{x}", "\ref{x}").
# No texto velho, a palavra apagada vinha depois de um espaço, salvo a
# colada ao fechamento, como o plural ("\emph{a}s"). O ’ e a aspa
# simples ficam de fora, porque são também o apóstrofo ("d’água"). A
# chave de outro comando (\alvopergunta{p1}, que abre o parágrafo, o
# \label, o acento com chaves) e o {} vazio (\ldots{}) não contam: ali o
# texto vinha colado.
FECHA = ")", "]", "''", "”", "»"
IMPRIME = re.compile(
    r"\\(?:emph|text(?:bf|md|it|sl|up|sc|tt|sf|rm|normal)"
    r"|TCC(?:emph|textbf|textit|texttt|fechaaspas)|enquote|[gG]ls(?:pl)?"
    r"|(?:text|paren|auto)?cites?|cite(?:author|year)|(?:auto)?ref)\*?"
    r"(?:\[[^\[\]]*\]|\{[^{}]*\})*\Z")
MARCADOR_DO_REALCE = "\\REALCEinicio{}", "\\REALCEfim{}"
# Entre o \DIFdelbegin e o \DIFdel, o latexdiff põe numa linha comentada
# o comando apagado que ele não marca, como o marcador do realce que saiu
# ("%DIFDELCMD < \REALCEinicio{}%%%"); a linha não imprime nada.
COLADA = re.compile(r"\\DIFdelbegin(?:FL)? (?:%DIFDELCMD <[^\n]*\n)*(?=(?:"
                    + FONTE + r")+(?P<primeira>" + ACENTO + "|.))", re.S)


def letra(c):
    """Se c é letra de um alfabeto que separa as palavras por espaço: a
    latina, a grega e a cirílica, pelo nome do caractere no Unicode, dos
    dois lados da marca colada. O algarismo cola na letra sem espaço
    ("2.5kg"), o sinal (o × e o ÷, no meio da faixa das latinas
    acentuadas) não é letra, e o ideograma não leva espaço entre as
    palavras."""
    return c.isalpha() and unicodedata.name(c, "").startswith(
        ("LATIN ", "GREEK ", "CYRILLIC "))


def abre(tex, k):
    """O índice da chave que abre a que fecha em tex[k], ou None. As chaves
    escapadas (\\{, \\}) não contam."""
    nivel = 0
    for i in range(k, max(-1, k - 2000), -1):
        if tex[i] not in "{}":
            continue
        barras = 0
        while i - 1 - barras >= 0 and tex[i - 1 - barras] == "\\":
            barras += 1
        if barras % 2:
            continue
        nivel += 1 if tex[i] == "}" else -1
        if nivel == 0:
            return i
    return None


def depois_de_palavra(tex, k, leitura):
    """Se antes de k vem o fim de uma palavra: uma letra, com os acentos
    combinantes que a seguem, que não feche uma palavra de controle
    (\\ldots), um fechamento (FECHA) que a leitura lê como texto, ou a
    chave que fecha o argumento de um comando de fonte, do \\enquote, de
    uma sigla, de uma citação ou de uma referência (IMPRIME). As letras
    depois de um número par de barras são palavra, como o "palavra" da
    quebra de linha em "\\\\palavra". Os marcadores do
    realce, que o bin/realce-no-latexdiff.py põe antes do latexdiff e tira
    depois deste filtro, não imprimem nada, e o que vem antes deles
    conta."""
    while (marcador := next((m for m in MARCADOR_DO_REALCE
                             if tex.endswith(m, 0, k)), None)):
        k -= len(marcador)
    if tex.endswith(FECHA, 0, k):
        return leitura.texto_em(k - 1)  # não o \), o \] nem o fim do \verb)x)
    if k > 0 and tex[k - 1] == "}":
        if leitura.literal_em(k - 1) is not None or leitura.comando(k - 2):
            return False  # no literal, ou o \}
        ini = abre(tex, k - 1)
        return (ini is not None
                and IMPRIME.search(tex, max(0, ini - 200), ini) is not None)
    while k > 0 and re.fullmatch(COMBINANTE, tex[k - 1]):
        k -= 1
    if k == 0 or not letra(tex[k - 1]):
        return False
    while k > 0 and tex[k - 1].isascii() and tex[k - 1].isalpha():
        k -= 1
    barras = 0
    while k > barras and tex[k - 1 - barras] == "\\":
        barras += 1
    return barras % 2 == 0


def letras(palavra):
    return re.findall(LETRA, palavra)


def por_letra(m):
    """A troca marcada por letra, ou None se não for uma inserção ou uma
    remoção só, dentro da palavra."""
    velha, nova = letras(m["velha"]), letras(m["nova"])
    if velha == nova:
        return None
    ini = 0
    while ini < min(len(velha), len(nova)) and velha[ini] == nova[ini]:
        ini += 1
    fim = 0
    while (fim < min(len(velha), len(nova)) - ini
           and velha[-1 - fim] == nova[-1 - fim]):
        fim += 1
    meio_velho = velha[ini:len(velha) - fim]
    meio_novo = nova[ini:len(nova) - fim]
    if meio_velho and meio_novo:
        return None  # substituição: duas marcas, fica a troca da palavra
    if meio_novo:
        marca = f"\\DIFaddbegin \\DIFadd{{{''.join(meio_novo)}}}\\DIFaddend"
    else:
        marca = f"\\DIFdelbegin \\DIFdel{{{''.join(meio_velho)}}}\\DIFdelend"
    depois = "".join(nova[len(nova) - fim:])
    espaco = m["espaco"]
    if depois:
        return "".join(nova[:ini]) + marca + " " + depois + espaco
    # A marca fecha a palavra: o {} guarda o espaço que vem depois.
    return "".join(nova[:ini]) + marca + ("{}" + espaco if espaco else " ")


def consertar(tex):
    leitura = sd.ler(tex)
    if leitura is None:
        return tex  # o bin/latexdiff-tcc.sh já recusa a saída sem ela

    def marca(k):
        """Se em k começa uma marca de bloco que o TeX lê."""
        return leitura.comeca(k, "marca") is not None

    trocas = []  # (início, fim, o que entra), em ordem
    coladas = set()
    for m in COLADA.finditer(tex, leitura.desde):
        primeira = m["primeira"]
        if not (re.fullmatch(ACENTO, primeira) or letra(primeira)):
            continue
        if depois_de_palavra(tex, m.start(), leitura) and marca(m.start()):
            trocas.append((m.start(), m.start(), " "))
            coladas.add(m.start())
    for m in TROCA.finditer(tex, leitura.desde):
        if m.start() in coladas:
            # A troca colada à palavra de antes fica inteira, depois do
            # espaço: marcada por letra, ela se juntaria àquela palavra.
            continue
        if not (marca(m.start()) and marca(m.start("fim"))):
            continue  # num comentário, num literal ou no código apagado
        if novo := por_letra(m):
            trocas.append((m.start(), m.end(), novo))
    trocas.sort(key=lambda t: (t[0], t[1]))
    partes, feito = [], 0
    for ini, fim, novo in trocas:
        partes += [tex[feito:ini], novo]
        feito = fim
    return "".join(partes) + tex[feito:]


def main():
    if sys.argv[1:]:
        sys.exit("uso: latexdiff ... | espaco-no-latexdiff.py >latexdiff.tex")
    sys.stdout.write(consertar(sys.stdin.read()))


if __name__ == "__main__":
    main()
