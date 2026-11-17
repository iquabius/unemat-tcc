#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""figura-no-latexdiff.py — mostra no PDF do latexdiff a figura TikZ que mudou.

    latexdiff ... | bin/figura-no-latexdiff.py [--motor=pdflatex|lualatex] \\
        PICTUREENV DIR... >latexdiff.tex

O latexdiff deixa o tikzpicture fora da marcação (o PICTUREENV do
bin/latexdiff-tcc.sh): marcando dentro do nó, parava o pdflatex ("A node
must have a (possibly empty) label text", pesquisa de 2026-10-24). A figura
que muda sai entre \\DIFdelbegin e \\DIFdelend, a velha em comentários
%DIFDELCMD <, e entre \\DIFaddbegin e \\DIFaddend, a nova inteira; no
float, as marcas terminam em FL. Sem este filtro, o PDF mostra só a nova,
igual a uma figura que não mudou.

O filtro tira a velha do comentário e mostra as duas, uma depois da outra,
cada uma inteira: a velha na moldura vermelha, "antes", e a nova na
verde, "depois". É a MOLDURA do float apagado e do novo, que a tabela e
a listagem sem par repetem: a linha tracejada das linhas apagadas da
listagem, na largura da linha, ou na do desenho mais a folga, se essa
for maior (escolhas do autor em 2026-11-16), com o rótulo numa aba da
cor da borda, na margem direita, fundida à linha da direita no canto de
cima. A aba flutua sempre por cima (overlay); na figura nova, a
moldura também, na altura, que a figura toma igual à de sem o
latexdiff, mas não na largura; na velha (a apagada e a de antes), a
moldura fica dentro da caixa (pedidos do autor de 2026-11-16). A
comparação palavra a palavra
entre as duas pinta as palavras
apagadas na velha (\\DIFdelfig, vermelho escuro) e as acrescentadas na nova
(\\DIFaddfig, azul), só na cor: o \\sout e o \\uwave do ulem não se testaram
dentro dos nós. O vermelho é mais escuro que o do \\DIFdel do pdflatex, que
se perderia nos fundos claros de cor, como os cantos da grade do núcleo.
No nó de texto claro, como o branco sobre o índigo vivo do núcleo, a cor
escura se perderia no fundo, e a palavra sai num tom claro da
mesma cor, azul-claro ou rosa-claro (o \\DIFfigcor do PREAMBULO, escolhas
do autor em 2026-10-31). No LuaLaTeX, em que o \\DIFadd sai no fundo verde,
a palavra e o tom claro da figura nova saem em verde. A figura
inteira acrescentada ganha a moldura da nova, "figura nova"; a apagada sai
do comentário, na moldura vermelha, "figura apagada", onde estava. A figura
em que só mudou comentário ou espaço que não se imprime fica como o
latexdiff a deixou; a linha em branco, que é um \\par, conta (codigo()).

O par é a figura velha de um bloco apagado e a nova do bloco acrescentado
que vem logo depois dele. As duas com o mesmo \\label dentro (fora de
comentário) formam par, em qualquer ordem, e duas com \\label diferentes
nunca formam; as outras se alinham na ordem dos dois lados, pela maior
soma da semelhança (semelhanca()), e a figura sem par fica nova ou
apagada. Duas figuras sem \\label em comum e com menos de PISO na razão
das palavras são figuras diferentes e não formam par, como a cadeia de
pares que a grade do núcleo substituiu em 2026-10-31: pareadas, a nova
saía com quase todas as palavras pintadas. Duas figuras sem \\label que
trocam de lugar entre si não se cruzam: uma forma par, e a outra sai
apagada e nova. A figura dentro de um comentário, de um código em linha
(\\verb, \\Verb, \\lstinline, \\mintinline) ou de um ambiente literal (os do
ambientes_literais() do bin/marcar-quebras.py menos o tikzpicture: o
minted, o verbatim, o lstlisting) é texto e fica como está.

Antes de soltar, o filtro compila o .tex inteiro, como sai, com os DIR no
TEXINPUTS (compilador()), no motor em que o PDF do latexdiff compila, que
o --motor diz (o pdflatex, se ele falta): conferido no outro motor, o
.tex que só um deles compila passaria. Por isso ele é o último do pipe do
bin/latexdiff-tcc.sh que compila; depois dele vem só o
bin/movida-no-latexdiff.py, que não compila. A velha volta com o
preâmbulo da versão nova, e o que mudou nele (um estilo, um comando,
uma cor que saiu, a aridade de um comando) pode deixá-la sem compilar;
a palavra pintada num argumento que não é texto também, e a figura no
contexto dela (no argumento de um \\textbf, depois de um \\newlength
que saiu dela). Se o .tex com as figuras não compila e o .tex sem elas
compila, o filtro compila cada versão de cada figura num documento só
com ela (a velha pintada, a velha sem pintura, a nova pintada, a velha
sem par): a velha que não compila fica no comentário, e a nova sai
como "figura alterada"; a nova pintada que não compila sai sem
pintura; cada recusa vira uma linha no stderr.
Depois, o .tex inteiro com o que passou; se ainda falha, o .tex sai como
sem o filtro. O .tex que não compila nem sem as figuras, como o texto não
aprovado no meio de uma edição, sai com elas, porque o erro é de outro lugar; sem
o motor, nada se confere, e o .tex sai sem as figuras. A compilação do
latexdiff do TCC no pdflatex leva uns 4,3 s (2026-10-29), uma vez a
cada .tex com figura mudada; quando ela falha, mais uma do .tex sem as
figuras, uma de uns 2,4 s por versão e outra do .tex inteiro.

Só se pinta palavra do texto de um nó: dentro de um grupo {...} que não
está em [...] nem (...) e que não vem depois de = nem de "in" (as opções,
as coordenadas e a lista do \\foreach); no nível do TikZ (também no corpo
do \\foreach), o primeiro grupo depois de um node ou de uma matrix no
mesmo comando (o texto do nó e o corpo da matriz, e não o grupo de um
caminho nem o tipo de um \\pic), e, dentro dele, o grupo sem comando ou
argumento de um comando de texto do LaTeX (TEXTO) ou de um comando
definido no próprio documento, como o \\tecnologia do texto/latex/tcc.tex. O
argumento de outro comando (o contador do \\roman, a chave do \\cite) não
se pinta, nem o ponto e vírgula, a medida (2.9cm), a palavra colada num
comando (\\enspace·, o \\'a) ou num # e o argumento sem letra nenhuma (o
ângulo do \\rotatebox{30}). A moldura e a aba vêm do estilo DIFaddfigura
ou DIFdelfigura, posto nas opções do tikzpicture e definido no preâmbulo,
com o \\RequirePackage{tikz}, só quando o .tex tem figura marcada.

O custo: o filtro lê o rastro do latexdiff 1.4.0 (os comentários
%DIFDELCMD < e as marcas de bloco). Se o rastro mudar, a figura deixa de
casar e sai como sem o filtro, a velha comentada e a nova sem moldura,
sem erro. A velha volta sem o que a envolvia fora do tikzpicture (um
\\resizebox, por exemplo), num parágrafo centrado, que parte o parágrafo
da figura que estava no meio do texto. No float, as duas figuras somam a
altura das duas, e a figura de mais de meia página sai sozinha numa
página, ou com "Float too large". A palavra pintada num argumento de
comando do documento que não é texto, mas não para o pdflatex (a chave de
um \\cite dentro de um comando próprio, o argumento de um \\detokenize),
sai errada no PDF. O \\label da legenda, fora do tikzpicture, não
identifica a figura no pareamento. A figura sem \\label em comum
que troca quase todo o texto fica sem par, apagada e nova: a de uma só
palavra que muda, a de uma que passa a nove, a que ganha texto onde não
havia nenhum, a que passa o texto para o argumento de um comando que não
é de texto (o \\textcolor). A cor da palavra pintada segue a do texto, e
não a do fundo: o texto escuro num fundo escuro sai em azul ou
vermelho escuro, pior que no vermelho do \\DIFdel do pdflatex (no
índigo do núcleo, cerca da metade do contraste), e o claro
num fundo claro, no tom claro, e os dois se leem mal como já se liam
sem o latexdiff. O \\DIFfigcor não lê a cor de texto que o
pacote color definiu antes de o xcolor carregar ("Undefined color
model"), e a figura que a usa sai sem pintura.
"""
import dataclasses
import difflib
import importlib.util
import os
import re
import subprocess
import sys
import tempfile
from collections import namedtuple
from pathlib import Path

# Um bloco apagado, com o acrescentado que vem logo depois, ou um bloco
# acrescentado sozinho. O grupo de FL sempre participa, vazio fora do
# float, para a referência a ele casar.
BLOCO = re.compile(
    r"\\DIFdelbegin(?P<fl>(?:FL)?)(?![A-Za-z])(?P<del>.*?)"
    r"\\DIFdelend(?P=fl)(?![A-Za-z])"
    r"(?:\s*\\DIFaddbegin(?P=fl)(?![A-Za-z])(?P<add>.*?)"
    r"\\DIFaddend(?P=fl)(?![A-Za-z]))?"
    r"|\\DIFaddbegin(?P<fla>(?:FL)?)(?![A-Za-z])(?P<so>.*?)"
    r"\\DIFaddend(?P=fla)(?![A-Za-z])",
    re.S)
# O código de uma linha, até o primeiro % que não seja \%.
CODIGO = r"(?:[^\n%\\]|\\[^\n])*"
# A linha de comentário do latexdiff, com o que vem antes dela na mesma
# linha (o espaço depois do \DIFdelbegin, outro trecho apagado).
COMENTADA = re.compile(
    r"(?m)^(?P<prefixo>[^%\n]*%DIFDELCMD < )(?P<resto>[^\n]*)$")
# A figura velha em comentários, que separar() deixa com o \begin no começo
# de uma linha de comentário e o \end no fim, fora de um comentário da
# própria figura. A linha em branco de dentro da figura sai do latexdiff
# 1.4.0 como "%DIFDELCMD < " seguida de uma linha vazia, sem o prefixo.
VELHA = re.compile(
    r"(?:\A|(?<=\n))(?P<codigo>[^%\n]*)%DIFDELCMD < [ \t]*"
    r"\\begin\{tikzpicture\}"
    r"(?P<corpo>(?:[^\n]*\n+%DIFDELCMD <(?: |(?=\n)))*?" + CODIGO + r"?)"
    r"\\end\{tikzpicture\}[ \t]*(?:\n|\Z)")
# A figura nova, com o \end fora de comentário.
NOVA = re.compile(
    r"\\begin\{tikzpicture\}(?:%[^\n]*|\\.|[^%\\])*?\\end\{tikzpicture\}", re.S)
# O \begin{document} no começo da linha, como o procura o awk das siglas
# do bin/latexdiff-tcc.sh, e não num comentário do preâmbulo.
DOCUMENTO = re.compile(r"(?m)^\\begin\{document\}")
# Segundos de cada compilação de teste: a do latexdiff do TCC leva uns
# 4,3 s no pdflatex, e o limite só segura o motor que trava, sem prender o
# latexdiff ao vivo.
LIMITE = 60
# O \label, que identifica a figura no pareamento.
ROTULO = re.compile(r"\\label\{([^}]*)\}")
# Os caminhos do \graphicspath, que só resolvem no diretório certo.
CAMINHOS = re.compile(r"\\graphicspath\{((?:\{[^}]*\})*)\}")
# A definição de \difancora que o bin/anotar-latexdiff.py montar põe no
# latexdiff entre marcos depois deste filtro: a compilação de teste precisa
# dela antes.
DIFANCORA = "\\providecommand{\\difancora}[1]{}\n"
# O começo do código em linha: o \verb inteiro, com o delimitador que ele
# escolhe, e o \lstinline, o \Verb do fancyvrb e o \mintinline até a chave
# que abre o código ou até o fim do código entre o delimitador que
# escolhem. Podem vir espaços, com uma quebra de linha no meio, depois do
# nome do comando, que o TeX pula, depois das opções e da linguagem e
# antes do código. As opções podem ter chaves em qualquer profundidade,
# com o ] dentro delas, e quebras de linha (depois_das_opcoes()). O
# delimitador não é espaço nem a barra invertida, que no .tex do
# latexdiff começa uma marca (o \mintinline{js}\DIFadd{|x|} do código
# acrescentado), só não pode ser letra colado ao nome do comando, de que
# ela faria parte, e não é [ no \lstinline e no \Verb, em que o [ abre as
# opções. O código do \verb, do \lstinline e do \Verb acaba na mesma
# linha, e o do \mintinline pode passar dela, como o pdflatex aceita
# (conferido em 2026-11-15).
ESPACO = r"[ \t]*(?:\n[ \t]*)?"
ESPACOS = re.compile(ESPACO)
NOME_VERB = re.compile(
    r"\\(?:(?P<verb>verb)|(?P<estrela>Verb)|lstinline|(?P<mint>mintinline))(?![a-zA-Z])")
CODIGO_VERB = re.compile(r"\*?(?P<d>[^\s*\\])[^\n]*?(?P=d)")
CODIGO_LST = re.compile(r"(?:(?P<chave>\{)|(?P<e>[^\s{\[\\])[^\n]*?(?P=e))")
LINGUAGEM = re.compile(rf"\{{[^}}\n]*\}}{ESPACO}")
CODIGO_MINT = re.compile(r"(?:(?P<mchave>\{)|(?P<f>[^\s{\\])[\s\S]*?(?P=f))")


def depois_das_opcoes(texto, k):
    """Onde acabam as opções [...] que começam em k, contadas as chaves,
    com o ] de dentro delas, em qualquer profundidade; k, sem opções; None,
    sem o ] que as fecha antes de dois fins de linha seguidos. O caractere
    depois de uma barra invertida, como a chave do \\{, não conta."""
    if not texto.startswith("[", k):
        return k
    nivel = 0
    escapado = False
    for j in range(k + 1, len(texto)):
        c = texto[j]
        if escapado:
            escapado = False
            continue
        if c == "\\":
            escapado = True
            continue
        if c == "]" and nivel == 0:
            return j + 1
        if c == "\n" and texto.startswith("\n", j + 1):
            return None
        nivel += (c == "{") - (c == "}")
    return None


def inicio_verb(texto, nome):
    """O casamento do código em linha cujo nome é o casamento nome, até a
    chave que abre o código ou até o fim do código entre o delimitador; ou
    None."""
    k = ESPACOS.match(texto, nome.end()).end()
    if nome["verb"]:
        return CODIGO_VERB.match(texto, k)
    if nome["estrela"] and texto.startswith("*", k):
        k = ESPACOS.match(texto, k + 1).end()
    fim = depois_das_opcoes(texto, k)
    if fim is None:
        return None
    if fim > k:
        k = ESPACOS.match(texto, fim).end()
    if not nome["mint"]:
        return CODIGO_LST.match(texto, k)
    if lingua := LINGUAGEM.match(texto, k):
        return CODIGO_MINT.match(texto, lingua.end())
    return None


@dataclasses.dataclass(frozen=True)
class EmLinha:
    """Um código em linha achado pelo VERB, com o span() e o end() de um
    re.Match, os que os chamadores usam."""
    inicio: int
    fim: int

    def span(self):
        return self.inicio, self.fim

    def end(self):
        return self.fim


class CodigoEmLinha:
    """O código em linha, com o match() e o finditer() de uma regex. O
    código entre chaves acaba na chave que fecha a que o abre, contadas as
    do meio em qualquer profundidade, e não se acha sem ela: no
    \\lstinline e no \\Verb, na mesma linha; no \\mintinline, em qualquer
    linha."""

    def _fim(self, texto, nome):
        if nome is None or (m := inicio_verb(texto, nome)) is None:
            return None
        grupos = m.groupdict()
        if grupos.get("chave") is None and grupos.get("mchave") is None:
            return EmLinha(nome.start(), m.end())
        uma_linha = grupos.get("chave") is not None
        nivel = 1
        for k in range(m.end(), len(texto)):
            c = texto[k]
            if c == "\n" and uma_linha:
                return None
            nivel += (c == "{") - (c == "}")
            if nivel == 0:
                return EmLinha(nome.start(), k + 1)
        return None

    def match(self, texto, pos=0):
        return self._fim(texto, NOME_VERB.match(texto, pos))

    def finditer(self, texto):
        pos = 0
        while nome := NOME_VERB.search(texto, pos):
            if trecho := self._fim(texto, nome):
                yield trecho
                pos = trecho.fim
            else:
                pos = nome.start() + 1


VERB = CodigoEmLinha()
# Onde separar() parte a linha: antes de um \begin com algo antes dele e
# depois de um \end com algo depois.
ANTES_DO_BEGIN = re.compile(r"(?<=\S)(?=\\begin\{tikzpicture\})")
DEPOIS_DO_END = re.compile(r"(?<=\\end\{tikzpicture\})(?=\s*\S)")
# O início da figura, com as opções, que podem vir depois de um comentário
# ou na linha seguinte.
INICIO = re.compile(r"\\begin\{tikzpicture\}([ \t]*(?:%[^\n]*)?\n?[ \t]*\[)?")

TOKEN = re.compile(r"""
    (?P<comentario>%[^\n]*)
  | (?P<cs>\\(?:[A-Za-z@]+|.))
  | (?P<espaco>\s+)
  | (?P<palavra>[^\s\\{}\[\]()%&|$#^_~=;,/*]+)
  | (?P<outro>.)
""", re.X | re.S)
DIMENSAO = re.compile(r"-?\d*\.?\d+(?:pt|cm|mm|em|ex|in|bp|sp|pc|dd|cc|mu)")
LETRA = re.compile(r"[^\W\d_]")
# Os comandos do LaTeX cujos argumentos são texto.
TEXTO = {
    "textbf", "textit", "textsl", "textsc", "textrm", "textsf", "texttt",
    "textup", "textmd", "emph", "underline", "mbox", "enquote",
}
DEFINICAO = {"newcommand", "renewcommand", "providecommand", "def"}
DEFINIDO = re.compile(
    r"\\(?:(?:re)?newcommand|providecommand|DeclareRobustCommand"
    r"|(?:New|Renew|Provide)DocumentCommand)\*?\s*\{?\\([A-Za-z@]+)"
    r"|\\def\s*\\([A-Za-z@]+)")
SEM_CODIGO = ("espaco", "comentario")
# O espaço com uma linha em branco, que é um \par.
PARAGRAFO = re.compile(r"\n[ \t]*\n")
# No grupo de texto, o grupo é texto (True), não é (False) ou é do nível
# do TikZ (TIKZ), como o corpo do \foreach.
TIKZ = None
Grupo = namedtuple("Grupo", "fecha texto dono inicio")

# A razão das palavras abaixo da qual duas figuras sem o mesmo \label não
# formam par (semelhanca()): entre as redesenhadas (0,25) e as diferentes
# (de 0,12 a 0,20; 0,155 entre a cadeia e a grade do núcleo, 2026-10-31).
PISO = 0.22

# A moldura do float novo ou apagado, a mesma da figura, da tabela e da
# listagem sem par (o bin/tabela-no-latexdiff.py e o
# bin/listagem-no-latexdiff.py a põem no próprio preâmbulo): a linha
# tracejada das linhas apagadas da listagem, verde no novo e vermelha no
# apagado, as bordas da listagem (escolhas do autor em 2026-11-16); a
# folga entre o conteúdo e a moldura, o framesep do \setminted do
# texto/latex/src_code.sty; o rótulo numa aba da cor da borda, na
# margem direita (\DIFmolduraaba). A moldura flutua no float novo, que
# toma a mesma altura que sem o latexdiff, e ocupa lugar no apagado,
# fora do float (\ifDIFmolduraflutua); a aba flutua sempre. Os
# preâmbulos dos filtros a repetem: as cores, a folga e o \newif ficam
# na primeira (\providecolor, \providecommand, o \ifx do \csname), e o
# \tikzset se refaz igual.
MOLDURA = r"""%DIF MOLDURA (bin/figura-no-latexdiff.py)
\RequirePackage{tikz}
\providecolor{DIFmolduranova}{rgb}{0.247,0.420,0.290}
\providecolor{DIFmolduraapagada}{rgb}{0.522,0.302,0.302}
\providecommand{\DIFmolduraesp}{2mm}
% A moldura flutua (overlay) no float novo, que toma a mesma altura que
% sem o latexdiff; no apagado, que volta fora do float, ocupa lugar. O
% \newif pelo \csname: na segunda MOLDURA do preâmbulo, o \ifDIF... já
% definido contaria como um \if aberto no ramo saltado.
\expandafter\ifx\csname ifDIFmolduraflutua\endcsname\relax
  \expandafter\newif\csname ifDIFmolduraflutua\endcsname
  \csname DIFmolduraflutuatrue\endcsname
\fi
\tikzset{
  DIFmoldura/.style={line width=.3pt, dash pattern=on 1.2pt off .8pt},
  DIFmolduracamada/.code={\ifDIFmolduraflutua\tikzset{overlay}\fi},
  DIFmolduraaba/.style={anchor=north west, inner xsep=3pt, inner ysep=3pt,
    outer sep=0pt, font=\scriptsize\fontfamily{lmss}\fontseries{sbc}\selectfont,
    align=left},
}
% O rótulo numa aba da cor da borda, com o texto em branco, no
% semi-negrito condensado (sbc) da Latin Modern Sans, e não na sem
% serifa do documento: a Heros do texto/latex/tcc.tex só tem a regular
% e o negrito, e o LaTeX trocaria o sbc pela regular. Uma linha por
% trecho entre espaços (o til prende o "p/~a~p.~N" da movida), na
% margem direita, encostada no canto de fora #1 da
% moldura, o de cima à direita: a esquerda na linha da direita, que ela
% cobre, e o alto no alto da moldura. O canto da moldura fica reto, os
% dois da direita, arredondados, e o encontro de baixo com a linha da
% direita, côncavo, como numa aba de pasta. A aba flutua sempre
% (overlay): fica na margem, fora da caixa, sem tocar a legenda nem
% mudar a altura ou a largura da ilustração. O primeiro nó, invisível,
% mede a aba; o segundo põe o texto por cima do fundo. Depois do
% \DIFmovida, a aba diz o rótulo dele, e não o #3, marca o lugar com
% a âncora e o \label do lado e leva o link ao outro lado, numa caixa
% do tamanho da aba, sem a borda do hyperref.
\providecommand{\DIFmolduraaba}[3]{\begin{scope}[overlay]%
  \ifx\DIFmolduraabaaqui\empty
    \def\DIFmolduraabaconteudo{\DIFmolduraabalinhas{#3}}%
    \let\DIFmolduraabamedida\DIFmolduraabaconteudo
  \else
    \def\DIFmolduraabaconteudo{\BeginAccSupp{method=escape,
        ActualText=\DIFmovidabusca}\DIFmolduraabalinhas{\DIFmovidatexto}\EndAccSupp{}}%
    \def\DIFmolduraabamedida{\BeginAccSupp{ActualText={}}%
      \DIFmolduraabalinhas{\DIFmovidatexto}\EndAccSupp{}}%
  \fi
  \path #1 node[DIFmolduraaba, text opacity=0] (DIFaba) {\DIFmolduraabamedida};
  \fill[#2] ([xshift=-.3pt]DIFaba.north west)
    -- ([xshift=-1.5pt]DIFaba.north east)
    arc[start angle=90, end angle=0, radius=1.5pt]
    -- ([yshift=1.5pt]DIFaba.south east)
    arc[start angle=0, end angle=-90, radius=1.5pt]
    -- ([xshift=1.5pt]DIFaba.south west)
    arc[start angle=90, end angle=180, radius=1.5pt]
    -- ([xshift=-.3pt,yshift=-1.5pt]DIFaba.south west)
    -- cycle;
  \path #1 node[DIFmolduraaba, text=white] {\DIFmolduraabaconteudo};
  \ifx\DIFmolduraabaaqui\empty\else
    \path #1 node[inner sep=0pt]
      {\hypertarget{\DIFmolduraabaaqui}{}\label{\DIFmolduraabaaqui}};
    \pgfpointdiff{\pgfpointanchor{DIFaba}{south west}}%
      {\pgfpointanchor{DIFaba}{north east}}%
    \pgfgetlastxy\DIFmolduraabal\DIFmolduraabaa
    \path (DIFaba.south west) node[anchor=south west, inner sep=0pt, outer sep=0pt]
      {\hypersetup{pdfborder={0 0 0}}\hyperlink{\DIFmolduraabaalvo}%
        {\hbox to\DIFmolduraabal{\vrule height\DIFmolduraabaa width0pt\hfil}}};
  \fi\end{scope}}
% As palavras de #1, uma por linha (o \\ do nó com align); o rótulo
% que chega numa macro (o \DIFlst@rotulo) se expande antes.
\providecommand{\DIFmolduraabalinhas}[1]{\expandafter\DIFmolduraabauma#1 \DIFmolduraabafim}
\def\DIFmolduraabauma#1 #2\DIFmolduraabafim{#1%
  \if\relax\detokenize{#2}\relax\else\\\DIFmolduraabauma#2\DIFmolduraabafim\fi}
% A ilustração movida (bin/movida-no-latexdiff.py): #1 é o lado, velha
% ou nova, #2, o tipo (figura, listagem, tabela), e #3, o \label do
% float. Antes da marca da ilustração, no grupo dela, guarda os nomes
% do \label deste lado e do outro e o rótulo da aba, em três linhas: o
% tipo, no \tiny, "movida" e "p/ a p. N" no velho, "da p. N" no novo,
% com o "p. N" em negrito, ou "nesta p." com as duas páginas iguais.
% O texto que o leitor de PDF extrai é o \DIFmovidabusca, numa linha só
% (o ActualText do accsupp): sem ele, o Poppler do Evince lê a linha do
% \tiny num bloco à parte, e a busca por "figura movida" pode não achar
% a aba; o nó invisível que mede a aba extrai o texto vazio, para ela
% não sair duas vezes. Sem o hyperref, a aba sai sem o link.
\RequirePackage{refcount}
\providecommand*{\DIFmolduraabaaqui}{}
\providecommand{\hypersetup}[1]{}
\providecommand{\hyperlink}[2]{#2}
\providecommand{\hypertarget}[2]{#2}
\providecommand*{\DIFmovidaoutrovelha}{nova}
\providecommand*{\DIFmovidaoutronova}{velha}
\providecommand*{\DIFmovidaparavelha}{p/~a}
\providecommand*{\DIFmovidaparanova}{da}
\providecommand{\DIFmovidatipo}[1]{{\tiny #1}}
\providecommand*{\DIFmovidabuscavelha}{p/ a}
\providecommand*{\DIFmovidabuscanova}{da}
\RequirePackage{accsupp}
\providecommand{\DIFmovida}[3]{%
  \edef\DIFmolduraabaaqui{DIFmovida-#1-#3}%
  \edef\DIFmolduraabaalvo{DIFmovida-\csname DIFmovidaoutro#1\endcsname-#3}%
  \edef\DIFmovidaaqui{\getpagerefnumber{\DIFmolduraabaaqui}}%
  \edef\DIFmovidala{\getpagerefnumber{\DIFmolduraabaalvo}}%
  \ifx\DIFmovidaaqui\DIFmovidala
    \def\DIFmovidatexto{\DIFmovidatipo{#2} movida nesta~p.}%
    \def\DIFmovidabusca{#2 movida nesta p.}%
  \else
    \def\DIFmovidatexto{\DIFmovidatipo{#2} movida
      \csname DIFmovidapara#1\endcsname~{\fontseries{bx}\selectfont p.~\DIFmovidala}}%
    \edef\DIFmovidabusca{#2 movida \csname DIFmovidabusca#1\endcsname\space
      p. \DIFmovidala}%
  \fi}
% A legenda da ilustração movida, no lugar velho, fora do float: #1, o
% float (figure, listing, table), #2, o \label, e #3, o texto apagado.
% Com o caption, o \caption* do tipo, fora do contador e da lista;
% sem ele, um parágrafo centrado. O número é o do lugar novo, sem link. O
% nome é o \<float>name ou, no float do pacote float (o minted sem a
% opção newfloat), o \fname@<float>.
\providecommand*{\DIFmovidanome}[1]{%
  \ifcsname #1name\endcsname\csname #1name\endcsname
  \else\csname fname@#1\endcsname\fi}
\providecommand{\DIFmovidalegenda}[3]{%
  \par\addvspace{\intextsep}%
  \begingroup
  \ifdefined\captionsetup
    \captionsetup{type=#1}%
    \caption*{\DIFmovidanome{#1}~\getrefnumber{#2} -- #3}%
  \else
    \centering\DIFmovidanome{#1}~\getrefnumber{#2} -- #3\par
  \fi
  \endgroup}
% O fim da ilustração movida, no lugar velho, depois do \end do float
% comentado: o mesmo \intextsep que a legenda abre antes dela, para o
% parágrafo seguinte não vir logo depois da "Fonte:". O \@doendpe, o do
% fim de uma lista, deixa sem recuo o texto que continua o parágrafo da
% ilustração; quando a versão nova tem ali um parágrafo novo, o filtro
% põe um \par, que o desfaz, como a linha em branco depois de uma
% lista: logo depois do \DIFmovidafim ou, com texto apagado antes da
% linha em branco, no começo dela.
\providecommand{\DIFmovidafim}{%
  \par\addvspace{\intextsep}\csname @doendpe\endcsname}
%DIF FIM DA MOLDURA
"""

# A cor da palavra pintada sai do \DIFfigcor: no texto claro (o cinza do
# xcolor, 0,3 R + 0,59 G + 0,11 B, acima de 0,5), que pede fundo escuro, o
# tom claro da marca, e no escuro, o azul do \DIFadd do pdflatex e um
# vermelho escuro.
# O tom claro guarda dois terços do contraste do branco com o fundo: 9,9:1
# no índigo do núcleo (#291770), onde o branco tem 14,5:1. O vermelho do
# \DIFdel do pdflatex (#FF0000) tem 2,8:1 no salmão claro do canto
# declarativo da grade (#F9CFC8), e o escuro (#A80000), 5,5:1, contra 6,1:1
# do azul; 7,0:1 no azul claro do canto imperativo (#EAF3FB) e 7,9:1 no
# branco.
# No LuaLaTeX, a palavra pintada da figura nova sai em verde, como o
# \DIFadd do fundo do bin/latexdiff-tcc.sh: o escuro tem 5,2:1 no salmão
# claro, 6,6:1 no azul claro e 7,4:1 no branco, e o claro, 10,8:1 no
# índigo.
PREAMBULO = MOLDURA + r"""%DIF FIGURAS TIKZ (bin/figura-no-latexdiff.py)
\RequirePackage{iftex}
\ifLuaTeX
  \definecolor{DIFaddfigescuro}{HTML}{006400}
  \definecolor{DIFaddfigclaro}{HTML}{A8F0A8}
\else
  \colorlet{DIFaddfigescuro}{blue}
  \definecolor{DIFaddfigclaro}{HTML}{A8DCFF}
\fi
\definecolor{DIFdelfigescuro}{HTML}{A80000}
\definecolor{DIFdelfigclaro}{HTML}{FFC8C8}
\providecommand{\DIFfigcor}[2]{%
  \colorlet{DIFfigtexto}{.}%
  \extractcolorspec{DIFfigtexto}\DIFfigspec
  \expandafter\convertcolorspec\DIFfigspec{gray}\DIFfigcinza
  \ifdim\DIFfigcinza pt>0.5pt \color{#2}\else\color{#1}\fi}
\providecommand{\DIFaddfig}[1]{{\protect\DIFfigcor{DIFaddfigescuro}{DIFaddfigclaro}#1}}
\providecommand{\DIFdelfig}[1]{{\protect\DIFfigcor{DIFdelfigescuro}{DIFdelfigclaro}#1}}
% A moldura da figura, desenhada no fim do tikzpicture: centrada no
% desenho, na largura da linha, ou na do desenho mais a folga dos dois
% lados, se essa for maior, e com a folga em cima e embaixo. A
% transformação zerada antes de ler as âncoras deixa as medidas e o
% desenho da moldura fora do x, do y e do scale da figura.
% O traço vai por dentro da caixa, que fica com a largura exata da moldura.
\newdimen\DIFmolduraxa \newdimen\DIFmolduraya
\newdimen\DIFmolduraxb \newdimen\DIFmolduravb
\newdimen\DIFmolduram
\newcommand{\DIFmolduradafigura}[2]{{%
  \pgftransformreset
  \pgfextractx\DIFmolduraxa{\pgfpointanchor{current bounding box}{south west}}%
  \pgfextracty\DIFmolduraya{\pgfpointanchor{current bounding box}{south west}}%
  \pgfextractx\DIFmolduraxb{\pgfpointanchor{current bounding box}{north east}}%
  \pgfextracty\DIFmolduravb{\pgfpointanchor{current bounding box}{north east}}%
  \DIFmolduram=\dimexpr(\DIFmolduraxb-\DIFmolduraxa)/2+\DIFmolduraesp\relax
  \ifdim\DIFmolduram<.5\linewidth \DIFmolduram=.5\linewidth\fi
  \DIFmolduraxa=\dimexpr(\DIFmolduraxa+\DIFmolduraxb)/2-\DIFmolduram+.15pt\relax
  \DIFmolduraxb=\dimexpr\DIFmolduraxa+2\DIFmolduram-.3pt\relax
  \DIFmolduraya=\dimexpr\DIFmolduraya-\DIFmolduraesp\relax
  \DIFmolduravb=\dimexpr\DIFmolduravb+\DIFmolduraesp\relax
  \draw[DIFmoldura, color=#1, DIFmolduracamada] (\DIFmolduraxa,\DIFmolduraya)
    rectangle (\DIFmolduraxb,\DIFmolduravb);
  % Só a altura flutua: a largura da moldura fica na caixa, como sem o
  % overlay, por dois pontos na altura do topo do desenho, que já está
  % nela, por fora do traço; senão a figura fora do float, sem o
  % \centering, encosta à esquerda com a moldura passando da margem.
  \path ({\DIFmolduraxa-.15pt},{\DIFmolduravb-\DIFmolduraesp})
    ({\DIFmolduraxb+.15pt},{\DIFmolduravb-\DIFmolduraesp});
  \DIFmolduraaba{({\DIFmolduraxb+.15pt},{\DIFmolduravb+.15pt})}{#1}{#2}}}
\tikzset{
  DIFaddfigura/.style={execute at end picture={\DIFmolduradafigura{DIFmolduranova}{#1}}},
  DIFdelfigura/.style={execute at end picture={\DIFmolduraflutuafalse
    \DIFmolduradafigura{DIFmolduraapagada}{#1}}},
}
%DIF FIM DAS FIGURAS TIKZ
"""


def ambientes_literais(picturenv):
    """O ambientes_literais() do bin/marcar-quebras.py, a regex do \\begin
    e do \\end dos ambientes literais."""
    caminho = Path(__file__).resolve().with_name("marcar-quebras.py")
    spec = importlib.util.spec_from_file_location("marcar_quebras", caminho)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo.ambientes_literais(picturenv)


def tokens(fonte):
    return [(m.lastgroup, m.group()) for m in TOKEN.finditer(fonte)]


def codigo(toks):
    """Os tokens de código, em (início, fim, valor), com o fim incluído: os
    que não são espaço nem comentário, e a linha em branco, que é um \\par.
    O % colado na palavra engole o fim da linha e o espaço da seguinte: a
    palavra partida por ele ("A%" e "B" na linha seguinte) é uma só, "AB",
    e "A B" são duas. O espaço que se imprime antes de um comando vai no
    valor do token de antes."""
    saida = []
    for k, (tipo, t) in enumerate(toks):
        anterior = saida[-1][1] if saida else None
        if tipo == "palavra" and anterior is not None and \
                toks[anterior][0] == "palavra" and \
                toks[anterior + 1][0] == "comentario" and \
                all(toks[x][0] in SEM_CODIGO and not PARAGRAFO.search(toks[x][1])
                    for x in range(anterior + 1, k)):
            inicio, _, valor = saida.pop()
            saida.append((inicio, k, valor + t))
        elif tipo not in SEM_CODIGO:
            saida.append((k, k, t))
        elif tipo == "espaco" and PARAGRAFO.search(t):
            saida.append((k, k, "\\par"))
        elif tipo == "espaco" and saida and saida[-1][1] == k - 1 and \
                toks[k - 1][0] == "palavra" and k + 1 < len(toks) and \
                (toks[k + 1][0] == "cs" and toks[k + 1][1][1:].isalpha() or
                 toks[k + 1][1] == "$"):
            # "A \textbf{B}" se imprime com espaço, "A\textbf{B}" sem: o
            # espaço vai no valor da palavra de antes. Entre duas palavras,
            # ele já está em serem duas; entre dois argumentos (o "}" e o
            # "{" do \rodada em duas linhas), o TeX o pula.
            inicio, fim, valor = saida.pop()
            saida.append((inicio, fim, valor + " "))
    return saida


def texto(toks, comandos=TEXTO):
    """Para cada token, se é palavra (ou vírgula) do texto de um nó, pelas
    regras do docstring do módulo; comandos são os nomes dos comandos
    cujos argumentos são texto."""
    eh = [False] * len(toks)
    pilha = []       # os Grupo abertos
    dono = None      # o comando cujos argumentos se leem neste nível
    anterior = None  # o último token que não é espaço nem comentário
    no = False       # no nível do TikZ, se o próximo grupo é texto de nó
    for i, (tipo, t) in enumerate(toks):
        nivel = pilha[-1].texto if pilha else TIKZ
        if nivel is TIKZ and t in ("node", "\\node", "matrix", "\\matrix"):
            no = True
        elif nivel is TIKZ and t == ";":
            no = False
        # A palavra colada num comando é argumento dele (\'a), e a colada
        # num # é parâmetro de macro.
        colado = i > 0 and (toks[i - 1][1] == "#" or
                            toks[i - 1][0] == "cs" and toks[i - 1][1] != "\\\\")
        if tipo == "palavra":
            eh[i] = nivel is True and not colado and not DIMENSAO.fullmatch(t)
        elif t == ",":
            eh[i] = nivel is True
        if tipo in SEM_CODIGO:
            continue
        if tipo == "outro" and t in "[(":
            pilha.append(Grupo({"[": "]", "(": ")"}[t], False, dono, i))
        elif t == "{":
            if anterior in ("=", "in"):
                grupo = False
            elif nivel is TIKZ and no:
                grupo, no = True, False  # o texto do nó ou o corpo da matriz
            elif nivel is TIKZ:
                grupo = TIKZ if dono is None else False
            else:
                grupo = nivel and (dono is None or dono in comandos)
            pilha.append(Grupo("}", grupo, dono, i))
        elif tipo == "outro" and t in "]})":
            if pilha and pilha[-1].fecha == t:
                fechado = pilha.pop()
                dono = fechado.dono
                if t == "}":
                    dentro = toks[fechado.inicio:i]
                    # O argumento de comando sem letra é número ou medida.
                    if dono and not any(tipo_ == "palavra" and LETRA.search(t_)
                                        for tipo_, t_ in dentro):
                        eh[fechado.inicio:i] = [False] * (i - fechado.inicio)
                    # Na definição, o grupo que não é só o nome é o corpo, o
                    # último argumento.
                    if dono in DEFINICAO and [tipo_ for tipo_, _ in dentro[1:]
                                              if tipo_ not in SEM_CODIGO] != ["cs"]:
                        dono = None
            if t == ")":
                dono = None
            anterior = t
            continue  # depois de ] ou }, o comando pode ter mais argumentos
        elif tipo == "cs":
            if dono not in DEFINICAO:  # o nome definido é argumento
                dono = t[1:] if t[1:].isalpha() else None
        elif not (dono == "def" and (t == "#" or t.isdigit())):
            dono = None
        anterior = t
    return eh


def faixas(a, b):
    """As faixas de tokens que mudaram de a para b, em (ia, fa, ib, fb), pelo
    comparação só dos tokens de código: o espaço e o comentário não casam nem
    contam como mudança, só o que codigo() diz que se imprime."""
    ca, cb = codigo(a), codigo(b)
    sm = difflib.SequenceMatcher(None, [v for _, _, v in ca],
                                 [v for _, _, v in cb], autojunk=False)

    def faixa(tokens_, i, f):  # vazia na inserção ou na remoção pura
        return (tokens_[i][0], tokens_[f - 1][1] + 1) if i < f else (0, 0)

    return [faixa(ca, i1, i2) + faixa(cb, j1, j2)
            for op, i1, i2, j1, j2 in sm.get_opcodes() if op != "equal"]


def pintar(toks, trechos, cmd, comandos=TEXTO):
    """Envolve em \\cmd{...} cada série de palavras do texto de um nó dentro
    dos trechos (início, fim), com os espaços de uma linha só entre elas."""
    eh = texto(toks, comandos)
    marca = [False] * len(toks)
    for a, b in trechos:
        for k in range(a, b):
            marca[k] = eh[k] or (toks[k][0] == "espaco" and "\n" not in toks[k][1])
    saida, k = [], 0
    while k < len(toks):
        if marca[k] and toks[k][0] != "espaco":
            fim = j = k
            while j < len(toks) and marca[j]:
                if toks[j][0] != "espaco":
                    fim = j
                j += 1
            saida.append("\\%s{%s}" % (cmd, "".join(t for _, t in toks[k:fim + 1])))
            k = fim + 1
        else:
            saida.append(toks[k][1])
            k += 1
    return "".join(saida)


def semelhanca(a, b, comandos, piso=PISO):
    """A semelhança de duas figuras: o quadrado da razão das palavras de
    texto, como o codigo() as junta (a palavra partida por um % é uma só),
    que separa a figura mudada da que só divide o esqueleto do TikZ, mais
    um centésimo da dos tokens de código, que desempata as de mesma razão,
    como as figuras sem palavra nenhuma. Nas do delineamento, de v0.11 ao
    HEAD de 2026-10-29, a razão das palavras é 0,82 na cadeia e 0,25 nas
    interfaces redesenhadas, e de 0,12 a 0,20 entre uma e outra; a dos
    tokens não as separa (0,145 nas interfaces, de 0,135 a 0,139 entre uma
    e outra). Com a razão das palavras abaixo do piso, as duas são figuras
    diferentes, e a semelhança é None."""
    def razao(x, y):
        return difflib.SequenceMatcher(None, x, y, autojunk=False).ratio()

    def palavras(toks, cod):
        eh = texto(toks, comandos)
        return [v.rstrip() for i, _, v in cod
                if toks[i][0] == "palavra" and eh[i]]

    ta, tb = tokens(a), tokens(b)
    ca, cb = codigo(ta), codigo(tb)
    das_palavras = razao(palavras(ta, ca), palavras(tb, cb))
    if das_palavras < piso:
        return None
    return das_palavras ** 2 + razao(
        [v for _, _, v in ca], [v for _, _, v in cb]) / 100


def alinhar(velhas, novas, comandos=TEXTO):
    """Os pares {i: j} de figuras velhas e novas. As que têm o mesmo \\label
    dentro, um só de cada lado, são a mesma figura, em qualquer ordem. As
    outras se pareiam na ordem dos dois lados, com a maior soma de
    semelhança: o par que somaria menos que outros, ou de figuras
    diferentes (semelhança None), não se forma, e as duas figuras ficam
    sem par. O par com um \\label em comum, repetido num dos lados, não
    passa pelo PISO."""
    pares = {}
    rotulos_velhos = [set(ROTULO.findall(sem_comentarios(v))) for v in velhas]
    rotulos_novos = [set(ROTULO.findall(sem_comentarios(n))) for n in novas]
    for rotulo in set().union(*rotulos_velhos):
        iv = [i for i, r in enumerate(rotulos_velhos) if rotulo in r]
        jn = [j for j, r in enumerate(rotulos_novos) if rotulo in r]
        if len(iv) == len(jn) == 1 and iv[0] not in pares \
                and jn[0] not in pares.values():
            pares[iv[0]] = jn[0]
    iv = [i for i in range(len(velhas)) if i not in pares]
    jn = [j for j in range(len(novas)) if j not in pares.values()]
    soma = [[0.0] * (len(jn) + 1) for _ in range(len(iv) + 1)]
    for a in range(1, len(iv) + 1):
        for b in range(1, len(jn) + 1):
            rv, rn = rotulos_velhos[iv[a - 1]], rotulos_novos[jn[b - 1]]
            soma[a][b] = max(soma[a - 1][b], soma[a][b - 1])
            if rv and rn and not rv & rn:  # rótulos diferentes: outras figuras
                continue
            par = semelhanca(velhas[iv[a - 1]], novas[jn[b - 1]], comandos,
                             0 if rv & rn else PISO)
            if par is not None:
                soma[a][b] = max(soma[a][b], soma[a - 1][b - 1] + par)
    a, b = len(iv), len(jn)
    while a and b:
        if soma[a][b] == soma[a - 1][b]:
            a -= 1
        elif soma[a][b] == soma[a][b - 1]:
            b -= 1
        else:
            pares[iv[a - 1]] = jn[b - 1]
            a, b = a - 1, b - 1
    return dict(sorted(pares.items()))


def com_estilo(figura, estilo):
    """Põe o estilo nas opções do \\begin{tikzpicture} do começo da figura."""
    return INICIO.sub(lambda m: "\\begin{tikzpicture}[%s%s"
                      % (estilo, ", " if m[1] else "]"), figura, count=1)


def centrada(figura):
    """A figura velha, fora do comentário, num parágrafo centrado: no float
    que o latexdiff comentou inteiro, ela cai no texto corrido. O \\endgraf
    fecha o parágrafo também no argumento de um comando curto (\\textbf),
    que não aceita o \\par; na matemática, onde nenhum dos dois cabe, a
    figura fica onde estava."""
    return ("{\\ifmmode\\else\\endgraf\\centering\\fi\n%s\\ifmmode\\else\\endgraf\\fi}"
            % figura)


def separar(apagado):
    """O bloco apagado com cada \\begin{tikzpicture} no começo e cada
    \\end{tikzpicture} no fim de uma linha de comentário, fora de um
    comentário da figura: o latexdiff põe duas figuras seguidas na mesma
    linha. Comentário partido continua comentário; o código em linha (VERB)
    não se parte, para continuar reconhecível como literal."""
    def linha(m):
        k = re.match(CODIGO, m["resto"]).end()
        em_linha = [v.span() for v in VERB.finditer(m["resto"])]

        def fora(p):  # a posição p não está num código em linha
            return not any(a < p.start() < b for a, b in em_linha)

        def partir(regex, fonte):
            return regex.sub(lambda p: "\n%DIFDELCMD < " if fora(p) else "", fonte)

        partes = partir(ANTES_DO_BEGIN, m["resto"][:k])
        em_linha = [v.span() for v in VERB.finditer(partes)]
        partes = partir(DEPOIS_DO_END, partes)
        comentario = m["resto"][k:]  # o %%% que o latexdiff cola no \end
        if comentario and re.search(r"\\end\{tikzpicture\}\s*$", partes):
            comentario = "\n%DIFDELCMD < " + comentario
        return m["prefixo"] + partes + comentario

    return COMENTADA.sub(linha, apagado)


def velha_de(m):
    """A figura velha de um casamento de VELHA, fora do comentário."""
    corpo = re.sub(r"^%DIFDELCMD < ?", "", m["corpo"], flags=re.M)
    return "\\begin{tikzpicture}" + corpo + "\\end{tikzpicture}"


def substituir(fonte, casamentos, troca):
    """A fonte com cada casamento trocado por troca(índice, casamento)."""
    partes, k = [], 0
    for i, m in enumerate(casamentos):
        partes += [fonte[k:m.start()], troca(i, m)]
        k = m.end()
    return "".join(partes) + fonte[k:]


def sem_comentarios(fonte):
    """A fonte sem os comentários."""
    return re.sub(r"(?m)^(" + CODIGO + r")%.*$", r"\1", fonte)


def executavel(fonte, k):
    """Se a posição k da fonte é código: fora de comentário, ou no código
    apagado que o latexdiff comenta com %DIFDELCMD <, e não num
    comentário dentro dele."""
    linha = fonte[fonte.rfind("\n", 0, k) + 1:k]
    apagada = re.match(r"[^%\n]*%DIFDELCMD < ?", linha)
    if apagada:
        linha = linha[apagada.end():]
    return re.match(CODIGO, linha).end() == len(linha)


def literais(fonte, literal):
    """Os trechos (início, fim) da fonte que são texto literal: cada código
    em linha e cada ambiente que a regex literal casa, menos o tikzpicture,
    com o \\begin e o \\end no código (executavel())."""
    trechos = [m.span() for m in VERB.finditer(fonte)]
    aberto = None
    for m in literal.finditer(fonte):
        if not executavel(fonte, m.start()):
            continue
        nome = m[0][m[0].index("{") + 1:-1]
        if aberto is None and m[1] == "begin" and nome != "tikzpicture":
            aberto = (m.start(), nome)
        elif aberto and m[1] == "end" and nome == aberto[1]:
            trechos.append((aberto[0], m.end()))
            aberto = None
    return trechos


def soltas(fonte, casamentos, literal):
    """Os casamentos que não começam num comentário nem num trecho literal
    da fonte."""
    trechos = literais(fonte, literal)
    return [m for m in casamentos if not comentado(fonte, m.start())
            and not any(a <= m.start() < b for a, b in trechos)]


def comentado(fonte, k):
    """Se a posição k da fonte está depois de um % na linha dela."""
    linha = fonte[fonte.rfind("\n", 0, k) + 1:k]
    return re.match(CODIGO, linha).end() < len(linha)


def trocar(apagado, acrescentado, literal, comandos, compila):
    """O texto de um bloco apagado e o do acrescentado que vem logo depois
    dele, cada um "" se não há, com as figuras à mostra. compila(figura)
    diz se a figura que o filtro muda compila."""
    separado = separar(apagado)
    velhas = soltas(separado, VELHA.finditer(separado), literal)
    novas = soltas(acrescentado, NOVA.finditer(acrescentado), literal)
    pares = alinhar([velha_de(m) for m in velhas], [m[0] for m in novas],
                    comandos)

    # Sem par, a velha sai apagada e a nova, nova.
    saida_velhas = {}
    for i, m in enumerate(velhas):
        if i in pares:
            continue
        figura = com_estilo(velha_de(m), "DIFdelfigura=figura apagada")
        saida_velhas[i] = (m["codigo"] + centrada(figura) + "\n"
                           if compila(figura) else m[0])
    saida_novas = {j: com_estilo(m[0], "DIFaddfigura=figura nova")
                   for j, m in enumerate(novas)}
    for i, j in pares.items():
        tv, tn = tokens(velha_de(velhas[i])), tokens(novas[j][0])
        mudou = faixas(tv, tn)
        if not mudou:  # só comentário ou espaço: como o latexdiff deixou
            saida_velhas[i], saida_novas[j] = velhas[i][0], novas[j][0]
            continue
        # Cada figura pintada; a que não compila, sem pintura; a velha que
        # nem assim compila, no comentário.
        velha = next((v for v in (
            pintar(tv, [(a, b) for a, b, _, _ in mudou], "DIFdelfig", comandos),
            velha_de(velhas[i])) if compila(com_estilo(v, "DIFdelfigura=antes"))), None)
        nova = pintar(tn, [(c, d) for _, _, c, d in mudou], "DIFaddfig", comandos)
        if not compila(com_estilo(nova, "DIFaddfigura=depois")):
            nova = novas[j][0]
        if velha is not None:
            velha = com_estilo(velha, "DIFdelfigura=antes")
            saida_velhas[i] = (velhas[i]["codigo"] + centrada(velha)
                               + "\\ifmmode\\else\\medskip\\fi\n")
            saida_novas[j] = com_estilo(nova, "DIFaddfigura=depois")
        else:
            saida_velhas[i] = velhas[i][0]
            saida_novas[j] = com_estilo(nova, "DIFaddfigura=figura alterada")

    if all(saida_velhas[i] == m[0] for i, m in enumerate(velhas)):
        novo_apagado = apagado  # sem figura à mostra, nada a separar
    else:
        novo_apagado = substituir(separado, velhas, lambda i, m: saida_velhas[i])
    return novo_apagado, substituir(acrescentado, novas,
                                    lambda j, m: saida_novas[j])


def emendar(m, grupos):
    """O texto do casamento m com o de cada grupo trocado pelo de grupos."""
    saida, k = [], m.start()
    for nome in sorted(grupos, key=m.start):
        saida += [m.string[k:m.start(nome)], grupos[nome]]
        k = m.end(nome)
    return "".join(saida) + m.string[k:m.end()]


def site_do_venv(inicio):
    """O site-packages do .venv mais próximo subindo de inicio, em cada
    pasta e no texto/ dela, ou None: a mesma busca do
    texto/latex/latexmkrc, que este filtro não lê, porque chama o motor
    sem o latexmk. É lá que está o pygments-styles do
    texto/requirements.txt, de onde vem o estilo do
    texto/latex/src_code.sty; sem ele no PYTHONPATH, o latexminted para
    ("Pygments style ... was not found"). Da worktree sem .venv, a busca
    chega ao do checkout principal, e para nele, a pasta com o .git de
    diretório. Se a busca falha, vale o .venv da variável TCC_VENV, quando
    ela existe, tornado absoluto, porque o motor roda noutro diretório; sem
    site-packages nele, um aviso no stderr. Mudar uma busca é mudar as
    duas."""
    def sites(venvs):
        return sorted(p for venv in venvs
                      for p in venv.glob("lib/python3.*/site-packages")
                      if p.is_dir())

    for pasta in [Path(inicio).resolve(), *Path(inicio).resolve().parents]:
        site = sites([pasta / ".venv", pasta / "texto/.venv"])
        if site:
            return str(site[0])
        if (pasta / ".git").is_dir():
            break
    venv = os.environ.get("TCC_VENV")
    if not venv:
        return None
    site = sites([Path(venv).resolve()])
    if not site:
        print("figura-no-latexdiff.py: TCC_VENV=%s sem lib/python3.*/site-packages"
              % venv, file=sys.stderr)
        return None
    return str(site[0])


def compilador(diretorios, motor="pdflatex"):
    """compila(documento): se o documento compila no motor, o pdflatex ou o
    lualatex em que o PDF do latexdiff compila (None quando não há o motor
    para rodar), com os
    auxiliares num temporário e os diretórios à frente do TEXINPUTS (a
    classe e os estilos), e o shell escape restrito, em que o minted 3 do
    texto/latex/src_code.sty chama o latexminted: sem ele, o preâmbulo do
    TCC para ("Missing definition for highlighting style"), e nenhuma
    compilação de teste passava. Ele roda no primeiro diretório em que os
    caminhos do \\graphicspath do documento existem, o do NOVO.tex: no
    latexdiff ao vivo, texto/pdf/ao-vivo/novo/latex/, cujo ../fig é um link
    para o texto/fig da árvore; no latexdiff entre marcos, uma cópia da
    árvore. O texto/latex/ do repositório vem depois, como reserva."""
    site = site_do_venv(Path(__file__).parent)
    pythonpath = ":".join(filter(None, [site, os.environ.get("PYTHONPATH")]))

    def compila(documento):
        caminhos = re.findall(r"\{([^}]*)\}", "".join(CAMINHOS.findall(documento)))
        onde = next((d for d in diretorios
                     if all(Path(d, c).is_dir() for c in caminhos)),
                    diretorios[0] if diretorios else None)
        with tempfile.TemporaryDirectory() as tmp:
            fonte = Path(tmp, "figuras.tex")
            fonte.write_text(documento, encoding="utf-8")
            ambiente = dict(os.environ, TEXINPUTS=":".join(
                [*diretorios, os.environ.get("TEXINPUTS", "")]))
            if pythonpath:
                ambiente["PYTHONPATH"] = pythonpath
            try:
                return subprocess.run(
                    [motor, "-draftmode", "-interaction=batchmode",
                     "-halt-on-error", "-shell-restricted",
                     "-output-directory=" + tmp, str(fonte)],
                    cwd=onde or tmp, env=ambiente,
                    capture_output=True, timeout=LIMITE).returncode == 0
            except subprocess.TimeoutExpired:
                print("figura-no-latexdiff.py: o %s passou de %d s" % (motor, LIMITE),
                      file=sys.stderr)
                return False
            except OSError as erro:  # sem o motor: None, nem sim nem não
                print("figura-no-latexdiff.py: sem compilar (%s)" % erro, file=sys.stderr)
                return None

    return compila


def figuras(tex, picturenv, compila):
    """O .tex com as figuras TikZ alteradas, novas e apagadas à mostra, e as
    definições delas no preâmbulo, se houver alguma; picturenv é a regex do
    PICTUREENV, e compila é a de compilador()."""
    inicio = DOCUMENTO.search(tex)
    if not inicio:
        return tex
    k = inicio.start()
    literal = ambientes_literais(picturenv)
    comandos = TEXTO | {a or b for a, b in DEFINIDO.findall(tex)}
    corpo = tex[k:]

    def documento(novo):  # o .tex com as figuras, como sai
        return tex[:k] + PREAMBULO + novo

    def testavel(texto):  # o documento com a \difancora definida
        i = DOCUMENTO.search(texto).start()
        return texto[:i] + DIFANCORA + texto[i:]

    def sozinha(figura):  # o documento só com a figura
        return testavel(tex[:k] + PREAMBULO + "\\begin{document}\n"
                        + figura + "\n\\end{document}\n")

    # Um \DIFaddbegin escrito à mão num comentário, num \verb ou numa
    # listagem não é bloco do latexdiff.
    trechos = literais(corpo, literal)

    def passada(aceita):
        def troca(m):
            if comentado(m.string, m.start()) or \
                    any(a <= m.start() < b for a, b in trechos):
                return m[0]
            if m["so"] is not None:
                _, so = trocar("", m["so"], literal, comandos, aceita)
                return emendar(m, {"so": so})
            apagado, acrescentado = trocar(m["del"], m["add"] or "", literal,
                                           comandos, aceita)
            if m["add"] is None:
                return emendar(m, {"del": apagado})
            return emendar(m, {"del": apagado, "add": acrescentado})

        return BLOCO.sub(troca, corpo)

    # Primeiro, o .tex inteiro com todas as figuras pintadas e à mostra. Se
    # não compila e o .tex sem elas compila, cada versão de cada figura
    # sozinha, e o .tex inteiro com o que passou, de novo: a figura no
    # contexto (num \textbf, depois de um \newlength que saiu dela) quebra
    # onde ela sozinha passa. O .tex que não compila nem sem as figuras (o
    # texto não aprovado no meio de uma edição) sai com elas, sem mais
    # compilações.
    novo = passada(lambda figura: True)
    if novo == corpo:
        return tex
    compilou = compila(testavel(documento(novo)))
    if compilou is None:  # sem o motor, nada se confere: sai sem as figuras
        return tex
    if compilou or not compila(testavel(tex)):
        return documento(novo)
    candidatas = []

    def junta(figura):  # dá cada versão por reprovada, para juntar todas
        candidatas.append(figura)
        return False

    passada(junta)
    aprovadas = set()
    for figura in dict.fromkeys(candidatas):
        if compila(sozinha(figura)):
            aprovadas.add(figura)
        else:
            print("figura-no-latexdiff.py: não compila; sai sem pintura ou como o "
                  "latexdiff a deixou: " + figura.split("\n")[0][:80],
                  file=sys.stderr)
    novo = passada(lambda figura: figura in aprovadas)
    if novo != corpo and compila(testavel(documento(novo))):
        return documento(novo)
    print("figura-no-latexdiff.py: o .tex não compila com as figuras; sai sem "
          "elas", file=sys.stderr)
    return tex


MOTORES = ("pdflatex", "lualatex")


def main():
    args = sys.argv[1:]
    motor = "pdflatex"
    if args and args[0].startswith("--motor="):
        motor = args.pop(0).removeprefix("--motor=")
    if not args or motor not in MOTORES:
        sys.exit("uso: figura-no-latexdiff.py [--motor=pdflatex|lualatex] PICTUREENV DIR..."
                 " <latexdiff.tex >saida.tex")
    # Em bytes, com os que não são UTF-8 devolvidos como vieram: a leitura
    # nunca falha.
    tex = sys.stdin.buffer.read().decode("utf-8", "surrogateescape")
    try:
        saida = figuras(tex, args[0], compilador(args[1:], motor))
    except Exception as erro:  # o filtro com defeito não derruba o latexdiff
        print("figura-no-latexdiff.py: %r; o .tex sai sem as figuras" % erro,
              file=sys.stderr)
        saida = tex
    sys.stdout.buffer.write(saida.encode("utf-8", "surrogateescape"))


if __name__ == "__main__":
    main()
