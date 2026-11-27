# 0049. A coluna da propagação se decide pela releitura do derivado

07/11/2026, revisto em 21/11/2026. Quem põe uma tecnologia na grade do
ADR 0021 não sabe em que coluna ela cai quando o código escreve as duas
famílias de sinais.
O Preact com *signals* escreve `{count}`, que atualiza só o texto, e
`{count.value}`, que renderiza o componente de novo
(`acervo/paginas-web/preact2026-signals.md`). O Qwik atualiza o nó de
texto numa leitura simples e refaz o componente quando a leitura fica
num ramo (`qwik2026-reactivity.mdx`, o `ComplexCounter`). O Angular sem
*signals* deriva por *getter*, uma função que roda de novo a cada
detecção de mudança (`angular2026-control-flow.ts`). A família de
sinais (`const` contra `createMemo`, `&&` e `.map` contra `<Show>` e
`<For>`) vem de como a tecnologia executa o componente, e a marca da
leitura que vem com ela muda com a linguagem hospedeira, e não com a
coluna.

Critérios:

- cada implementação numa coluna só, com o caso híbrido decidido;
- a pergunta que decide a coluna tirada de uma fonte revisada;
- a marca da leitura explicada, e não usada para classificar;
- cada diferença pelas DCs ainda atribuída a um sinal escrito (ADR
  0021);
- as quatro colunas e as nove células do núcleo mantidas (ADR 0013).

A coluna da propagação se decide pela releitura do derivado: o código
em que o programador escreve o derivado roda de novo a cada
renderização? Se roda, a coluna é a da re-renderização; se não roda,
a do granular, com o derivado numa marca que acompanha a dependência
ou numa função que roda quando é lida (decisões do autor em 07/11/2026
e em 21/11/2026). É a pergunta de Lee, Ahn e Yi (2025, p. 289:38, Tabela
2), se o componente relê a especificação a cada renderização, aplicada
ao derivado, o que é leitura deste trabalho. Releem o React (`const`
no corpo da função), o Lit (`const` no `render()`) e o Angular sem
*signals* (o *getter*); não releem o Solid (`createMemo`), o Vue e o
Angular com *signals* (`computed`) e o Svelte (`$derived`). O Vue fica
no granular pelo `computed`, que o programador escreve, e não pela
função de renderização que o *template* gera e que roda de novo pelo
DOM virtual. A pergunta decide só a fronteira entre as duas colunas: a
manual, em que o programador escreve a atualização, e a por
combinadores, em que a dependência se escreve com operadores sobre
fluxos, continuam definidas pelo que se escreve, como a orquestração
inteira.

A implementação que relê em algum ponto fica na re-renderização: o
granular pede que nenhuma parte do código escrito no componente rode de
novo a cada renderização. O Preact com *signals* fica no granular só
quando o código escreve `{count}`, `computed`, `<Show>` e `<For>` em
todo lugar, e na re-renderização quando o JSX lê o `.value`; o Qwik
fica na re-renderização sempre que uma leitura cai num ramo do JSX.

A família de sinais deixa de decidir a coluna e passa a ser o que a
coluna deixa à vista no código. A marca da leitura (a chamada, o
`.value` ou nenhuma) é efeito da linguagem hospedeira e de a tecnologia
ser biblioteca ou compilador: numa biblioteca, "lifting must happen
explicitly" (Bainomugisha et al. 2013, p. 52:11), daí a chamada do
Solid contra a leitura sem marca do Svelte, que compila; os acessores
do JavaScript interceptam campos e "cannot intercept storage operations
on local variables" (Ramson e Hirschfeld 2017, p. 12-16), daí o
`.value` do Vue, do Preact e do Qwik; na linguagem embarcada, a sintaxe
"is far from optimal" (Mernik, Heering e Sloane 2005, p. 331); e o
mesmo programa de PFR em Java traz "considerable notational overhead"
contra o Haskell (Courtney 2001, p. 8 do PDF). A hospedeira delimita as
formas, e a biblioteca ou o compilador escolhe entre elas; ela não
causa a coluna. O React e o Solid, os dois em TypeScript, ficam em
colunas diferentes, e o Elm, na mesma linguagem, passou dos
combinadores sobre *signals* (Kiss 2014, p. 80-82, com o Elm 0.12.3,
p. 114) à mensagem × re-renderização, que o pacote `start-app` já
escrevia na 0.15 (2015) e que ficou sozinha na 0.17 (10/05/2016), sem
*signals*.

A célula diz como o programa executa; a análise pelas DCs diz o que, no
sinal escrito, deixa essa execução à vista ou a esconde, porque quem lê
o código precisa prever a execução a partir da notação. A *notional
machine* é "the idealized model of the computer implied by the
constructs of the programming language" (du Boulay, O'Shea e Monk 1981,
p. 237), e "the purpose of a notional machine is to explain program
execution" (Sorva 2013, p. 8:2). No JavaScript, os estudantes explicam
errado quem chama o *listener*, porque "the execution model of such a
program is different" (Lukkarinen et al. 2021, p. 9), e, no React,
"the rendering process is opaque" (Lee, Ahn e Yi 2025, p. 289:2). A
ligação entre a *notional machine* e as DCs é deste trabalho, e cai em
duas DCs que a análise já lê, as dependências ocultas e as operações
mentais difíceis, que Green e Petre (1996, p. 150) põem "at the
notational level".

Em vez de: a coluna pela família de sinais escrita, o que se escreve
porque a tecnologia executa o código do componente uma vez só (decisão
do autor de 07/11/2026, no ADR 0021); seguia o critério "pelo que se
escreve" do ADR 0021, mas aceitava "uma função" como marca do granular,
o que punha o *getter* do Angular, que roda a cada detecção, ao lado do
`createMemo`, e não decidia o Preact nem o Qwik, que escrevem as duas
famílias (falha o primeiro).
Em vez de: a família como desempate da pergunta; deixava o sinal
escrito no critério, mas voltava a decidir o híbrido pela escrita (falha
o primeiro e o terceiro).
Em vez de: a pergunta de Stokke, Barash e Järvi (2023, p. 25:3, Tabela
1), o DOM virtual contra a renderização compilada; é a taxonomia mais
próxima da grade, mas põe o Vue no DOM virtual pela função que o
*template* gera, junta no rastreamento o que se escreve (*setter*,
mensagens) e o que o ambiente faz, e separaria o Lit, que não tem DOM
virtual, do React, desfazendo o passo de controle do núcleo (falha o
quinto).
Em vez de: uma coluna híbrida; daria nome ao caso, mas levaria a grade
de 16 a 20 células, com mais um nome sem fonte (falha o quinto).
Em vez de: o Angular sem *signals* fora da grade, como uso antigo; o
Angular vem sem ZoneJS por padrão desde a v21
(`angular2026-zoneless.md`), mas o *playground* oficial ainda escreve
assim (falha o primeiro).

Custo: a pergunta aplicada ao derivado é leitura deste trabalho, e a
Tabela 2 de Lee, Ahn e Yi não traz o Lit, o Qwik nem o Angular sem
*signals*; a coluna se decide pela execução, que o código não mostra
sozinho, e classificar pede a documentação de cada tecnologia; o
critério "pelo que se escreve" do ADR 0021 passa a valer só para a
orquestração e para as colunas manual e por combinadores; o Preact com
*signals* e o Qwik ficam quase sempre na re-renderização, embora a
documentação dos dois os apresente como granulares; o Vue fica no
granular contra Stokke, Barash e Järvi (2023, p. 25:3) e Ollila,
Mäkitalo e Mikkonen (2022, p. 798), que o põem no DOM virtual, e o
texto diz que a pergunta é a do derivado; a ligação entre a *notional
machine* e as DCs não tem fonte que a faça.

Fontes: Lee, Ahn e Yi (2025, p. 289:2 e 289:38); Bainomugisha et al.
(2013, p. 52:11); Ramson e Hirschfeld (2017, p. 12-16); Mernik, Heering
e Sloane (2005, p. 331); Courtney (2001, p. 8 do PDF); Kiss (2014, p.
80-82 e 114); du Boulay, O'Shea e Monk (1981, p. 237); Sorva (2013, p.
8:2); Lukkarinen et al. (2021, p. 9); Stokke, Barash e Järvi (2023, p.
25:3); Ollila, Mäkitalo e Mikkonen (2022, p. 798), esses conferidos no
PDF em 07/11/2026; Green e Petre (1996, p. 150), como no ADR 0021; as cópias da
documentação do Preact, do Qwik, do Angular, do Vue e do Svelte em
`acervo/paginas-web/`; o anúncio da 0.17 do Elm (elm-lang.org/news/farewell-to-frp)
e os manifestos do `start-app` no GitHub, sem cópia; a nota
`docs/plataformas/alternativas.md`; `tmp/pesquisas/2026-11-07-alternativas/`
(fora do git), com `decisoes-do-criterio.md`, as cinco decisões; a
cópia da documentação do Solid, *derived signals*, em
`acervo/paginas-web/solidjs2026-derived-signals.mdx`; tarefa tcc-t0k5.
