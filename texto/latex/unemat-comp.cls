%% -------------------------------------------------------------------------
%% LaTeX document class for typesetting thesis
%% Ciência da Computação - Universidade do Estado de Mato Grosso
%%
%% Adapted from `inf-ufg.cls'
%% Instituto de Informática - Universidade Federal de Goiás
%% Author: Humberto Longo
%%
%% Any modified versions of this file must be renamed
%% with new filenames distinct from `unemat-comp.cls'
%%
%% -------------------------------------------------------------------------
%%
%% \CharacterTable
%%  {Upper-case    \A\B\C\D\E\F\G\H\I\J\K\L\M\N\O\P\Q\R\S\T\U\V\W\X\Y\Z
%%   Lower-case    \a\b\c\d\e\f\g\h\i\j\k\l\m\n\o\p\q\r\s\t\u\v\w\x\y\z
%%   Digits        \0\1\2\3\4\5\6\7\8\9
%%   Exclamation   \!     Double quote  \"     Hash (number) \#
%%   Dollar        \$     Percent       \%     Ampersand     \&
%%   Acute accent  \'     Left paren    \(     Right paren   \)
%%   Asterisk      \*     Plus          \+     Comma         \,
%%   Minus         \-     Point         \.     Solidus       \/
%%   Colon         \:     Semicolon     \;     Less than     \<
%%   Equals        \=     Greater than  \>     Question mark \?
%%   Commercial at \@     Left bracket  \[     Backslash     \\
%%   Right bracket \]     Circumflex    \^     Underscore    \_
%%   Grave accent  \`     Left brace    \{     Vertical bar  \|
%%   Right brace   \}     Tilde         \~}
%%
%% ----------------------------------------------------------------------------


%%======================================================================
%% unemat-comp Class Identification
%%======================================================================
\newcommand{\docdate}{}  % See the renewcommands below,
\newcommand{\filedate}{} % these contain the content;-))
\newcommand{\fileversion}{}
\renewcommand{\docdate}{2008/12/29}
\renewcommand{\filedate}{2008/12/29}
\renewcommand{\fileversion}{1.8}
\NeedsTeXFormat{LaTeX2e}[1999/12/01]
\ProvidesClass{tex/unemat-comp}%
[\filedate\space v\fileversion\space unemat-comp Thesis Class]
\typeout{LaTeX 2e package unemat-comp' -- Released 5 Aug 2017}

%%======================================================================
%% unemat-comp Class Options
%%======================================================================
\RequirePackage{ifthen}

\newboolean{tese} \setboolean{tese}{false}
\newboolean{diss} \setboolean{diss}{true}
\newboolean{mngr} \setboolean{mngr}{false}
\newboolean{rtcc} \setboolean{rtcc}{false}
\newboolean{abnt} \setboolean{abnt}{false}
\newboolean{link} \setboolean{link}{false}

\DeclareOption{tese}{
 \setboolean{tese}{true}
 \setboolean{diss}{false}
 \setboolean{mngr}{false}
 \setboolean{rtcc}{false}}

\DeclareOption{dissertacao}{
 \setboolean{tese}{false}
 \setboolean{diss}{true}
 \setboolean{mngr}{false}
 \setboolean{rtcc}{false}}

\DeclareOption{monografia}{
 \setboolean{tese}{false}
 \setboolean{diss}{false}
 \setboolean{mngr}{true}
 \setboolean{rtcc}{false}}

\DeclareOption{relatorio}{
 \setboolean{tese}{false}
 \setboolean{diss}{false}
 \setboolean{mngr}{false}
 \setboolean{rtcc}{true}}

\DeclareOption{abnt}{
 \setboolean{abnt}{true}}

\DeclareOption{nocolorlinks}{
 \setboolean{link}{true}}

\DeclareOption{american,english,french,german,brazil,portuguese}{
 \PassOptionsToPackage{\CurrentOption}{babel,fancyref}}

\ProcessOptions\relax

\def\titulo#1{\def\@titulo{#1}}                 \titulo{}
\def\subtitulo#1{\def\@subtitulo{#1}}           \subtitulo{}
\def\larguradotitulo#1{\def\@larguradotitulo{#1}} \larguradotitulo{\textwidth}
\def\tamanhodotitulo#1#2{\def\@tamanhodotitulo{\fontsize{#1}{#2}\selectfont}}
\def\@tamanhodotitulo{}
\def\tamanhodosubtitulo#1#2{\def\@tamanhodosubtitulo{\fontsize{#1}{#2}\selectfont}}
\def\@tamanhodosubtitulo{}
\def\vaodosubtitulo#1{\def\@vaodosubtitulo{#1}}  \vaodosubtitulo{1cm}
\def\autor#1{\def\@autor{#1}}                   \autor{}
% O nome do autor na capa, na folha de rosto e na de aprovação: em negrito,
% na caixa em que o documento o escreve e no \tamanhodoautor (ADR 0026).
\def\tamanhodoautor#1#2{\def\@tamanhodoautor{\fontsize{#1}{#2}\selectfont}}
\def\@tamanhodoautor{}
\newcommand{\@nomedoautor}{\textoC{1}{\@tamanhodoautor\textbf{\@autor}}}
\def\autorR#1{\def\@autorR{#1}}                 \autorR{}
\def\orientador#1{\def\@orientador{#1}}         \orientador{}
\def\orientadora#1{\def\@orientadora{#1}}       \orientadora{}
\def\orientadorR#1{\def\@orientadorR{#1}}       \orientadorR{}
\def\orientadoraR#1{\def\@orientadoraR{#1}}     \orientadoraR{}
\def\coorientador#1{\def\@coorientador{#1}}     \coorientador{}
\def\coorientadora#1{\def\@coorientadora{#1}}   \coorientadora{}
\def\coorientadorR#1{\def\@coorientadorR{#1}}   \coorientadorR{}
\def\coorientadoraR#1{\def\@coorientadoraR{#1}} \coorientadoraR{}
\def\chaves#1{\def\@chaves{#1}}                 \chaves{}
\def\keys#1{\def\@keys{#1}}                     \keys{}
\def\dia#1{\def\@dia{#1}}                       \dia{}
\def\mes#1{\def\@mes{#1}}                       \mes{\month}
\def\@mesP{
  \ifcase\@mes\or
    Janeiro\or Fevereiro\or Mar\c{c}o\or
    Abril\or Maio\or Junho\or
    Julho\or Agosto\or Setembro\or
    Outubro\or Novembro\or Dezembro\fi}
\def\ano#1{\def\@ano{#1}}                       \ano{}
% A data da compilação, em DD/MM/AAAA, para o \ano das versões de trabalho.
\newcommand{\datadacompilacao}{\two@digits{\day}/\two@digits{\month}/\the\year}
\def\cidade#1{\def\@cidade{#1}}                 \cidade{Goi\^ania}
\def\departamento#1{\def\@departamento{#1}}     \departamento{}
\def\unidadeco#1{\def\@unidadeco{#1}}           \unidadeco{Instituto de Inform\'atica}
\def\programa#1{\def\@programa{#1}}             \programa{Computa\c{c}\~ao}
\def\unidade#1{\def\@unidade{#1}}               \unidade{Instituto de Inform\'atica}
\def\universidade#1{\def\@universidade{#1}}     \universidade{Universidade Federal de Goi\'as}
\def\universidadeco#1{\def\@universidadeco{#1}} \universidadeco{Universidade Federal de Goi\'as}
\def\uni#1{\def\@uni{#1}}                       \uni{UFG}
\def\unico#1{\def\@unico{#1}}                   \unico{UFG}
\def\concentracao#1{\def\@concentracao{#1}}     \concentracao{Otimiza\c c\~ao}


%%======================================================================
%% unemat-comp Class Preliminary Declarations
%%======================================================================
\LoadClass[a4paper,12pt]{report}
\RequirePackage{texnames}

% Minhas alterações à Classe unemat-comp --- Comandos e Pacotes
%% - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
\RequirePackage{amsmath}
\RequirePackage{amssymb}
\RequirePackage{amsfonts}

\RequirePackage{stmaryrd} % usei para obter o símbolo de subgrupo normal

\RequirePackage{graphicx}

\RequirePackage{pdfpages}


\usepackage{tikz}
\usetikzlibrary{matrix,arrows}

% \input{./meus-comandos/conectivos-e-quantificadores.sty}
% \input{./meus-comandos/conjuntos.sty}
% \input{./meus-comandos/funcoes.sty}
% \input{./meus-comandos/grupos.sty}

% Necessários para se acrescentar a Marca da Universidade na capa da Tese
\usepackage{blindtext,graphicx}
\usepackage[absolute]{textpos}
\usepackage{float}
\usepackage{longtable}

\setlength{\TPHorizModule}{1cm}
\setlength{\TPVertModule}{1cm}


% Hyphenation
%% - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
\RequirePackage[english,portuguese,brazil]{babel} % Termos pré-definidos em Português
% O PDF do latexdiff compila no LuaLaTeX, pelo fundo do lua-ul (tcc-v3hx), e
% o do TCC, no pdflatex. No LuaLaTeX, as fontes de 8 bits do pslatex perdem
% os caracteres de código Unicode acima de 255 (as aspas curvas, as
% reticências, o "ć" de nomes das referências): lá entram a TeX Gyre
% Termes, o mesmo desenho Times da Nimbus do pslatex, e a DejaVu Sans Mono
% do src_code.sty, pelo fontspec.
\RequirePackage{iftex}
\ifLuaTeX
  \RequirePackage{fontspec}
  \setmainfont{TeX Gyre Termes}
  \setmonofont[Scale=0.86]{DejaVu Sans Mono}
\else
  \RequirePackage[utf8]{inputenc}                 % Inserção de acentos
  \RequirePackage[T1]{fontenc}                    % Hifenização correta em Português
\fi

% Citations and References
% biblatex-abnt
\usepackage[
  % Biber já é a opção padrão no TeXLive 2016
  backend=biber,
  style=abnt,
  language=brazil,
  sortlocale=pt_BR,
  url=false,
  doi=true,
  eprint=false,
  maxcitenames=3,           % ABNT: até três autores, todos; quatro ou mais, et al.
  uniquelist=false,         % não desambigua "Autor; Coautor et al." entre obras do mesmo primeiro autor
  maxbibnames=100,
  uniquename=allinit,
  block        = space,   % Use spaces between blocks, making the text justified
  extradate,              % a letra de "2026a" também na referência (NBR 10520:2023)
  sortcites,              % várias obras numa chamada, na ordem da lista
  hyperref,               % Turn citations into links
  backref,                % "citado nas páginas 9, 15", com link (tcc-xcdg)
]{biblatex}

% As páginas que citam a obra, por extenso: a forma abreviada do
% biblatex-abnt é "citado nas pp.". A língua do biblatex aqui é brazil.
\DefineBibliographyStrings{brazil}{%
  backrefpage  = {citado na página},
  backrefpages = {citado nas páginas},
}

% No @online, o note sai depois da data, e não antes: no vídeo, a NBR 6023
% pede "data. 1 vídeo (duração). Publicado pelo canal X. Disponível em",
% e o driver online do standard.bbx, que o biblatex-abnt herda, imprime o
% note logo depois do título
\RequirePackage{xpatch}
\xpatchbibdriver{online}
  {\printfield{note}}
  {}
  {}{\ClassError{unemat-comp}{patch do driver online falhou (note)}{}}
\xpatchbibdriver{online}
  {\usebibmacro{date}}
  {\usebibmacro{date}\newunit\newblock\printfield{note}}
  {}{\ClassError{unemat-comp}{patch do driver online falhou (date)}{}}

% O dois-pontos conta como parte do número, para as páginas por artigo
% (pages = {86:1--86:24}, da PACMPL) ganharem o "p." do \mkpageprefix, que
% só o põe quando o campo passa no \ifnumerals
\DeclareNumChars*{:}

% fornece o comando \textelp{} -> […]
\usepackage[autostyle]{csquotes}

%% Fontes adicionais
%% - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
%\RequirePackage{amsfonts}
\ifLuaTeX\else\RequirePackage{pslatex}\fi
\newcommand{\arial}{\sf}

%% Verbatim
%% - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
\RequirePackage{fancyvrb}

%% Page layout
%% - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
\RequirePackage{indentfirst}
\RequirePackage{setspace}


% Escrita de ``Modelo'' na capa
% - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
\RequirePackage{eso-pic}
\newcommand{\modelo}{
 \AddToShipoutPicture*{%
  \setlength{\@tempdimb}{.5\paperwidth}%
  \setlength{\@tempdimc}{.5\paperheight}%
  \setlength{\unitlength}{1pt}%
  \put(\strip@pt\@tempdimb,\strip@pt\@tempdimc){%
  \makebox(-30,-30){\rotatebox{60}{\textcolor[gray]{0.90}%
  {\fontsize{8cm}{8cm}\selectfont{}}}}%
  }}}

% Referências cruzadas
% - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
\RequirePackage{lastpage}
\RequirePackage{ifpdf} % running on pdfTeX?
\ifpdf
 \RequirePackage{hyperref}  % o driver (hpdftex ou hluatex), ele escolhe
 \ifLuaTeX
  \adjustspacing=1          % o \pdfadjustspacing do pdfTeX
 \else
  \pdfadjustspacing=1    %%% force LaTeX-like character spacing
 \fi
\else
 \RequirePackage[dvips,breaklinks]{hyperref}
\fi

\hypersetup{
 bookmarksopen=false,
 bookmarksnumbered=true,
 pdfstartview=FitH,
 hypertexnames=false,
 naturalnames=true,
 % O retângulo do link, e o sublinhado do \linhadocodigo, a meio ponto do
 % texto, e não a 1pt: perto das letras, sem tocar a perna do g e do p.
 pdflinkmargin=0.5pt,
}

\ifthenelse{\boolean{link}}
{}
{\hypersetup{
    % Texto em preto (NBR 14724, 5.1): os links continuam clicáveis, sem cor
    % nem retângulo.
    hidelinks,
    colorlinks=false,
    linkcolor=blue,             % Cor para links internos.
    citecolor=blue,             % Cor para citações referênciais no texto.
    urlcolor=blue,              % Cor para links URL da Internet.
    filecolor=blue,             % Cor para URLs que abrem arquivos locais.
    citebordercolor=0 1 0,      % Cor em RGB
    filebordercolor=0 .5 .5,
    linkbordercolor=1 0 0,
    urlbordercolor=0 1 1,
}}

% Siglas (ADR 0027): glossaries, depois do hyperref, ordenado pelo próprio
% TeX (\makenoidxglossaries), sem makeglossaries nem regra no latexmk.
% A sigla é link para a entrada da lista, invisível com o hidelinks, e o
% leitor que mostra a prévia do link mostra a forma longa; a primeira
% ocorrência, que já a traz, fica sem link (hyperfirst=false). A lista dá
% as páginas de cada sigla, embaixo da forma longa.
\RequirePackage[acronym, nopostdot, nogroupskip, toc=false,
  hyperfirst=false]{glossaries}
\makenoidxglossaries
% Na lista de siglas, 6pt depois da linha das páginas, como depois da linha
% de chamada nas listas de figuras, de códigos e de tabelas
% (listas-com-chamadas.sty), pelo \depoisdaspaginas, que só o estilo siglas
% preenche: o glossário de termos, uma description, fica como está. O
% estilo não redefine o \glossaryentrynumbers, porque o glossaries o volta
% ao de antes do estilo logo depois do \begin{theglossary}
% (\glsresetentrylist). O \kern segura o espaço no fim da célula, de onde o
% \unskip do \@finalstrut da coluna p tiraria um \vskip solto.
\newcommand*{\depoisdaspaginas}{}
\renewcommand*{\glossaryentrynumbers}[1]{%
  \par{\footnotesize p.~#1}\depoisdaspaginas}
\setlength{\glsdescwidth}{.78\textwidth}
\newglossarystyle{siglas}{%
  \setglossarystyle{long}%
  \renewcommand*{\depoisdaspaginas}{\par\vskip6pt\kern\z@}%
  \renewenvironment{theglossary}%
    {\begin{longtable}[l]{@{}p{.18\textwidth}p{\glsdescwidth}@{}}}%
    {\end{longtable}\addtocounter{table}{-1}}}% a longtable conta como tabela

% Link escrito à mão para um trecho do próprio texto:
% \alvotexto{nome} marca o trecho, uma linha acima dele, para o leitor
% chegar ao começo da frase, e \linktexto{nome}{texto} imprime o texto
% como link até lá. O texto fica preto, como os outros links (NBR
% 14724:2024, 5.1), e o leitor de PDF sublinha o link em preto; o
% sublinhado é a borda de baixo da anotação, que não sai na impressão.
% Essa borda fica no fundo da caixa da linha, e o link que quebra de
% linha ganha uma anotação por linha: a linha sem letra que desce da
% linha de base, como "das rodadas", deixava o traço a meio ponto das
% letras, e a com o p ou o g, abaixo deles. Por isso cada palavra do
% texto leva a profundidade do p, invisível, e todo pedaço do link sai
% com o traço na mesma distância. As palavras dentro de chaves, como as
% de um \textbf{...}, ficam sem ela.
\ExplSyntaxOn
\tl_new:N \l__unemat_linktexto_tl
\NewDocumentCommand{\linktexto}{m m}{
  \group_begin:
  \hypersetup{pdfborder={0~0~0.6},pdfborderstyle={/S/U/W~0.6},
    linkbordercolor={0~0~0}}
  \tl_set:Nn \l__unemat_linktexto_tl {#2}
  \tl_replace_all:Nnn \l__unemat_linktexto_tl {~} {\vphantom{p}~}
  \hyperlink{#1}{\vphantom{p}\l__unemat_linktexto_tl\vphantom{p}}
  \group_end:
}
\ExplSyntaxOff
\newcommand*{\alvotexto}[1]{%
  \raisebox{1.2\baselineskip}[0pt][0pt]{\hypertarget{#1}{}}}

% Perguntas de pesquisa (ADR 0046), pelos macros de texto/perguntas.setup:
% \alvopergunta{p1} marca o enunciado na introdução, uma linha acima dele,
% para o leitor chegar ao começo da frase; \pergunta{p1}{QP1}{enunciado}
% imprime o rótulo como link ao enunciado, com ele num balão do pdfcomment
% (botão invisível com /TU). O leitor que não mostra o balão fica com o
% link. No balão, a sigla do enunciado sai pela forma curta, sem gastar a
% primeira ocorrência.
\RequirePackage{pdfcomment}
\pdfstringdefDisableCommands{%
  \def\gls#1{\glsentrytext{#1}}\def\glspl#1{\glsentryplural{#1}}}
\newcommand*{\alvopergunta}[1]{\alvotexto{perg:#1}}
\newcommand*{\pergunta}[3]{\pdftooltip{\hyperlink{perg:#1}{#2}}{#3}}

% Figures
% - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
%\ifpdf
% \RequirePackage[pdftex]{graphicx}
% \DeclareGraphicsExtensions{.jpg, .pdf, .mps, .png}
%\else
% \RequirePackage[dvips]{graphicx}
%\fi
%\RequirePackage[small,bf,up,format=hang,width=.75\textwidth]{caption}
%\renewcommand{\captionfont}{\small\itshape}
%\setlength{\abovecaptionskip}{0.5\abovecaptionskip}
%\setlength{\belowcaptionskip}{0.5\belowcaptionskip}

%% Subfigures
%% - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
\RequirePackage[IT,hang,FIGBOTCAP,TABBOTCAP]{subfigure}
\subfiglabelskip=3pt

%% algorithms
%% - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
\RequirePackage[ruled, algo2e, vlined, portuguese, algochapter]{algorithm2e}
\renewcommand{\listofalgorithmes}{\begingroup
 \tocfile{\listalgorithmcfname}{loa}
 \endgroup}

\usepackage{src_code}

% A linha citada de uma listagem (bin/listagens-org.el, o coderef do Org):
% \linhadocodigo{code:x}{N} imprime "linha N do Código M", e
% \linhadocodigo[linha]{code:x}{N}, "linha N", num link só para a linha,
% sublinhado como o \linktexto. O exportador cerca o minted do bloco de um include
% com :trecho e #+NAME com \listagemalvo, e cada linha numerada ganha a
% âncora <nome>:<linha>, um pouco acima, para a linha não ficar colada no
% alto da tela. O número da linha continua como o texto/latex/src_code.sty
% o escreve.
\let\listagem@numero\theFancyVerbLine
\renewcommand{\theFancyVerbLine}{%
  \ifdefined\listagemalvo
    \raisebox{1.5\normalbaselineskip}[0pt][0pt]{%
      \hypertarget{\listagemalvo:\arabic{FancyVerbLine}}{}}%
  \fi
  \listagem@numero}
\newcommand{\linhadocodigo}[3][]{%
  \ifx\relax#1\relax
    \linktexto{#2:#3}{linha~#3 do \listingname~\ref*{#2}}%
  \else
    \linktexto{#2:#3}{#1~#3}%
  \fi}

% Legendas (NBR 14724:2024, 5.8 e 5.9): nome, número de ordem no texto,
% travessão e título, em espaço simples. A numeração é corrida, como nos
% modelos do curso, e não reinicia a cada seção primária.
\RequirePackage{caption}
% Referências separadas entre si por uma linha em branco de espaço simples
% (NBR 14724:2024, 5.2), e não de 1,5.
\AtBeginBibliography{\setlength{\bibitemsep}{14.5pt}}
% Hifenização de nomes que o padrão quebra errado.
\hyphenation{Type-Script Java-Script}

% Os espaços em volta da ilustração: a NBR 14724:2024 não os fixa, e os
% TCCs, as dissertações e as teses brasileiras do acervo, medidos em
% 2026-11-14, deixam pouco mais de meia linha entre o título e a
% ilustração e cerca de uma linha simples entre ela e a fonte. O skip do
% caption dá o primeiro, cerca de 9 pt de branco com o descendente do
% título (e o \lineskip, fora da borda do código); o \fonte, o segundo,
% cerca de 12 pt, em \small e centrada, igual na
% figura, na tabela e no código, sem o espaço que o minted e o parágrafo
% deixam antes dela.
\captionsetup{labelsep=endash, font={stretch=1}, position=top, skip=7pt}
\newlength{\fonteskip}
\setlength{\fonteskip}{12pt}
\newcommand{\fonte}[1]{%
  \par\removelastskip\nointerlineskip\vspace{\fonteskip}%
  {\centering\small Fonte: #1\par}}
% O fancyvrb, sob o minted, cerca a borda com o \topsep e o \parskip de
% uma lista, e redefine o \topsep ao montá-la (\@listi), por cima de
% qualquer \setlength feito antes; dentro do Código, o espaço fica com o
% skip do caption e o \fonte. O listparameters roda depois que o fancyvrb
% monta a lista e antes do espaço. O listing* é o do :float multicolumn.
\RequirePackage{etoolbox}
\newcommand{\listagem@semlista}{\setminted{listparameters={%
  \setlength{\topsep}{0pt}\setlength{\partopsep}{0pt}%
  \setlength{\parskip}{0pt}}}}
\AtBeginEnvironment{listing}{\listagem@semlista}
\AtBeginEnvironment{listing*}{\listagem@semlista}
\DeclareCaptionListFormat{figura}{\figurename~#2~--}
\DeclareCaptionListFormat{tabela}{\tablename~#2~--}
\DeclareCaptionListFormat{codigo}{\listingname~#2~--}
\captionsetup[figure]{listformat=figura}
\captionsetup[table]{listformat=tabela}
\captionsetup[listing]{listformat=codigo}
\counterwithout{figure}{chapter}
\counterwithout{table}{chapter}

%% Code lists
%% - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
%\RequirePackage{float}
%\floatstyle{ruled}  %%% options: plain, boxed, ruled
%\newfloat{codigo}{htbp}{loc}[chapter] %% numera captions com número de seção.
%\floatname{codigo}{C\'{o}digo}
%\newcommand{\listofcodes}{
% \listof{codigo}{Lista de C\'{o}digos de Programas}
% \phantomsection
% \addcontentsline{toc}{chapter}{Lista de C\'{o}digos de Programas}}
% \newcommand{\listofcodes}{\begingroup
%  \tocfile{Lista de C\'{o}digos de Programas}{loc}
%  \endgroup}

%%======================================================================
%% Declarations
%%======================================================================

%% Page layout
%% - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
% Margens de 3 cm em cima e à esquerda e de 2 cm embaixo e à direita, como os
% modelos do curso (w:pgMar 1701/1134), dentro do limite do regimento (Anexo
% II, item 5). O número da página fica a 2 cm da borda superior, como o
% cabeçalho dos modelos (w:header 1134). As notas \todo vão na margem
% esquerda, com 2,4 cm de largura, nas versões com e sem notas.
\RequirePackage[a4paper, left=3cm, right=2cm, top=3cm, bottom=2cm,
  headheight=14pt, headsep=0.64cm,
  marginparwidth=2.4cm, marginparsep=0.3cm]{geometry}
\setlength{\parindent}{1.5cm}
\addtolength{\skip\footins}{15pt}

%% line spacing
%% - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
\onehalfspacing
\frenchspacing
\clubpenalty=2000
\emergencystretch=20pt
\pretolerance=500
\tolerance=2500
\widowpenalty=2000

%% number of floats per page
%% - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
\renewcommand\floatpagefraction{.7}
\renewcommand\topfraction{.7}
\renewcommand\bottomfraction{.7}
\renewcommand\textfraction{.3}
\setcounter{totalnumber}{10}
\setcounter{topnumber}{10}
\setcounter{bottomnumber}{10}

%% Ambiente para citações diretas longas
%% - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
\newenvironment{citacao}%
  {\begin{spacing}{1.}%
   \small
   \begin{list}{}{%
       \setlength{\listparindent}{0cm}%
       \setlength{\itemindent}{\listparindent}%
       \setlength{\rightmargin}{0cm}%
       \setlength{\leftmargin}{\dimexpr4cm-\@totalleftmargin\relax}%
       \setlength{\parsep}{0pt}}%
    \item\relax}%
  {\end{list}\end{spacing}}
% O #+begin_quote do Org exporta quote: mesma forma da citação longa.
\renewenvironment{quote}{\begin{citacao}}{\end{citacao}}

%% Section titles
%% - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
% \def\mghrulefill#1{\leavevmode\leaders\hrule\@height #1\hfill\kern\z@}

% Seção primária (\chapter): no alto da mancha, à esquerda, 12 pt, negrito e
% caixa alta, o indicativo separado do título por um espaço e a segunda linha
% sob a primeira letra do título (regimento, Anexo II, XI; NBR 6024:2012);
% uma linha em branco de 1,5 antes do texto (NBR 14724:2024, 5.2).
\def\@makechapterhead#1{%
  {\parindent\z@ \raggedright \interlinepenalty\@M
   \normalfont\normalsize\bfseries
   \settowidth{\@tempdima}{\thechapter\space}%
   \hangindent\@tempdima \hangafter\@ne
   \thechapter\space\MakeUppercase{#1}\par\nobreak}%
  \vskip\baselineskip}

\def\@schapter#1{\if@twocolumn
                   \@topnewpage[\@makeschapterhead{#1}]%
                 \else
                   \@makeschapterhead{#1}%
                   \@afterheading
                 \fi}

% Títulos sem indicativo (sumário, listas, resumos, referências): centrados,
% com o destaque da seção primária (NBR 6024:2012).
\def\@makeschapterhead#1{%
  {\parindent\z@ \centering \interlinepenalty\@M
   \normalfont\normalsize\bfseries \MakeUppercase{#1}\par\nobreak}%
  \vskip\baselineskip}

% Destaque do regimento (Anexo II, XI) e do modelo
% modelo-tcc2-unemat-monografia-exemplo.docx: secundária em negrito; da terciária em
% diante, negrito e itálico. Numeradas até a quinária, todas no sumário (NBR 6024 e 6027).
\usepackage{titlesec}
\setcounter{secnumdepth}{4}
\titleformat{\section}[hang]{\normalfont\normalsize\bfseries}{\thesection}{\wordsep}{}
\titleformat{\subsection}[hang]{\normalfont\normalsize\bfseries\itshape}{\thesubsection}{\wordsep}{}
\titleformat{\subsubsection}[hang]{\normalfont\normalsize\bfseries\itshape}{\thesubsubsection}{\wordsep}{}
\titleformat{\paragraph}[hang]{\normalfont\normalsize\bfseries\itshape}{\theparagraph}{\wordsep}{}
\titlespacing*{\section}{0pt}{\baselineskip}{\baselineskip}
\titlespacing*{\subsection}{0pt}{\baselineskip}{\baselineskip}
\titlespacing*{\subsubsection}{0pt}{\baselineskip}{\baselineskip}
\titlespacing*{\paragraph}{0pt}{\baselineskip}{\baselineskip}

%% header and footer
%% - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
\RequirePackage{fancyhdr}
\fancyhf{} % delete current setting for header and footer

\fancyhead[R]{\footnotesize \thepage}
\renewcommand{\headrulewidth}{0pt}

% As páginas pré-textuais são contadas, mas não numeradas (NBR 14724:2024,
% 5.3): o estilo plain, que o \chapter* do sumário e das listas usa, fica
% vazio até o \sumario, que liga o número a partir da Introdução.
\fancypagestyle{plain}{\fancyhf{}}
\newcommand{\@numerarpaginas}{%
  \fancypagestyle{plain}{\fancyhf{}\fancyhead[R]{\footnotesize\thepage}}%
  \pagestyle{fancy}}

% Remove o recuo do parágrafo nos rodapés
\usepackage[hang,flushmargin]{footmisc}

\RequirePackage{etoolbox}

% Apêndices: "APÊNDICE A – TÍTULO", centrado e com o destaque da seção
% primária, no texto e no sumário (NBR 14724:2024, 4.2.3.3).
\newcommand{\apendices}{%
  \cleardoublepage
  \appendix
  \def\@makechapterhead##1{%
    {\parindent\z@ \centering \interlinepenalty\@M
     \normalfont\normalsize\bfseries
     \MakeUppercase{\appendixname}\space\thechapter\space--\space\MakeUppercase{##1}\par\nobreak}%
    \vskip\baselineskip}%
  \addtocontents{toc}{%
    \protect\renewcommand*{\protect\cftchappresnum}{\protect\MakeUppercase{\appendixname}\space}%
    \protect\renewcommand*{\protect\cftchapaftersnum}{\space--}%
    \protect\settowidth{\protect\cftchapnumwidth}{\protect\bfseries\protect\MakeUppercase{\appendixname}\space M\space--\space}}%
}

\renewcommand\chapter{\if@openright\cleardoublepage\else\clearpage\fi
  \@mkboth{}{}
  \thispagestyle{plain}
  \global\@topnum\z@
  \@afterindentfalse
  \secdef\@capitulo\@schapter}

% A linha de cada seção primária no sumário sai em caixa alta, como o título
% no texto (NBR 6027:2012): o título curto, que vai para o sumário, chega ao
% \@chapter já em caixa alta; nos marcadores do PDF, como foi escrito.
% Cada seção primária define de novo as siglas na primeira ocorrência
% (\glsresetall), pela regra de texto/AGENTS.md (ADR 0027); os termos do
% glossário, que não têm definição a repetir, ficam de fora.
\def\@capitulo[#1]#2{\glsresetall[\acronymtype]
  \@chapter[\texorpdfstring{\MakeUppercase{#1}}{#1}]{#2}}

%% table of contents
%% - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
% Sumário (NBR 6027:2012): os indicativos alinhados à esquerda, os títulos
% alinhados pela margem do indicativo mais extenso e com o destaque que têm
% no texto. Os elementos pré-textuais ficam fora dele.
\RequirePackage[titles,subfigure]{tocloft}
% As páginas que citam cada figura, código e tabela, nas listas; depois do
% tocloft, que não instala os ganchos dele no \@starttoc se esse comando já
% mudou.
\RequirePackage{listas-com-chamadas}
\setcounter{tocdepth}{4}
\newlength{\@indicativo}
\settowidth{\@indicativo}{\normalsize\bfseries 0.0.0.0.0\space}
\renewcommand{\cftdotsep}{2}
\renewcommand{\cftchapleader}{\normalfont\cftdotfill{\cftdotsep}}
\renewcommand{\cftchappagefont}{\normalfont}
\setlength{\cftbeforechapskip}{0pt}
\renewcommand{\cftchapfont}{\bfseries}
\renewcommand{\cftsecfont}{\bfseries}
\renewcommand{\cftsubsecfont}{\bfseries\itshape}
\renewcommand{\cftsubsubsecfont}{\bfseries\itshape}
\renewcommand{\cftparafont}{\bfseries\itshape}
\cftsetindents{chapter}{0pt}{\@indicativo}
\cftsetindents{section}{0pt}{\@indicativo}
\cftsetindents{subsection}{0pt}{\@indicativo}
\cftsetindents{subsubsection}{0pt}{\@indicativo}
\cftsetindents{paragraph}{0pt}{\@indicativo}

% Listas de ilustrações e de tabelas (NBR 14724:2024, 4.2.1.9): cada linha
% com o nome, o número, o travessão e o título. O nome entra pelo listformat
% do caption, e a coluna cabe "Código 99 –".
\newlength{\@nomenalista}
\settowidth{\@nomenalista}{Código 99 --\space}
\cftsetindents{figure}{0pt}{\@nomenalista}
\cftsetindents{table}{0pt}{\@nomenalista}
\setlength{\cftbeforefigskip}{0pt}
\setlength{\cftbeforetabskip}{0pt}
% A lista de códigos (newfloat, do minted) usa o mesmo formato da de figuras.
\AtBeginDocument{\let\l@listing\l@figure}

% Link na entrada inteira, no sumário e nas listas: o hyperref liga só o
% indicativo e o título (linktoc=section), e o clique nos pontos ou no
% número da página não leva a lugar nenhum. Aqui o link abre antes do
% indicativo e fecha no \cft<nível>afterpnum do tocloft, que vem depois do
% número da página e antes do \par; o pdfTeX e o LuaTeX partem o link em
% um retângulo por linha, e o título que quebra fica ligado em todas as
% linhas, com os pontos e o número da última. O \Hy@toclinkstart abre um
% grupo que o \Hy@toclinkend fecha, e o tocloft compõe o título dentro de
% {\cft<nível>font #1}: o link abre depois de um \egroup que fecha esse
% grupo, e um \bgroup o reabre com a mesma fonte, para o link abrir e
% fechar no mesmo nível. Os tipos de entrada fora da tabela
% @linkinteiro@<tipo> abaixo ficam com o link do hyperref, só no título:
% a parte, por exemplo, que o tocloft compõe noutra forma. O \contentsline
% segue o do hyperref, sem o \Hy@linktoc: a opção linktoc deixa de valer.
% O hyperref define o dele ao carregar, antes daqui; o \AtBeginDocument
% mantém este depois de um pacote carregado mais tarde que o redefina ao
% carregar. Com o \contentsline do kernel (\DocumentMetadata, que deixa
% definido o \hyper@nopatch@toc), nada muda.
\newif\if@linkdaentrada
\newcommand*{\@fechalinkdaentrada}{%
  \if@linkdaentrada
    \global\@linkdaentradafalse
    \Hy@toclinkend
  \fi}
\@for\@tempa:=chap,sec,subsec,subsubsec,para,subpara,fig,tab\do{%
  \expandafter\g@addto@macro\csname cft\@tempa afterpnum\endcsname
    {\@fechalinkdaentrada}}
% O tipo da entrada e o nível do tocloft que o compõe.
\@namedef{@linkinteiro@chapter}{chap}
\@namedef{@linkinteiro@section}{sec}
\@namedef{@linkinteiro@subsection}{subsec}
\@namedef{@linkinteiro@subsubsection}{subsubsec}
\@namedef{@linkinteiro@paragraph}{para}
\@namedef{@linkinteiro@subparagraph}{subpara}
\@namedef{@linkinteiro@figure}{fig}
\@namedef{@linkinteiro@table}{tab}
\@namedef{@linkinteiro@listing}{fig}
\AtBeginDocument{%
  \@ifundefined{hyper@nopatch@toc}{%
    \def\contentsline#1#2#3#4{%
      \begingroup
        \Hy@safe@activestrue
      \edef\x{\endgroup
        \def\noexpand\Hy@tocdestname{#4}%
      }\x
      \ifx\Hy@tocdestname\@empty
        \csname l@#1\endcsname{#2}{#3}%
      \else\ifcsname @linkinteiro@#1\endcsname
        \edef\@nivelcft{\csname @linkinteiro@#1\endcsname}%
        \csname l@#1\endcsname{%
          \egroup
          \global\@linkdaentradatrue\Hy@toclinkstart
          \bgroup\csname cft\@nivelcft font\endcsname#2}{#3}%
      \else
        \csname l@#1\endcsname{\Hy@toclinkstart{#2}\Hy@toclinkend}{#3}%
      \fi\fi}%
  }{}%
}

%% theorems environments
%% - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
\renewcommand{\theequation}{\thechapter-\arabic{equation}}
\newtheorem{definition}{Defini\c{c}\~{a}o}[chapter]
\newtheorem{theorem}[definition]{Teorema}
\newtheorem{corollary}[definition]{Corol\'{a}rio}
\newtheorem{lemma}[definition]{Lema}
\newtheorem{proposition}[definition]{Proposi\c{c}\~{a}o}
\newtheorem{comment}[definition]{Observa\c{c}\~{a}o}
\newenvironment{proof}{\par \noindent \textit{Prova}.}{\hfill $\Box$\newline}

%% itemize environment
%% - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
\RequirePackage{enumitem}
% Listas como as alíneas da NBR 6024:2012 e de Garcia (2010): o marcador ou
% o rótulo recuado da margem, como o parágrafo, e a segunda linha do item
% sob a primeira letra do texto dele.
\setlist{noitemsep}
\setlist[itemize]{labelindent=\parindent, leftmargin=*}
\setlist[enumerate]{labelindent=\parindent, leftmargin=*}
\setlist[description]{labelindent=\parindent, leftmargin=\parindent,
  itemindent=0pt, labelwidth=0pt, labelsep=0.5em, style=standard}

\renewcommand{\cleardoublepage}{
 \clearpage\if@twoside \ifodd\c@page\else
 \thispagestyle{empty}
 \hbox{}\newpage\if@twocolumn\hbox{}\newpage\fi\fi\fi}
 
%%======================================================================
%% Pre-textual elements
%%======================================================================
\makeatletter

\newcommand{\margem}[1]{\hspace{0.5cm}\begin{minipage}[top]{13.0cm}#1\end{minipage}}
\newcommand{\textoC}[2]{\begin{center}\linespread{#1}#2\end{center}}
% O título, centrado numa medida de \larguradotitulo, para escolher onde ele
% quebra sem mexer no subtítulo, que segue na largura do texto; em
% \tamanhodotitulo, quando o documento o dá, e no corpo do texto, senão.
\newcommand{\textoT}[1]{\begin{center}\@tamanhodotitulo%
 \leftskip=\dimexpr(\textwidth-\@larguradotitulo)/2\relax plus 1fil%
 \rightskip=\leftskip#1\end{center}}
% Título e subtítulo da capa, da folha de rosto e da folha de aprovação, em um
% lugar só: os tamanhos, a largura e o vão vêm do documento (\tamanhodotitulo,
% \tamanhodosubtitulo, \larguradotitulo e \vaodosubtitulo). O \addvspace toma o
% lugar do espaço do center, e o \nointerlineskip tira a entrelinha que o TeX
% somaria a ele, para o vão ser o branco pedido. A caixa é a que o documento
% escreve, nas três folhas, como na capa de Machado (2015), e não as letras
% versais que o regimento, Anexo II, II, pede na folha de rosto (ADR 0026).
\newcommand{\@blocodotitulo}{%
 \textoT{\textbf{\@titulo}}%
 \ifthenelse{\equal{\@subtitulo}{}}{}{%
  \addvspace{\@vaodosubtitulo}%
  \textoC{1}{\nointerlineskip\@tamanhodosubtitulo\textbf{\@subtitulo}}}}
\newcommand{\textoF}[1]{\begin{minipage}[top]{12.0cm}#1\end{minipage}}
\newcommand{\textoD}[1]{\margem{\begin{flushright}#1\end{flushright}}}
\newcommand{\margemD}[1]{\hspace{3.5cm}\begin{minipage}[top]{10cm}#1\end{minipage}}

%% Capa
%% - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
% Fonte de 12 pt na capa, com o cabeçalho (regimento, Anexo II, item 3, e
% NBR 14724:2024, 5.1, que a recomenda para todo o texto, inclusive a capa),
% menos no título e no subtítulo, nos tamanhos que o documento der; só os
% itens do Anexo II, I: instituição, autor, título, subtítulo, local e ano.
%
% O cabeçalho é uma linha só, com o brasão do estado, as linhas do texto e o
% da UNEMAT centrados juntos: os brasões ficam junto do texto, como na tese
% de Machado (2015), em vez de presos às margens; aqui, a \vaodobrasao dele
% e no meio da altura das linhas. Os dois brasões vão em caixas da largura
% do mais largo, para o texto ficar no meio da mancha. Com a altura, 1,85 cm,
% e o vão, 0,1 cm, o cabeçalho cabe na mancha com a secretaria numa linha só,
% a mais larga, em 12 pt (escolha do autor), e nenhum dos dois cresce 0,01 cm
% sem passar dela; o bloco de cinco linhas, a 15 pt, fica mais alto que os
% brasões. O estado, a secretaria e o departamento entram só quando o
% documento os dá.
%
% A caixa segue a da capa de Machado (2015), já que o regimento, Anexo II,
% I, não a fixa para a capa: o cabeçalho em versalete, com as maiúsculas em
% 12 pt e as outras letras menores; o autor, o título e o subtítulo como o
% documento os escreve, em Title Case; e o local com a sigla do estado,
% separada por hífen, como nos endereços dos Correios ("Barra do Bugres -
% MT"). Entre o local e o ano, \vaodolocal a mais que a entrelinha
% simples, abaixo dos 19,5 pt de uma linha à outra na capa dela.
\def\estado#1{\def\@estado{#1}}                 \estado{}
\def\secretaria#1{\def\@secretaria{#1}}         \secretaria{}
\def\siglaestado#1{\def\@siglaestado{#1}}       \siglaestado{}
\newlength{\alturadobrasao}\setlength{\alturadobrasao}{1.85cm}
\newlength{\vaodolocal}\setlength{\vaodolocal}{3pt}
% O local e o ano, iguais na capa e na folha de rosto (ADR 0026).
\newcommand{\@localeano}{\textoC{1}{%
 \@cidade\ifx\@siglaestado\@empty\else\ - \@siglaestado\fi
 \\[\vaodolocal] \@ano}}
\newlength{\vaodobrasao}\setlength{\vaodobrasao}{0.1cm}
\newlength{\@larguradobrasao}
\newsavebox{\@brasaoesquerdo}
\newsavebox{\@brasaodireito}
\def\@linhasdacapa{}
\newcommand{\@poelinhadacapa}[1]{%
 \ifx#1\@empty\else
  \ifx\@linhasdacapa\@empty\else\g@addto@macro\@linhasdacapa{\\}\fi
  \g@addto@macro\@linhasdacapa{#1}%
 \fi}
\newcommand{\@nomeio}[1]{$\vcenter{\hbox{#1}}$}
\newcommand{\@cabecalhodacapa}{%
 \gdef\@linhasdacapa{}%
 \@poelinhadacapa\@estado
 \@poelinhadacapa\@secretaria
 \@poelinhadacapa\@universidade
 \@poelinhadacapa\@unidade
 \@poelinhadacapa\@departamento
 \sbox{\@brasaoesquerdo}{\includegraphics[height=\alturadobrasao]{img/brasao/mt_cor.png}}%
 \sbox{\@brasaodireito}{\includegraphics[height=\alturadobrasao]{img/brasao/unemat_cor.png}}%
 \setlength{\@larguradobrasao}{\wd\@brasaoesquerdo}%
 \ifdim\wd\@brasaodireito>\@larguradobrasao
  \setlength{\@larguradobrasao}{\wd\@brasaodireito}\fi
 \par\noindent\makebox[\linewidth]{%
  \makebox[\@larguradobrasao][r]{\@nomeio{\usebox{\@brasaoesquerdo}}}%
  \hspace{\vaodobrasao}%
  {\fontsize{12}{15}\selectfont\scshape
   \begin{tabular}{@{}c@{}}\@linhasdacapa\end{tabular}}%
  \hspace{\vaodobrasao}%
  \makebox[\@larguradobrasao][l]{\@nomeio{\usebox{\@brasaodireito}}}}\par}
\newcommand{\capa}{%
 \ifpdf
  \pdfbookmark[0]{Elementos Pré-Textuais}{pretexto}
  \pdfbookmark[1]{Capa}{pretexto.1}
 \fi
 % O título dos metadados leva o subtítulo; os dois pontos entre eles ficam
 % no fim do \titulo, como na capa.
 \ifthenelse{\equal{\@subtitulo}{}}%
  {\hypersetup{pdftitle={\@titulo}}}%
  {\hypersetup{pdftitle={\@titulo\space\@subtitulo}}}%
 \hypersetup{
  pdfauthor={\@autor},
  pdfsubject={\@concentracao}
 }

 \modelo%
 \singlespacing%
 \begin{titlepage}%
  \@cabecalhodacapa%
  % Os pesos deixam o mesmo branco do cabeçalho ao autor e do autor ao
  % título, medido na tinta; com 3 e 4, o primeiro saía 1,4 cm menor.
  % Mudar o tamanho do título ou do autor pede medir de novo.
  \vspace*{\stretch{3.78}}%
  \@nomedoautor%
  \vspace*{\stretch{3.22}}%
  \@blocodotitulo%
  \vspace*{\stretch{9}}%
  \@localeano%
 \end{titlepage}%
 \onehalfspacing%
 \normalfont%
}%


%% Autorização para publicação na Internet
%% - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
\newcommand{\publica}{\includepdf[pages={1},templatesize={250mm}{297mm}]{./pre/AutorizacaoPublicacao.pdf}}

%% Natureza do trabalho
%% - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
% Tipo, objetivo, instituição e linha de pesquisa (o \concentracao, que o
% regimento, Anexo II, II, chama de área de concentração), em espaço
% simples, do
% meio da mancha até a margem direita (NBR 14724:2024, 5.2), na folha de
% rosto e na de aprovação; o argumento entra no fim do bloco, como a
% orientação na folha de rosto. O trabalho se apresenta à unidade, e não ao
% curso, para o grau, e não o título, de bacharel; o "à" pede uma unidade
% de nome feminino, como a Faculdade.
\newcommand{\@natureza}[1]{%
 \par\hfill\begin{minipage}[t]{.5\textwidth}%
  \singlespacing\raggedright
  Trabalho de Conclus\~ao de Curso apresentado \`a \@unidade\ da
  \@universidade\ -- \@uni, como requisito parcial para obten\c c\~ao do
  grau de Bacharel em \@programa.%
  % A linha de pesquisa fica fora do PDF, por escolha do autor, e só aqui,
  % no fonte; para mostrá-la, tire os comentários das duas linhas abaixo.
  % \ifthenelse{\equal{\@concentracao}{}}{}{%
  %  \par\medskip \textit{Linha de pesquisa:} \@concentracao.}%
  #1%
 \end{minipage}\par}

%% Folha de rosto
%% - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
% Na ordem e na forma do regimento (Anexo II, II): autor em negrito no alto
% da mancha, a 3 cm da borda; título e subtítulo em negrito; autor, título e
% subtítulo na caixa da capa, e não em caixa alta (ADR 0026); natureza;
% orientador; local e ano, como na capa, e não o local em caixa alta (ADR
% 0026). O orientador
% entra no bloco da natureza, alinhado à esquerda dele, como nos modelos do
% curso e na amostra de Arquitetura e Urbanismo, e não centrado na mancha.
\newcommand{\rosto}{%
 \ifpdf
  \pdfbookmark[1]{Folha de Rosto}{pretexto.3}
 \fi
 \singlespacing%
 \@nomedoautor%
 \vspace*{\stretch{3}}%
 \@blocodotitulo%
 \vspace*{\stretch{3}}%
 \@natureza{%
  \par\bigskip
  \ifthenelse{\equal{\@orientador}{}}
   {\textbf{Orientadora:} Prof.ª \@orientadora}%
   {\textbf{Orientador:} Prof. \@orientador}%
  \ifthenelse{\equal{\@coorientador}{}}
   {\ifthenelse{\equal{\@coorientadora}{}}
    {}
    {\par\smallskip \textbf{Coorientadora:} Prof.ª \@coorientadora}}
   {\par\smallskip \textbf{Coorientador:} Prof. \@coorientador}}%
 \vspace*{\stretch{7}}%
 \@localeano%
 \onehalfspacing%
 \normalfont%
 \clearpage%
}

%% Folha de aprovação
%% - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
% Regimento, Art. 26 e Anexo II, III: título e subtítulo, local e data da
% aprovação, nome, assinatura e instituição de cada membro da banca. A banca
% vem de \examinadorUm e \examinadorDois no tcc.tex; sem nome, a linha
% fica para preencher.
\def\examinadorUm#1#2{\def\@examinadorUm{#1}\def\@instexaminadorUm{#2}}
\def\examinadorDois#1#2{\def\@examinadorDois{#1}\def\@instexaminadorDois{#2}}
\examinadorUm{}{}
\examinadorDois{}{}
\newcommand{\@assinatura}[3]{%
 \vspace*{\stretch{1}}%
 \textoC{1}{\rule{.7\textwidth}{0.5pt}\\
  \ifthenelse{\equal{#1}{}}{\phantom{Prof.}}{#1}\\
  \ifthenelse{\equal{#2}{}}{}{#2\\}%
  #3}}
\newcommand{\aprovacao}{%
 \ifpdf
  \pdfbookmark[1]{Folha de Aprovação}{pretexto.4}
 \fi
 \singlespacing%
 \@nomedoautor%
 \vspace*{\stretch{1}}%
 \@blocodotitulo%
 \vspace*{\stretch{1}}%
 \@natureza{}%
 \vspace*{\stretch{1}}%
 \textoC{1}{\@cidade, \rule{1cm}{0.5pt} de \rule{3cm}{0.5pt} de \rule{1.5cm}{0.5pt}.}%
 \vspace*{\stretch{1}}%
 \textoC{1}{\textbf{BANCA EXAMINADORA}}%
 \ifthenelse{\equal{\@orientador}{}}
  {\@assinatura{Prof.ª \@orientadora}{Orientadora e presidente da banca}{\@universidade}}
  {\@assinatura{Prof. \@orientador}{Orientador e presidente da banca}{\@universidade}}%
 \@assinatura{\@examinadorUm}{}{\@instexaminadorUm}%
 \@assinatura{\@examinadorDois}{}{\@instexaminadorDois}%
 \vspace*{\stretch{1}}%
 \onehalfspacing%
 \normalfont%
 \clearpage%
}

%% Direitos autorais
%% - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
\newcommand{\direitos}[1]{
 \ifpdf
  \pdfbookmark[1]{Direitos Autorais}{pretexto.5}
 \fi
 \singlespacing\arial%
 \margem{\normalfont \normalsize Todos os direitos reservados. \'{E} proibida
  a reprodu\c{c}\~{a}o total ou parcial do trabalho sem autoriza\c{c}\~{a}o da
  universidade, do autor e do orientador(a).}%
 \vspace*{\stretch{2}}%
 \par%
 \margem{\arial \textbf{\@autor}}%
 \vspace*{\stretch{0.2}}%
 \par%
 \margem{\normalfont #1}%
 \clearpage\onehalfspacing\normalfont%
}

%% dedicatoria
%% - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
\newenvironment{dedicatoria}{
 \ifpdf
  \pdfbookmark[1]{Dedicatória}{pretexto.6}
 \fi
 \normalfont\vspace*{\stretch{1}}
}{\clearpage}

%% Agradecimentos
%% - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
\newenvironment{agradecimentos}{
 \ifpdf
  \pdfbookmark[1]{Agradecimentos}{pretexto.7}
 \fi
 \@makeschapterhead{Agradecimentos}
}{\clearpage}

%% Resumo e abstract
%% - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
% NBR 6028:2021: parágrafo único e, logo abaixo, "Palavras-chave:" com os
% termos separados por ponto e vírgula e terminados por ponto, que o
% ambiente acrescenta. Espaço 1,5 (regimento, Anexo II, VII). Sem a
% referência do trabalho no topo, opcional quando o resumo está no próprio
% documento.
\newenvironment{resumo}{%
 \ifpdf
  \pdfbookmark[1]{Resumo}{pretexto.8}
 \fi
 \@makeschapterhead{Resumo}%
 \onehalfspacing\noindent\ignorespaces
}{%
 \par\vspace{\baselineskip}%
 \noindent Palavras-chave: \@chaves.%
 \clearpage
}

\renewenvironment{abstract}{%
 \ifpdf
  \pdfbookmark[1]{Abstract}{pretexto.9}
 \fi
 \begin{otherlanguage}{english}%
 \@makeschapterhead{Abstract}%
 \onehalfspacing\noindent\ignorespaces
}{%
 \par\vspace{\baselineskip}%
 \noindent Keywords: \@keys.%
 \end{otherlanguage}%
 \clearpage
}

%% Epígrafe
%% - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
\newcommand{\epigrafe}[3]{%
  \ifpdf
   \pdfbookmark[1]{Epígrafe}{pretexto.10}
  \fi
  \thispagestyle{empty}\singlespacing\normalfont%
  \vspace*{\stretch{1}}\par%
  \begin{quotation}%
  #1%
  \par%
  \begin{flushright}
  \textbf{#2}, \\ \textit{#3}.
  \end{flushright}%
  \end{quotation}%
  \onehalfspacing
  \clearpage%
}

%% Sumário
%% - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
%% The \IfSubStringInString command is based on H. Harders "substr" class.
%%
%% expands the first and second argument with
%% \protected@edef and calls #3 with them:
\newcommand\su@ExpandTwoArgs[3]{%
  \protected@edef\su@SubString{#1}%
  \protected@edef\su@String{#2}%
  \expandafter\expandafter\expandafter#3%
  \expandafter\expandafter\expandafter{%
    \expandafter\su@SubString\expandafter
  }\expandafter{\su@String}%
}
%%
%% tests if #1 in #2. If yes execute #3, else #4
\newcommand*\IfSubStringInString[2]{%
  \su@ExpandTwoArgs{#1}{#2}\su@IfSubStringInString
}
%%
\newcommand*\su@IfSubStringInString[2]{%
  \def\su@compare##1#1##2\@nil{%
    \def\su@param{##2}%
    \ifx\su@param\@empty
      \expandafter\@secondoftwo
    \else
      \expandafter\@firstoftwo
    \fi
  }%
  \su@compare#2#1\@nil
}
%%
% Listas de ilustrações (figuras, códigos, algoritmos) e de tabelas, nesta ordem e sem número de página
% (NBR 14724:2024, 4.2.1). Opções: fig, tab, alg e cod, em qualquer
% combinação. A lista de siglas vem depois, pelo \siglas, e o sumário por
% último, pelo \sumario.
\newcommand{\tabelas}[1][]
{
\begingroup\hypersetup{linkcolor=black}%
\singlespacing%
% Com a numeração corrida, sem o espaço que cada \chapter põe nas listas.
\renewcommand{\addvspace}[1]{}%
\IfSubStringInString{fig}{#1}
 {\listoffigures\clearpage
 }{}
\IfSubStringInString{cod}{#1}
 {\listoflistings\clearpage
 }{}
\IfSubStringInString{alg}{#1}
 {\listofalgorithmes\clearpage
 }{}
\IfSubStringInString{tab}{#1}
 {\listoftables\clearpage
 }{}
\endgroup
\onehalfspacing
}

% Lista de siglas: as siglas marcadas no texto com \gls, \glspl ou \acrshort
% (glossaries, entradas em texto/latex/siglas.tex), em ordem alfabética.
\newcommand{\siglas}{%
 \begingroup\singlespacing
 \printnoidxglossary[type=\acronymtype, style=siglas, title={Lista de siglas}]%
 \endgroup
 \clearpage}

% Glossário, pós-textual e entre as Referências e os apêndices (NBR
% 14724:2024, 4.2.3.2): os termos marcados no texto com \gls ou \glspl
% (entradas em texto/latex/glossario.tex), em ordem alfabética, cada um com as
% páginas em que aparece. A opção toc=false do pacote vale para todos os
% glossários, e a entrada do sumário se escreve aqui. O ambiente termos é a
% lista description com outro nome, para o paragrafos.sty, que numera os itens
% da description, não numerar as entradas.
\newenvironment{termos}{\description}{\enddescription}
\newglossarystyle{termos}{%
  \setglossarystyle{list}%
  \renewenvironment{theglossary}{\begin{termos}}{\end{termos}}}
\newcommand{\glossario}{%
 \cleardoublepage
 \phantomsection
 \addcontentsline{toc}{chapter}{GLOSSÁRIO}%
 \printnoidxglossary[type=main, style=termos, title={Glossário}]%
}

% Sumário, o último elemento pré-textual (NBR 6027:2012). Depois dele, a
% página passa a mostrar o número, e as siglas voltam a expandir na primeira
% ocorrência, caso o resumo tenha usado alguma.
\newcommand{\sumario}{%
 \ifpdf
  \pdfbookmark[0]{Sumário}{sumario}
 \fi
 \clearpage\singlespacing%
 {\hypersetup{linkcolor=black}\tableofcontents}%
 \clearpage%
 \normalfont\onehalfspacing
 \glsresetall[\acronymtype]
 \@numerarpaginas
}

\makeatother


%%======================================================================
%% unemat-comp Class Delayed Codes
%%======================================================================
\AtBeginDocument{%
  \author{\LARGE \arial \autor}%
  \title{\Huge \arial \titulo}%
  \date{\large \arial \data}%
  \pagestyle{empty}%
  }
\AtEndDocument{%
  \label{endpage}%
  }


%% Local Variables:
%% mode: LaTeX
%% End:
\endinput
%%======================================================================
%% End of file unemat-comp.cls'.
%%======================================================================
