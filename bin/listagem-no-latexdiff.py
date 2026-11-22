#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""listagem-no-latexdiff.py — mostra linha a linha a listagem que mudou.

    latexdiff ... | bin/listagem-no-latexdiff.py [--velho=DIR] >latexdiff.tex

O latexdiff deixa o minted fora da marcação (o PICTUREENV do
bin/latexdiff-tcc.sh), e a listagem que muda sai duas vezes: a velha em
comentários %DIFDELCMD <, que o PDF não mostra, e a nova inteira, igual
a uma listagem que não mudou. Este filtro troca o par por uma listagem
só, como a comparação de um editor de código: cada linha com o número de
antes, o de depois ou os dois, a linha apagada no fundo vermelho claro e a
acrescentada no verde claro, cada uma na própria caixa tracejada, na cor
do lado, com as palavras novas num verde mais forte, e as cores da
sintaxe do minted. A linha que só mudou de recuo sai uma vez, com o
recuo novo, e uma faixa estreita no começo da linha, da beira do fundo,
onde começam as caixas das linhas apagadas e acrescentadas, até pouco
depois do começo do código, cada uma na própria caixa tracejada
(escolha do autor em 2026-11-19): vermelha quando o recuo diminuiu,
verde quando aumentou; na coluna do sinal, o ‹ ou o ›, para a direção
não ficar só na cor. As duas colunas de números não têm cabeçalho: a
cor, o sinal e a coluna que tem o número dizem o lado de cada linha,
como nas ferramentas de comparação (escolha do autor em 2026-11-17). A
listagem sem par leva a aba da moldura, que não se repete no alto de
outra página: as listagens do texto ficam no float listing, que não
quebra, e só a sem legenda, que a exportação do Org não põe no float, e
a apagada inteira, que sai do float comentado, podem quebrar.

O par é o bloco apagado que só tem um minted e o bloco acrescentado logo
depois, que só tem um minted da mesma linguagem, com o \\listagemalvo do
bin/listagens-org.el em volta ou sem ele. A listagem apagada sem par e
com código, inteira ou a velha de um par com outra coisa no bloco (a
legenda, outro comando) ou com a nova noutra linguagem, sai do
comentário onde estava, como a figura apagada do
bin/figura-no-latexdiff.py: cada linha com o número de antes, numa
coluna só, sem a vazia do número de depois, no fundo vermelho claro, e
a moldura do float apagado em volta das de cada página, no lugar do
fundo e da borda do minted, com a aba "listagem apagada" na margem
direita. A moldura é a MOLDURA do bin/figura-no-latexdiff.py, a mesma
da figura e da tabela: a linha tracejada das linhas mudadas, da margem
esquerda do texto à direita, com a folga do fundo do minted (3pt, menor
que a da figura e da tabela) mais a borda dele, menos o traço, entre
ela e o código: dos lados, a borda é zero, salvo no estilo de um commit
anterior (\\DIFlst@bordalado), e no alto e no pé, 0,6pt (escolhas do
autor em 2026-11-16; a folga e a borda, em 2026-11-18). Em toda
listagem do
filtro, os números e o sinal ficam fora da coluna do texto, na margem da
página, como os do minted sem a xleftmargin, na fonte do código e dois
pontos menores que ele, com o sinal na coluna logo depois da do número de
depois, ou
colado ao único número da listagem sem par, como na comparação do Cursor
(pedido do autor de 2026-11-17). Os números saem no cinza neutro das
listagens do texto (texto/latex/src_code.sty), e o sinal, no preto do
código (pedido do autor de 2026-11-17). A listagem nova sem par e com
código, inteira ou a nova do par que não se compara, sai do mesmo jeito,
com o número de depois, nas cores das linhas acrescentadas, em verde
também no pdflatex: o fundo verde claro, a moldura verde e a aba
"listagem nova". A nova toma a mesma altura que sem o latexdiff: a
moldura no lugar do fundo e da borda do minted, e a aba na margem
(pedido do autor de 2026-11-16), também com a linha longa, que a
listagem nova e o minted do texto quebram nos mesmos pontos (escolha
do autor de 2026-11-17). Com o \\listagemalvo, cada linha que existe
depois ganha a âncora <nome>:<linha do depois>, a mesma do
texto/latex/unemat-comp.cls, e o link do \\linhadocodigo chega à linha
certa.

As linhas se alinham pelo conteúdo sem o espaço do começo (difflib): a
que só mudou o espaço do fim sai apagada e acrescentada. A linha em que
o \\w não casa nada (o "});") não ancora o primeiro alinhamento; no
bloco mudado, o começo e o fim iguais saem como linhas comuns, e o
miolo se alinha com todas as linhas, na ordem de sempre ou de trás para
a frente, a que deixa menos palavras mudadas (alinhar()). As palavras
novas saem da comparação das palavras do trecho trocado, em que a
quebra de linha conta como uma palavra: a quebra que só um lado tem,
no bloco com linhas dos dois lados, pinta do fim da linha até a beira
direita do fundo e, na seguinte, da beira esquerda ao fim do recuo, no
verde mais forte na acrescentada e no vermelho mais forte na apagada,
como a comparação do Cursor (pedido do autor de 2026-11-22). As cores da
sintaxe vêm do Pygments que o TeX Live traz ao lado do latexminted, o
mesmo do minted, no estilo do \\usemintedstyle do
texto/latex/src_code.sty, que o pygments-styles do .venv traz (setup.org,
"O estilo das listagens"); sem o Pygments, o estilo ou o
\\usemintedstyle, o .tex sai como veio, com um aviso no stderr; sem o
latexminted no PATH, vale o Pygments que se importar, com outro aviso.
No par, o fundo e a borda repetem, escritos aqui, as cores, o
bgcolorpadding, o framerule do \\setminted do mesmo arquivo e o
framerulealtoepe do \\fvset dele; o tamanho da fonte e a altura das
linhas, a listagem lê do \\setminted global do documento, onde o minted 3 o
guarda, e com um minted.sty que não o guarda ali sai no tamanho do
texto, com outro aviso. A quebra das linhas longas (a QUEBRA: no
espaço, antes do ponto e depois do parêntese que abre, da vírgula e do
>) também se escreve aqui, igual à do \\setminted do mesmo arquivo. A listagem
cujo minted tem opções além do [] vazio, ou cuja linguagem não tem
lexer no Pygments, fica como veio: a listagem montada aqui não leva as
opções. O par com opções num dos dois minted não se compara, e cada
lado segue como listagem sem par. Duas linhas vazias seguidas no código
apagado, o latexdiff as escreve como uma só, e o número de antes das
linhas seguintes ficaria uma abaixo do original. Com o --velho=DIR, o
diretório do .tex velho, que o bin/latexdiff-tcc.sh passa, as linhas
velhas, as da apagada e as da velha do par, vêm de lá (da_fonte()), pelo
\\label do float da listagem, quando batem com as do comentário salvo
nas vazias; sem um float de rótulo único no .tex velho com um minted só,
da mesma linguagem, ou com outras linhas, ficam as do comentário.

Protótipo em tmp/revisao/2026-11-14-cronometro-latexdiff/ do checkout
principal, fora do git (a variante "vertical"), com a faixa do recuo no
começo da linha (escolhas do autor em 2026-11-14); os rótulos de antes
e depois do protótipo saíram, e a faixa ganhou a caixa tracejada, em
2026-11-17.
"""
import difflib
import itertools
import re
import shutil
import subprocess
import sys
from io import StringIO
from pathlib import Path

import saida_do_latexdiff as sd

BIN = Path(__file__).resolve().parent
SRC_CODE = BIN.parent / "texto/latex/src_code.sty"
USEMINTEDSTYLE = re.compile(r"(?m)^\\usemintedstyle\{([^{}\n]+)\}")
PREFIXO = "DIFPY"  # os comandos do Pygments, longe do \PYG do minted

DOCUMENTO = re.compile(r"(?m)^\\begin\{document\}")
# A quebra de linha conta como uma palavra, com o recuo da linha seguinte.
PALAVRAS = re.compile(r"\w+|[^\w\s]|\n[ \t]*")
# O fim do código: o \end{minted}, que pode vir recuado, como o
# literal do bin/saida_do_latexdiff.py o aceita, e ter espaços depois, até
# o fim da linha. O FIM_NOVO vai sem os espaços de depois, para o aceitos()
# o comparar com o fim do literal da leitura.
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
# o aceitos() decide, pela leitura do bin/saida_do_latexdiff.py. O que
# vem antes dele no bloco (a legenda, o \listagemalvo) fica como veio.
NOVA = (
    r"\\begin\{minted\}(?P<nop>\[[^\]\n]*\])?\{(?P<nlin>[\w+#.-]+)\}\n"
    rf"(?P<nnovo>(?:(?!{FIM_NOVO}{FIM_DA_LINHA}).*\n)*)"
    rf"(?P<nfim>{FIM_NOVO}){FIM_DA_LINHA}")
COMBINADA = re.compile(f"(?:{PAR.pattern})|(?:{APAGADA})|(?:{NOVA})")
# O minted inteiro no .tex velho, do \begin ao \end, como o literal do
# bin/saida_do_latexdiff.py o acha: o código vai até a linha do \end.
MINTED = re.compile(
    r"\\begin\{minted\}(?:\[[^\]\n]*\])?\{(?P<lin>[\w+#.-]+)\}\n"
    r"(?P<corpo>(?:.*\n)*?)[ \t]*\\end\{minted\}")

PREAMBULO = r"""%DIF LISTAGENS ALTERADAS (bin/listagem-no-latexdiff.py)
\usepackage{zref-abspage}
% Os fundos da comparação do Cursor no tema GitHub Light High Contrast, que têm
% transparência, compostos sobre o branco: o da linha (removedLine e
% insertedLineBackground, FFECEB e D9F7DF em HTML) e, por cima dele, o do
% trecho (removed e insertedTextBackground, F8B2B2 e 8EDEA1), o das
% palavras novas e o da faixa do recuo (escolha do autor em 2026-11-17).
\definecolor{DIFlstdel}{rgb}{1.000,0.925,0.922}
\colorlet{DIFlstborda}{DIFmolduraapagada}
\definecolor{DIFlstadd}{rgb}{0.851,0.969,0.875}
\definecolor{DIFlstaddforte}{rgb}{0.557,0.871,0.631}
\definecolor{DIFlstmenos}{rgb}{0.973,0.698,0.698}
\colorlet{DIFlstmais}{DIFlstaddforte}
\colorlet{DIFlstbordamais}{DIFmolduranova}
% Os números das linhas no cinza das listagens do texto
% (\theFancyVerbLine do texto/latex/src_code.sty), de 4,5:1 contra o branco
% da margem (WCAG 2.2, 1.4.3); o sinal fica no preto do código, no
% contraste mais alto (pedido do autor de 2026-11-17). A linha que não
% mudou fica no fundo das listagens do texto.
\providecolor{numerodalinha}{HTML}{767676}
\providecolor{fundodocodigo}{HTML}{F6F8FA}
\providecolor{bordadocodigo}{HTML}{7C99B6}
% A chave da espessura do alto e do pé do quadro, que o
% texto/latex/src_code.sty acrescenta ao fancyvrb. Sem o estilo, ela não
% faz nada, e o alto e o pé da comparada ficam no framerule dos lados,
% que ali tem os 0,3pt dos estilos de antes dos lados em zero, como
% abaixo.
\makeatletter
\ifcsname KV@FV@framerulealtoepe\endcsname\else
  \define@key{FV}{framerulealtoepe}{}
\fi
\makeatother
% O realce do trecho novo e a quebra, que pinta do fim do código até a
% beira direita do fundo, como a comparação do Cursor: o \hfill até o fim
% da linha e, numa caixa sem largura, a folga até a beira (o
% \DIFlst@lados). O recuo que vem da quebra da linha de cima pinta desde
% a beira esquerda, como a faixa do recuo: o recuo sai sem cor, como o
% Pygments o escreve, para o fvextra recuar a continuação da linha longa
% (o breakautoindent), e depois dele vai uma caixa sem largura da folga
% mais a largura do recuo, que o argumento repete e uma caixa mede, para
% a tabulação contar como o fancyvrb a compõe. No verde forte na linha
% acrescentada, no vermelho forte na apagada.
\newsavebox\DIFlstrecuomedido
\ifdefined\highLight
  \newcommand{\DIFlstrealce}[1]{\highLight[DIFlstaddforte]{#1}}
  \newcommand{\DIFlstrealcemenos}[1]{\highLight[DIFlstmenos]{#1}}
  \newcommand{\DIFlstfolgana}[2][]{\sbox\DIFlstrecuomedido{#1}\highLight[#2]{%
    \hskip\dimexpr\csname DIFlst@lados\endcsname+\wd\DIFlstrecuomedido\relax}}
  \newcommand{\DIFlstfimna}[1]{\highLight[#1]{\hfill}}
\else
  \newcommand{\DIFlstrealce}[1]{{\setlength{\fboxsep}{0pt}\colorbox{DIFlstaddforte}{\strut#1}}}
  \newcommand{\DIFlstrealcemenos}[1]{{\setlength{\fboxsep}{0pt}\colorbox{DIFlstmenos}{\strut#1}}}
  \newcommand{\DIFlstfolgana}[2][]{{\sbox\DIFlstrecuomedido{#1}\color{#2}%
    \vrule width\dimexpr\csname DIFlst@lados\endcsname+\wd\DIFlstrecuomedido\relax
    height\ht\strutbox depth\dp\strutbox}}
  \newcommand{\DIFlstfimna}[1]{{\color{#1}%
    \leaders\hrule height\ht\strutbox depth\dp\strutbox\hfill}}
\fi
\newcommand{\DIFlstquebra}{\DIFlstfimna{DIFlstaddforte}\rlap{\DIFlstfolgana{DIFlstaddforte}}}
\newcommand{\DIFlstquebramenos}{\DIFlstfimna{DIFlstmenos}\rlap{\DIFlstfolgana{DIFlstmenos}}}
\newcommand{\DIFlstdaquebra}[1]{\llap{\DIFlstfolgana[#1]{DIFlstaddforte}}}
\newcommand{\DIFlstdaquebramenos}[1]{\llap{\DIFlstfolgana[#1]{DIFlstmenos}}}
\tikzset{DIFlstremocao/.style={DIFmoldura,draw=DIFlstborda}}
\makeatletter
\newsavebox\DIFlst@caixa
\newdimen\DIFlst@topo
\newdimen\DIFlst@base
% A faixa do recuo, no começo da linha: da beira esquerda do fundo, por
% dentro da borda do quadro, onde começam as caixas das linhas mudadas,
% até 2,2pt depois do começo do código (o \DIFlst@faixa); estreita, e não
% da largura do recuo que saiu, que passaria por cima do código quando
% ele é maior que o que ficou. Na linha sem recuo, ela ainda passa pelo
% começo do código, onde o fundo multiplicado escurece a letra de cor da
% sintaxe e o tracejado da direita, que não se multiplica, risca a letra;
% os 2,2pt limitam esse trecho. Cada linha tem a própria caixa, fechada,
% com o traço e o tracejado das caixas das linhas (o DIFlstremocao) e a
% borda de fora rente à beira da faixa, e o traço da esquerda no mesmo
% lugar que o das caixas (escolhas do autor em 2026-11-17; a faixa até a
% beira do fundo e fechada, em 2026-11-19).
\def\DIFlst@faixa{2.2pt}
\newlength\DIFlst@col
\newlength\DIFlst@sinallarg
% O bgcolorpadding do \setminted do texto/latex/src_code.sty, que o
% fundo da listagem comparada repete; a espessura da borda dos lados (o
% framerule) e a do alto e do pé (o framerulealtoepe do \fvset), que a
% comparada também repete; a folga entre o código e a borda de fora da
% moldura da listagem sem par, dos lados e no alto e no pé, a folga do
% fundo mais a borda (zero na comparada, cujo fundo e borda são os do
% Verbatim); o vão entre o sinal e a beira de fora da borda; e a
% distância dos números ao começo da linha, que o fancyvrb conta da
% beira de fora da borda na comparada e do código na sem par, e por isso
% passa por fora da folga.
\newlength\DIFlst@fundosep \DIFlst@fundosep=3pt
% Os lados da borda saem em zero com o estilo que os tira, que o diz pelo
% \codigo@semlados. O de um commit anterior, sem ele (o
% bin/gerar-versao.sh compila com o estilo de REF), desenha os lados em
% 0,3pt desde que a borda é azul aço, e a comparada os segue, com o
% código no mesmo lugar que o da listagem sem mudança; o de antes dela,
% com os marcos até a v0.12, os desenha no framerule padrão do fancyvrb,
% e ali a comparada fica com os 0,3pt, como antes deste estilo.
\newlength\DIFlst@bordalado \DIFlst@bordalado=0pt
\ifdefined\codigo@semlados\else \DIFlst@bordalado=.3pt \fi
\newlength\DIFlst@bordaaltoepe \DIFlst@bordaaltoepe=.6pt
\newlength\DIFlst@folga
\newlength\DIFlst@folgav
% Dos lados da linha mudada, o quanto o realce e a caixa tracejada passam
% do código: na comparada, a folga do fundo do Verbatim, para o realce ir
% até a beira do fundo, por dentro da borda dos lados, quando o estilo a
% desenha (\DIFlst@bordalado); na sem par, a folga dela,
% que soma a borda (\DIFlst@umacoluna).
\newlength\DIFlst@lados \DIFlst@lados=\DIFlst@fundosep
% O centro do traço da esquerda, o mesmo na caixa da linha mudada e na
% faixa do recuo: meio traço por dentro da beira de fora, o \DIFlst@lados
% antes do código.
\def\DIFlst@esq{\dimexpr\DIFmolduraespessura/2-\DIFlst@lados\relax}
\newlength\DIFlst@vao \DIFlst@vao=2pt
\newlength\DIFlst@numsep \DIFlst@numsep=\DIFlst@vao
\newif\ifDIFlst@unica
\newif\ifDIFlst@abapendente
% O tamanho da fonte e a altura das linhas do \setminted global do
% documento (hoje, o do texto/latex/src_code.sty), para a listagem do
% filtro, comparada ou sem par, sair como as outras: o minted 3 guarda as
% opções de fancyvrb do \setminted, como "fontsize={\codigo@tamanho},", em
% \minted@fvoptlist@global. A altura das linhas inclui o \vphantom da
% régua do fundo (bgcolorvphantom, ou backgroundcolorvphantom). As
% outras ficam de fora porque o fundo, os números e as margens (bgcolor,
% bgcolorpadding, linenos, numbersep, xleftmargin) são os da listagem do
% filtro. Só o \setminted global: o de uma linguagem (\setminted[js])
% não se lê, e sem o minted 3 a listagem sai no tamanho do texto, com o
% aviso de minted_sem_setminted(). O bgcolorboxoverlap, o minted 3.7 não
% o aceita no \setminted, e ele chega aos dois pelo \fvset.
\def\DIFlst@fontsize{fontsize}
\def\DIFlst@baselinestretch{baselinestretch}
\def\DIFlst@bgcolorvphantom{bgcolorvphantom}
\def\DIFlst@backgroundcolorvphantom{backgroundcolorvphantom}
% A entrada vai inteira ao \fvset, e não "chave={valor}": a chave sem
% valor ("baselinestretch,") tem o padrão do fancyvrb (auto), que o
% valor vazio trocaria pelo espaçamento simples.
\def\DIFlst@opcaodocodigo#1{\DIFlst@opcaodocodigo@i#1=\@nil{#1}}
\def\DIFlst@opcaodocodigo@i#1=#2\@nil#3{%
  \def\DIFlst@chave{#1}%
  \ifx\DIFlst@chave\DIFlst@fontsize\fvset{#3}\fi
  \ifx\DIFlst@chave\DIFlst@baselinestretch\fvset{#3}\fi
  \ifx\DIFlst@chave\DIFlst@bgcolorvphantom\fvset{#3}\fi
  \ifx\DIFlst@chave\DIFlst@backgroundcolorvphantom\fvset{#3}\fi}
\def\DIFlst@opcoesdocodigo{%
  \ifcsname minted@fvoptlist@global\endcsname
    \expandafter\let\expandafter\DIFlst@lista@codigo
      \csname minted@fvoptlist@global\endcsname
    \expandafter\forcsvlist\expandafter\DIFlst@opcaodocodigo
      \expandafter{\DIFlst@lista@codigo}%
  \fi}
% Os números e o sinal vão na margem da página, fora da coluna do texto,
% como os do minted sem a xleftmargin, na fonte do código, como na
% comparação do Cursor (pedido do autor de 2026-11-17), dois pontos
% menores que ele, como os do texto/latex/src_code.sty (escolhas do autor
% de 2026-11-18 e, os dois pontos, de 2026-11-21). A coluna de cada
% número cabe os algarismos do maior número da listagem (o argumento do
% \DIFlst@medir), e a do sinal, um caractere; as duas colunas de números
% encostam os números à direita, com um caractere entre elas, e o sinal
% vem na coluna logo depois da do número de depois. As larguras se medem
% no \DIFlst@fonte, sobre o tamanho do código, que o
% \DIFlst@opcoesdocodigo põe no \FV@FontSize.
\def\DIFlst@fonte{\ttfamily\upshape\mdseries
  \fontsize{\strip@pt\dimexpr\f@size pt-2pt\relax}{\f@baselineskip}\selectfont}
% A coluna de cada número cabe os algarismos do maior número da
% listagem, que o verbatim() passa ao \DIFlst@medir depois do
% \DIFlstinicio, quando o tamanho do código já está no \FV@FontSize (00
% até a linha 99): no par lado a lado, os números da coluna da direita
% ficam no vão entre as colunas, e cada algarismo a mais sai da largura
% do código (escolha do autor de 2026-11-18). Na coluna (b) de um par
% lado a lado, o \ladoalado@dofiltro do texto/latex/src_code.sty pede
% o vão largo, com os zeros da coluna, que contam também os números de
% antes; ele não passa do estreito no par da exceção que o comentário do
% ladoalado descreve.
\newcommand\DIFlst@medir[1]{%
  \ifdefined\ladoalado@dofiltro\ladoalado@dofiltro{#1}\fi
  \settowidth\DIFlst@col{\FV@FontSize\DIFlst@fonte #1}%
  \settowidth\DIFlst@sinallarg{\FV@FontSize\DIFlst@fonte +}}
% O sinal da linha que só mudou de recuo, na coluna do sinal: o código
% foi para a esquerda (‹) ou para a direita (›). Sem ele, a direção
% ficava só na cor da faixa, e a WCAG 2.2 (1.4.1) pede outro meio além
% da cor (escolha do autor em 2026-11-17). Na codificação sem o glifo,
% como a OT1 do pdflatex sem o fontenc, o < e o >.
\newcommand\DIFlst@seglifo[2]{%
  \ifcsname\f@encoding\string#1\endcsname#1\else#2\fi}
\newcommand\DIFlstrecuomenos{\DIFlst@seglifo\guilsinglleft<}
\newcommand\DIFlstrecuomais{\DIFlst@seglifo\guilsinglright>}
% O sinal da linha apagada sai como o sinal de menos (U+2212), da largura
% do traço do +, como na comparação do Cursor, e não como o hífen, mais
% curto (pedido do autor de 2026-11-18); o \textminus vem do TS1 no
% pdflatex e do TU no LuaLaTeX. O argumento continua "-".
\def\DIFlst@hifen{-}
\newcommand\DIFlst@mostrasinal[1]{%
  \def\DIFlst@estesinal{#1}%
  \ifx\DIFlst@estesinal\DIFlst@hifen\textminus\else#1\fi}
\newcommand\DIFlst@colunas[3]{%
  \makebox[\DIFlst@col][r]{\color{numerodalinha}#1}\kern\DIFlst@sinallarg
  \makebox[\DIFlst@col][r]{\color{numerodalinha}#2}%
  \makebox[\DIFlst@sinallarg][l]{\DIFlst@mostrasinal{#3}}}
% Linha #1 da listagem: número de antes, de depois, o sinal à mostra (o
% "-", o "+", o ‹ ou o › da linha que só mudou de recuo, ou nada), o
% código do lado da linha (45 na apagada, 43 na acrescentada, 32 na
% comum e na de recuo) e o sentido da mudança do recuo (-, + ou nada).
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
\def\DIFlst@menos{-}
\let\DIFlst@original\FancyVerbHighlightLineFirst
% Na listagem sem par, a moldura tracejada vai em volta das linhas com o
% sinal \DIFlst@caixasinal, na cor \DIFlst@caixacor: as apagadas, na
% borda vermelha, e, na listagem nova, as acrescentadas, na verde.
\def\DIFlst@caixasinal{45}
\def\DIFlst@caixacor{DIFlstborda}
\def\DIFlst@caixafundo{DIFlstdel}% o fundo da folga, o das linhas da caixa
% O fundo de cada linha, a moldura tracejada e a faixa do recuo, no
% começo da linha, por cima do fundo.
\let\DIFlst@strut\relax% o \strut da sem par (\DIFlst@umacoluna)
\newcommand\DIFlst@destaque[1]{%
  \sbox\DIFlst@caixa{\DIFlst@strut\DIFlst@original{#1}}%
  \DIFlst@topo=\ht\DIFlst@caixa \DIFlst@base=-\dp\DIFlst@caixa
  \leavevmode
  \def\DIFlst@moldura{0}%
  \ifDIFlst@unica
    \ifnum\DIFlst@sinal{\value{FancyVerbLine}}=\DIFlst@caixasinal\relax
      \def\DIFlst@moldura{1}%
    \fi
  \else
    % Na comparada, cada linha apagada ou acrescentada tem a própria
    % caixa, na cor do lado, como a borda de cada linha mudada na
    % comparação do Cursor: duas linhas seguidas dão um traço duplo.
    \ifnum\DIFlst@sinal{\value{FancyVerbLine}}=45\relax
      \def\DIFlst@moldura{1}\def\DIFlst@caixacor{DIFlstborda}%
      \def\DIFlst@caixafundo{DIFlstdel}%
    \else\ifnum\DIFlst@sinal{\value{FancyVerbLine}}=43\relax
      \def\DIFlst@moldura{1}\def\DIFlst@caixacor{DIFlstbordamais}%
      \def\DIFlst@caixafundo{DIFlstadd}%
    \fi\fi
  \fi
  \ifnum\DIFlst@moldura=1
    % Na listagem sem par, a moldura abre embaixo e em cima, quando a
    % linha de baixo ou a de cima também a tem e está na mesma página: as
    % linhas formam uma caixa só.
    \def\DIFlst@abaixo{0}%
    \def\DIFlst@acima{0}%
    \ifDIFlst@unica
      \ifnum\DIFlst@sinal{\value{FancyVerbLine}+1}=\DIFlst@caixasinal\relax
        \ifnum\DIFlst@pagina{\value{FancyVerbLine}+1}=\DIFlst@pagina{\value{FancyVerbLine}}\relax
          \def\DIFlst@abaixo{1}%
        \fi
      \fi
      \ifnum\DIFlst@sinal{\value{FancyVerbLine}-1}=\DIFlst@caixasinal\relax
        \ifnum\DIFlst@pagina{\value{FancyVerbLine}-1}=\DIFlst@pagina{\value{FancyVerbLine}}\relax
          \def\DIFlst@acima{1}%
        \fi
      \fi
    \fi
    % A folga entre o código e a borda de fora da moldura, em cima e
    % embaixo da caixa, a do alto e do pé (dos lados, o \DIFlst@lados: a
    % beira do fundo do minted na comparada, a folga dos lados na sem
    % par), salvo embaixo na sem par, onde o centro do traço sobe 1pt da
    % beira; a caixa que
    % continua na outra página fecha com a folga também. A borda de fora
    % do traço de cima fica rente à beira da caixa (a da linha na
    % comparada, a da folga na sem par), como a borda da comparação do
    % Cursor, e não uma espessura para dentro, que na comparada o
    % encostava no código. Na comparada, o de baixo também fica rente à
    % beira da linha.
    \ifnum\DIFlst@acima=0 \advance\DIFlst@topo by \dimexpr\DIFlst@folgav-\DIFmolduraespessura/2\relax\fi
    \ifnum\DIFlst@abaixo=0
      \ifDIFlst@unica\advance\DIFlst@base by \dimexpr1pt-\DIFlst@folgav\relax
      \else\advance\DIFlst@base by \dimexpr\DIFmolduraespessura/2\relax\fi
    \fi
    % O fundo da folga, na cor das linhas da caixa, dos lados até o
    % \DIFlst@lados: na sem par, até a borda da moldura, no lugar da do
    % minted; na comparada, até a beira do fundo, por dentro da borda dos
    % lados, quando o estilo a desenha (\DIFlst@bordalado), na
    % altura da linha, que o realce do fvextra (highlightlines) já pinta
    % no meio.
    \rlap{\tikz[overlay,baseline=0pt]{%
      \ifDIFlst@unica
        \fill[\DIFlst@caixafundo] (-\DIFlst@lados,\DIFlst@base)
          rectangle (\dimexpr\wd\DIFlst@caixa+\DIFlst@lados\relax,\DIFlst@topo);
      \else
        \fill[\DIFlst@caixafundo] (-\DIFlst@lados,-\dp\DIFlst@caixa)
          rectangle (\dimexpr\wd\DIFlst@caixa+\DIFlst@lados\relax,\ht\DIFlst@caixa);
      \fi}}%
  \fi
  \rlap{\usebox\DIFlst@caixa}% a faixa vem depois, por cima do fundo da linha
  \edef\DIFlst@r{\DIFlst@recuo{\value{FancyVerbLine}}}%
  \ifx\DIFlst@r\@empty\else
    \rlap{\tikz[overlay,baseline=0pt]{%
      \ifx\DIFlst@r\DIFlst@menos\def\DIFlst@cor{DIFlstmenos}\def\DIFlst@traco{DIFlstborda}%
      \else\def\DIFlst@cor{DIFlstmais}\def\DIFlst@traco{DIFlstbordamais}\fi
      % Multiplicado, o fundo fica por baixo da letra da linha
      % sem recuo, que começa na faixa, como no Cursor; no fundo
      % cinza das listagens, sai um pouco mais escura que a cor dele.
      \fill[\DIFlst@cor,blend mode=multiply] (-\DIFlst@lados,\DIFlst@base) rectangle (\DIFlst@faixa,\DIFlst@topo);
      % Fechada como a caixa das linhas mudadas, que começa embaixo à
      % esquerda e fecha com cycle, para não deixar entalhe no canto.
      \def\DIFlst@dir{\dimexpr\DIFlst@faixa-\DIFmolduraespessura/2\relax}%
      \draw[DIFlstremocao,draw=\DIFlst@traco]
        (\DIFlst@esq,\dimexpr\DIFlst@base+\DIFmolduraespessura/2\relax)
        -- (\DIFlst@esq,\dimexpr\DIFlst@topo-\DIFmolduraespessura/2\relax)
        -- (\DIFlst@dir,\dimexpr\DIFlst@topo-\DIFmolduraespessura/2\relax)
        -- (\DIFlst@dir,\dimexpr\DIFlst@base+\DIFmolduraespessura/2\relax)
        -- cycle;}}%
  \fi
  \ifnum\DIFlst@moldura=1
    \rlap{\tikz[overlay,baseline=0pt]{%
      % Na listagem sem par, a moldura do float novo ou apagado: da margem
      % esquerda do texto à direita, com os números fora, na margem da
      % página. Na comparada, a caixa da linha, da beira esquerda do fundo
      % à direita, com a borda de fora do traço rente à beira da linha em
      % cima e embaixo e à do fundo dos lados, por dentro da borda dos
      % lados, quando o estilo a desenha (\DIFlst@bordalado). Os
      % lados ficam o \DIFlst@lados longe do código: a folga do fundo das
      % listagens do texto na comparada, e ela mais a borda na sem par.
      \def\DIFlst@dir{\dimexpr\wd\DIFlst@caixa+\DIFlst@lados-\DIFmolduraespessura/2\relax}%
      % A caixa fechada em cima começa embaixo à esquerda, para os traços
      % se juntarem no canto de cima, e a fechada também embaixo fecha
      % com cycle: o caminho que acaba onde começou deixa ali um entalhe
      % de meio traço.
      \ifnum\DIFlst@acima=0
        \draw[DIFlstremocao,draw=\DIFlst@caixacor] (\DIFlst@esq,\DIFlst@base)
          -- (\DIFlst@esq,\DIFlst@topo) -- (\DIFlst@dir,\DIFlst@topo)
          -- (\DIFlst@dir,\DIFlst@base) \ifnum\DIFlst@abaixo=0 -- cycle\fi;
      \else
        \draw[DIFlstremocao,draw=\DIFlst@caixacor] (\DIFlst@esq,\DIFlst@topo) -- (\DIFlst@esq,\DIFlst@base)
          \ifnum\DIFlst@abaixo=0 -- \fi (\DIFlst@dir,\DIFlst@base)
          -- (\DIFlst@dir,\DIFlst@topo);
      \fi
      % A aba da listagem sem par, no canto de fora da primeira caixa; a
      % que continua na outra página abre sem ela. Na coluna da esquerda
      % de um par lado a lado, o canto da direita fica no vão entre as
      % colunas, e a aba cobriria os números e o código da outra: ela vai
      % à margem esquerda, antes dos números, ligada à moldura por um
      % traço cheio da cor dela, na altura da linha de cima (escolhas do
      % autor de 2026-11-18).
      \ifDIFlst@abapendente
        \ifnum\ifcsname c@colunadecodigo\endcsname\value{colunadecodigo}\else\z@\fi=\@ne
          \DIFmolduraabaesquerdatrue
          \DIFmolduraaba{(\dimexpr-\DIFlst@folga-\DIFlst@numsep-\DIFlst@col-\DIFlst@sinallarg-\DIFlst@numsep\relax,\dimexpr\DIFlst@topo+\DIFmolduraespessura/2\relax)}%
            {\DIFlst@caixacor}{\DIFlst@rotulo}%
          \DIFmolduraabaesquerdafalse
          \draw[overlay,line width=\DIFmolduraespessura,draw=\DIFlst@caixacor]
            (\dimexpr-\DIFlst@folga-\DIFlst@numsep-\DIFlst@col-\DIFlst@sinallarg-\DIFlst@numsep\relax,\DIFlst@topo)
            -- (\DIFlst@esq,\DIFlst@topo);
        \else
          \DIFmolduraaba{(\dimexpr\DIFlst@dir+\DIFmolduraespessura/2\relax,\dimexpr\DIFlst@topo+\DIFmolduraespessura/2\relax)}%
            {\DIFlst@caixacor}{\DIFlst@rotulo}%
        \fi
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
  \DIFlst@opcoesdocodigo
  \ifDIFlst@unica
    % A listagem sem par: acima da primeira linha, a folga do fundo do
    % minted (\setminted do texto/latex/src_code.sty) mais a borda do
    % alto, para a listagem nova tomar a mesma altura que sem o
    % latexdiff; a aba flutua na margem.
    \global\DIFlst@abapendentetrue
    \par\nobreak\nointerlineskip
    \vskip\DIFlst@folgav\nobreak
  \else
    % A comparada, sem cabeçalho: a cor, o sinal e a coluna que tem o
    % número já dizem o lado de cada linha, como nas ferramentas de
    % comparação (escolha do autor em 2026-11-17). Acima da primeira
    % linha, a folga do fundo do Verbatim, como a do minted.
    % O fundo com folga é um quadro preenchido, com a borda na linha
    % dele, e o fancyvrb 4.6 (\FV@RightListFrame@Single) pinta a folga da
    % direita de cada linha depois do código, por cima do realce e da
    % caixa que o \DIFlst@destaque leva até a beira do fundo. Aqui as
    % duas folgas se pintam antes do código, no lado esquerdo do quadro,
    % e a da direita só guarda o lugar. A da direita vai na própria
    % caixa da linha, com o avanço desfeito em seguida: o \vrule sem
    % altura toma a da linha inteira, também a das continuações da linha
    % que quebra, como o do fancyvrb. Sem a cor do quadro, o lado
    % esquerdo não pinta nada, como o do fancyvrb; o direito não precisa
    % da guarda, porque não pinta. O \FV@FrameSep e o \FV@FrameRule acabam
    % em \relax, e por isso entram por \advance, e não num \dimexpr.
    \let\DIFlst@esquerda\FV@LeftListFrame@Single
    \def\FV@LeftListFrame@Single{%
      \DIFlst@esquerda
      \ifx\FancyVerbFillColor\relax\else
        \dimen@=\linewidth
        \advance\dimen@-\FV@FrameSep \advance\dimen@-\FV@FrameSep
        \advance\dimen@-\FV@FrameRule \advance\dimen@-\FV@FrameRule
        \kern\dimen@{\FancyVerbFillColor\vrule\@width\FV@FrameSep}%
        \advance\dimen@\FV@FrameSep \kern-\dimen@
      \fi}%
    \def\FV@RightListFrame@Single{%
      \kern\FV@FrameSep
      {\FancyVerbRuleColor{\vrule\@width\FV@FrameRule}}}%
    \par\nobreak\nointerlineskip
  \fi
  \parskip=\z@
  % A quebra também dentro do \DIFPY (o PREFIXO), como o minted faz com o
  % \PYG: sem isso, o ponto e o parêntese de um token não quebram, e a
  % linha passa da moldura ou do fundo. O gancho é trocado no grupo, e
  % não somado ao global do fvextra.
  \def\FV@PygmentsHook{\FV@VerbatimPygments\DIFPY\DIFPY}%
  \let\FancyVerbHighlightLineFirst\DIFlst@destaque
  \let\FancyVerbHighlightLineMiddle\DIFlst@destaque
  \let\FancyVerbHighlightLineLast\DIFlst@destaque
  \let\FancyVerbHighlightLineSingle\DIFlst@destaque
  \renewcommand{\theFancyVerbLine}{\DIFlst@fonte\csname DIFlst@n\arabic{FancyVerbLine}\endcsname}%
  \def\FancyVerbFormatLine##1{%
    \zref@labelbyprops{#1-\arabic{FancyVerbLine}}{abspage}%
    \edef\FancyVerbHighlightColor{%
      \ifnum\DIFlst@sinal{\value{FancyVerbLine}}=45 DIFlstdel%
      \else\ifnum\DIFlst@sinal{\value{FancyVerbLine}}=43 DIFlstadd%
      \else fundodocodigo\fi\fi}%
    ##1}}
% A listagem sem par tem um número só por linha: uma coluna, colada ao
% sinal. Entre o código e a borda de fora da moldura, a folga do fundo
% do minted mais a borda dele: a dos lados à esquerda e à direita, e a
% do alto e do pé em cima e embaixo. Assim o código começa e acaba onde
% o do minted, e a linha longa quebra nos mesmos pontos; a moldura
% tracejada vai da margem esquerda do texto à direita, no lugar da
% borda, e os números ficam fora dela, a um vão da moldura, como na
% comparada. A sem par não tem o fundo do Verbatim, que o fvextra
% pinta linha a linha por cima da moldura da linha de cima; cada linha
% leva a régua invisível que o fundo põe nas linhas do minted, para a
% listagem nova tomar a mesma altura que sem o latexdiff. A régua é o
% próprio \FV@bgcolorstrut do fvextra: a altura do \strut com o
% \vphantom do bgcolorvphantom e, embaixo, a sobra do
% bgcolorboxoverlap, que afasta as linhas, com as guardas dele (o
% \vphantom "none" e a sobra em zero são \relax). Ele só soma a sobra
% com um fundo, e a sem par não tem nenhum: o fundo vale ali só no
% grupo da régua, que não pinta nada.
\newcommand\DIFlst@umacoluna{%
  \DIFlst@folga=\dimexpr\DIFlst@fundosep+\DIFlst@bordalado\relax
  \DIFlst@folgav=\dimexpr\DIFlst@fundosep+\DIFlst@bordaaltoepe\relax
  \DIFlst@lados=\DIFlst@folga
  \DIFlst@numsep=\dimexpr\DIFlst@vao+\DIFlst@folga\relax
  \def\DIFlst@strut{{\def\FancyVerbBackgroundColor{fundodocodigo}\FV@bgcolorstrut}}%
  \renewcommand\DIFlst@colunas[3]{%
    \makebox[\DIFlst@col][r]{\color{numerodalinha}##1##2}%
    \makebox[\DIFlst@sinallarg][l]{\DIFlst@mostrasinal{##3}}}}
% A listagem apagada: a aba "listagem apagada", como a da figura
% apagada.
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
# O sinal da linha que só mudou de recuo, pelo sentido da mudança: a
# direção não fica só na cor da faixa (WCAG 2.2, 1.4.1).
RECUO = {"-": r"\DIFlstrecuomenos", "+": r"\DIFlstrecuomais"}
FIM_DO_PREAMBULO = "%DIF FIM DAS LISTAGENS\n"
# A quebra da linha longa do \setminted do texto/latex/src_code.sty, para a
# listagem nova quebrar nos mesmos pontos que o minted do texto.
QUEBRA = ("breaklines,breakbefore=.,breakafter={(,>},"
          "breakbeforesymbolpre={},breakaftersymbolpre={}")


def figura():
    """O bin/figura-no-latexdiff.py, de que este filtro usa a busca do
    .venv e a MOLDURA."""
    return sd.script("figura-no-latexdiff")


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


def minted_sem_setminted():
    """True quando o minted.sty que o kpsewhich acha não guarda o
    \\setminted em \\minted@fvoptlist@... (o minted 3 guarda), de onde a
    listagem lê o tamanho da fonte e a altura das linhas; False com ele,
    e também sem o kpsewhich ou sem o minted.sty, que não dizem nada."""
    kpsewhich = shutil.which("kpsewhich")
    if kpsewhich is None:
        return False
    caminho = subprocess.run([kpsewhich, "minted.sty"], capture_output=True,
                             text=True).stdout.strip()
    if not caminho:
        return False
    texto = Path(caminho).read_text(encoding="utf-8", errors="replace")
    return "minted@fvoptlist@" not in texto


def carregar_pygments():
    """(get_lexer_by_name, formatador) do Pygments, ou None sem ele. O
    Pygments é o do minted, o que pinta as outras listagens do PDF; o
    .venv entra no caminho, como no PYTHONPATH do latexmkrc, pelo estilo do
    pygments-styles. Sem o latexminted, vale o Pygments que se importar,
    com um aviso no stderr; com um minted.sty que não guarda o \\setminted
    onde a listagem o lê, sai outro."""
    wheel = wheel_do_minted()
    if wheel is None:
        print("listagem-no-latexdiff.py: sem o Pygments do latexminted; as "
              "cores podem não ser as do minted", file=sys.stderr)
    if minted_sem_setminted():
        print("listagem-no-latexdiff.py: o minted.sty não guarda o \\setminted "
              "onde a listagem o lê (minted 3); as listagens saem no tamanho "
              "do texto", file=sys.stderr)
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
    """Os trechos (início, fim) de cada linha velha e de cada nova, como
    duas listas: nas novas, as palavras que não estavam nas velhas, sem o
    recuo; nas duas, a quebra de linha que só um lado tem, a nova ou a
    apagada, que vai do fim da linha (o fim len(linha) + 1) ao fim do
    recuo da seguinte, como na comparação do Cursor. O bloco só
    acrescentado realça as linhas inteiras, sem as quebras, e o só
    apagado não realça nada."""
    if not velhas or not novas:
        return [[] for _ in velhas], [[(recuo(l), len(l))] for l in novas]
    antes = list(PALAVRAS.finditer("\n".join(velhas)))
    depois = list(PALAVRAS.finditer("\n".join(novas)))
    # A quebra casa com a quebra, com qualquer recuo depois.
    sm = difflib.SequenceMatcher(None, [m[0].rstrip(" \t") for m in antes],
                                 [m[0].rstrip(" \t") for m in depois], autojunk=False)
    velhos, novos = [], []
    for tag, a, b, c, d in sm.get_opcodes():
        if tag != "equal":
            velhos += [m.span() for m in antes[a:b] if m[0][0] == "\n"]
            if c < d:
                novos.append((depois[c].start(), depois[d - 1].end()))
    return por_linha(velhas, velhos), por_linha(novas, novos)


def por_linha(linhas, trechos):
    """Os trechos do texto das linhas juntas por quebras, partidos por
    linha; o que passa do fim da linha passa pela quebra dela (o fim
    len(linha) + 1), e o que vem da quebra da linha de cima começa nela
    (o início -1), também o que termina no começo da linha, a quebra sem
    recuo depois, no (-1, 0)."""
    partidos, deslocamento = [], 0
    for linha in linhas:
        fim = deslocamento + len(linha)
        partidos.append([(max(a - deslocamento, -1), min(b, fim + 1) - deslocamento)
                         for a, b in trechos if a <= fim and b >= deslocamento])
        deslocamento = fim + 1
    return partidos


def mudadas(v, n, opcodes):
    """Quantas palavras das linhas v e n os opcodes deixam fora do
    casamento, na comparação das palavras de cada bloco mudado, a do
    realces(), com a quebra como palavra; o bloco só acrescentado ou só
    apagado conta todas as dele."""
    total = 0
    for tag, a, b, c, d in opcodes:
        if tag != "equal":
            x, y = ([m[0].rstrip(" \t") for m in PALAVRAS.finditer("\n".join(lado))]
                    for lado in (v[a:b], n[c:d]))
            casadas = difflib.SequenceMatcher(None, x, y, autojunk=False).get_matching_blocks()
            total += len(x) + len(y) - 2 * sum(bloco.size for bloco in casadas)
    return total


def alinhar(v, n):
    """Os opcodes do difflib das linhas v contra as n, em que a linha em
    que o \\w não casa nada (o "});", o "}", a vazia) não ancora o
    primeiro alinhamento: ela podia casar com a primeira igual do outro
    lado, e a chamada que se partiu, sair em dois blocos, um trocado e um
    só acrescentado. No bloco mudado, o começo e o fim iguais dos dois
    lados saem como linhas comuns, e o miolo fica com a ordem, a de
    sempre ou a de trás para a frente, que deixa menos palavras mudadas;
    nos testes, o "});" velho casa assim com o da chamada que não se
    partiu, como na comparação do Cursor (escolha do autor de
    2026-11-22)."""
    sm = difflib.SequenceMatcher(lambda linha: not re.search(r"\w", linha), v, n,
                                 autojunk=False)
    opcodes = []
    for tag, a, b, c, d in sm.get_opcodes():
        if tag == "equal":
            opcodes.append((tag, a, b, c, d))
            continue
        comeco = 0
        while a + comeco < b and c + comeco < d and v[a + comeco] == n[c + comeco]:
            comeco += 1
        fim = 0
        while (a + comeco < b - fim and c + comeco < d - fim
               and v[b - fim - 1] == n[d - fim - 1]):
            fim += 1
        if comeco:
            opcodes.append(("equal", a, a + comeco, c, c + comeco))
        # O miolo se alinha com todas as linhas, para a linha vazia entre
        # dois trechos trocados casar, como sem a regra. O difflib casa a
        # primeira linha igual, e o "});" velho casaria com o da chamada
        # de cima mesmo quando a partida é a de baixo; nas listas
        # invertidas, a primeira igual é a última, com o erro do outro
        # lado. Das duas ordens, fica a que deixa menos palavras mudadas
        # na comparação das palavras, e, no empate, a de trás para a
        # frente: o trecho i:j das listas invertidas é o b0-j:b0-i.
        a0, b0, c0, d0 = a + comeco, b - fim, c + comeco, d - fim
        direto = [(t, a0 + i, a0 + j, c0 + k, c0 + m) for t, i, j, k, m in
                  difflib.SequenceMatcher(None, v[a0:b0], n[c0:d0],
                                          autojunk=False).get_opcodes()]
        inverso = [(t, b0 - j, b0 - i, d0 - m, d0 - k) for t, i, j, k, m in reversed(
            difflib.SequenceMatcher(None, v[a0:b0][::-1], n[c0:d0][::-1],
                                    autojunk=False).get_opcodes())]
        opcodes += min(inverso, direto, key=lambda ops: mudadas(v, n, ops))
        if fim:
            opcodes.append(("equal", b - fim, b, d - fim, d))
    return opcodes


def comparar(velhas, novas):
    """As linhas da listagem única: (antes, depois, sinal, índice velho,
    índice novo, trechos realçados, recuo), com antes e depois numerados
    de 1 ou vazios, e o recuo "-", "+" ou "" na linha comum."""
    linhas = []
    for tag, a, b, c, d in alinhar([l.lstrip() for l in velhas],
                                   [l.lstrip() for l in novas]):
        if tag == "equal":
            for i, j in zip(range(a, b), range(c, d)):
                delta = recuo(novas[j]) - recuo(velhas[i])
                sentido = "" if not delta else "+" if delta > 0 else "-"
                linhas.append((str(i + 1), str(j + 1), " ", None, j, [], sentido))
            continue
        velhos, novos = realces(velhas[a:b], novas[c:d])
        linhas.extend((str(i + 1), "", "-", i, None, trechos, "")
                      for i, trechos in zip(range(a, b), velhos))
        linhas.extend(("", str(j + 1), "+", None, j, trechos, "")
                      for j, trechos in zip(range(c, d), novos))
    return linhas


def pintar(formatador, tokens, trechos, apagada=False):
    """A linha em LaTeX, com as cores da sintaxe e os trechos realçados,
    no verde forte, ou no vermelho forte na linha apagada; o trecho que
    passa do fim da linha leva a quebra, que pinta até a beira direita, e
    o que vem da quebra da linha de cima pinta desde a beira esquerda,
    com o recuo sem cor e a caixa da cor depois dele, que o fvextra não
    conta no recuo da continuação da linha longa."""
    sufixo = "menos" if apagada else ""

    def latex(parte):
        saida = StringIO()
        formatador.format(((tipo, "".join(c for c, _ in grupo))
                           for tipo, grupo in itertools.groupby(parte, key=lambda t: t[1])),
                          saida)
        return saida.getvalue()

    pedacos, anterior = [], 0
    if any(inicio < 0 for inicio, _ in trechos):
        anterior = len(list(itertools.takewhile(lambda t: t[0] in " \t", tokens)))
        brancos = latex(tokens[:anterior])
        pedacos = [brancos, f"\\DIFlstdaquebra{sufixo}{{{brancos}}}"]
        trechos = [(anterior if inicio < 0 else inicio, fim) for inicio, fim in trechos]
    for inicio, fim in trechos:
        if inicio < min(fim, len(tokens)):
            pedacos += [latex(tokens[anterior:inicio]), f"\\DIFlstrealce{sufixo}{{"
                        + latex(tokens[inicio:fim]) + "}"]
            anterior = min(fim, len(tokens))
    pedacos.append(latex(tokens[anterior:]))
    if any(fim > len(tokens) for _, fim in trechos):
        pedacos.append(f"\\DIFlstquebra{sufixo}{{}}")
    return "".join(pedacos)


def velho_de(bloco):
    """As linhas da listagem apagada, sem o %DIFDELCMD < de cada uma e sem
    a linha vazia de verdade que o latexdiff põe depois da vazia (o
    LINHA_VELHA). A linha só de espaços sai vazia, como a da nova, de que
    o latexdiff tira os espaços."""
    linhas = (re.match(r"%DIFDELCMD <(?: (.*))?$", l)[1] or ""
              for l in bloco.splitlines() if l)
    return [l if l.strip() else "" for l in linhas]


def colapsadas(linhas):
    """As linhas com cada sequência de vazias numa só, como o latexdiff
    1.4.0 as escreve no comentário do código apagado (o LINHA_VELHA)."""
    return [l for i, l in enumerate(linhas) if l or not i or linhas[i - 1]]


COLUNA = re.compile(r"\\colunadecodigo\b")


def coluna_do_par(leitura, k):
    """A ordem, de 0, da coluna do par lado a lado (o ladoalado do
    texto/latex/src_code.sty) em que está a posição k, na versão velha:
    quantos \\colunadecodigo, no código apagado ou no código fora de um
    bloco acrescentado, há entre o começo do float mais de dentro e k,
    menos um; None fora de uma coluna. O título mudado de uma coluna sai
    duas vezes, o velho apagado e o novo acrescentado, e só o velho
    conta."""
    floats = [a for a in leitura.ambientes(sd.FLOAT) if a.inicio < k < a.fim]
    if not floats:
        return None
    a = max(floats, key=lambda a: a.inicio)
    colunas = sum(1 for m in COLUNA.finditer(leitura.tex, a.inicio, k)
                  if leitura.comando(m.start(), apagado=True)
                  and not leitura.literal_em(m.start())
                  and not leitura.dentro(m.start(), m.end(), "add"))
    return colunas - 1 if colunas else None


def da_fonte(velhas, linguagem, velho, leitura, k):
    """As linhas da listagem velha como estão no .tex velho, ou velhas,
    as do comentário (velho_de()), quando não dá para achá-la lá. O
    minted de k está num float com um \\label só, e o .tex velho, em
    velho, tem um float só com ele (rotulo_do_float() e float_na_fonte()
    do bin/saida_do_latexdiff.py), com um minted só (no par lado a lado,
    o minted da mesma coluna, coluna_do_par()), da mesma linguagem,
    cujas linhas, com cada sequência de vazias numa só, são as do
    comentário: o que muda é só a linha vazia que o latexdiff junta à de
    antes. O rótulo que passou a outra listagem fica com o comentário,
    salvo se as linhas das duas baterem assim."""
    if velho is None:
        return velhas
    rotulo = sd.rotulo_do_float(leitura, k)
    achado = rotulo and sd.float_na_fonte(velho, rotulo)
    if not achado:
        return velhas
    minted = [n for n in achado.nos if n.tipo == "literal" and n.nome == "minted"]
    if len(minted) != 1:
        # O par lado a lado: a coluna de k é o minted de mesma ordem no
        # float velho; o casamento das linhas abaixo confere a escolha.
        coluna = coluna_do_par(leitura, k)
        if coluna is None or coluna >= len(minted):
            return velhas
        minted = [minted[coluna]]
    m = MINTED.fullmatch(achado.tex, minted[0].inicio, minted[0].fim)
    if not m or m["lin"] != linguagem:
        return velhas
    linhas = [l if l.strip() else "" for l in m["corpo"].splitlines()]
    return linhas if colapsadas(linhas) == colapsadas(velhas) else velhas


def listagem(nome, m, lexer, formatador, velhas):
    """O LaTeX da listagem única que substitui o par m, com as linhas
    velhas do par."""
    novas = m["novo"].splitlines()
    tok_velho = sintaxe(lexer, "\n".join(velhas), len(velhas))
    tok_novo = sintaxe(lexer, "\n".join(novas), len(novas))
    return verbatim(nome, comparar(velhas, novas), tok_velho, tok_novo,
                    formatador, alvo=m["alvo"])


def apagada(nome, m, lexer, formatador, velhas):
    """O LaTeX da listagem apagada m, com as linhas velhas, cada linha
    apagada, com o número de antes, e a moldura tracejada das linhas no
    lugar do fundo e da borda do minted."""
    tok_velho = sintaxe(lexer, "\n".join(velhas), len(velhas))
    linhas = [(str(i + 1), "", "-", i, None, [], "") for i in range(len(velhas))]
    return "\n" + verbatim(nome, linhas, tok_velho, [], formatador,
                           inicio="DIFlstapagada", fundo=False)


def nova(nome, m, lexer, formatador, _velhas):
    """O LaTeX da listagem nova m, só o minted, sem o que vem antes dele no
    bloco: cada linha acrescentada, com o número de depois, e a moldura tracejada
    verde das linhas no lugar do fundo e da borda do minted."""
    novas = m["nnovo"].splitlines()
    tok_novo = sintaxe(lexer, "\n".join(novas), len(novas))
    linhas = [("", str(j + 1), "+", None, j, [], "") for j in range(len(novas))]
    return verbatim(nome, linhas, [], tok_novo, formatador,
                    inicio="DIFlstnova", fundo=False)


def sem_opcoes(*opcoes):
    """Se nenhum dos minted tem opções além do [] vazio."""
    return all(op in (None, "[]") for op in opcoes)


def aceitos(fonte):
    """Os casamentos da COMBINADA que são listagem, em ordem e sem se
    sobrepor. O par começa num comando, não tem opções em nenhum dos
    dois minted, e a nova dele acaba onde acaba o literal que a
    leitura abriu nela; a apagada começa num comentário, que é onde o
    latexdiff a põe; a nova começa num comando, num bloco acrescentado, e acaba
    onde acaba o literal que a leitura abriu nela. O par com opções
    deixa a velha à apagada e a nova à nova: o lado com opções fica como
    veio, com o aviso, e o outro sai como listagem sem par.
    O casamento que não vale não consome o texto: a busca segue do
    caractere seguinte, e o minted comentado sem \\end não engole a
    listagem nova depois dele. O que é comando, comentário, literal e
    bloco acrescentado diz a leitura do bin/saida_do_latexdiff.py; o
    bloco sem o \\DIFaddend que o fecha não vale."""
    leitura = sd.ler(fonte, desde=0)

    def fim_do_literal(k):  # onde acaba o literal que começa em k
        literal = leitura.comeca(k, "literal")
        return literal.fim if literal else None

    busca = 0
    while m := COMBINADA.search(fonte, busca):
        i = m.start()
        if m["alin"] is not None:
            vale = leitura.comeca(i, *sd.COMENTARIOS) is not None
        elif m["nlin"] is not None:
            vale = (fim_do_literal(i) == m.end("nfim")
                    and leitura.dentro(i, i, "add"))
        else:
            # A nova do par acaba onde acaba o literal que a leitura
            # abriu nela, como a NOVA.
            vale = (leitura.comando(i) and sem_opcoes(m["op"], m["op2"])
                    and fim_do_literal(m.start("pnovo")) == m.end("fimnovo"))
        if vale:
            yield m
            busca = m.end()
        else:
            busca = i + 1


def verbatim(nome, linhas, tok_velho, tok_novo, formatador, alvo=None,
             inicio="DIFlstinicio", fundo=True):
    """O Verbatim das linhas de comparar(), com o comando inicio antes."""
    partes = ["\\begingroup"]
    if alvo is not None:
        partes.append(f"\\def\\listagemalvo{{{alvo}}}%")
    partes.append(f"\\{inicio}{{{nome}}}%")
    # A coluna dos números, do tamanho do maior deles.
    algarismos = max((len(n) for antes, depois, *_ in linhas for n in (antes, depois)),
                     default=1)
    partes.append(f"\\csname DIFlst@medir\\endcsname{{{'0' * algarismos}}}%")
    codigo = []
    for k, (antes, depois, sinal, i, j, trechos, sentido) in enumerate(linhas, 1):
        marca = sinal.strip() or RECUO.get(sentido, "")
        partes.append(f"\\csname DIFlst@linha\\endcsname{{{k}}}{{{antes}}}{{{depois}}}"
                      f"{{{marca}}}{{{ord(sinal)}}}{{{sentido}}}%")
        tokens = tok_velho[i] if i is not None else tok_novo[j]
        codigo.append(pintar(formatador, tokens, trechos, sinal == "-") or r"\relax{}")
    # Na comparada, o fundo e a borda do minted, que o fvextra desenha
    # como um quadro preenchido, com a folga dele; o quadro vem depois do
    # bgcolorpadding, como no \setminted. Na sem par, nenhum: o fvextra
    # pintaria o fundo de cada linha por cima da moldura tracejada da
    # linha de cima, e os fundos e a moldura são os do \DIFlst@destaque.
    caixa = ("bgcolor=fundodocodigo,"
             "bgcolorpadding=\\csname DIFlst@fundosep\\endcsname,"
             "frame=single,framerule=\\csname DIFlst@bordalado\\endcsname,"
             "framerulealtoepe=\\csname DIFlst@bordaaltoepe\\endcsname,"
             "rulecolor=bordadocodigo," if fundo
             else "frame=none,")
    partes.append(
        "\\begin{Verbatim}[commandchars=\\\\\\{\\},numbers=left,"
        "xleftmargin=\\csname DIFlst@folga\\endcsname,"
        "xrightmargin=\\csname DIFlst@folga\\endcsname,"
        "numbersep=\\csname DIFlst@numsep\\endcsname,"
        f"{caixa}vspace=0pt,listparameters=\\csname DIFlst@lista\\endcsname,"
        f"{QUEBRA},highlightlines={{1-{len(linhas)}}}]")
    partes += codigo
    partes.append("\\end{Verbatim}")
    # A moldura desce a folga do pé abaixo da última linha
    # (\DIFlst@umacoluna): num \kern, que o \removelastskip do \fonte da
    # classe não tira, como tiraria um \vskip.
    if not fundo:
        partes.append("\\kern\\csname DIFlst@folgav\\endcsname")
    partes += ["\\endgroup%", ""]
    return "\n".join(partes)


def listagens(tex, pygments, velho=None):
    """O .tex com cada par de listagens trocado pela listagem única, cada
    listagem apagada sem par tirada do comentário e cada listagem nova sem
    par marcada, e o preâmbulo delas, se houver alguma troca; velho é o
    diretório do .tex velho, de onde vêm as linhas velhas (da_fonte())."""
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
        velhas = []
        if m["alin"] is not None:
            opcoes, linguagem, monta = (m["aop"],), m["alin"], apagada
            velhas = da_fonte(velho_de(m["avelho"]), linguagem, velho, leitura,
                              m.start())
            linhas = velhas
        elif m["nlin"] is not None:
            opcoes, linguagem, monta = (m["nop"],), m["nlin"], nova
            linhas = m["nnovo"].splitlines()
        else:
            opcoes, linguagem, monta = (m["op"], m["op2"]), m["lin"], listagem
            velhas = da_fonte(velho_de(m["velho"]), linguagem, velho, leitura,
                              m.start())
            linhas = m["novo"].splitlines()
        if not sem_opcoes(*opcoes):
            return recusa(m, "minted com opções", linhas)
        if monta is not listagem and not linhas:
            return m[0]  # o minted sem par e sem linha nenhuma
        try:
            lexer = get_lexer_by_name(linguagem, stripnl=False, ensurenl=False)
        except ClassNotFound:
            return recusa(m, f"linguagem {linguagem} sem lexer no Pygments", linhas)
        return monta(f"DIFlst{next(contador)}", m, lexer, formatador, velhas)

    k = inicio.start()
    fonte = tex[k:]
    leitura = sd.ler(fonte, desde=0) if velho else None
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
    args = sys.argv[1:]
    velho = args.pop(0).removeprefix("--velho=") if args and args[0].startswith(
        "--velho=") else None
    if args:
        sys.exit("uso: listagem-no-latexdiff.py [--velho=DIR] <latexdiff.tex >saida.tex")
    tex = sys.stdin.buffer.read().decode("utf-8", "surrogateescape")
    try:
        # Sem listagem a trocar (aceitos()), como no .tex em que só há
        # minted que não mudou: o Pygments não carrega, e o aviso não sai.
        inicio = DOCUMENTO.search(tex)
        a_trocar = inicio and next(aceitos(tex[inicio.start():]), None)
        saida = listagens(tex, carregar_pygments(), velho) if a_trocar else tex
    except Exception as erro:  # o filtro com defeito não derruba o latexdiff
        print("listagem-no-latexdiff.py: %r; as listagens saem como o "
              "latexdiff as deixou" % erro,
              file=sys.stderr)
        saida = tex
    sys.stdout.buffer.write(saida.encode("utf-8", "surrogateescape"))


if __name__ == "__main__":
    main()
