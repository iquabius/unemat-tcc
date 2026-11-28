# Formas de anotar o texto para o orientador

As notas para o orientador usam o todonotes, em três comandos do
`texto/latex/tcc.tex` que dizem a função de cada nota pela cor, com o realce do
soul na frase a que uma pergunta se refere e a página "Assuntos", que abre
o PDF antes da capa. Escolha do autor em 09/10/2026, depois de mapear e
testar as formas abaixo na classe do TCC (pdflatex: a classe carrega
`inputenc` e `pslatex`); a página passou para antes da capa, com a
legenda das cores, em 03/11/2026 (05b9c820). A regra curta está no
`texto/AGENTS.md`; aqui ficam o mapa, os testes e o que conferir no
PDF.

## O esquema

| Comando | Cor | Para quê |
|---|---|---|
| `\notamudou[opções]{texto}` | azul (`CFE2F3`) | o que mudou desde o projeto de 2017 |
| `\notapergunta[opções]{texto}` | laranja (`FCE5CD`) | a decisão pedida ao orientador |
| `\notaproxima[opções]{texto}` | não sai no PDF (`[disable]`) | nota de uma reunião seguinte, guardada no `.org` |
| `\realce{trecho}` | laranja | a frase de que uma pergunta trata |
| página "Assuntos" (`\@starttoc{tdo}`) | quadrado da cor de cada nota | legenda das cores e índice dos assuntos, com link para a nota |

- No `.org`: `@@latex:\notapergunta{...}@@` na margem, junto da frase;
  `@@latex:\notapergunta[inline]{...}@@` no corpo, só para a nota longa;
  `#+LATEX: \notamudou[inline]{...}` em linha própria também sobrevive.
- A nota no corpo não tem a linha até a frase que a de margem tem. Para
  apontar o trecho, `@@latex:\alvonota{nome}@@` logo depois dele e
  `\setanota{nome}` no começo do texto da nota: a seta sobe pela margem
  esquerda até a linha em que o trecho termina. Trecho e nota na mesma
  página; noutra, a seta sai torta.
- Nenhum `\todo` cru no texto: ele sai no laranja padrão do todonotes
  (`orange`), fora do esquema. A nota que
  é só do autor, sem lugar no PDF, vai num `\notaproxima` (a da conclusão,
  em cc0719c9).
- A página "Assuntos" fica no `texto/latex/tcc.tex`, antes da `\capa`, e no
  PDF do latexdiff entre marcos (`bin/gerar-versao.sh`), logo depois do
  resumo da versão. Um parágrafo diz que as
  notas são para o orientador e saem da versão entregue, que as azuis
  são todas do assunto 1 e como fica o trecho realçado; uma nota azul e
  uma laranja em `[inline]` servem de amostra; embaixo vem a lista. A
  capa continua na página 1, porque o `titlepage` reinicia o contador.
  A legenda das cores fica só nessa página: a caixa cinza do
  `\notalegenda`, que abria a introdução, saiu em 05b9c820, e o comando
  ficou definido no `texto/latex/tcc.tex` sem uso.
- Lista de assuntos: o padrão é `nolist`. A primeira nota de cada assunto
  passa `[list,prepend,caption={\textbf{N. Assunto}}]`, com o número e o
  título do assunto nas mensagens ao orientador; o rótulo abre a nota e é
  a entrada da lista, que leva à nota pelo link do hyperref. As outras
  notas do assunto ficam fora. A lista segue a ordem das páginas, e não a
  dos números.
- Realce: `@@latex:\realce{@@trecho@@latex:}@@`, um trecho Org entre dois
  trechos LaTeX. Passa pela exportação mesmo em duas linhas do `.org` e
  com itálico dentro. Ponha a nota logo depois:
  `@@latex:}\notapergunta{...}@@`.
- O PDF não diz data nem "orientação": o rótulo é o assunto, e a legenda
  diz só o que cada cor quer dizer.
- A versão entregue (`\usepackage[disable]{todonotes}`) tira as notas, a
  página "Assuntos" e o realce; testado em 09/10/2026 e, com a página
  antes da capa, em 03/11/2026.

## O texto da nota: copy e ênfase

A nota é lida fria, na margem, longe da frase, por quem leu o projeto de
2017 e nenhuma versão intermediária. Cada nota criada ou alterada passa
por duas leituras antes de ir ao `git diff`, e o que elas acham se corrige na
mesma passada:

- **Texto** (lente da skill `revisao-de-usabilidade`, `references/texto.md` e
  `references/heuristicas.md`): leia a nota em voz alta como o orientador,
  sem o resto da conversa, e anote cada ponto em que ele para, adivinha
  ou acha duas leituras: um pronome sem antecedente na nota ("a dizia",
  "o das listas", "aqui"), um termo que só a pauta explica, uma frase que
  descreve onde ele precisa de uma pergunta. A nota de pergunta termina
  numa decisão que se responde com sim ou não, ou entre opções nomeadas.
  Corte metade das palavras e depois metade do que sobrou (terceira lei
  de Krug), sem tirar o que ele precisa para decidir.
- **Escrita** (skill `escrita-academica`): tópico no início e o novo no
  fim, na posição de ênfase (`references/principios-escrita.md`, Gopen e
  Swan); as marcas de texto gerado por IA (`references/marcas-de-ia.md`);
  as preferências de `texto/AGENTS.md`.

Ênfase, para o olho achar o núcleo da nota na margem:

- **negrito** (`\textbf{...}`) no núcleo: o que muda, na nota azul ("a
  natureza sai"), e a decisão pedida, na laranja ("Entra um avaliador
  externo"). Uma expressão por nota, duas no máximo, de preferência no
  fim da frase. O rótulo da lista já sai em negrito no começo; mais de
  dois pontos de negrito na mesma caixa achatam a hierarquia (lente de
  ergonomia e hierarquia da `revisao-de-usabilidade`, peso e teste de apertar os olhos);
- *itálico* (`\emph{...}`) como no texto: estrangeirismo (\emph{callbacks},
  \emph{signals}) e termo do trabalho na definição, e não para ênfase;
- citação entre aspas (`\enquote{...}`) para as palavras do projeto ou de
  uma fonte, que já se destacam por isso;
- sem sublinhado: o `\ul` do soul tem a limitação do `\hl` (não aceita
  citação nem sigla), e o sublinhado disputa com o realce, que já marca o
  trecho do texto.

Exemplos de 09/10/2026: "O projeto a dizia exploratória" pedia o
antecedente ("a pesquisa"); "O das listas sai" se referia a um objetivo
que a frase anterior não nomeava; "Declarar aqui" virou "nas limitações e
nos controles".

## O que conferir no PDF

- Notas de margem a menos de umas cinco linhas uma da outra se empilham e
  descem ("Marginpar on page N moved" no log), longe da frase. Uma delas
  vai para o corpo, ou a nota sai do parágrafo vizinho.
- A margem tem 2,4 cm, umas 15 letras por linha em `scriptsize`: nota de
  margem com mais de duas frases fica difícil de ler (achado de
  07/10/2026); vai para o corpo.
- A nota de margem que passa da borda inferior da página sai cortada, e o
  todonotes não a move sozinho. Ela sobe com a opção `acima` do
  `texto/latex/tcc.tex`, `\notapergunta[acima=2cm]{...}`, e a linha até a frase
  acompanha (04/11/2026, notas 2 e 3 da introdução). A medida se escolhe à
  mão e se confere de novo no PDF quando o texto muda de lugar na página.
- O realce não cobre citação nem sigla. Com `\textcite`, `\cite` ou `\gls`
  dentro, o `\hl` do soul não compila ("Argument of \blx@citeargs@i has an
  extra }", "Glossary entry `{pr}' has not been defined"), e o
  `\soulregister` não resolve, porque passa o argumento pelo soul. Só com
  `\mbox{...}` em volta, que no `.org` pede mais dois trechos LaTeX: prefira
  realçar só a parte da frase sem citação.
- A página "Assuntos" vem antes da capa, e a lista tem um item por
  assunto, numerado sem pulos, cada um com o link para a nota certa.
- O parágrafo pode abrir com o realce ou com outro `@@latex:...@@`, como
  o `\alvotexto`: o `bin/conferir-fontes.py` conta o começo do parágrafo
  depois desse LaTeX, e o link de busca da matriz de fontes
  (`texto/fontes/<chave>.org`) pode começar pelas primeiras palavras do
  texto. O `@@latex:...@@` que vem depois delas, como o `@@latex:}@@` que
  fecha o realce, vai na busca como está no `.org`: a busca que o pula
  não casa com o texto. Com o realce de uma ou duas palavras, a busca
  que para antes do `@@latex:}@@` pode casar antes noutro parágrafo, e
  então leva o fecho e as palavras seguintes.

## No latexdiff ao vivo e no latexdiff entre marcos

- `\todo` e os comandos de nota de um argumento só entram no
  `\DIFaddbegin`, fora do `\DIFadd`, e compilam. O `\notamudou` e o
  `\notapergunta` são a exceção: o `bin/latexdiff-tcc.sh` os declara
  `--append-context2cmd`, as palavras mudadas do argumento saem
  marcadas, e a nota nova inteira sai com o texto do argumento no
  `\DIFadd`, como o do corpo, que deixa sem marca o texto de um comando
  que o latexdiff não conhece (o `\linktexto`); a apagada inteira, sem
  sigla, fica no comentário, e nunca dentro de outra nota; a reescrita
  quase por inteiro (menos de metade das palavras da mais curta em
  comum, na mesma ordem) sai como apagada e nova; e o argumento
  opcional mudado sai sem marca
  (`bin/nota-no-latexdiff.py`, 24/11/2026 e 26/11/2026).
- O trecho que só ganhou o realce sai no PDF do latexdiff sem marca de
  mudança e em laranja, salvo o de uma ou duas palavras (abaixo). O
  `bin/latexdiff-tcc.sh` troca cada `\realce{X}` fora de comentário e fora
  de outro `\realce` por dois marcadores antes
  do latexdiff (`bin/realce-no-latexdiff.py`), e as palavras de X entram
  no latexdiff como palavras; depois, devolve `\realce{X}` onde X saiu sem
  marca. Se uma palavra de X mudou, o trecho sai com as marcas do
  latexdiff e sem o laranja: no pdflatex, o `\hl` não aceita dentro o
  `\DIFadd`, um `\uwave` do ulem, e no LuaLaTeX, em que o `\DIFadd` é o
  `\highLight` do lua-ul, o `\realce` também não volta. Isso
  inclui a frase nova que já entra realçada, que só ganha o laranja no PDF
  do latexdiff depois do commit, e o realce que cresce sobre palavras que
  já estavam no texto. Escolha do autor em 10/10/2026. O realce que sai do
  texto não deixa marca, salvo o de uma ou duas palavras, porque tirá-lo
  não muda as palavras, e o latexdiff só marca palavras. O trecho com um
  comentário (`%`) dentro também sai sem o laranja, porque o `\hl` não
  aceita o comentário.
- O realce de uma ou duas palavras que entra ou sai do texto aparece apagado
  e reescrito, sem o laranja: o latexdiff 1.4.0 junta à mudança vizinha o
  trecho igual com menos de três palavras (`MINWORDSBLOCK=3`), e os
  marcadores contam como mudança. Baixar o `MINWORDSBLOCK` resolveria, mas
  picotaria a saída inteira do latexdiff em blocos menores (10/10/2026).
- O `git latexdiff` do `readme.org` não passa pelo `bin/latexdiff-tcc.sh` e
  usa `--exclude-safecmd=realce`, que deixa o `\realce` fora do `\DIFadd`:
  compila, e o trecho que só ganhou o realce sai apagado e reescrito, em
  laranja.
- Por que o realce precisa disso: o latexdiff compara o `\realce{X}` como
  um token só, diferente das palavras de X, e marcava o trecho como
  apagado (vermelho riscado) e reescrito (azul). E o latexdiff 1.4.0 (sub
  `add_safe_commands`) põe na lista de comandos seguros todo
  `\newcommand` do preâmbulo novo cujo corpo só tem comandos seguros: o
  `\newcommand{\realce}[1]{#1}` do ramo `[disable]` passa, e o `\realce`
  caía dentro do `\DIFadd`, no pdflatex um `\uwave` do ulem, onde o `\hl`
  não compila ("Leaders not followed by proper glue"). Nas amostras de
  09/10/2026, o `\realce` ficou fora do `\DIFadd` só onde o preâmbulo não
  o definia como `{#1}`.
- Alternativas descartadas em 10/10/2026: nenhuma opção do latexdiff faz
  um envoltório contar como texto igual (`--append-textcmd=realce` dá
  `\realce{\DIFadd{X}}`, e o seguro vence o de texto);
  `--exclude-safecmd=realce` deixa o `\realce` fora do `\DIFadd` e mostra o
  laranja, mas o trecho segue apagado e reescrito; um realce feito com o
  ulem (`\markoverwith`) compila dentro do `\uwave`, mas não quebra a
  linha e passa da margem, e o trecho segue apagado e reescrito; tirar o
  `\realce` das duas versões sem devolvê-lo deixa o trecho sem marca de
  mudança e perde o laranja.
- O negrito dentro da nota sai no PDF do latexdiff: a nota fica fora do
  `\DIFadd` (10/10/2026).
- Um comando com dois argumentos obrigatórios, como o `\hlfix` da
  documentação do todonotes (1.8.13), realce e nota numa chamada só, cai
  inteiro no `\DIFadd`, e no pdflatex o `\todo` dentro do ulem não
  compila. Por isso são dois comandos seguidos.

## O mapa

Documentação consultada no CTAN em 09/10/2026: todonotes 1.1.7
(05/01/2024; a do host), soul 3.2 (06/03/2026; host 3.1), lua-ul 0.2.1
(26/02/2024), changes 4.2.1 (15/07/2021; fora do host), pdfcomment 3.0b
(15/06/2026; host 2.4a, de 2018) e marginnote 1.5 (15/06/2026; host 1.4d).
O `texdoc` do host não tem a documentação local. Em 12/11/2026, o lua-ul
passou a dar o fundo das mudanças no PDF do latexdiff, que sai no
LuaLaTeX (`bin/latexdiff-ao-vivo.sh`, pelo `bin/latexdiff-tcc.sh`),
e continua fora do PDF do TCC, que sai no pdflatex. Entre marcos, o latexdiff sai no pdflatex quando a classe
da versão nova não tem o `\ifLuaTeX` (`bin/gerar-versao.sh`).

| Forma | Pacote | Como se escreve | Prós | Contras |
|---|---|---|---|---|
| Margem | todonotes | `\todo{...}` | ao lado do trecho, com linha até ele | margem estreita; notas próximas se empilham |
| Corpo | todonotes | `\todo[inline]{...}` | largura do texto, legível | interrompe a leitura; só entre parágrafos |
| Sem linha | todonotes | `[noline]` | menos ruído, para nota do parágrafo todo | não aponta o lugar |
| Seta curva | todonotes | `[fancyline]` | — | a seta cinza atravessa o texto: descartada |
| Traço no ponto | todonotes | `[tickmarkheight=0.15cm]` | discreto | redundante com a linha |
| Rótulo do autor | todonotes | `[author=X]` | nome na nota | na margem, abre uma segunda caixa |
| Legenda | todonotes | `[caption={...}]`, `prepend` | entrada curta na lista, rótulo na nota | — |
| Lista | todonotes | `\listoftodos[Título]`, `colorinlistoftodos` | índice com página e link | uma página a mais |
| Desligar | todonotes | `[disable]` no pacote ou na nota | nota guardada sem sair no PDF | — |
| Estilo | todonotes | `\todostyle{nome}{opções}` | atalho de opções | zera as outras opções (1.6.11); use `\newcommand` |
| Realce | soul | `\hl{...}`, `\sethlcolor` | frase exata, no pdflatex | sem citação nem sigla dentro; não obedece ao `[disable]` sozinho |
| Realce | lua-ul | `\highLight{...}` | aceita qualquer conteúdo | só LuaLaTeX: fora |
| Marcas de mudança | changes | `\added`, `\deleted`, `\replaced{novo}{velho}`, `\comment`, `[final]` | mudança por autor, com lista | o orientador compara com o projeto de 2017, outro texto; o latexdiff já marca; carrega ulem e todonotes; não instalado |
| Anotação nativa | pdfcomment | `\pdfmargincomment`, `\pdfmarkupcomment[markup=Highlight]{trecho}{nota}`, `[final]` | não ocupa espaço | o Evince (poppler) mostra o ícone, e o texto só ao passar o mouse; depende do visualizador, a referência da documentação é o Adobe Reader; não imprime; o ícone cobriu o texto na prova; sem formatação LaTeX no comentário |
| Margem sem caixa | marginnote | `\marginnote{...}` | não flutua, funciona em figura e rodapé | notas se sobrepõem; sem cor, lista nem `[disable]` |

Os testes ficaram em `tmp/prototipos/2026-10-09-anotacoes/` do checkout principal:
`prova.org` (todas as formas, exportado pelo `bin/exportar-org.sh -o`),
`amostra.tex` (o esquema sobre parágrafos da introdução) e os PDFs do
latexdiff pelo `bin/latexdiff-tcc.sh`.
