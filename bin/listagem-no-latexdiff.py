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
exportação do Org não põe no float, pode quebrar e seguir sem ele. A
listagem sem par leva no lugar do cabeçalho a aba da moldura, que também
não se repete; dela, a apagada inteira, que sai do float comentado, também
quebra.

O par é o bloco apagado que só tem um minted e o bloco acrescentado logo
depois, que só tem um minted da mesma linguagem, com o \\listagemalvo do
bin/listagens-org.el em volta ou sem ele. A listagem apagada sem par e
com código, inteira ou a velha de um par com outra coisa no bloco (a
legenda, outro comando) ou com a nova noutra linguagem, sai do
comentário onde estava, como a figura apagada do
bin/figura-no-latexdiff.py: cada linha com o número de antes, numa
coluna só, sem a vazia do número de depois, no fundo vermelho claro, e
a moldura do float apagado em volta das de cada página, no lugar da
moldura do minted, com a aba "listagem apagada" na margem
direita. A moldura é a MOLDURA do bin/figura-no-latexdiff.py, a mesma
da figura e da tabela: a linha tracejada das linhas apagadas, da margem
esquerda do texto à direita, com os números dentro, e com a folga do
minted entre ela e os números, e entre ela e o código (escolhas do
autor em 2026-11-16). A listagem nova sem par e com código, inteira ou
a nova do par que não se compara, sai do mesmo jeito, nas cores das
linhas acrescentadas, em verde também no pdflatex: o número de depois,
o fundo verde claro, a moldura verde e a aba "listagem nova". A nova
toma a mesma altura que sem o latexdiff: a moldura no lugar do quadro
do minted, e a aba na margem (pedido do autor de 2026-11-16). Com o
\\listagemalvo, cada linha que existe depois ganha a âncora <nome>:<linha
do depois>, a mesma do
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
par, ou para a única da listagem sem par. A listagem cujo minted tem
opções, ou cuja linguagem não tem lexer no Pygments, fica como veio: a
listagem montada aqui não leva as opções. O par com opções num dos dois
minted não se compara, e cada lado segue como listagem sem par. Duas
linhas vazias seguidas no código apagado, o latexdiff as escreve como uma
só, e o número de antes das linhas seguintes fica uma abaixo do original.

Protótipo em tmp/revisao/2026-11-14-cronometro-latexdiff/ do checkout
principal, fora do git (a variante "vertical"), com os rótulos de
antes e depois na horizontal e a faixa do recuo no começo da linha
(escolhas do autor em 2026-11-14).
"""
import bisect
import difflib
import functools
import importlib.util
import itertools
import re
import shutil
import sys
from io import StringIO
from pathlib import Path

from saida_do_latexdiff import VERB

BIN = Path(__file__).resolve().parent
SRC_CODE = BIN.parent / "texto/latex/src_code.sty"
USEMINTEDSTYLE = re.compile(r"(?m)^\\usemintedstyle\{([^{}\n]+)\}")
PREFIXO = "DIFPY"  # os comandos do Pygments, longe do \PYG do minted

DOCUMENTO = re.compile(r"(?m)^\\begin\{document\}")
PALAVRAS = re.compile(r"\w+|[^\w\s]")
# O fim do código: o \end{minted}, que pode vir recuado, como o
# fim_literal() o aceita, e ter espaços depois, até o fim da linha. O
# FIM_NOVO vai sem os espaços de depois, para o aceitos() o comparar com o
# fim do literal do varrer().
FIM_VELHO = r"%DIFDELCMD < [ \t]*\\end\{minted\}[ \t]*\n"
FIM_NOVO = r"[ \t]*\\end\{minted\}"
FIM_DA_LINHA = r"[ \t]*\n"
# Uma linha do código apagado, até o \end{minted} do bloco. A linha vazia,
# o latexdiff 1.4.0 a escreve como "%DIFDELCMD < ", e a só de espaços, com
# os espaços dela depois, cada uma seguida de uma linha vazia de verdade,
# que não é do código; duas vazias seguidas, ele as escreve como uma só.
LINHA_VELHA = (rf"(?!{FIM_VELHO})"
               r"(?:%DIFDELCMD <[ \t]*\n\n?|%DIFDELCMD < .*\n)")
PAR = re.compile(
    r"\\DIFdelbegin %DIFDELCMD < \\begin\{minted\}(?P<op>\[[^\]\n]*\])?"
    r"\{(?P<lin>[\w+#.-]+)\}\n"
    # O código de cada lado para no primeiro \end{minted}: sem isso, o par
    # com outra coisa no bloco casava com o par seguinte e o engolia.
    rf"(?P<velho>(?:{LINHA_VELHA})*)"
    rf"{FIM_VELHO}(?:%DIFDELCMD < %%%\n)?"
    r"\\DIFdelend \\DIFaddbegin "
    r"(?:\\def\\listagemalvo\{(?P<alvo>[^{}\n]*)\}%DIF > ?\n)?"
    r"(?P<pnovo>\\begin\{minted\})(?P<op2>\[[^\]\n]*\])?\{(?P=lin)\}\n"
    rf"(?P<novo>(?:(?!{FIM_NOVO}{FIM_DA_LINHA}).*\n)*)"
    rf"(?P<fimnovo>{FIM_NOVO}){FIM_DA_LINHA}"
    r"(?:\\let\\listagemalvo\\undefined\n)?"
    r"\\DIFaddend ?")
# O minted que só existe no comentário de um bloco apagado, sem a nova logo
# depois (o PAR), como o do float apagado inteiro. A COMBINADA tenta o PAR
# primeiro: o par que o aceitos() aceita não volta como apagado, e o do
# par com opções, que ele recusa, volta pela APAGADA.
APAGADA = (
    r"%DIFDELCMD < \\begin\{minted\}(?P<aop>\[[^\]\n]*\])?"
    r"\{(?P<alin>[\w+#.-]+)\}\n"
    rf"(?P<avelho>(?:{LINHA_VELHA})*){FIM_VELHO}")
# O minted de um bloco acrescentado sem a velha logo antes, como o do float
# novo inteiro ou a nova do par que o PAR não casa ou que o aceitos()
# recusa. Se o \begin é comando, e não comentário, código em linha nem
# exemplo num ambiente literal, e se está dentro de um bloco acrescentado,
# o aceitos() decide, pelo varrer() e pelo dentro_de_acrescimo(). O que
# vem antes dele no bloco (a legenda, o \listagemalvo) fica como veio.
NOVA = (
    r"\\begin\{minted\}(?P<nop>\[[^\]\n]*\])?\{(?P<nlin>[\w+#.-]+)\}\n"
    rf"(?P<nnovo>(?:(?!{FIM_NOVO}{FIM_DA_LINHA}).*\n)*)"
    rf"(?P<nfim>{FIM_NOVO}){FIM_DA_LINHA}")
COMBINADA = re.compile(f"(?:{PAR.pattern})|(?:{APAGADA})|(?:{NOVA})")
# O \begin de um ambiente literal: o que ele guarda é texto, mesmo quando
# mostra um %DIFDELCMD. O DIFverbatim é o verbatim que o latexdiff 1.4.0
# marca como mudado, e o comment, o do VERBATIMENV padrão dele; os outros
# de [BL]Verbatim a VerbatimOut são os do fancyvrb.
INICIO_LITERAL = re.compile(
    r"\\begin\{(minted|[BL]?Verbatim\*?|SaveVerbatim\*?|VerbatimOut\*?|verbatim\*?"
    r"|DIFverbatim\*?|lstlisting|comment)\}")


@functools.cache
def fim_literal(ambiente):
    """O \\end do ambiente literal, no começo de uma linha (depois de
    espaços), onde a exportação do Org o põe."""
    return re.compile(r"(?m)^[ \t]*\\end\{%s\}" % re.escape(ambiente))

PREAMBULO = r"""%DIF LISTAGENS ALTERADAS (bin/listagem-no-latexdiff.py)
\usepackage{zref-abspage}
\definecolor{DIFlstdel}{rgb}{0.980,0.910,0.910}
\colorlet{DIFlstborda}{DIFmolduraapagada}
\definecolor{DIFlstadd}{rgb}{0.839,0.914,0.855}
\definecolor{DIFlstaddforte}{rgb}{0.639,0.784,0.678}
\colorlet{DIFlstmenos}{DIFlstdel!65!DIFlstborda}% a do protótipo
\definecolor{DIFlstmais}{rgb}{0.435,0.655,0.494}
\colorlet{DIFlstbordamais}{DIFmolduranova}
\ifdefined\highLight
  \newcommand{\DIFlstrealce}[1]{\highLight[DIFlstaddforte]{#1}}
\else
  \newcommand{\DIFlstrealce}[1]{{\setlength{\fboxsep}{0pt}\colorbox{DIFlstaddforte}{\strut#1}}}
\fi
\tikzset{DIFlstremocao/.style={DIFmoldura,draw=DIFlstborda}}
\makeatletter
\newsavebox\DIFlst@caixa
\newsavebox\DIFlst@antes
\newdimen\DIFlst@topo
\newdimen\DIFlst@base
\newlength\DIFlst@col
\newlength\DIFlst@margem
% O framesep do \setminted do texto/latex/src_code.sty, que a moldura da
% listagem comparada repete; a folga entre o código e a moldura da
% listagem sem par, o mesmo valor (zero na comparada, cuja moldura é a do
% Verbatim); e a distância dos números ao código, que passa por fora dela.
\newlength\DIFlst@framesep \DIFlst@framesep=2mm
\newlength\DIFlst@folga
\newlength\DIFlst@numsep \DIFlst@numsep=1pt
\newif\ifDIFlst@unica
\newif\ifDIFlst@abapendente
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
% A moldura tracejada vai em volta das linhas com o sinal
% \DIFlst@caixasinal, na cor \DIFlst@caixacor: as apagadas, na borda
% vermelha, e, na listagem nova, as acrescentadas, na verde.
\def\DIFlst@caixasinal{45}
\def\DIFlst@caixacor{DIFlstborda}
\def\DIFlst@caixafundo{DIFlstdel}% o fundo da folga, o das linhas da caixa
% O fundo de cada linha, a moldura tracejada, aberta embaixo quando a
% linha de baixo também a tem e está na mesma página, e a faixa do recuo,
% no começo da linha, por cima do fundo.
\newcommand\DIFlst@destaque[1]{%
  \sbox\DIFlst@caixa{\DIFlst@original{#1}}%
  \DIFlst@topo=\ht\DIFlst@caixa \DIFlst@base=-\dp\DIFlst@caixa
  \leavevmode
  \def\DIFlst@moldura{0}%
  \ifnum\DIFlst@sinal{\value{FancyVerbLine}}=\DIFlst@caixasinal\relax
    \def\DIFlst@moldura{1}%
    \def\DIFlst@abaixo{0}%
    \ifnum\DIFlst@sinal{\value{FancyVerbLine}+1}=\DIFlst@caixasinal\relax
      \ifnum\DIFlst@pagina{\value{FancyVerbLine}+1}=\DIFlst@pagina{\value{FancyVerbLine}}\relax
        \def\DIFlst@abaixo{1}%
      \fi
    \fi
    % Na listagem sem par, a moldura também abre em cima, quando a linha
    % de cima a tem e está na mesma página: as linhas formam uma caixa só.
    \def\DIFlst@acima{0}%
    \ifDIFlst@unica
      \ifnum\DIFlst@sinal{\value{FancyVerbLine}-1}=\DIFlst@caixasinal\relax
        \ifnum\DIFlst@pagina{\value{FancyVerbLine}-1}=\DIFlst@pagina{\value{FancyVerbLine}}\relax
          \def\DIFlst@acima{1}%
        \fi
      \fi
    \fi
    % A folga entre o código e a moldura, nos quatro lados da caixa; a
    % caixa que continua na outra página fecha com a folga também.
    \ifnum\DIFlst@acima=0 \advance\DIFlst@topo by \dimexpr\DIFlst@folga-.3pt\relax\fi
    \ifnum\DIFlst@abaixo=0 \advance\DIFlst@base by \dimexpr1pt-\DIFlst@folga\relax\fi
    \ifdim\DIFlst@folga>\z@
      \rlap{\tikz[overlay,baseline=0pt]{%
        \fill[\DIFlst@caixafundo] (-\DIFlst@folga,\DIFlst@base)
          rectangle (\dimexpr\wd\DIFlst@caixa+\DIFlst@folga\relax,\DIFlst@topo);}}%
    \fi
  \fi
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
  \ifnum\DIFlst@moldura=1
    \rlap{\tikz[overlay,baseline=0pt]{%
      % Na listagem sem par, a moldura do float novo ou apagado: da margem
      % esquerda do texto à direita, com os números dentro, na largura da
      % linha. Na comparada, a caixa das linhas apagadas, só em volta do
      % código.
      \ifDIFlst@unica
        \def\DIFlst@esq{\dimexpr.15pt-\DIFlst@margem\relax}%
        \def\DIFlst@dir{\dimexpr\wd\DIFlst@caixa+\DIFlst@folga-.15pt\relax}%
      \else
        \def\DIFlst@esq{\dimexpr.3pt-\DIFlst@folga\relax}%
        \def\DIFlst@dir{\dimexpr\wd\DIFlst@caixa+\DIFlst@folga-.3pt\relax}%
      \fi
      \draw[DIFlstremocao,draw=\DIFlst@caixacor] (\DIFlst@esq,\DIFlst@topo) -- (\DIFlst@esq,\DIFlst@base)
        \ifnum\DIFlst@abaixo=0 -- \fi (\DIFlst@dir,\DIFlst@base)
        -- (\DIFlst@dir,\DIFlst@topo)
        \ifnum\DIFlst@acima=0 -- (\DIFlst@esq,\DIFlst@topo)\fi;
      % A aba da listagem sem par, no canto de fora da primeira caixa; a
      % que continua na outra página abre sem ela.
      \ifDIFlst@abapendente
        \DIFmolduraaba{(\dimexpr\DIFlst@dir+.15pt\relax,\dimexpr\DIFlst@topo+.15pt\relax)}%
          {\DIFlst@caixacor}{\DIFlst@rotulo}%
        \global\DIFlst@abapendentefalse
      \fi}}%
  \fi
  \hspace{\wd\DIFlst@caixa}\hss}
% O listparameters do Verbatim, depois do \@listi da classe, que o
% fancyvrb chama e que repõe o que se mudar antes; o \topsep sai pela
% chave vspace.
\newcommand\DIFlst@lista{\partopsep=\z@ \@beginparpenalty=\@M}
% Dentro de um grupo: o que muda vale só para a listagem #1.
\newcommand\DIFlstinicio[1]{%
  \def\DIFlst@nome{#1}%
  \ifDIFlst@unica
    % A listagem sem par, sem cabeçalho: acima da primeira linha, o espaço
    % do quadro do minted (\setminted do texto/latex/src_code.sty), a
    % linha de 0,4pt e o framesep, para a listagem nova tomar a mesma
    % altura que sem o latexdiff; a aba flutua na margem.
    \global\DIFlst@abapendentetrue
    \par\nobreak\nointerlineskip
    \vskip\dimexpr.4pt+\DIFlst@folga\relax\nobreak
  \else
    \par\noindent\DIFlst@cabecalho\par\nobreak
    % O cabeçalho a 3pt das colunas que ele nomeia: sem o espaço entre as
    % linhas nem o que a lista do Verbatim põe antes de si (o vspace e o
    % \DIFlst@lista).
    \nointerlineskip\vskip3pt\nobreak
  \fi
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
% sinal, e a margem esquerda à largura dela e da folga. Entre o código e
% a moldura, a folga do framesep do minted, nos quatro lados; a moldura
% vai da margem esquerda do texto à direita, e a folga da esquerda fica
% antes dos números.
\newcommand\DIFlst@umacoluna{%
  \DIFlst@folga=\DIFlst@framesep
  \DIFlst@numsep=\dimexpr1pt+\DIFlst@folga\relax
  \DIFlst@margem=\dimexpr\DIFlst@folga+\DIFlst@col+6pt+\DIFlst@numsep\relax
  \renewcommand\DIFlst@colunas[3]{%
    \makebox[\DIFlst@col][r]{##1##2\kern1.5pt}\makebox[6pt]{##3}}}
% A listagem apagada: no lugar do cabeçalho, a aba "listagem apagada",
% como a da figura apagada.
\newcommand\DIFlstapagada[1]{%
  \DIFlst@unicatrue
  \DIFmolduraflutuafalse
  \DIFlst@umacoluna
  \def\DIFlst@rotulo{listagem apagada}%
  \DIFlstinicio{#1}}
% A listagem nova, como a figura nova: as linhas acrescentadas na moldura
% verde, com a aba "listagem nova".
\newcommand\DIFlstnova[1]{%
  \DIFlst@unicatrue
  \DIFlst@umacoluna
  \def\DIFlst@caixasinal{43}\def\DIFlst@caixacor{DIFlstbordamais}%
  \def\DIFlst@caixafundo{DIFlstadd}%
  \def\DIFlst@rotulo{listagem nova}%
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


@functools.cache
def figura():
    """O bin/figura-no-latexdiff.py, de que este filtro usa a busca do
    .venv, o reconhecimento do código em linha e a MOLDURA."""
    spec = importlib.util.spec_from_file_location(
        "figura_no_latexdiff", BIN / "figura-no-latexdiff.py")
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def site_do_venv(inicio):
    """A busca do .venv do bin/figura-no-latexdiff.py, a mesma do
    texto/latex/latexmkrc: o estilo do pygments-styles está lá."""
    return figura().site_do_venv(inicio)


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


def nova(nome, m, lexer, formatador):
    """O LaTeX da listagem nova m, só o minted, sem o que vem antes dele no
    bloco: cada linha acrescentada, com o número de depois, e a moldura tracejada
    verde das linhas no lugar da do minted."""
    novas = m["nnovo"].splitlines()
    tok_novo = sintaxe(lexer, "\n".join(novas), len(novas))
    linhas = [("", str(j + 1), "+", None, j, [], "") for j in range(len(novas))]
    return verbatim(nome, linhas, [], tok_novo, formatador,
                    inicio="DIFlstnova", moldura="none")


ACRESCIMO = re.compile(r"\\DIFadd(begin|end)(?:FL)?\b")
# Onde a varredura para: o começo de um comentário ou de um comando.
PARADA = re.compile(r"[%\\]")


def varrer(corpo):
    """Uma varredura só do corpo, da esquerda para a direita, que separa o
    que é comando do que é texto: (o fim de cada trecho literal pelo
    início dele, o início de cada comentário, o início de cada comando).
    O comando começa na barra que não está escapada por outra, nem num
    comentário (do % não escapado ao fim da linha), nem num código em
    linha (\\verb, \\Verb, \\lstinline, \\mintinline, pelo VERB do
    bin/saida_do_latexdiff.py), nem num ambiente literal depois do
    \\begin, até o fim do \\end de fim_literal(). Cada trecho literal vai
    do \\begin ao fim do \\end; o \\begin sem \\end não abre trecho, e o
    que vem depois dele se varre como o resto. O que se pergunta sobre uma posição (se
    abre um comando, se abre um comentário, onde acaba o literal que ela
    abre) se responde por esta varredura, e por nenhuma outra regra."""
    trechos, comentarios, comandos, k = {}, set(), set(), 0
    while p := PARADA.search(corpo, k):
        i = p.start()
        if corpo[i] == "%":
            fim = corpo.find("\n", i)
            k = len(corpo) if fim < 0 else fim
            comentarios.add(i)
            continue
        comandos.add(i)
        if v := VERB.match(corpo, i):
            k = v.end()
        elif (m := INICIO_LITERAL.match(corpo, i)) and (
                f := fim_literal(m[1]).search(corpo, m.end())):
            trechos[i] = f.end()
            k = f.end()
        else:
            k = i + 2  # a barra e o que ela escapa, como o \% e o \\
    return trechos, comentarios, comandos


def acrescimos(corpo, comandos):
    """As marcas \\DIFaddbegin e \\DIFaddend, com ou sem o FL, que
    começam num comando de varrer(), em ordem: (posição, "begin" ou
    "end"). A de um comentário, a de um código em linha, a de dentro de
    um ambiente literal, como a de um exemplo, e a que segue um \\\\ são
    texto."""
    return [(m.start(), m[1]) for m in ACRESCIMO.finditer(corpo)
            if m.start() in comandos]


def sem_opcoes(*opcoes):
    """Se nenhum dos minted tem opções além do [] vazio."""
    return all(op in (None, "[]") for op in opcoes)


def aceitos(fonte):
    """Os casamentos da COMBINADA que são listagem, em ordem e sem se
    sobrepor. O par começa num comando, não tem opções em nenhum dos
    dois minted, e a nova dele acaba onde acaba o literal que a
    varredura abriu nela; a apagada começa num comentário, que é onde o
    latexdiff a põe; a nova começa num comando, num bloco acrescentado, e acaba
    onde acaba o literal que a varredura abriu nela. O par com opções
    deixa a velha à apagada e a nova à nova: o lado com opções fica como
    veio, com o aviso, e o outro sai como listagem sem par.
    O casamento que não vale não consome o texto: a busca segue do
    caractere seguinte, e o minted comentado sem \\end não engole a
    listagem nova depois dele."""
    trechos, comentarios, comandos = varrer(fonte)
    marcas = acrescimos(fonte, comandos)
    busca = 0
    while m := COMBINADA.search(fonte, busca):
        i = m.start()
        if m["alin"] is not None:
            vale = i in comentarios
        elif m["nlin"] is not None:
            vale = (i in comandos and trechos.get(i) == m.end("nfim")
                    and dentro_de_acrescimo(marcas, i))
        else:
            # A nova do par acaba onde acaba o literal que a varredura
            # abriu nela, como a NOVA.
            vale = (i in comandos and sem_opcoes(m["op"], m["op2"])
                    and trechos.get(m.start("pnovo")) == m.end("fimnovo"))
        if vale:
            yield m
            busca = m.end()
        else:
            busca = i + 1


def dentro_de_acrescimo(marcas, posicao):
    """Se a posição está num bloco acrescentado e fechado: a última marca
    de acrescimos() antes dela é um \\DIFaddbegin, e a primeira depois
    dela, um \\DIFaddend. O latexdiff fecha todo bloco que abre; o bloco
    sem o \\DIFaddend vem de uma marca que a varredura leu errado, como a
    que um código em linha lido além do fim engoliu ou a de dentro de um
    código em linha que ela não reconheceu."""
    k = bisect.bisect_left(marcas, (posicao,))
    return (0 < k < len(marcas) and marcas[k - 1][1] == "begin"
            and marcas[k][1] == "end")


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
        "xleftmargin=\\csname DIFlst@margem\\endcsname,"
        "xrightmargin=\\csname DIFlst@folga\\endcsname,"
        "numbersep=\\csname DIFlst@numsep\\endcsname,"
        f"frame={moldura},"
        "framesep=\\csname DIFlst@framesep\\endcsname,vspace=0pt,listparameters=\\csname DIFlst@lista\\endcsname,"
        "breaklines,"
        f"breakanywhere,highlightlines={{1-{len(linhas)}}}]")
    partes += codigo
    partes.append("\\end{Verbatim}")
    # A moldura desce a folga abaixo da última linha, com a linha de 0,4pt
    # do quadro do minted: num \kern, que o \removelastskip do \fonte da
    # classe não tira, como tiraria um \vskip.
    if moldura == "none":
        partes.append("\\kern\\dimexpr\\csname DIFlst@folga\\endcsname+.4pt\\relax")
    partes += ["\\endgroup%", ""]
    return "\n".join(partes)


def listagens(tex, pygments):
    """O .tex com cada par de listagens trocado pela listagem única, cada
    listagem apagada sem par tirada do comentário e cada listagem nova sem
    par marcada, e o preâmbulo delas, se houver alguma troca."""
    inicio = DOCUMENTO.search(tex)
    if not inicio or pygments is None:
        return tex
    get_lexer_by_name, formatador = pygments
    from pygments.util import ClassNotFound
    contador = itertools.count(1)

    def recusa(m, motivo, linhas):  # fica como veio, com uma linha no stderr
        primeira = linhas[0] if linhas else ""
        print(f"listagem-no-latexdiff.py: {motivo}; a listagem sai como o "
              f"latexdiff a deixou: {primeira[:60]}", file=sys.stderr)
        return m[0]

    def troca(m):
        """A listagem de um casamento de aceitos(), ou o casamento como
        veio: com aviso, quando o minted tem opções ou a linguagem não tem
        lexer, e sem aviso, quando a listagem sem par e sem opções não tem
        linha."""
        if m["alin"] is not None:
            opcoes, linguagem, monta = (m["aop"],), m["alin"], apagada
            linhas = velho_de(m["avelho"])
        elif m["nlin"] is not None:
            opcoes, linguagem, monta = (m["nop"],), m["nlin"], nova
            linhas = m["nnovo"].splitlines()
        else:
            opcoes, linguagem, monta = (m["op"], m["op2"]), m["lin"], listagem
            linhas = m["novo"].splitlines()
        if not sem_opcoes(*opcoes):
            return recusa(m, "minted com opções", linhas)
        if monta is not listagem and not linhas:
            return m[0]  # o minted sem par e sem linha nenhuma
        try:
            lexer = get_lexer_by_name(linguagem, stripnl=False, ensurenl=False)
        except ClassNotFound:
            return recusa(m, f"linguagem {linguagem} sem lexer no Pygments", linhas)
        return monta(f"DIFlst{next(contador)}", m, lexer, formatador)

    k = inicio.start()
    fonte = tex[k:]
    partes, feito = [], 0
    for m in aceitos(fonte):
        partes += [fonte[feito:m.start()], troca(m)]
        feito = m.end()
    corpo = "".join(partes) + fonte[feito:]
    if corpo == fonte:
        return tex
    estilo = formatador.get_style_defs()
    # Como no minted, só quando o Pygments os define com o \char.
    remendos = REMENDOS if all(d in estilo for d in DEFINICOES_REMENDADAS) else ""
    return (tex[:k] + figura().MOLDURA + PREAMBULO + estilo + "\n" + remendos
            + FIM_DO_PREAMBULO + corpo)


def main():
    if sys.argv[1:]:
        sys.exit("uso: listagem-no-latexdiff.py <latexdiff.tex >saida.tex")
    tex = sys.stdin.buffer.read().decode("utf-8", "surrogateescape")
    try:
        # Sem listagem a trocar (aceitos()), como no .tex em que só há
        # minted que não mudou: o Pygments não carrega, e o aviso não sai.
        inicio = DOCUMENTO.search(tex)
        a_trocar = inicio and next(aceitos(tex[inicio.start():]), None)
        saida = listagens(tex, carregar_pygments()) if a_trocar else tex
    except Exception as erro:  # o filtro com defeito não derruba o latexdiff
        print("listagem-no-latexdiff.py: %r; as listagens saem como o "
              "latexdiff as deixou" % erro,
              file=sys.stderr)
        saida = tex
    sys.stdout.buffer.write(saida.encode("utf-8", "surrogateescape"))


if __name__ == "__main__":
    main()
