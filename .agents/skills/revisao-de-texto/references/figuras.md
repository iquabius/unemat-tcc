# Regras de layout das figuras em TikZ

A figura em TikZ do texto usa as cores e os estilos do `texto/latex/tcc.tex`,
menos o estilo que só ela usa (regra 1),
cabe nos 16 cm do texto, se monta numa grade de caixas de altura fixa
(os 15,6 cm da regra 3 são das figuras do delineamento), e compila num protótipo, medida no log e vista em
cinza, antes de ir ao `.org`. Regras aprovadas pelo autor em 26/10/2026,
depois da revisão de design das figuras do delineamento
(a `fig:cadeia-e-rodadas`, que saiu do texto, e a
`fig:interfaces-por-rodada`, que em 16/11/2026 está em
`texto/comparacao.org`, como a `fig:grade-do-nucleo`). A regra curta está no
`texto/AGENTS.md` (item da figura em TikZ); aqui ficam as regras, o
porquê e a medida de cada uma. A grade, a altura fixa, a paleta e os
tipos são das grades e das figuras do delineamento; a figura adaptada
de uma fonte segue a original, com as regras da seção "A figura
adaptada de uma fonte".

## As regras

As primeiras medidas são de 26/10/2026, num protótipo com o preâmbulo
do trabalho (seção "O protótipo"); 1 cm = 28,45 pt.

1. **Estilos num lugar só.** As cores e os estilos TikZ que mais de uma
   figura usa ficam no `texto/latex/tcc.tex`, e a figura só cita os
   nomes; o estilo que uma figura só usa pode ficar na abertura do
   `tikzpicture` dela, como o `tabela`, o `marca` e o `corte` da
   `fig:interfaces-por-rodada`, com o comando `\corte` definido logo
   antes do `tikzpicture` (decisão do autor de 16/11/2026). No
   preâmbulo ficam os estilos das figuras de `texto/modelos.org`
   (`vanroy`, `bainomugisha`, `propagacao`, `bolinhas`, `estados` e
   `ciclo`) e, das grades, o estilo `grade` e, dentro dele, `celulas`, `tec`, `nucleo`, as
   larguras `largo`, `maislargo`, `medio` e `estreito`, as setas
   `primeiras` e `terceira`, a ligação `leitura`, `linha`, `divisa`,
   `cantoimp`, `cantodec`, os rótulos dos eixos e a `amostra` da legenda;
   os comandos `\nagrade`, `\nagradecom` e `\iconegrade`; as cores
   `cornucleo`, `corfaixa`, `corcantoimp` e `corcantodec`. O estilo `delineamento` (`imp`, `gra`, `rer`,
   `caixa`, `seta`, `ramo` e `cadeia`), os comandos `\tecnologia`,
   `\imperativo`, `\granular` e `\rerender` e as cores dos três modelos
   (`corgrafite`, `corocre` e `corroxo`, com os nomes `corimperativo`,
   `corgranular` e `correrender`), sem figura do texto que os usasse
   desde 01/11/2026, saíram do preâmbulo depois da v0.13, em ae3b3017d
   ("Tira do tcc.tex as cores e os comandos dos três modelos antigos").
   Nenhuma figura redefine cor. Por quê:
   com a cor definida em cada figura, a troca de paleta muda uma figura
   e esquece a outra, e figuras de capítulos diferentes usam o mesmo
   código de cor.
2. **Largura.** A grade de colunas das figuras do delineamento tem 15,6 cm
   (regra 3), e a figura
   inteira, com as bordas e os rótulos, cabe no `\textwidth` de 16 cm
   (455,24 pt), medida pelo `\sbox` no protótipo; as duas figuras do
   delineamento medem 447,3 pt (15,72 cm). Nenhum nó com `text width`
   vazio para alinhar texto à direita. Por quê: o log do trabalho não
   acusa a figura que passa da margem, embora o do protótipo acuse. A da
   introdução passava 6,6 pt (461,9 pt), e a de cases.org 3,3 pt, sem
   nenhum *overfull* no log do trabalho; o excesso era o vazio à esquerda
   dos rótulos das rodadas, num `text width=2.5cm` alinhado à direita.
3. **Grade.** Nas grades e nas figuras do delineamento, e não na figura
   adaptada de uma fonte (seção "A figura adaptada de uma fonte"),
   colunas de largura igual, pela `matrix` do TikZ: 2,72 cm
   com 0,5 cm entre elas, cinco colunas em 15,6 cm, a largura em que o
   "Web Component" em negrito (2,53 cm) cabe numa linha; a faixa cobre as
   cinco, com o rótulo sob a primeira e o conteúdo sob as outras. Posição
   pela matriz ou a partir da âncora de um nó (`|-`, `-|`, `xshift` sobre
   `wc.west`), nunca por coordenada solta (`at (2,1)`), e distância pelo
   estilo. Por quê: com a posição solta, os
   rótulos das rodadas terminavam em x = −38,4 pt, as faixas começavam em
   −34,8 e as caixas em −36,2, e as faixas ficavam 2,8 pt mais estreitas
   que a fileira das caixas (365,5 contra 368,3 pt): nada se alinhava
   numa coluna. As cinco colunas iguais são das figuras do delineamento;
   na grade, cada coluna tem a largura da caixa mais larga dela (`largo`,
   `maislargo`, `medio` e `estreito`, com o porquê no comentário do
   `texto/latex/tcc.tex`), e a posição pela matriz vale igual.
4. **Altura fixa por fileira.** Nas grades e nas figuras do
   delineamento, e não na figura adaptada, o conteúdo de cada caixa,
   rótulo e faixa
   vai em espaços de altura fixa (o `\parbox` com a altura no segundo
   argumento opcional, como o `[c][20.4pt][t]` do `\nagradecom`, de
   10/11/2026), com o
   mesmo alinhamento em todas as caixas da fileira: todas com a mesma
   altura e as mesmas linhas de base. O nome cabe em duas linhas, e o subtítulo em duas; a altura é
   a do conteúdo mais longo, conferida no log. Por quê: com a altura
   tirada da quantidade de texto, as caixas da cadeia mediam de 40,6 pt
   (React) a 76,9 pt (Web Component com *signals*), centradas, com topo e
   base variando 18 pt para cada lado, e as células do ecossistema de
   37,8 a 65,3 pt. O olho ia à caixa maior, que não era a mais importante,
   e a fileira não se lia como fileira.
5. **Quebra escrita.** Dentro de caixa, faixa e rótulo não há hifenização
   (`\hyphenpenalty=10000`), e a quebra que o texto pede se escreve entre
   itens ou sintagmas (`\\`, `·`), nunca no meio de uma palavra. Numa
   célula da `matrix`, `\par` no lugar de `\\`, que encerraria a linha da
   matriz. Por quê: o TeX quebrava "tec-/nologias" e "API nova da/
   plataforma" nas faixas das rodadas, numa coluna estreita demais para a
   hifenização da prosa.
6. **Identificador inteiro.** Nome de pacote, de API ou de arquivo em
   `\ttfamily`, sem quebra, ou quebrado só depois da barra
   (`/\allowbreak`); o que não cabe na coluna vai para uma tabela. Por
   quê: "`react-use-`/`websocket`", quebrado à mão, deixava o leitor sem
   saber se o hífen era do nome, e a célula do Solid ganhava cinco linhas
   e chegava a 0,9 pt da borda da terceira faixa. Em
   `\scriptsize\ttfamily`, `react-use-websocket` mede 2,72 cm e
   `@solid-primitives/websocket` 3,87 cm, mais que os 2,58 cm de texto de
   uma coluna da grade: as bibliotecas foram para uma tabela, que depois
   saiu do texto.
7. **Setas visíveis e iguais.** Vão de pelo menos 0,5 cm entre as caixas
   de uma fileira e de pelo menos 0,35 cm (10 pt) entre fileiras, para o corpo da
   seta aparecer além da ponta (de 5 pt, e de 7 pt nas setas
   `primeiras` da grade); o vão menor entre fileiras baixa
   a grade do núcleo (decisão do autor em 10/11/2026); as setas de uma
   fileira com o mesmo comprimento, pela distância do estilo; traço
   próprio para o que não é passo (o ramo, tracejado). Por quê: o vão
   entre as caixas da cadeia era de 1,56 pt, a ponta cobria a seta
   inteira, e o sentido da cadeia só se lia pelos rótulos; as setas que
   descem das faixas das rodadas mediam 10,6, 7,5 e 8,7 pt; o ramo do Lit
   tinha a seta dos passos e se lia como mais um passo.
8. **Rótulo de passo em três linhas fixas**, o nome em negrito na
   primeira, na mesma linha de base em todos. Por quê: ancorados embaixo,
   os rótulos mediam 23,4 pt (o ramo, duas linhas), 25,1 pt (o 1.º e o
   3.º passos, duas linhas) e 44,1 pt (o 2.º, quatro linhas), e os nomes
   dos passos caíam em alturas diferentes.
9. **Tipos.** Nas grades, e não nas figuras do delineamento, cujos
   tipos o `\tecnologia` fixava (regra 1), nem na figura adaptada,
   que leva os tipos da original: o nome da tecnologia em
   `\scriptsize` e negrito, pelo `\nagrade` e pelo `\nagradecom`, e a
   tecnologia secundária (o Effect, o RxJS) também em negrito, como o
   nome (decisão do autor em 10/11/2026; a regra de 05/11/2026 pedia o
   `\footnotesize` redondo, que a figura não segue), o modelo de programação em `\scriptsize` redondo,
   como o resto; nada menor que `\scriptsize`. Sem itálico nem sem serifa
   para diferenciar as partes: o itálico, no texto, marca termo
   estrangeiro, DC e rótulo, e o *signals* do nome continua em itálico por ser termo estrangeiro. Por
   quê: os cabeçalhos "L, WC, WS, S, R" da figura de cases.org estavam em
   `\tiny` (6 pt), e um itálico só de forma se confundiria com o itálico
   de sentido do texto.
10. **Cor.** Nas grades e nas figuras do delineamento, e não na figura
    adaptada, que leva as cores da original, inclusive o vermelho e o
    verde: a cor marca o grupo da tecnologia e o canto da grade; o
    modelo de programação se lê pela célula. Nenhuma cor é vermelha nem
    verde, que dizem certo e errado (e trocam de sentido entre o
    Ocidente e o Oriente), salvo o fundo do canto declarativo, um
    salmão, por decisão do autor em 04/11/2026. A caixa do núcleo é
    cheia, no índigo vivo do brasão da UNEMAT, #291770 (`cornucleo`), com
    o texto branco a 14,5:1, e a do entorno leva uma lavanda pálida, o
    índigo clareado, #DAD5EE (`corentorno`), com o texto preto a 14,7:1 e
    a borda preta a 75%. O entorno é opcional no delineamento e pode
    entrar ou não no texto: desde 0bfde938 ("Tira o entorno do núcleo do
    texto"), está fora dele, e o `texto/latex/tcc.tex` não tem a
    `corentorno`; as regras do entorno, aqui e na regra 13, valem para
    quando ele entrar (decisão do autor de 16/11/2026). O canto imperativo nos dois eixos leva um azul
    claro, #EAF3FB (`corcantoimp`), e o declarativo nos dois eixos, o
    salmão, #F9CFC8 (`corcantodec`), sob um padrão de bolinhas
    (`cantodec`), e o texto preto fica a 18,7:1 e 14,8:1 (decisão do autor
    em 05/11/2026). A linha da grade (`linha`) é o índigo a 18%,
    translúcido, a uma diferença de L* de 14,1 do branco, 13,4 do azul e
    11,8 do salmão. Em cinza, a luminosidade L* fica em 17 no índigo, 95
    no canto imperativo, 86 no declarativo e na lavanda e 100 na célula
    sem tom; a caixa do núcleo se separa dos cantos a 12,9:1 e 10,2:1, e
    os cantos, a 1,27:1 (calculado em 05/11/2026). A cor nunca vai
    sozinha: as bolinhas separam os cantos em preto e branco, a borda
    separa a caixa do entorno do canto, a divisa e os rótulos dizem o lado
    de cada célula, a legenda diz o que cada tom marca, e o nome da
    tecnologia vai escrito na caixa. Figura nova usa estas cores, e não as
    dos três modelos (grafite #474747, ocre #9A6200 e roxo #7B3FA8, em
    `corgrafite`, `corocre` e `corroxo`), que saíram do preâmbulo depois
    da v0.13 (regra 1). Por quê: o tom frio marca o canto imperativo,
    o quente, o declarativo, e o núcleo se destaca nos dois cantos; o
    entorno, claro, fica na família do núcleo, e a lavanda dá cor ao furo
    do logo do Cycle.js. A paleta de antes de 26/10/2026 punha o texto
    branco a 4,45:1 no cinza (#74787B), 4,15:1 no vermelho e 3,07:1
    no azul (os dois a 85%), abaixo dos 4,5:1 da WCAG 1.4.3; o cinza e o
    vermelho diferiam 0,017 em luminância e saíam iguais em preto e
    branco; e, na figura de cases.org, só a cor dizia o modelo de cada
    coluna (WCAG 1.4.1).
11. **Protótipo antes do texto.** A figura nova ou mudada compila num
    `.tex` autônomo com o preâmbulo do trabalho, no host, mede alturas e
    larguras no log (`\medir`, `\medirfigura`) e se renderiza em cor e em
    cinza (`pdftoppm -gray`) antes de ir ao `.org`. Por quê: nenhum dos
    defeitos acima aparecia no log do PDF do trabalho, e o preto e branco
    só se vê na página renderizada em cinza.
12. **Texto do nó legível pelo latexdiff.** No PDF do latexdiff (ao
    vivo e entre marcos), a figura alterada sai duas vezes, a velha na
    moldura vermelha e a nova na verde, as duas tracejadas e na largura
    da linha, ou na do desenho mais a folga, se essa for maior, e o
    `bin/figura-no-latexdiff.py` pinta as palavras que saíram e entraram
    só quando estão no texto de
    um nó ou da matriz, ou no argumento de um comando de texto do LaTeX
    (`\textbf`, `\emph`) ou de um comando definido no documento
    (`\nagrade`, `\nagradecom`, `\modo`), por `\newcommand` ou
    por outra forma de definição (`\renewcommand`, `\providecommand`,
    `\DeclareRobustCommand`, `\NewDocumentCommand`, `\def`). O texto escrito
    direto no argumento de `\parbox`, `\makebox` ou de outro comando de
    pacote não se pinta; o comando próprio da figura, que recebe o texto
    e monta a caixa (como o `\nagrade`), deixa a palavra legível pelo
    filtro. Por quê: a cor na lista do `\foreach` parou o pdflatex no
    protótipo de 29/10/2026, e o filtro só pinta onde sabe que é texto.
    A figura que mudou só no comentário ou num espaço que não se imprime
    sai como antes, uma vez e sem moldura; a linha em branco, que é um
    `\par`, conta como mudança. O filtro compila antes a saída inteira do latexdiff
    com as figuras, com o preâmbulo da versão nova. Se não compila e a
    saída sem elas compila, a pintada que não compila sai sem pintura, e a
    velha que nem assim compila (porque usa um estilo, comando ou cor que
    o `texto/latex/tcc.tex` mudou no mesmo intervalo) fica no comentário, e a
    nova sai como "figura alterada"; se a saída ainda não compila, sai
    como o latexdiff a deixou, sem as figuras do filtro.
    A saída que não compila nem sem elas (o `.org` no meio de uma edição)
    sai com elas; sem o motor do PDF (o lualatex no latexdiff ao vivo),
    sai como o latexdiff a deixou.
13. **Logos numa faixa.** Na grade, cada caixa traz o logo da tecnologia
    numa faixa à esquerda (decisão do autor em 05/11/2026). No núcleo, a
    faixa é violeta sóbria, #403275 (`corfaixa`), a 1,33:1 do índigo,
    encostada na borda da caixa e sem traço em volta; no entorno, quando
    ele entrar (regra 10), só um fio, à mesma distância da borda visível. A faixa tem 15,6 pt, o logo
    cabe em 7,8 pt de altura e 8,6 pt de largura (`\alturaicone` e
    `\larguraicone`), na proporção dele, e fica a pelo menos 3,5 pt dos lados dela, e o texto começa
    3,5 pt depois (a largura de 8,6 pt e os 3,5 pt, decisões do autor em
    10/11/2026). O logo acompanha o nome e o modo: `\iconegrade` liga o texto da caixa ao
    arquivo em `texto/latex/img/grade/`, e a figura cita só o texto (regra 12).
    O logo novo entra com a origem no `README.org` da pasta, e nenhum se
    recolore: no núcleo, a variante oficial para fundo escuro, onde há.
    Por quê: sobre o índigo, o preto do logo do Web Component (#010101)
    fica a 1,44:1, nenhum fundo leva todas as cores desse logo a 3:1, e a
    variante recolorida seria uma alteração nossa; na faixa, ele fica a
    1,92:1.

## A figura adaptada de uma fonte

A figura que redesenha a de uma fonte, traduzida, segue o layout, as
cores e a formatação dos textos da original o mais perto possível, e
não a grade, a altura fixa, a paleta nem os tipos das regras 3, 4, 9 e
10, escritas para as grades e as figuras do delineamento (decisão do
autor de 14/11/2026, para a figura "Languages, paradigms, and concepts"
de Van Roy, 2009, p. 12). A posição pode ser por coordenada, medida na
imagem da fonte, com a unidade da figura num pixel dela; as cores são
as tiradas da imagem; o corpo, a família (sem serifa, quando a original
é) e o itálico dos textos são os da original. Por quê: a figura diz o
que a fonte diz, e o leitor que conhece a original a reconhece; a
grade e a paleta do trabalho a transformariam noutra figura, que a
fonte não desenhou.

Continuam valendo:

- a largura no `\textwidth` (regra 2), medida pelo `\medirfigura`;
- o protótipo antes do texto (regra 11), em cor e em cinza;
- as cores e os estilos no `texto/latex/tcc.tex`, ou na figura o
  estilo que só ela usa (regra 1), com nomes próprios da figura, sem
  redefinir os das outras;
- o texto dos nós legível pelo latexdiff (regra 12);
- a linha "Fonte: adaptado de Autor (ano, p. N)." sob a figura, pelo
  `\fonte{adaptado de ...}` da `texto/latex/unemat-comp.cls`
  (`texto/AGENTS.md`).

O caso de referência é o protótipo de
`tmp/prototipos/2026-11-14-linguagens-paradigmas-conceitos/`, no
checkout principal, cujo comentário de abertura explica a exceção.

## O protótipo

O protótipo fica em `tmp/prototipos/AAAA-MM-DD-<assunto>/`, no checkout
principal e fora do git, como todo o `tmp/`. O preâmbulo repete o que a
classe `unemat-comp` e o `texto/latex/tcc.tex` carregam e muda a figura: 12 pt,
A4, margens de 3 cm à esquerda e 2 cm à direita, `pslatex` (Times), a
Heros na sem serifa (`qhv`, do `texto/latex/tcc.tex`) e a DejaVu Sans
Mono no `\ttfamily` (do `texto/latex/src_code.sty`), T1, babel, `caption` no alto com travessão, o TikZ
com as bibliotecas da classe e do `texto/latex/tcc.tex`, e as cores e os estilos
copiados dele. As duas macros de medida escrevem no log, em pt:

```latex
% \medir{nó}: o topo, a base, a esquerda e a direita do nó.
\newcommand\medir[1]{%
  \pgfpointanchor{#1}{north}\pgfgetlastxy{\mnx}{\mny}%
  \pgfpointanchor{#1}{south}\pgfgetlastxy{\msx}{\msy}%
  \pgfpointanchor{#1}{west}\pgfgetlastxy{\mwx}{\mwy}%
  \pgfpointanchor{#1}{east}\pgfgetlastxy{\mex}{\mey}%
  \typeout{MEDIDA #1 topo=\mny\space base=\msy\space esq=\mwx\space dir=\mex}}
% \medirfigura{nome}{conteúdo}: a largura e a altura da figura inteira.
\newsavebox\caixafigura
\newcommand\medirfigura[2]{%
  \sbox\caixafigura{#2}%
  \typeout{FIGURA #1 largura=\the\wd\caixafigura\space altura=\the\dimexpr\ht\caixafigura+\dp\caixafigura\relax\space textwidth=\the\textwidth}%
  \usebox\caixafigura}
```

O `\medir` vai dentro do `tikzpicture`, depois do nó; o `\medirfigura`
envolve o `tikzpicture`. Depois do `pdflatex`, `grep -a -E
'MEDIDA|FIGURA|Overfull|^!'` no log dá as medidas, e `pdftoppm -r 130
-png` e `pdftoppm -r 130 -gray -png` dão a página em cor e em cinza.
