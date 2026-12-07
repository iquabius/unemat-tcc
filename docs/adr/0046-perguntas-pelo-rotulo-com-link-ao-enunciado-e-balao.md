# 0046. As perguntas pelo rótulo, com link ao enunciado e balão

03/11/2026. O leitor do PDF que encontra o rótulo de uma pergunta
longe da introdução não tinha como reler a pergunta sem folhear até
ela: o
rótulo era texto comum, e o enunciado só aparece em `texto/intro.org`.
Em 31/10/2026, o autor pediu as perguntas no glossário, para ler a
pergunta pelo link sem voltar à introdução; o glossário em si não era o
objetivo.

Critérios:

- o rótulo da pergunta leva ao enunciado pelo clique;
- no Evince, que o autor usa, a pergunta inteira se lê ao passar o
  mouse sobre o rótulo;
- o enunciado se escreve num lugar só, no `.org`;
- a pergunta não entra numa lista feita para outra coisa nem numa lista
  que a NBR 14724 não menciona.

As perguntas pelo rótulo são um link ao enunciado, com um balão que
mostra a pergunta inteira, por decisão do autor. O enunciado de cada
pergunta é um `#+MACRO` do Org em `texto/perguntas.setup`, que o
`intro.org`, o `modelos.org` e o `comparacao.org` leem por
`#+SETUPFILE`. A introdução
imprime o enunciado pelo macro, depois de um alvo (`\alvopergunta`, um
`\hypertarget` erguido 1,2 linha, para o link chegar ao começo da
frase), e as menções seguintes saem por outro macro, que exporta
`\pergunta{p1}{QP}{<enunciado>}`. A classe faz dele o
`\pdftooltip{\hyperlink{...}{QP}}{<enunciado>}` do `pdfcomment` (v2.4a):
o link leva ao enunciado, e o balão é um botão invisível com o texto
em `/TU`, numa anotação à parte. As siglas do enunciado (`[[glspl:dc]]`)
saem no balão pela forma curta, por um `\pdfstringdefDisableCommands`,
sem gastar a primeira ocorrência. Em 03/11/2026, o TCC exportado pelo
`bin/exportar-org.sh` (Org 9.8.7) e compilado pelo `latexmk` trouxe os
seis balões com o enunciado; no protótipo do mesmo dia, o autor viu o
balão no Evince 48.4.

A pergunta não cabe na lista de siglas nem no glossário. A sigla
abrevia um nome e se define na primeira vez que aparece, e a lista de
siglas dá cada uma com a forma por extenso. O glossário dá as "palavras
ou expressões técnicas de uso restrito ou de sentido obscuro" com as
definições. QP não abrevia o enunciado: é um rótulo, mais
perto do número de uma equação, que a NBR 14724 deixa citar só pelo
número nas menções seguintes; a norma não fala de perguntas, e a
aproximação é desta decisão.

O rótulo é QP, de "questão de pesquisa", por decisão do autor de
01/12/2026; até então era P sozinho (P1, P1.1, P1.2). Entre os 25
trabalhos de um levantamento de 13/10/2026 dos rótulos de pergunta,
nenhum rotula a pergunta com P sozinho: os escritos em inglês usam RQ,
e os três em português que rotulam usam QP.

O rótulo vai sem número, QP e não QP1, por decisão do autor de
07/12/2026: a pesquisa ficou com uma pergunta só (ADR 0014), e o número
anunciava uma segunda. Num levantamento de 07/12/2026, dos 23 trabalhos
com uma pergunta só, um numera a pergunta, oito usam a sigla sem número
(em português, QP: Oliveira et al., SBIE 2023, p. 3, e Prado, UnB 2025,
p. 4) e 14 não usam sigla. A forma sem sigla, a mais comum ali, não se
adotou porque o link e o balão desta decisão saem do rótulo.

Em vez de: só o link ao enunciado, sem o balão. Não pede o `pdfcomment`,
e o Evince mostra uma prévia do destino ao passar o mouse, como nas
citações (ADR 0027). Mas a prévia é um recorte da página do destino, e
não a pergunta inteira (falha o segundo critério).
Em vez de: as perguntas como entradas do `glossaries`, como o autor
pediu em 31/10/2026, na lista de siglas ou num tipo novo, uma "Lista de
perguntas". É o mecanismo das siglas, que já dá o link e a prévia (ADR
0027), mas a lista de siglas é feita para as siglas, e uma lista de
perguntas a NBR 14724 não menciona (falha o quarto).
Em vez de: o enunciado escrito em `intro.org` e copiado num arquivo de
`latex/` para o balão, com um teste que confira as duas versões. O
`git diff` em palavras e o `metricas_texto.py` continuam vendo a frase, mas cada
mudança da pergunta se escreve duas vezes (falha o terceiro).
Custo:

- o `.org` e o `git diff` em palavras mostram `{{{enun-p1}}}` na introdução, e
  não a frase, que se revisa em `texto/perguntas.setup`; o
  `metricas_texto.py` não mede o enunciado, nem na introdução nem no
  arquivo dos macros, cujas linhas `#+MACRO` ele pula;
- o balão não se conferiu no Okular, no Firefox, no Chrome nem no Adobe,
  e o leitor que não o mostra fica só com o link;
- cada rótulo citado vira um botão no PDF, sem `/AcroForm` no catálogo
  (o `pdfinfo` diz `Form: none`); não se conferiu como isso passa na
  entrega em PDF/A;
- o `pdfcomment` volta ao preâmbulo, depois de o ADR 0027 o ter recusado
  para as siglas, porque o leitor do Firefox e muitos de celular não
  mostram o balão e cada sigla viraria um ícone ou um retângulo; aqui o
  botão é invisível e vem por cima do link, e não no lugar dele;
- na figura das rodadas (`texto/comparacao.org`), num título ou numa
  legenda, o rótulo fica como texto comum;
- o rótulo escrito sem o macro sai sem link, e nada avisa.

A revisão desta forma, com as outras ao lado, fica para a Fase 4 (tarefa
tcc-8wfu).

Fontes: NBR 14724:2024, 5.7, pelo resumo da UVA de 2024, p. 3; manual de
normalização da UFV de 2025, 3.1.13 (p. 39), 3.3.2 (p. 44) e 4.7
(p. 50); ADR 0027; protótipo em `tmp/prototipos/2026-11-03-perguntas-no-pdf/`,
fora do git.
