#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""par-no-latexdiff.py — mostra a listagem que passou da largura inteira a
uma coluna de um par lado a lado, ou de uma coluna à largura inteira.

    latexdiff ... | bin/listagem-no-latexdiff.py |
        bin/par-no-latexdiff.py [--velho=DIR] [--novo=DIR]

Quando duas listagens, cada uma no seu float, com a legenda e a fonte,
viram as colunas (a) e (b) de um Código só (o ladoalado do
texto/latex/src_code.sty), o latexdiff casa o código velho de cada uma
com o da coluna e deixa entre as duas colunas, num bloco apagado, o que
sobrou da primeira e da segunda: a fonte da primeira, o fim e o começo
dos floats e a legenda da segunda. O bloco saía dentro da coluna (a),
espremido na metade da largura, e os títulos novos das colunas, sem
marca. No contrário, o par que volta a duas listagens, os títulos das
colunas sumiam do PDF, no comentário do latexdiff, e nada dizia que a
listagem tinha sido uma coluna.

Este filtro, depois do bin/listagem-no-latexdiff.py, de que lê as
marcas, faz o seguinte (variante L1, escolhida pelo autor em 2026-11-19
entre protótipos compilados):

- de uma para duas colunas: a legenda apagada da segunda listagem sai
  do bloco e vai logo abaixo da legenda nova, na largura inteira, na
  forma das legendas (o \\caption* do pacote caption), e a fonte apagada
  sai, quando está escrita igual à do par; o título novo de cada
  coluna ganha a marca do acrescentado; a coluna cujo código já existia
  (o minted que não mudou ou a listagem comparada linha a linha) ganha,
  no canto de cima do quadro do código, a aba "listagem / antes na /
  largura toda";
- de duas colunas para uma: o título da coluna cujo código já existia
  volta, apagado, acima desse código, como o \\colunadecodigo o
  escrevia, e a listagem ganha a aba "listagem / antes na / coluna
  (a)" ou "(b)".

A aba é a da MOLDURA do bin/figura-no-latexdiff.py, mas no
azul-acinzentado escuro (#4A6584), um tom da borda do código: a troca de
largura não é acréscimo nem remoção, e a borda (#7C99B6) dava ao texto
branco da aba 3,0:1, abaixo do 4,5:1 da WCAG 1.4.3; o escuro dá 6,0:1.
Na coluna da direita e na listagem da largura inteira, ela fica na
margem direita; na coluna da esquerda, na margem esquerda, além dos
números, ligada ao quadro por um traço, como a aba da listagem nova
(escolhas do autor em 2026-11-18 e 2026-11-19). Ela entra antes do
código, num \\vbox de altura zero, e não muda a altura da coluna. A
legenda e o título apagados que voltam ocupam altura, e a "Fonte:"
pode descer com eles, pela exceção da regra de altura do AGENTS.md,
seção "Texto" (decisão do autor de 2026-11-19).

O par é o \\begin{ladoalado} num bloco acrescentado, com o
\\end{ladoalado} no código, sem outro \\begin{ladoalado} apagado no
mesmo float (o par que só muda o argumento do ladoalado não troca uma
listagem da largura toda por uma coluna). O bloco apagado de dentro
do par que se tira tem o fim e o começo de um listing comentados e,
além deles, só legendas, no máximo uma fonte e as linhas que o
latexdiff põe entre dois floats (ENTRE_FLOATS): o bloco com mais
alguma coisa, ou com uma fonte diferente da do par, fica como o
latexdiff o deixou. As fontes se comparam cruas, no .tex de cada lado
(--velho e --novo): a da listagem da coluna de antes do bloco, pelo
rótulo dela, no velho, e a do par, pelo \\label dele, no novo; sem as
duas, ou escritas de outra forma, o bloco com a fonte fica. A coluna
do contrário é o \\colunadecodigo apagado fora de um ladoalado da
versão nova, entre um
\\begin{ladoalado} apagado e o \\end{ladoalado} apagado seguinte, com
o rótulo igual ao \\listagemalvo do código que o segue, quando os
dois o têm; o título que só muda num par que continua (o
\\colunadecodigo apagado e o novo, num float com um \\begin{ladoalado}
da versão nova) não ganha aba. A coluna cuja
listagem é nova ou apagada inteira não ganha esta aba; leva a do
bin/listagem-no-latexdiff.py quando ele a pinta. O que é código,
comentário, código apagado e bloco mudado diz a leitura do
bin/saida_do_latexdiff.py.

O custo: o filtro lê as marcas do bin/listagem-no-latexdiff.py (o
\\DIFlstinicio, o \\DIFlstnova e o \\DIFlstapagada) e a forma em que o
latexdiff 1.4.0 deixa a legenda e a fonte apagadas; a forma que mudar
deixa como o latexdiff a deixou a parte do par que depende dela, e o
erro do filtro devolve a saída inteira como veio. O filtro não compila
o que escreve: o título apagado que volta roda os comandos dele. O que
usa um comando que aparece numa linha %DIF < do preâmbulo (a
definição apagada ou só uma menção dele) e que o preâmbulo vivo não
define fica como o latexdiff o deixou; o de um pacote que só o
preâmbulo velho carrega não se vê, e pararia o LaTeX. O "(a)" e o "(b)"
do título novo, que o \\colunadecodigo escreve, ficam fora da marca. A
legenda apagada entra antes do bloco acrescentado que abre o par, e por
isso só sai do bloco de entre as colunas quando a legenda nova fecha
antes desse bloco; o bloco acrescentado que inclui a legenda nova, ou o
par sem legenda antes das colunas, deixa o bloco de entre as colunas
como o latexdiff o deixou.
"""
import re
import sys

import saida_do_latexdiff as sd

DOCUMENTO = re.compile(r"(?m)^\\begin\{document\}")
COLUNA = re.compile(r"\\colunadecodigo(?![A-Za-z])")
INICIO_PAR = re.compile(r"\\begin\{ladoalado\}")
FIM_PAR = re.compile(r"\\end\{ladoalado\}")
FIM_FLOAT = re.compile(r"\\end\{%s\}" % sd.FLOAT)
# O começo do código de uma coluna: o minted, ou a listagem que o
# bin/listagem-no-latexdiff.py montou, com o \listagemalvo antes ou
# dentro do grupo.
ALVO = r"\\def\\listagemalvo\{[^{}\n]*\}%\n"
CODIGO = re.compile(
    rf"(?:{ALVO})?(?:(?P<minted>\\begin\{{minted\}})"
    rf"|\\begingroup\n(?:{ALVO})?\\DIFlst(?P<tipo>inicio|nova|apagada)\{{)")
# A legenda apagada, como o latexdiff 1.4.0 a deixa: o \caption
# comentado e o argumento num grupo aberto fora do comentário, que acaba
# na chave que o fecha, seguida de um %DIFAUXCMD.
LEGENDA = re.compile(r"%DIFDELCMD < \\caption\{%\n(?P<abre>\{)%DIFAUXCMD\n")
FONTE = re.compile(r"\\fonte(?P<abre>\{)")
# A legenda nova do par, que o TeX lê.
LEGENDA_NOVA = re.compile(r"\\caption(?:\[[^\]\n]*\])?\{")
ROTULO = re.compile(r"%DIFDELCMD < \\label\{[^{}\n]*\}%%%\n")
# As linhas que o latexdiff 1.4.0 deixa no bloco apagado entre o fim de
# uma listagem e o começo da outra, além da legenda e da fonte: o
# \end{listing} e o \begin{listing} comentados, a linha em branco
# comentada, o %%% e o %DIFAUXCMD. O bloco com outra linha (um \index
# apagado, um parágrafo) fica como veio.
ENTRE_FLOATS = re.compile(
    r"%DIFDELCMD <(?: ?\\(?:end|begin)\{listing\*?\}(?:\[[^\]\n]*\])?| ?%%%)?"
    r"|%(?:DIFAUXCMD)?|\\DIF(?:del|add)(?:begin|end)")
COMENTARIO = re.compile(r"(?<!\\)%[^\n]*\n?")
ROTULO_DA_COLUNA = re.compile(r"\\colunadecodigo\[([^\]\n]*)\]")
# A definição do comando n: o \newcommand e os parentes, o \def e os
# parentes (\gdef, \edef, \xdef) e o \let.
DEFINE = (r"\\(?:(?:re)?newcommand|providecommand|DeclareRobustCommand"
          r"|(?:New|Renew|Provide|Declare)DocumentCommand)\*?\s*\{?\s*\\%(n)s(?![A-Za-z@])"
          r"|\\(?:[gex]?def|let)\s*\\%(n)s(?![A-Za-z@])")
LARGURA_TODA = "listagem antes~na largura~toda"

PREAMBULO = r"""%DIF PAR LADO A LADO (bin/par-no-latexdiff.py)
% A aba da troca de largura, no azul-acinzentado escuro, um tom da borda
% do código (#7C99B6); o escuro dá ao texto branco 6,0:1 (WCAG 1.4.3).
\providecolor{DIFlstlargura}{HTML}{4A6584}
\makeatletter
% A aba no canto de cima do quadro do código que vem logo depois, num
% \vbox de altura zero entre o parágrafo de antes e o código, com o
% \prevdepth de antes, para o código não sair do lugar. Com #1 igual a
% 1, a coluna da esquerda de um par: a aba na margem esquerda, além dos
% números da listagem do filtro, que ocupam na margem até o
% \ladoalado@numerosdofiltro do texto/latex/src_code.sty menos o respiro
% de 6pt, também quando o vão entre as colunas é o estreito, salvo na
% listagem velha com mais algarismos que a nova, que passa dele
% (readme.org, "Duas listagens lado a lado"), ligada ao quadro por um
% traço; senão, a aba na margem direita, encostada no quadro. #2 é o
% texto, uma linha por trecho entre espaços. O estilo de um commit
% anterior ao vão estreito (o bin/gerar-versao.sh compila com o de REF)
% não tem o \ladoalado@numerosdofiltro, e ali o vão é sempre o largo.
\providecommand\DIFlst@numerosdofiltro{%
  \ifdefined\ladoalado@numerosdofiltro\ladoalado@numerosdofiltro
  \else\ladoalado@vao\fi}
% O canto de cima à direita da aba da coluna da esquerda: a reserva dos
% números na margem, o \DIFlst@numerosdofiltro, começa pelo respiro de
% 6pt, e a aba acaba 2pt antes do fim dele, onde a reserva dá aos
% números; o encontro côncavo com o traço passa desse canto.
\providecommand\DIFlst@beiradaaba{\dimexpr-\DIFlst@numerosdofiltro+6pt-2pt\relax}
\providecommand\DIFlstlargura[2]{\par
  \begingroup\dimen@=\prevdepth\nointerlineskip
  \vbox to\z@{\hbox{\tikz[overlay]{%
    \ifnum#1=\@ne
      \DIFmolduraabaesquerdatrue
      \DIFmolduraaba{(\DIFlst@beiradaaba,\DIFmolduraespessura/2)}%
        {DIFlstlargura}{#2}%
      \DIFmolduraabaesquerdafalse
      \draw[line width=\DIFmolduraespessura,draw=DIFlstlargura]
        (\DIFlst@beiradaaba,0pt) -- (0pt,0pt);
    \else
      \DIFmolduraaba{(\linewidth,\DIFmolduraespessura/2)}{DIFlstlargura}{#2}%
    \fi}}\vss}%
  \global\dimen@i=\dimen@\endgroup\prevdepth=\dimen@i}
% A legenda apagada de uma listagem que virou coluna, logo abaixo da
% legenda nova do par, na forma das legendas e sem número.
\providecommand\DIFlegendaapagada[1]{%
  \ifdefined\captionsetup\caption*{#1}\else{\centering#1\par}\fi}
% O título apagado da coluna #1, como o \colunadecodigo o escrevia; #2
% vem no \DIFdel.
\providecommand\DIFcolunaapagada[2]{{\small\DIFdel{(#1)~}#2\par}\vspace{3pt}}
\makeatother
%DIF FIM DO PAR LADO A LADO
"""


def chave(tex, k):
    """O fim (exclusive) do grupo cuja chave abre em k, contadas as chaves,
    sem as de depois de uma barra invertida e as dos comentários; None sem
    o fecho."""
    nivel = 0
    j = k
    while j < len(tex):
        c = tex[j]
        if c == "\\":
            j += 2
            continue
        if c == "%":
            fim = tex.find("\n", j)
            if fim < 0:
                return None
            j = fim
            continue
        nivel += (c == "{") - (c == "}")
        if nivel == 0:
            return j + 1
        j += 1
    return None


def titulo(tex, k):
    """O título do \\colunadecodigo que começa em k: (início, fim) do
    argumento, com as chaves, ou None. O rótulo opcional vem antes, numa
    linha só."""
    m = re.compile(r"\\colunadecodigo(?:\[[^\]\n]*\])?\{").match(tex, k)
    if not m:
        return None
    fim = chave(tex, m.end() - 1)
    return (m.end() - 1, fim) if fim else None


def titulo_apagado(leitura, tex, k):
    """O texto do título do \\colunadecodigo apagado que começa em k, ou
    None. O título que se quebra em linhas fica em várias linhas
    %DIFDELCMD do bloco, e a chave que o fecha, num comentário: lê-se o
    bloco sem os prefixos."""
    b = leitura.bloco_em(k)
    trecho = re.sub(r"\n%DIFDELCMD < ?", "\n", tex[k:b.fim if b else len(tex)])
    arg = titulo(trecho, 0)
    return trecho[arg[0] + 1:arg[1] - 1] if arg else None


def so_no_velho(leitura, tex, texto):
    """Se o texto usa um comando que aparece numa linha apagada do
    preâmbulo (o latexdiff a comenta com %DIF <) e que o preâmbulo vivo
    não define com o \\newcommand e os parentes, o \\def e os parentes
    ou o \\let (DEFINE): o texto apagado que volta com ele pode parar o
    LaTeX. O comando do núcleo, da classe ou de um pacote que só aparece
    ali também conta, e o título que o usa fica no comentário."""
    preambulo = tex[:leitura.desde]
    apagado = "\n".join(l for l in preambulo.splitlines() if l.startswith("%DIF <"))
    vivo = COMENTARIO.sub("", preambulo)
    return any(re.search(r"\\%s(?![A-Za-z@])" % n, apagado)
               and not re.search(DEFINE % {"n": n}, vivo)
               for n in set(re.findall(r"\\([A-Za-z@]+)", texto)))


def fonte_no_tex(diretorio, rotulo):
    """O texto da \\fonte do float de rotulo num .tex de diretorio, cru,
    como o autor o escreveu, ou None: sem o diretório, sem um float só
    com o rótulo ou sem uma fonte só nele. A saída não serve para
    comparar as fontes: o latexdiff põe em volta do texto apagado
    comentários, \\mbox e \\hskip0pt, e comenta o comando que não sabe
    marcar (um \\url), e cada forma pedia uma regra. Pelo mesmo motivo,
    o texto não se normaliza: tirar os comentários e juntar os espaços
    pedia imitar o TeX (o \\\\% e os espaços que ele salta depois de um
    %), e a fonte igual escrita de outra forma cai no fallback."""
    achado = diretorio and rotulo and sd.float_na_fonte(diretorio, rotulo)
    if not achado:
        return None
    fontes = [m for m in FONTE.finditer(achado.tex) if achado.comando(m.start())]
    fim = chave(achado.tex, fontes[0].end() - 1) if len(fontes) == 1 else None
    return achado.tex[fontes[0].end():fim - 1] if fim else None


def rotulo_vivo(leitura, tex, flt):
    """O \\label que o TeX lê no float flt, do \\begin ao \\end que a
    leitura lhe dá (que pode ser o \\end apagado de uma das listagens
    velhas), ou None, se não há um só."""
    rotulos = {m[1] for m in sd.ROTULO.finditer(tex, flt.inicio, flt.fim)
               if leitura.comando(m.start()) and not leitura.literal_em(m.start())}
    return rotulos.pop() if len(rotulos) == 1 else None


def codigo(leitura, tex, k, ate):
    """O casamento do CODIGO, o primeiro código depois de k e antes de
    ate cujo começo o TeX lê, ou None. O minted sem o \\listagemalvo antes
    é ele mesmo o começo do literal; o que fica dentro de um literal não
    conta."""
    for m in CODIGO.finditer(tex, k, ate):
        literal = leitura.literal_em(m.start())
        if leitura.comando(m.start()) and (literal is None or literal.inicio == m.start()):
            return m
    return None


def mesmo_rotulo(tex, k, m):
    """Se o rótulo do \\colunadecodigo que começa em k e o \\listagemalvo
    do casamento m do CODIGO são o mesmo, quando os dois existem: com as
    listagens em outra ordem, o primeiro código depois do título apagado
    é o de outra coluna."""
    coluna = re.compile(r"\\colunadecodigo\[([^\]\n]*)\]").match(tex, k)
    alvo = re.search(r"\\listagemalvo\{([^{}\n]*)\}", m[0])
    return not (coluna and alvo) or coluna[1] == alvo[1]


def ja_existia(leitura, m):
    """Se o código do casamento m existia na versão velha: o minted fora
    de um bloco acrescentado ou a listagem comparada linha a linha."""
    if m["minted"]:
        return not leitura.dentro(m.start("minted"), m.start("minted"), "add")
    return m["tipo"] == "inicio"


def legenda_e_fonte(tex, bloco):
    """O conteúdo da legenda apagada do bloco (sem o \\label comentado) e o
    da fonte apagada, ou None, se o bloco não é o que fica entre duas
    listagens que viraram um par: tirados a legenda e a fonte, só as
    linhas de ENTRE_FLOATS, com o fim e o começo de um listing."""
    # O bloco sem a fonte abre no comentário, depois do espaço que segue
    # o \DIFdelbegin.
    trecho = tex[bloco.dentro:bloco.ate]
    if not (re.search(r"(?m)^ ?%DIFDELCMD < \\end\{listing\*?\}", trecho)
            and re.search(r"(?m)^ ?%DIFDELCMD < \\begin\{listing\*?\}", trecho)):
        return None
    resto, legendas, fontes = trecho, [], []
    for regex, saida in ((LEGENDA, legendas), (FONTE, fontes)):
        while m := regex.search(resto):
            fim = chave(resto, m.start("abre"))
            if fim is None:
                return None
            saida.append(ROTULO.sub("", resto[m.end():fim - 1]).strip())
            resto = resto[:m.start()] + resto[fim:]
    if any(l.strip() and not ENTRE_FLOATS.fullmatch(l.strip()) for l in resto.splitlines()):
        return None
    if len(fontes) > 1:
        return None
    return legendas, fontes[0] if fontes else None


def fim_do_float(leitura, tex, k):
    """O começo do primeiro \\end de um float que o TeX lê depois de k, ou
    o fim do texto. (O fim do float da leitura.ambientes() pode ser o \\end
    apagado de uma das listagens velhas.)"""
    return next((m.start() for m in FIM_FLOAT.finditer(tex, k) if leitura.comando(m.start())),
                len(tex))


def de_uma_para_duas(leitura, tex, velho=None, novo=None):
    """As inserções e as remoções (posição, fim, texto) dos pares que se
    formaram. velho e novo são os diretórios dos .tex de cada lado, de
    onde vêm as fontes que se comparam (fonte_no_tex())."""
    trocas = []
    floats = leitura.ambientes(sd.FLOAT)
    for inicio in INICIO_PAR.finditer(tex, leitura.desde):
        k = inicio.start()
        if not (leitura.comando(k) and leitura.dentro(k, k, "add")):
            continue
        fim = next((m for m in FIM_PAR.finditer(tex, k) if leitura.comando(m.start())), None)
        dentro = [a for a in floats if a.inicio < k < a.fim]
        if fim is None or not dentro:
            continue
        flt = max(dentro, key=lambda a: a.inicio)
        if any(leitura.comando(m.start(), apagado=True) and not leitura.comando(m.start())
               for m in INICIO_PAR.finditer(tex, flt.inicio, flt.fim)):
            continue
        colunas = [m.start() for m in COLUNA.finditer(tex, k, fim.start())
                   if leitura.comando(m.start())]
        legendas = []
        fonte_par = fonte_no_tex(novo, rotulo_vivo(leitura, tex, flt))
        # A legenda apagada vai antes do bloco acrescentado que abre o par:
        # só quando a legenda nova fecha antes dele ela fica logo abaixo.
        antes = leitura.bloco_em(k).inicio
        abaixo = any(leitura.comando(m.start()) and (chave(tex, m.end() - 1) or antes + 1) <= antes
                     for m in LEGENDA_NOVA.finditer(tex, flt.inicio, antes))
        for b in leitura.blocos:
            if not abaixo or b.lado != "del" or not k < b.inicio < fim.start():
                continue
            achado = legenda_e_fonte(tex, b)
            if achado is None:
                continue
            leg, fonte = achado
            # A fonte apagada é a da listagem da coluna de antes do bloco,
            # que no .tex velho tem o rótulo dessa coluna.
            rotulos = [m[1] for m in ROTULO_DA_COLUNA.finditer(tex, k, b.inicio)
                       if leitura.comando(m.start())]
            if fonte is not None and (fonte_par is None or not rotulos
                                      or fonte_no_tex(velho, rotulos[-1]) != fonte_par):
                continue
            legendas += leg
            depois = b.fim + (tex[b.fim:b.fim + 1] == " ")
            trocas.append((b.inicio, depois, ""))
        if legendas:
            trocas.append((antes, antes, "".join(
                "\\DIFlegendaapagada{%s}\n" % leg for leg in legendas)))
        for n, c in enumerate(colunas):
            arg = titulo(tex, c)
            if arg and leitura.dentro(c, c, "add") and tex[arg[0] + 1:arg[1] - 1].strip():
                trocas += [(arg[0] + 1, arg[0] + 1, "\\DIFadd{"), (arg[1] - 1, arg[1] - 1, "}")]
            ate = colunas[n + 1] if n + 1 < len(colunas) else fim.start()
            m = codigo(leitura, tex, c, ate)
            if m and ja_existia(leitura, m):
                lado = 1 if n == 0 else 0
                trocas.append((m.start(), m.start(),
                               "\\DIFlstlargura{%d}{%s}\n" % (lado, LARGURA_TODA)))
    return trocas


def de_duas_para_uma(leitura, tex):
    """As inserções (posição, posição, texto) das colunas de pares que se
    desfizeram."""
    trocas = []
    pares_novos = leitura.ambientes("ladoalado", apagado=False)

    def apagado(k):
        return leitura.comando(k, apagado=True) and not leitura.comando(k)

    floats = leitura.ambientes(sd.FLOAT)

    def continua(k):
        """Se o float de k tem um \\begin{ladoalado} da versão nova: o
        par continua, e o \\colunadecodigo apagado nele é um título que
        mudou, também quando o latexdiff o põe no bloco apagado do
        \\begin{ladoalado} velho, antes do novo."""
        antes = [a.inicio for a in floats if a.inicio < k]
        if not antes:
            return False
        inicio = max(antes)
        fim = fim_do_float(leitura, tex, inicio)
        return k < fim and any(inicio < a.inicio < fim for a in pares_novos)

    inicios = [m.start() for m in INICIO_PAR.finditer(tex, leitura.desde) if apagado(m.start())]
    fins = [m.start() for m in FIM_PAR.finditer(tex, leitura.desde) if apagado(m.start())]
    colunas = [m.start() for m in COLUNA.finditer(tex, leitura.desde)
               if apagado(m.start()) and not leitura.literal_em(m.start())
               and not any(a.inicio < m.start() < a.fim for a in pares_novos)
               and not continua(m.start())]
    for c in colunas:
        abre = max((i for i in inicios if i < c), default=None)
        if (abre is None or any(abre < f < c for f in fins)
                or not any(f > c for f in fins)):
            continue
        letra = "abcdefghijklmnopqrstuvwxyz"[min(
            sum(1 for o in colunas if abre < o <= c) - 1, 25)]
        # O código da coluna vem antes da coluna seguinte e do fim do par
        # apagado, e no máximo no float seguinte ao da coluna, que é o da
        # listagem nova da (b).
        limite = min([o for o in colunas if o > c] + [f for f in fins if f > c]
                     + [fim_do_float(leitura, tex, fim_do_float(leitura, tex, c) + 1)])
        texto = titulo_apagado(leitura, tex, c)
        m = codigo(leitura, tex, c, limite)
        if (texto is None or so_no_velho(leitura, tex, texto) or not m
                or not ja_existia(leitura, m) or not mesmo_rotulo(tex, c, m)):
            continue
        # O título dentro do \DIFdel, para o bin/anotar-latexdiff.py o
        # contar como texto que saiu.
        trocas.append((m.start(), m.start(),
                       "\\DIFcolunaapagada{%s}{\\DIFdel{%s}}\n"
                       "\\DIFlstlargura{0}{listagem antes~na coluna~(%s)}\n"
                       % (letra, texto, letra)))
    return trocas


def pares(tex, velho=None, novo=None):
    """O .tex com os pares que se formaram e os que se desfizeram
    mostrados como diz o docstring, e o preâmbulo do filtro e a MOLDURA
    antes do \\begin{document}, se houver alguma troca. velho e novo são
    os diretórios dos .tex de cada lado; sem eles, o bloco com a fonte
    apagada fica."""
    leitura = sd.ler(tex)
    if leitura is None:
        return tex
    trocas = de_uma_para_duas(leitura, tex, velho, novo) + de_duas_para_uma(leitura, tex)
    if not trocas:
        return tex
    # Da última para a primeira, para as posições valerem; a remoção
    # vem antes da inserção na mesma posição.
    for a, b, texto in sorted(trocas, key=lambda t: (t[0], t[1]), reverse=True):
        tex = tex[:a] + texto + tex[b:]
    k = DOCUMENTO.search(tex).start()
    return tex[:k] + sd.script("figura-no-latexdiff").MOLDURA + PREAMBULO + tex[k:]


def main():
    dirs = {}
    for arg in sys.argv[1:]:
        nome, _, valor = arg.partition("=")
        if nome not in ("--velho", "--novo") or not valor or nome[2:] in dirs:
            sys.exit("uso: par-no-latexdiff.py [--velho=DIR] [--novo=DIR] "
                     "<latexdiff.tex >saida.tex")
        dirs[nome[2:]] = valor
    tex = sys.stdin.buffer.read().decode("utf-8", "surrogateescape")
    try:
        saida = pares(tex, dirs.get("velho"), dirs.get("novo"))
    except Exception as erro:  # o filtro com defeito não derruba o latexdiff
        print("par-no-latexdiff.py: %r; os pares saem como o latexdiff os "
              "deixou" % erro, file=sys.stderr)
        saida = tex
    sys.stdout.buffer.write(saida.encode("utf-8", "surrogateescape"))


if __name__ == "__main__":
    main()
