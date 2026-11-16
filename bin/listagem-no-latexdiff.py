#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""listagem-no-latexdiff.py — mostra linha a linha a listagem que mudou.

    latexdiff ... | bin/listagem-no-latexdiff.py >latexdiff.tex

O latexdiff deixa o minted fora da marcação (o PICTUREENV do
bin/latexdiff-tcc.sh), e a listagem que muda sai duas vezes: a velha em
comentários %DIFDELCMD <, que o PDF não mostra, e a nova inteira, igual
a uma listagem que não mudou. Este filtro troca o par por uma listagem
só, como a comparação de um editor de código: cada linha com o número de
antes, o de depois ou os dois, a linha apagada no fundo vermelho claro e numa
moldura tracejada, a acrescentada no fundo verde claro, com as palavras
novas num verde mais forte, e as cores da sintaxe do minted. A linha que
só mudou de recuo sai uma vez, com o recuo novo, e uma faixa estreita
com o contorno tracejado no começo da linha, onde começam os outros
fundos: vermelha quando o recuo diminuiu, verde quando aumentou. Acima
da listagem, o cabeçalho diz qual coluna de números é a de antes e qual
a de depois. Ele não se repete no alto de outra página: as listagens do
texto ficam no float listing, que não quebra, e só a sem legenda, que a
exportação do Org não põe no float, e a apagada inteira, que sai do
float comentado, podem quebrar e seguir sem ele.

O par é o bloco apagado que só tem um minted e o bloco acrescentado logo
depois, que só tem um minted da mesma linguagem, com o \\listagemalvo do
bin/listagens-org.el em volta ou sem ele. A listagem apagada sem par e
com código, inteira ou a velha de um par com outra coisa no bloco (a
legenda, outro comando) ou com a nova noutra linguagem, sai do
comentário onde estava, como a figura apagada do
bin/figura-no-latexdiff.py: cada linha com o número de antes, numa
coluna só, sem a vazia do número de depois, no fundo vermelho claro, e
a moldura tracejada das linhas apagadas em volta das de cada página, no
lugar da moldura do minted, com o rótulo "listagem apagada" acima do
canto direito. A listagem inteira nova fica como o
latexdiff a deixou. Com o \\listagemalvo, cada linha que existe depois
ganha a âncora <nome>:<linha do depois>, a mesma do
texto/latex/unemat-comp.cls, e o link do \\linhadocodigo chega à linha
certa.

As linhas se alinham pelo conteúdo sem o espaço do começo (difflib): a
que só mudou o espaço do fim sai apagada e acrescentada. As palavras
novas saem da comparação das palavras do trecho trocado. As cores da
sintaxe vêm do Pygments que o TeX Live traz ao lado do latexminted, o
mesmo do minted, no estilo do \\usemintedstyle do
texto/latex/src_code.sty, que o pygments-styles do .venv traz (setup.org,
"O estilo das listagens"); sem o Pygments, o estilo ou o
\\usemintedstyle, o .tex sai como veio, com um aviso no stderr; sem o
latexminted no PATH, vale o Pygments que se importar, com outro aviso.
A fonte e, no par, a moldura repetem, escritas aqui, as do \\setminted
do mesmo arquivo; a quebra das linhas longas (breaklines) é deste
filtro, e a margem esquerda cresce para as duas colunas de números do
par, ou para a única da listagem sem par. O par ou a
listagem apagada cujo minted tem opções, ou cuja linguagem não tem lexer
no Pygments, fica como veio: a listagem montada aqui não leva as opções.
Duas linhas vazias seguidas no código apagado, o latexdiff as escreve
como uma só, e o número de antes das linhas seguintes fica uma abaixo do
original.

Protótipo em tmp/revisao/2026-11-14-cronometro-latexdiff/ do checkout
principal, fora do git (a variante "vertical"), com os rótulos de
antes e depois na horizontal e a faixa do recuo no começo da linha
(escolhas do autor em 2026-11-14).
"""
import difflib
import importlib.util
import itertools
import re
import shutil
import sys
from io import StringIO
from pathlib import Path

BIN = Path(__file__).resolve().parent
SRC_CODE = BIN.parent / "texto/latex/src_code.sty"
USEMINTEDSTYLE = re.compile(r"(?m)^\\usemintedstyle\{([^{}\n]+)\}")
PREFIXO = "DIFPY"  # os comandos do Pygments, longe do \PYG do minted

DOCUMENTO = re.compile(r"(?m)^\\begin\{document\}")
PALAVRAS = re.compile(r"\w+|[^\w\s]")
# Uma linha do código apagado, até o \end{minted} do bloco. A linha vazia,
# o latexdiff 1.4.0 a escreve como "%DIFDELCMD < ", e a só de espaços, com
# os espaços dela depois, cada uma seguida de uma linha vazia de verdade,
# que não é do código; duas vazias seguidas, ele as escreve como uma só.
LINHA_VELHA = (r"(?!%DIFDELCMD < \\end\{minted\}\n)"
               r"(?:%DIFDELCMD <[ \t]*\n\n?|%DIFDELCMD < .*\n)")
PAR = re.compile(
    r"\\DIFdelbegin %DIFDELCMD < \\begin\{minted\}(?P<op>\[[^\]\n]*\])?"
    r"\{(?P<lin>[\w+#.-]+)\}\n"
    # O código de cada lado para no primeiro \end{minted}: sem isso, o par
    # com outra coisa no bloco casava com o par seguinte e o engolia.
    rf"(?P<velho>(?:{LINHA_VELHA})*)"
    r"%DIFDELCMD < \\end\{minted\}\n(?:%DIFDELCMD < %%%\n)?"
    r"\\DIFdelend \\DIFaddbegin "
    r"(?:\\def\\listagemalvo\{(?P<alvo>[^{}\n]*)\}%DIF > ?\n)?"
    r"\\begin\{minted\}(?P<op2>\[[^\]\n]*\])?\{(?P=lin)\}\n"
    r"(?P<novo>(?:(?!\\end\{minted\}\n).*\n)*)\\end\{minted\}\n"
    r"(?:\\let\\listagemalvo\\undefined\n)?"
    r"\\DIFaddend ?")
# O minted que só existe no comentário de um bloco apagado, sem a nova logo
# depois (o PAR), como o do float apagado inteiro. A COMBINADA tenta o PAR
# primeiro, na mesma posição: o par que ele recusa não volta como apagado.
APAGADA = (
    r"%DIFDELCMD < \\begin\{minted\}(?P<aop>\[[^\]\n]*\])?"
    r"\{(?P<alin>[\w+#.-]+)\}\n"
    rf"(?P<avelho>(?:{LINHA_VELHA})*)"
    r"%DIFDELCMD < \\end\{minted\}\n")
COMBINADA = re.compile(f"(?:{PAR.pattern})|(?:{APAGADA})")
# O \begin de um ambiente literal: o que ele guarda é texto, mesmo quando
# mostra um %DIFDELCMD.
INICIO_LITERAL = re.compile(r"\\begin\{(minted|Verbatim|verbatim\*?|lstlisting)\}")

PREAMBULO = r"""%DIF LISTAGENS ALTERADAS (bin/listagem-no-latexdiff.py)
\usepackage{zref-abspage}
\definecolor{DIFlstdel}{rgb}{0.980,0.910,0.910}
\definecolor{DIFlstborda}{rgb}{0.522,0.302,0.302}
\definecolor{DIFlstadd}{rgb}{0.839,0.914,0.855}
\definecolor{DIFlstaddforte}{rgb}{0.639,0.784,0.678}
\colorlet{DIFlstmenos}{DIFlstdel!65!DIFlstborda}% a do protótipo
\definecolor{DIFlstmais}{rgb}{0.435,0.655,0.494}
\definecolor{DIFlstbordamais}{rgb}{0.247,0.420,0.290}
\ifdefined\highLight
  \newcommand{\DIFlstrealce}[1]{\highLight[DIFlstaddforte]{#1}}
\else
  \newcommand{\DIFlstrealce}[1]{{\setlength{\fboxsep}{0pt}\colorbox{DIFlstaddforte}{\strut#1}}}
\fi
\tikzset{DIFlstremocao/.style={draw=DIFlstborda,line width=.3pt,dash pattern=on 1.2pt off .8pt}}
\makeatletter
\newsavebox\DIFlst@caixa
\newsavebox\DIFlst@antes
\newdimen\DIFlst@topo
\newdimen\DIFlst@base
\newlength\DIFlst@col
\newlength\DIFlst@margem
\newif\ifDIFlst@unica
% A coluna de cada número cabe três algarismos; a margem esquerda, as duas
% colunas, a do sinal e o numbersep. Os números de antes encostam à
% direita e os de depois à esquerda da divisa entre as colunas, como os
% rótulos, que passam da coluna para fora.
\AtBeginDocument{%
  \settowidth\DIFlst@col{\tiny 000\kern3pt}%
  \global\DIFlst@col=\DIFlst@col
  \global\DIFlst@margem=\dimexpr2\DIFlst@col+7pt\relax}
\newcommand\DIFlst@colunas[3]{%
  \makebox[\DIFlst@col][r]{#1\kern1.5pt}\makebox[\DIFlst@col][l]{\kern1.5pt#2}%
  \makebox[6pt]{#3}}
% O rótulo da linha de base à altura das maiúsculas, com a mesma folga em
% cima e embaixo; a perna do p cabe na folga de baixo. O \strut deixava
% mais espaço embaixo.
\newcommand\DIFlst@marca[2]{{\setlength{\fboxsep}{1.2pt}%
  \colorbox{#1}{\vphantom{Ad}\kern.8pt\raisebox{0pt}[\height][0pt]{#2}\kern.8pt}}}
\newcommand\DIFlst@cabecalho{{\tiny\ttfamily
  \sbox\DIFlst@antes{\DIFlst@marca{DIFlstdel}{Antes}}%
  \DIFlst@colunas{\rlap{\usebox\DIFlst@antes}\rlap{\tikz[overlay,baseline=0pt]{
      \draw[DIFlstremocao] (.15pt,\dimexpr-\dp\DIFlst@antes+.15pt\relax)
        rectangle (\dimexpr\wd\DIFlst@antes-.15pt\relax,\dimexpr\ht\DIFlst@antes-.15pt\relax);}}%
      \hspace{\wd\DIFlst@antes}}%
    {\DIFlst@marca{DIFlstadd}{Depois}}{}}}
% Linha #1 da listagem: número de antes, de depois, o sinal à mostra, o
% código dele (45, 43 ou 32) e o sentido da mudança do recuo (-, + ou
% nada).
\newcommand\DIFlst@linha[6]{%
  \expandafter\def\csname DIFlst@n#1\endcsname{\DIFlst@colunas{#2}{#3}{#4}%
    \ifdefined\listagemalvo\ifx\relax#3\relax\else
      \raisebox{1.5\normalbaselineskip}[0pt][0pt]{\hypertarget{\listagemalvo:#3}{}}%
    \fi\fi}%
  \expandafter\def\csname DIFlst@s#1\endcsname{#5}%
  \expandafter\def\csname DIFlst@r#1\endcsname{#6}}
\newcommand\DIFlst@sinal[1]{%
  \ifcsname DIFlst@s\number\numexpr#1\relax\endcsname
    \csname DIFlst@s\number\numexpr#1\relax\endcsname\else0\fi}
\newcommand\DIFlst@recuo[1]{%
  \ifcsname DIFlst@r\number\numexpr#1\relax\endcsname
    \csname DIFlst@r\number\numexpr#1\relax\endcsname\fi}
\newcommand\DIFlst@pagina[1]{%
  \zref@extractdefault{\DIFlst@nome-\number\numexpr#1\relax}{abspage}{0}}
% 1 se a linha #1 continua a faixa da linha corrente: o mesmo sentido do
% recuo (\DIFlst@r) e a mesma página; senão 0, e a faixa fecha ali.
\newcommand\DIFlst@emenda[1]{%
  \ifcsname DIFlst@r\number\numexpr#1\relax\endcsname
    \expandafter\ifx\csname DIFlst@r\number\numexpr#1\relax\endcsname\DIFlst@r
      % O espaço, e não um \relax, fecha o número: o \relax sobraria no
      % \ifnum de quem chama.
      \ifnum\DIFlst@pagina{#1}=\DIFlst@pagina{\value{FancyVerbLine}} 1\else0\fi
    \else0\fi
  \else0\fi}
\def\DIFlst@menos{-}
\let\DIFlst@original\FancyVerbHighlightLineFirst
% O fundo de cada linha, a moldura tracejada das apagadas, aberta embaixo
% quando a de baixo também é apagada e está na mesma página, e a faixa do
% recuo, no começo da linha, por cima do fundo.
\newcommand\DIFlst@destaque[1]{%
  \sbox\DIFlst@caixa{\DIFlst@original{#1}}%
  \DIFlst@topo=\ht\DIFlst@caixa \DIFlst@base=-\dp\DIFlst@caixa
  \leavevmode
  \rlap{\usebox\DIFlst@caixa}% a faixa vem depois, por cima do fundo branco
  \edef\DIFlst@r{\DIFlst@recuo{\value{FancyVerbLine}}}%
  \ifx\DIFlst@r\@empty\else
    \rlap{\tikz[overlay,baseline=0pt]{%
      \ifx\DIFlst@r\DIFlst@menos\def\DIFlst@cor{DIFlstmenos}\def\DIFlst@traco{DIFlstborda}%
      \else\def\DIFlst@cor{DIFlstmais}\def\DIFlst@traco{DIFlstbordamais}\fi
      \fill[\DIFlst@cor] (0pt,\DIFlst@base) rectangle (2.2pt,\DIFlst@topo);
      \draw[DIFlstremocao,draw=\DIFlst@traco] (.15pt,\DIFlst@base) -- (.15pt,\DIFlst@topo)
        \ifnum\DIFlst@emenda{\value{FancyVerbLine}-1}=1 (2.05pt,\DIFlst@topo)
        \else -- (2.05pt,\DIFlst@topo)\fi
        -- (2.05pt,\DIFlst@base)
        \ifnum\DIFlst@emenda{\value{FancyVerbLine}+1}=0 -- (.15pt,\DIFlst@base)\fi;}}%
  \fi
  \ifnum\DIFlst@sinal{\value{FancyVerbLine}}=45\relax
    \def\DIFlst@abaixo{0}%
    \ifnum\DIFlst@sinal{\value{FancyVerbLine}+1}=45\relax
      \ifnum\DIFlst@pagina{\value{FancyVerbLine}+1}=\DIFlst@pagina{\value{FancyVerbLine}}\relax
        \def\DIFlst@abaixo{1}%
      \fi
    \fi
    % Na listagem apagada, a moldura também abre em cima, quando a linha de
    % cima é apagada e está na mesma página: as linhas formam uma caixa só.
    \def\DIFlst@acima{0}%
    \ifDIFlst@unica
      \ifnum\DIFlst@sinal{\value{FancyVerbLine}-1}=45\relax
        \ifnum\DIFlst@pagina{\value{FancyVerbLine}-1}=\DIFlst@pagina{\value{FancyVerbLine}}\relax
          \def\DIFlst@acima{1}%
        \fi
      \fi
    \fi
    \ifnum\DIFlst@acima=0 \advance\DIFlst@topo by -.3pt\fi
    \ifnum\DIFlst@abaixo=0 \advance\DIFlst@base by 1pt\fi
    \rlap{\tikz[overlay,baseline=0pt]{%
      \draw[DIFlstremocao] (.3pt,\DIFlst@topo) -- (.3pt,\DIFlst@base)
        \ifnum\DIFlst@abaixo=0 -- \fi (\dimexpr\wd\DIFlst@caixa-.3pt\relax,\DIFlst@base)
        -- (\dimexpr\wd\DIFlst@caixa-.3pt\relax,\DIFlst@topo)
        \ifnum\DIFlst@acima=0 -- (.3pt,\DIFlst@topo)\fi;}}%
  \fi
  \hspace{\wd\DIFlst@caixa}\hss}
% O listparameters do Verbatim, depois do \@listi da classe, que o
% fancyvrb chama e que repõe o que se mudar antes; o \topsep sai pela
% chave vspace.
\newcommand\DIFlst@lista{\partopsep=\z@ \@beginparpenalty=\@M}
% Dentro de um grupo: o que muda vale só para a listagem #1.
\newcommand\DIFlstinicio[1]{%
  \def\DIFlst@nome{#1}%
  \par\noindent\DIFlst@cabecalho\par\nobreak
  % O cabeçalho a 3pt da moldura, colado às colunas que ele nomeia: sem o
  % espaço entre as linhas nem o que a lista do Verbatim põe antes de si
  % (o vspace e o \DIFlst@lista).
  \nointerlineskip\vskip3pt\nobreak
  \parskip=\z@
  % O breakanywhere também dentro do \DIFPY (o PREFIXO), como o minted faz
  % com o \PYG: sem isso, um token longo passa da moldura. O gancho é
  % trocado no grupo, e não somado ao global do fvextra.
  \def\FV@PygmentsHook{\FV@VerbatimPygments\DIFPY\DIFPY}%
  \let\FancyVerbHighlightLineFirst\DIFlst@destaque
  \let\FancyVerbHighlightLineMiddle\DIFlst@destaque
  \let\FancyVerbHighlightLineLast\DIFlst@destaque
  \let\FancyVerbHighlightLineSingle\DIFlst@destaque
  \renewcommand{\theFancyVerbLine}{\rmfamily\tiny\csname DIFlst@n\arabic{FancyVerbLine}\endcsname}%
  \def\FancyVerbFormatLine##1{%
    \zref@labelbyprops{#1-\arabic{FancyVerbLine}}{abspage}%
    \edef\FancyVerbHighlightColor{%
      \ifnum\DIFlst@sinal{\value{FancyVerbLine}}=45 DIFlstdel%
      \else\ifnum\DIFlst@sinal{\value{FancyVerbLine}}=43 DIFlstadd%
      \else white\fi\fi}%
    ##1}}
% A listagem sem par tem um número só por linha: uma coluna, colada ao
% sinal, e a margem esquerda à largura dela.
\newcommand\DIFlst@umacoluna{%
  \DIFlst@margem=\dimexpr\DIFlst@col+7pt\relax
  \renewcommand\DIFlst@colunas[3]{%
    \makebox[\DIFlst@col][r]{##1##2\kern1.5pt}\makebox[6pt]{##3}}}
% A listagem apagada: no lugar do cabeçalho, o rótulo, como o da figura
% apagada, acima do canto direito da moldura.
\newcommand\DIFlstapagada[1]{%
  \DIFlst@unicatrue
  \DIFlst@umacoluna
  \def\DIFlst@cabecalho{\makebox[\linewidth][r]{%
    \color{DIFlstborda}\scriptsize\sffamily listagem apagada}}%
  \DIFlstinicio{#1}}
\makeatother
"""
# Os remendos que o minted faz no \PYGZsq e no \PYGZhy, depois das
# definições do Pygments: a aspa simples ativa, que o fvextra deixa reta
# dentro do Verbatim, e o hífen que não vira traço nem quebra a linha.
REMENDOS = r"""\begingroup\catcode`\'=\active
\gdef\DIFPYZsq{'}\endgroup
\def\DIFPYZhy{\mbox{-}}
"""
DEFINICOES_REMENDADAS = (r"\def\DIFPYZsq{\char`\'}", r"\def\DIFPYZhy{\char`\-}")
FIM_DO_PREAMBULO = "%DIF FIM DAS LISTAGENS\n"


def site_do_venv(inicio):
    """A busca do .venv do bin/figura-no-latexdiff.py, a mesma do
    texto/latex/latexmkrc: o estilo do pygments-styles está lá."""
    spec = importlib.util.spec_from_file_location(
        "figura_no_latexdiff", BIN / "figura-no-latexdiff.py")
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo.site_do_venv(inicio)


def wheel_do_minted():
    """O pygments-*.whl que o TeX Live traz ao lado do latexminted, que o
    põe no caminho do mesmo jeito; None sem o latexminted no PATH."""
    latexminted = shutil.which("latexminted")
    if latexminted is None:
        return None
    def versao(wheel):  # pygments-2.19.1-py3-none-any.whl: (2, 19, 1)
        return tuple(int(n) for n in re.findall(r"\d+", wheel.name.split("-")[1]))
    wheels = Path(latexminted).resolve().parent.glob("pygments-*.whl")
    mais_novo = max(wheels, key=versao, default=None)
    return None if mais_novo is None else str(mais_novo)


def carregar_pygments():
    """(get_lexer_by_name, formatador) do Pygments, ou None sem ele. O
    Pygments é o do minted, o que pinta as outras listagens do PDF; o
    .venv entra no caminho, como no PYTHONPATH do latexmkrc, pelo estilo do
    pygments-styles. Sem o latexminted, vale o Pygments que se importar,
    com um aviso no stderr."""
    wheel = wheel_do_minted()
    if wheel is None:
        print("listagem-no-latexdiff.py: sem o Pygments do latexminted; as "
              "cores podem não ser as do minted", file=sys.stderr)
    for caminho in (site_do_venv(BIN), wheel):  # o último vai à frente
        if caminho is not None and caminho not in sys.path:
            sys.path.insert(0, caminho)
    try:
        estilo = USEMINTEDSTYLE.search(SRC_CODE.read_text(encoding="utf-8"))[1]
        from pygments.formatters import LatexFormatter
        from pygments.lexers import get_lexer_by_name
        formatador = LatexFormatter(nowrap=True, style=estilo, commandprefix=PREFIXO)
    except Exception as erro:  # sem o \usemintedstyle, o Pygments ou o estilo
        print("listagem-no-latexdiff.py: %r; as listagens saem como o latexdiff "
              "as deixou" % erro, file=sys.stderr)
        return None
    return get_lexer_by_name, formatador


def recuo(linha):
    """O espaço antes do conteúdo; a linha só de brancos não tem recuo."""
    return len(linha) - len(linha.lstrip()) if linha.strip() else 0


def sintaxe(lexer, fonte, n):
    """As n linhas da fonte, cada uma como lista de (caractere, tipo)."""
    linhas, linha = [], []
    for _, tipo, valor in lexer.get_tokens_unprocessed(fonte):
        for i, parte in enumerate(valor.split("\n")):
            if i:
                linhas.append(linha)
                linha = []
            linha.extend((c, tipo) for c in parte)
    linhas.append(linha)
    return (linhas + [[]] * n)[:n]


def realces(velhas, novas):
    """Para cada linha nova, os trechos (início, fim) das palavras que não
    estavam nas velhas, sem o recuo."""
    antes = PALAVRAS.findall("\n".join(velhas))
    depois = list(PALAVRAS.finditer("\n".join(novas)))
    sm = difflib.SequenceMatcher(None, antes, [m[0] for m in depois], autojunk=False)
    trechos = [(depois[c].start(), depois[d - 1].end())
               for tag, _, _, c, d in sm.get_opcodes() if tag != "equal" and c < d]
    deslocamento = 0
    for linha in novas:
        yield [(max(a - deslocamento, recuo(linha)), min(b - deslocamento, len(linha)))
               for a, b in trechos
               if a < deslocamento + len(linha) and b > deslocamento]
        deslocamento += len(linha) + 1


def comparar(velhas, novas):
    """As linhas da listagem única: (antes, depois, sinal, índice velho,
    índice novo, trechos realçados, recuo), com antes e depois numerados
    de 1 ou vazios, e o recuo "-", "+" ou "" na linha comum."""
    sm = difflib.SequenceMatcher(None, [l.lstrip() for l in velhas],
                                 [l.lstrip() for l in novas], autojunk=False)
    linhas = []
    for tag, a, b, c, d in sm.get_opcodes():
        if tag == "equal":
            for i, j in zip(range(a, b), range(c, d)):
                delta = recuo(novas[j]) - recuo(velhas[i])
                sentido = "" if not delta else "+" if delta > 0 else "-"
                linhas.append((str(i + 1), str(j + 1), " ", None, j, [], sentido))
            continue
        linhas.extend((str(i + 1), "", "-", i, None, [], "") for i in range(a, b))
        for j, trechos in zip(range(c, d), realces(velhas[a:b], novas[c:d])):
            linhas.append(("", str(j + 1), "+", None, j, trechos, ""))
    return linhas


def pintar(formatador, tokens, trechos):
    """A linha em LaTeX, com as cores da sintaxe e os trechos realçados."""
    def latex(parte):
        saida = StringIO()
        formatador.format(((tipo, "".join(c for c, _ in grupo))
                           for tipo, grupo in itertools.groupby(parte, key=lambda t: t[1])),
                          saida)
        return saida.getvalue()

    pedacos, anterior = [], 0
    for inicio, fim in trechos:
        if inicio < fim:
            pedacos += [latex(tokens[anterior:inicio]),
                        r"\DIFlstrealce{" + latex(tokens[inicio:fim]) + "}"]
            anterior = fim
    return "".join(pedacos) + latex(tokens[anterior:])


def velho_de(bloco):
    """As linhas da listagem apagada, sem o %DIFDELCMD < de cada uma e sem
    a linha vazia de verdade que o latexdiff põe depois da vazia (o
    LINHA_VELHA). A linha só de espaços sai vazia, como a da nova, de que
    o latexdiff tira os espaços."""
    linhas = (re.match(r"%DIFDELCMD <(?: (.*))?$", l)[1] or ""
              for l in bloco.splitlines() if l)
    return [l if l.strip() else "" for l in linhas]


def listagem(nome, m, lexer, formatador):
    """O LaTeX da listagem única que substitui o par m."""
    velhas = velho_de(m["velho"])
    novas = m["novo"].splitlines()
    tok_velho = sintaxe(lexer, "\n".join(velhas), len(velhas))
    tok_novo = sintaxe(lexer, "\n".join(novas), len(novas))
    return verbatim(nome, comparar(velhas, novas), tok_velho, tok_novo,
                    formatador, alvo=m["alvo"])


def apagada(nome, m, lexer, formatador):
    """O LaTeX da listagem apagada m, cada linha apagada, com o número de
    antes, e a moldura tracejada das linhas no lugar da do minted."""
    velhas = velho_de(m["avelho"])
    tok_velho = sintaxe(lexer, "\n".join(velhas), len(velhas))
    linhas = [(str(i + 1), "", "-", i, None, [], "") for i in range(len(velhas))]
    return "\n" + verbatim(nome, linhas, tok_velho, [], formatador,
                           inicio="DIFlstapagada", moldura="none")


def verbatim(nome, linhas, tok_velho, tok_novo, formatador, alvo=None,
             inicio="DIFlstinicio", moldura="single"):
    """O Verbatim das linhas de comparar(), com o comando inicio antes."""
    partes = ["\\begingroup"]
    if alvo is not None:
        partes.append(f"\\def\\listagemalvo{{{alvo}}}%")
    partes.append(f"\\{inicio}{{{nome}}}%")
    codigo = []
    for k, (antes, depois, sinal, i, j, trechos, sentido) in enumerate(linhas, 1):
        marca = sinal.strip()
        partes.append(f"\\csname DIFlst@linha\\endcsname{{{k}}}{{{antes}}}{{{depois}}}"
                      f"{{{marca}}}{{{ord(sinal)}}}{{{sentido}}}%")
        tokens = tok_velho[i] if i is not None else tok_novo[j]
        codigo.append(pintar(formatador, tokens, trechos) or r"\relax{}")
    partes.append(
        "\\begin{Verbatim}[commandchars=\\\\\\{\\},fontsize=\\footnotesize,numbers=left,"
        "xleftmargin=\\csname DIFlst@margem\\endcsname,numbersep=1pt,"
        f"frame={moldura},"
        "framesep=2mm,vspace=0pt,listparameters=\\csname DIFlst@lista\\endcsname,"
        "breaklines,"
        f"breakanywhere,highlightlines={{1-{len(linhas)}}}]")
    partes += codigo
    partes += ["\\end{Verbatim}", "\\endgroup%", ""]
    return "\n".join(partes)


def literais(corpo):
    """Os trechos (início, fim) do corpo que cada ambiente literal guarda,
    do \\begin ao primeiro \\end do mesmo ambiente no começo de uma linha
    (depois de espaços), onde a exportação do Org o põe. Só abre trecho o
    \\begin no começo da linha ou logo depois do \\DIFaddbegin que a abre,
    onde o latexdiff e a exportação do Org o põem: o comentado, como o do minted
    apagado, e o de dentro de um \\verb ficam de fora, e o que vem depois
    de outro texto na linha, como um \\%, fica sem proteção."""
    trechos, k = [], 0
    while m := INICIO_LITERAL.search(corpo, k):
        k = m.end()
        antes = corpo[corpo.rfind("\n", 0, m.start()) + 1:m.start()].strip()
        if antes not in ("", "\\DIFaddbegin"):
            continue
        fim = re.compile(r"(?m)^[ \t]*\\end\{%s\}" % re.escape(m[1]))
        f = fim.search(corpo, m.end())
        if not f:
            break
        trechos.append((m.start(), f.end()))
        k = f.end()
    return trechos


def listagens(tex, pygments):
    """O .tex com cada par de listagens trocado pela listagem única e cada
    listagem apagada sem par tirada do comentário, e o preâmbulo delas, se
    houver alguma troca."""
    inicio = DOCUMENTO.search(tex)
    if not inicio or pygments is None:
        return tex
    get_lexer_by_name, formatador = pygments
    from pygments.util import ClassNotFound
    contador = itertools.count(1)

    def recusa(m, motivo):  # a listagem fica como veio, com uma linha no stderr
        linhas = (m["novo"].splitlines() if m["alin"] is None
                  else velho_de(m["avelho"]))
        primeira = linhas[0] if linhas else ""
        print(f"listagem-no-latexdiff.py: {motivo}; a listagem sai como o "
              f"latexdiff a deixou: {primeira[:60]}", file=sys.stderr)
        return m[0]

    def troca(m):
        if any(a <= m.start() < b for a, b in trechos):
            return m[0]  # dentro de uma listagem que continua: é texto
        so_velha = m["alin"] is not None
        opcoes = (m["aop"],) if so_velha else (m["op"], m["op2"])
        if any(op not in (None, "[]") for op in opcoes):
            return recusa(m, "minted com opções")
        if so_velha and not m["avelho"]:
            return m[0]  # o minted apagado sem linha nenhuma
        linguagem = m["alin"] if so_velha else m["lin"]
        try:
            lexer = get_lexer_by_name(linguagem, stripnl=False, ensurenl=False)
        except ClassNotFound:
            return recusa(m, f"linguagem {linguagem} sem lexer no Pygments")
        monta = apagada if so_velha else listagem
        return monta(f"DIFlst{next(contador)}", m, lexer, formatador)

    k = inicio.start()
    trechos = literais(tex[k:])
    corpo = COMBINADA.sub(troca, tex[k:])
    if corpo == tex[k:]:
        return tex
    estilo = formatador.get_style_defs()
    # Como no minted, só quando o Pygments os define com o \char.
    remendos = REMENDOS if all(d in estilo for d in DEFINICOES_REMENDADAS) else ""
    return (tex[:k] + PREAMBULO + estilo + "\n" + remendos
            + FIM_DO_PREAMBULO + corpo)


def main():
    if sys.argv[1:]:
        sys.exit("uso: listagem-no-latexdiff.py <latexdiff.tex >saida.tex")
    tex = sys.stdin.buffer.read().decode("utf-8", "surrogateescape")
    try:
        # Sem par nem listagem apagada, nada a trocar: o Pygments não
        # carrega, e o aviso não sai.
        inicio = DOCUMENTO.search(tex)
        a_trocar = inicio and COMBINADA.search(tex, inicio.start())
        saida = listagens(tex, carregar_pygments()) if a_trocar else tex
    except Exception as erro:  # o filtro com defeito não derruba o latexdiff
        print("listagem-no-latexdiff.py: %r; as listagens saem como o "
              "latexdiff as deixou" % erro,
              file=sys.stderr)
        saida = tex
    sys.stdout.buffer.write(saida.encode("utf-8", "surrogateescape"))


if __name__ == "__main__":
    main()
