# Alternativas web fora do TCC: as fontes de cada uma

Fontes. As tecnologias web que o TCC não analisa e que contam no estado
da arte do desenvolvimento de interfaces: o Astro, o Elm, o Svelte, o
Preact, o Qwik, o Vue e o Angular, com o Foldkit em menção honrosa. Para
cada uma, a célula da grade do ADR 0021 em que ela cairia, as fontes do
acervo com a página e o que faltaria para ela entrar na análise. Serve
aos trabalhos futuros da conclusão (tcc-dpci) e ao capítulo de
programação. Levantamento de 07/11/2026, pedido pelo autor no mesmo
dia; a legenda (conferido, leitura nossa, sem PDF) é a de
`docs/README.md`, seção "Legenda das notas de fontes".

**Conclusão.** Das oito, o Elm é a única que é objeto de estudo em
fonte revisada por pares: Czaplicki e Chong (2013) o propõem no PLDI,
Fowler (2020) formaliza a arquitetura dele, e Kiss (2014), numa
dissertação, o avalia pelas DCs em quatro das sete tarefas do 7GUIs, a
única leitura pelas DCs de uma das oito que a varredura do acervo
achou. O Angular, o Vue e o Svelte têm um estudo revisado da execução,
e não da notação: Ollila, Mäkitalo e Mikkonen (2022, p. 798) separam as
estratégias de renderização e as medem. Fora isso, os três e o Preact
aparecem em
fontes revisadas como exemplos de uma classificação (Lee; Ahn; Yi,
2025, p. 289:38; Sperber; Schlegel, 2025, p. 32; Tsukanova; Zabrodin,
2026, p. 59), e os estudos que as comparam medem desempenho, tamanho do
código e adoção (Borze et al., 2025; Dymora; Mazurek; Nycz, 2023, e uma
dezena de TCCs). O Qwik só tem, no acervo, um trabalho de bacharelado
(Botu, 2026) e uma pré-publicação (Shrinivass, 2025), e o Astro, uma
menção numa pré-publicação (Bai, 2023, p. 1-2); a fonte revisada dos
dois é Vepsäläinen, Hellas e Vuorimaa (2023), no WEBIST, que descreve as
ilhas do Astro (p. 235) e a "resumability" do Qwik (p. 237), e não a
notação. Bhardwaz e Godha
(2023), sobre o Svelte, não servem de fonte. Na
grade, o Svelte, o Vue e o Angular com *signals* ficam em atribuição ×
granular, com o Solid (decisão do autor de 29/10/2026), e o Angular sem
*signals*, em atribuição × re-renderização; o Elm e o Foldkit, em
mensagem × re-renderização, com o React com `useReducer`, e o Elm até a
0.16 também nos combinadores; o Preact tem duas notações, e com
*signals* só fica no granular se nenhuma leitura relê o componente; o
Qwik cai em atribuição × re-renderização sempre que uma leitura fica
num ramo do JSX; e o Astro não cabe na grade, porque não tem estado no
navegador: a ilha dele tem a célula do *framework* que roda dentro dela.

**Fontes centrais.** Lee, Ahn e Yi (2025, `lee2025`), Tabela 2, a única
fonte revisada que classifica o Svelte, o Vue, o Angular e o Preact
pelo mesmo critério; Kiss (2014, `kiss2014`), a única que leu uma delas
pelas DCs; Ollila, Mäkitalo e Mikkonen (2022), sem entrada, a única que
mede a execução do Angular, do Vue e do Svelte em periódico.

## A grade

Leitura nossa, conferida na documentação oficial nas datas de cada
seção. A célula é orquestração × propagação (ADR 0021), pelo que se
escreve, salvo a fronteira entre a re-renderização e o granular, que se
decide pela releitura do derivado: o código em que se escreve o
derivado roda de novo a cada renderização? A implementação que relê em
algum ponto fica na re-renderização, e a marca da leitura é traço
dentro da célula, efeito da linguagem hospedeira (ADR 0049; decisões do
autor de 07/11/2026).

| Tecnologia | Célula (orquestração × propagação) | Fonte revisada, tese ou dissertação no acervo | O que falta para entrar |
|---|---|---|---|
| Elm | mensagem × re-renderização (até a 0.16, também atribuição ou acumulação × combinadores, sobre *signals*) | Czaplicki e Chong (2013); Kiss (2014); Fowler (2020); Van den Vonder et al. (2020); Jakubovic et al. (2023); Krouse (2018); Sperber e Schlegel (2025) | linguagem própria, fora do TypeScript (ADR 0001) |
| Svelte | atribuição × granular | Ollila, Mäkitalo e Mikkonen (2022); Lee, Ahn e Yi (2025); Sperber e Schlegel (2025); Tsukanova e Zabrodin (2026); Grolaux et al. (2026); Borze et al. (2025) | um passo que mude só a notação dentro da célula do Solid |
| Vue | atribuição × granular | Ollila, Mäkitalo e Mikkonen (2022); Lee, Ahn e Yi (2025); Sperber e Schlegel (2025); Grolaux et al. (2026); Dymora, Mazurek e Nycz (2023) | o mesmo; a tela ainda passa pelo DOM virtual |
| Angular | atribuição × granular com *signals*; atribuição × re-renderização sem eles | Ollila, Mäkitalo e Mikkonen (2022); Lee, Ahn e Yi (2025); Sperber e Schlegel (2025); Tsukanova e Zabrodin (2026); Dymora, Mazurek e Nycz (2023) | o mesmo; o código de quatro interfaces existiu até 25/10/2026 |
| Preact | atribuição × re-renderização com *hooks*; com `@preact/signals`, atribuição × granular só se nenhuma leitura relê o componente | Lee, Ahn e Yi (2025); Madsen et al. (2020); Faizah et al. (2026) | nada de novo com *hooks*; com *signals*, um passo de uma coluna só |
| Qwik | atribuição × re-renderização quando uma leitura fica num ramo do JSX; atribuição × granular só sem isso | Vepsäläinen, Hellas e Vuorimaa (2023), WEBIST, sobre a "resumability", e não a notação (Botu, 2026, é bacharelado; Shrinivass, 2025, pré-publicação) | uma fonte revisada que compare a notação; a renderização no servidor, que o TCC não tem |
| Astro | fora da grade | Vepsäläinen, Hellas e Vuorimaa (2023), WEBIST, sobre as ilhas (Bai, 2023, pré-publicação, só o menciona) | um eixo de onde e quando o código roda, que o ADR 0021 não tem |
| Foldkit (menção honrosa) | mensagem × re-renderização | nenhuma | a versão 1.0 |

## Elm

**Célula.** Mensagem × re-renderização, com o React com `useReducer`. O
programador escreve um `update` que recebe a mensagem e o modelo e devolve
o modelo seguinte, e uma `view` que constrói a tela inteira a cada
modelo (Sperber; Schlegel, 2025, p. 31; Fowler, 2020, p. 14:4-14:5). O
React "re-renders the entire UI on each interaction, just like Elm"
(Sperber; Schlegel, 2025, p. 32).

Até a 0.16, o Elm escrevia também com *signals*, fora da escolha
(ADR 0049) e só como registro histórico. Kiss (2014) usou o Elm 0.12.3
(p. 114) e escreve a dependência com `lift` e `<~` sobre *signals*
que nomeiam a fonte (p. 80 e 82): propagação por combinadores. A
orquestração depende da implementação: com o *handle* que recebe
`count + 1`, atribuição (p. 81); com `count clicks.signal`, acumulação
(p. 82). Conferido em 07/11/2026. O pacote `start-app`, de 08/05/2015,
já escrevia `update` e `view` sobre mensagens na 0.15, e a 2.0.2
declara a 0.15 e a 0.16, pela conferência do Codex de 07/11/2026, sem
cópia; a 0.17, de 10/05/2016, tirou os *signals* ("A Farewell to FRP",
`acervo/paginas-web/czaplicki2016-farewell-frp.elm`, l. 14 e 54-60).
Na mesma linguagem, a coluna mudou com a biblioteca: é o exemplo de
que a hospedeira não decide a coluna (ADR 0049).

Documentação: o tutorial da
arquitetura (`acervo/paginas-web/czaplicki2016-elm-architecture.md`,
cópia de 23/10/2026).

Fontes revisadas, teses e dissertações:

- Czaplicki e Chong (2013, `czaplicki2013`), PLDI, p. 411: o Elm como
  linguagem de PFR para interfaces, com *signals* discretos e PFR
  assíncrona. Conferido em 07/11/2026, p. 1 do PDF.
- Czaplicki (2012, `czaplicki2012`): o trabalho de conclusão em
  Harvard que deu origem ao Elm; no `refs.bib`, `periferico`.
- Kiss (2014, `kiss2014`), dissertação de mestrado em Hannover: o Elm em quatro das sete
  tarefas do 7GUIs, porque o tempo acabou para as outras (p. 96), e,
  pelas DCs, um nível de abstração mais exigente e a prolixidade e a
  viscosidade um pouco maiores, com menos dependências ocultas e menos
  propensão a erros (p. 97). Conferido em 07/11/2026, p. 102 e 103 do
  PDF; os trechos estão em `texto/fontes/kiss2014.org`.
- Fowler (2020, `fowler2020`), ECOOP: formaliza a arquitetura do Elm
  como λMVU e diz que o MVU foi "pioneered by the Elm programming
  language" (p. 14:1 e 14:2). Conferido em 07/11/2026; os trechos estão em
  `texto/fontes/fowler2020.org`.
- Van den Vonder et al. (2020), ECOOP, sem entrada: os autores não
  conseguiram escrever no Elm o exemplo do artigo, porque a distribuição
  atual dele já não é de programação reativa (p. 19:24), e o põem na
  tabela das linguagens comparadas (p. 19:20). Conferido em 07/11/2026
  (`acervo/artigos/vandenvonder2020-actor-reactor.pdf`). A tese de Van
  den Vonder (2022, `acervo/teses/vandenvonder2022-reactive-imperative.pdf`)
  volta ao Elm na comparação das linguagens (p. 41 e 161-162 do PDF,
  pela varredura; não conferido).
- Jakubovic, Edwards e Petricek (2023), *The Art, Science, and
  Engineering of Programming* (pela procedência, cópia do arXiv), sem
  entrada: a depuração por viagem no
  tempo, popularizada pelo Elm, como exemplo de uma das dimensões
  técnicas dos sistemas de programação (p. 38 do PDF). Conferido em
  07/11/2026 (`acervo/artigos/jakubovic2023-technical-dimensions.pdf`).
  As dimensões técnicas são parentes das DCs, e o
  Elm entra como exemplo, e não como objeto avaliado.
- Sperber e Schlegel (2025, `sperber2025`), FUNARCH: o Elm começou, em
  2012, com os *signals* da PFR e os deixou em 2016, e o programa se
  resume a duas funções puras, `view` e `update` (p. 31); o MVU resolve a
  atualização da tela e deixa a modularidade ao programador (p. 32).
  Conferido em 07/11/2026; página impressa = página do PDF mais 26.
- Krouse (2018), REBLS, sem entrada no `refs.bib`: a arquitetura do Elm
  obriga a ler o programa inteiro para entender uma parte, porque o
  estado é um valor só, e inspirou o Redux, o Vuex e o Onionify do
  Cycle.js (p. 1); no Reflex, cada parte do estado tem a própria redução
  sobre eventos (p. 2). Conferido em 07/11/2026, cópia do site do autor
  (`acervo/candidatas/2026-11-05-lacuna/krouse2018-comprehensible-frp.pdf`);
  a cópia não diz se houve revisão por pares.
- Evergreen (2023), dissertação de mestrado em Tampere, sem entrada:
  descreve o modelo, a `view` e o `update` (p. 22-23) e diz que a
  arquitetura do Elm inspirou outras de gerência de estado (p. 23).
  Conferido em 07/11/2026; página impressa = página do PDF menos 7.
- Lee, Ahn e Yi (2025, `lee2025`): o Elm deixou a PFR pela arquitetura
  do Elm, o MVU, e o mesmo padrão se segue no React com o Redux
  (p. 289:25). Conferido em 07/11/2026.
- Grešak (2018), trabalho de diploma em Ljubljana, sem entrada: a mesma
  aplicação em Elm e em React, com o Elm melhor no desempenho e na
  robustez, e a experiência do programador, subjetiva, mais agradável
  (resumo, p. 17 do PDF). Conferido em 07/11/2026
  (`acervo/tccs/outras-linguas/gresak2018-elm.pdf`), sem linha em
  `acervo/procedencia.tsv`.
- Luxemburk (2017), bacharelado na Universidade Técnica de Praga, sem
  entrada: o Elm numa aplicação, com as ferramentas e a comparação com o
  JavaScript (p. 47-51 do PDF, pela varredura; só a folha de rosto
  conferida), sem linha em `acervo/procedencia.tsv`.

**O que falta.** O Elm é linguagem própria, que compila para
JavaScript, e a análise fica em TypeScript (ADR 0001): a comparação com
o React com `useReducer` mudaria a linguagem junto da notação. A
arquitetura do Elm em TypeScript é a do Foldkit (seção "Menção
honrosa: o Foldkit").

## Svelte

**Célula.** Atribuição × granular, com o Solid (decisão do autor de
29/10/2026, `tmp/pesquisas/2026-10-29-celulas-dos-eixos/levantamento.md`,
decisão 4). No Svelte 5, o estado se declara com `$state`, se altera
como variável comum (`n++`) e se lê sem marca (`n`), e o derivado se
escreve com `$derived(2 * n)`; as runas são palavras-chave do compilador
(`acervo/paginas-web/svelte2026-state.md` e `svelte2026-runes.md`,
cópias de 29/10/2026). A leitura não se marca por chamada, e a célula
vem da família dos *signals* (decisão do autor de 07/11/2026).

Fontes revisadas:

- Ollila, Mäkitalo e Mikkonen (2022), *Journal of Web Engineering*,
  v. 21, n. 3, p. 789-814, sem entrada: descrevem e medem a estratégia
  de renderização do Angular, do React, do Vue, do Svelte e do Blazor.
  O Angular e o Svelte resolvem a atualização sem DOM virtual (p. 795);
  na Tabela 2 (p. 798), o Svelte processa só os componentes sujos e só
  os *bindings*, sem DOM virtual, e as diferenças teóricas aparecem nas
  medidas, muitas vezes em uma ordem de grandeza ou mais (p. 809). É a
  execução, que a grade deixa em segundo plano, e as versões são
  anteriores às runas. Conferido em 07/11/2026
  (`acervo/artigos/ollila2022-rendering-performance.pdf`); página
  impressa = página do PDF mais 788.
- Tsukanova e Zabrodin (2026, `tsukanova2026`), em russo: quatro
  estratégias de reatividade nas interfaces; a quarta é a do Svelte, que
  analisa as dependências na construção e gera o código imperativo de
  atualização, com a complexidade no compilador (p. 59). Conferido em
  07/11/2026, p. 6 do PDF.
- Lee, Ahn e Yi (2025, `lee2025`), Tabela 2 (p. 289:38): o Svelte com
  runas não relê a especificação do componente, processa a alteração na
  hora e usa *signals*; sem runas, a primitiva é "Compiler-assisted". O
  contador em Svelte está na p. 289:41, e o Svelte aparece entre os
  *frameworks* com outros modelos de reatividade na p. 289:24.
  Conferido em 07/11/2026.
- Sperber e Schlegel (2025, `sperber2025`), p. 32: o Angular, o Svelte e
  o Vue.js, *toolkits* orientados a objetos, constroem a tela uma vez e
  atualizam só as partes que dependem da mudança, com um pré-processador
  que gera o código de atualização a partir do de construção; o preço é
  o modelo ficar acoplado à tela. Conferido em 07/11/2026.
- Grolaux et al. (2026, `grolaux2026`), p. 13: o Svelte atualiza o DOM
  por mutação direta, sem DOM virtual. Conferido em 07/11/2026, p. 7 do
  PDF; os trechos estão em `texto/fontes/grolaux2026.org`.
- Bahr (2025, `bahr2025`), pré-publicação, p. 25: o Svelte entre os
  *frameworks* em que os *signals* são células graváveis, alteradas por
  *setters* nos *callbacks* de evento. Conferido em 07/11/2026.
- Borze et al. (2025), EMES, IEEE, sem entrada: duas páginas (clima e
  notícias) em React e em Svelte, com o pacote menor e o carregamento
  mais rápido no Svelte, pelo compilador, sem DOM virtual (p. 2-3); não
  lê a notação. Conferido em 07/11/2026
  (`acervo/candidatas/2026-11-05-lacuna/borze2025-react-svelte.pdf`).
- Evergreen (2023), dissertação, p. 21: o Svelte, de API parecida com a
  do React, sem DOM virtual, entre os *frameworks* que ganham interesse.
  Conferido em 07/11/2026.
- Botu (2026), trabalho de bacharelado em LUT, sem entrada: a mesma
  aplicação de notas em React, Svelte e Qwik, medida no Lighthouse; o
  Svelte teve o menor tempo de desenvolvimento, pela sintaxe próxima do
  HTML, do CSS e do JavaScript (p. 30). Conferido em 07/11/2026; página
  impressa = página do PDF menos 3. Não é revisado por pares.
- Dékány (2025), bacharelado na Universidade Masaryk, sem entrada:
  React, Vue.js e Svelte com o mesmo Vite, em protótipos e medidas de
  atualização do DOM, de alteração de estado aninhado, de tratadores de
  evento e de campos de entrada, e na facilidade de uso e nas
  ferramentas (resumo, p. 4 do PDF). Conferido em 07/11/2026
  (`acervo/tccs/ingles/dekany2025-react-vue-svelte.pdf`), sem linha em
  `acervo/procedencia.tsv`.

Não serve de fonte: Bhardwaz e Godha (2023), INOCON, IEEE, DOI
10.1109/INOCON57975.2023.10101104. A comparação é uma tabela de
"excelente" e "bom" que os autores dizem tirar de conhecimento geral (p.
3), os parágrafos se repetem da p. 1 à p. 5, e a lista de referências
guarda exemplos do modelo de artigo da IEEE (p. 5-6). Lido em
06/11/2026.

**O que falta.** Um passo que mude só a notação dentro da célula do
Solid: a leitura sem marca e o compilador, contra a leitura por chamada.
O Svelte tem sintaxe e arquivo próprios (`.svelte`), e o passo mudaria
também a montagem da tela, que no Solid é JSX. Em 26/09/2026, era o
mais admirado do Stack Overflow 2025 (`docs/plataformas/web.md`, seções
"Uso" e "Prós e contras de cada escolha do ADR 0013").

## Vue

**Célula.** Atribuição × granular, com o Solid (decisão do autor de
29/10/2026). O estado se declara com `ref(0)`, se lê com `.value` no
código e sem ele no *template*, e se altera por atribuição
(`n.value++`); a documentação diz que os *signals* são "the same kind of
reactivity primitive as Vue refs" (`acervo/paginas-web/vuejs2026-reactivity-depth.md`,
seção "Connection to Signals", cópia de 29/10/2026). Na execução, a
tela ainda passa pelo DOM virtual, com o compilador, e o Vapor Mode,
"Solid-inspired", ainda não é estável (a mesma seção; 3.6.0-rc.9 em
`docs/plataformas/web.md`, seção "O modelo de reatividade segundo a
documentação oficial"). O Vue fica no granular pelo derivado em
`computed`, que roda só quando a dependência muda, e não pela função de
renderização que o *template* gera (ADR 0049).

Fontes revisadas, teses e dissertações:

- Ollila, Mäkitalo e Mikkonen (2022), Tabela 2 (p. 798): o Vue processa
  só os componentes sujos e só os *bindings*, com DOM virtual; o custo
  dos *proxies* entra na discussão (p. 807, pela varredura). Conferido
  em 07/11/2026, a tabela.
- Lee, Ahn e Yi (2025, `lee2025`), Tabela 2 (p. 289:38): não relê a
  especificação, alteração imediata, *signals*; o contador na p.
  289:41. Conferido em 07/11/2026.
- Sperber e Schlegel (2025, `sperber2025`), p. 32, com o Svelte e o
  Angular (seção "Svelte"). Conferido em 07/11/2026.
- Grolaux et al. (2026, `grolaux2026`), p. 13: o Vue, com o React, entre
  os sistemas que usam DOM virtual; p. 14: os autores comparam a própria
  biblioteca com o Vue.js. Conferido em 07/11/2026, p. 7 e 8 do PDF.
- Bahr (2025, `bahr2025`), pré-publicação, p. 25 (seção "Svelte").
- Dymora, Mazurek e Nycz (2023), JETACOMPS, n. 4, sem entrada: a mesma
  loja virtual em Angular, Vue e React, com o tempo de compilação e as
  linhas e os caracteres de HTML, CSS e *script* (Tabela 2, p. 220); o
  Vue ficou no meio, e o tempo de escrita não se compara, porque o
  Angular foi escrito primeiro (p. 221). Conferido em 07/11/2026;
  página impressa = página do PDF mais 209.
- Hoffmann, Pinto e Uriarte (2023), REIS, sem entrada: React, Angular e
  Vue por popularidade e desempenho (resumo, p. 1). Conferido em
  07/11/2026, o resumo (`acervo/artigos/pinto2023-react-angular-vue.pdf`).
- Madsen et al. (2020, `madsen2020`), ECOOP, p. 12:24: o Vue.js, outra
  biblioteca parecida com o React, focada na camada da tela.
- Krouse (2018), p. 1: o Vuex se inspira na arquitetura do Elm.
- Evergreen (2023), dissertação, p. 20-21: o Vue como *framework* MVVM e
  progressivo. Conferido em 07/11/2026.

**O que falta.** Um passo dentro da célula do Solid, como o do Svelte,
com o *template* do Vue no lugar do JSX. Se o Vapor Mode estabilizar, o
Vue terá as duas execuções na mesma notação, que a grade, por
classificar o que se escreve, não separa.

## Angular

**Célula.** Atribuição × granular, com o Solid (decisão do autor de
29/10/2026). O estado se declara com `signal(0)`, se lê por chamada
(`this.n()`, `{{ n() }}`) e se altera com `set` ou `update`
(`acervo/paginas-web/angular2026-signals.md`, cópia de 29/10/2026). O
Angular com *signals* esteve na análise até 19/10/2026, e o código de
quatro interfaces fica no commit anterior ao que tirou
`fora-da-analise/` (`docs/plataformas/web.md`, seção "Tecnologias por
modelo de programação").

Sem *signals*, atribuição × re-renderização. O *playground* oficial
(`acervo/paginas-web/angular2026-control-flow.ts`, cópia de 07/11/2026)
guarda o estado em campo comum (`todos = []`), altera por atribuição no
tratador (`this.todos.push(...)`) e lê sem marca no *template*
(`todo.done`); o derivado se escreve como *getter* ou método, que roda
de novo a cada detecção de mudança. A classe não roda de novo, mas o
código do derivado, sim, e a coluna vai pela releitura do derivado (ADR
0049). Desde a v21, o Angular vem sem ZoneJS por padrão
(`angular2026-zoneless.md`).

Fontes revisadas, teses e dissertações:

- Ollila, Mäkitalo e Mikkonen (2022), Tabela 2 (p. 798): o Angular
  processa todos os componentes e só os *bindings*, sem DOM virtual; a
  versão estudada é anterior aos *signals*. Conferido em 07/11/2026.
- Tsukanova e Zabrodin (2026, `tsukanova2026`), p. 59: o Angular até a
  versão 17, com o Zone.js, que intercepta as operações assíncronas e
  verifica a árvore inteira, e o Angular Signals desde a 17, com o
  Solid, em que o componente se inicializa uma vez e só os nós do DOM
  que dependem do *signal* mudam. Conferido em 07/11/2026.
- Lee, Ahn e Yi (2025, `lee2025`), Tabela 2 (p. 289:38): não relê a
  especificação, alteração imediata, *signals*; o contador na p.
  289:40. Conferido em 07/11/2026.
- Sperber e Schlegel (2025, `sperber2025`), p. 32 (seção "Svelte").
- Bahr (2025, `bahr2025`), pré-publicação, p. 25 (seção "Svelte").
- Dymora, Mazurek e Nycz (2023), p. 220-221 (seção "Vue"): o Angular
  teve a compilação mais longa e o código mais extenso, e o componente
  fica em três arquivos (p. 214). Conferido em 07/11/2026.
- Evergreen (2023), dissertação, p. 20: o Angular, com o *data binding*
  que leva a alteração do estado à tela; p. 34: o NgRx, inspirado no
  Redux, sobre o RxJS. Conferido em 07/11/2026.
- Narechania et al. (2025, `narechania2025`) e Verma et al. (2026,
  `verma2026`) escreveram as próprias bibliotecas em Angular e não
  avaliam a notação dele (`texto/fontes/narechania2025.org` e
  `verma2026.org`).

**O que falta.** O mesmo passo do Vue e do Svelte, dentro da célula do
Solid. Com o Solid, o Angular varia também na montagem da tela, no
modelo de componente (classe, decorador, injeção de dependências) e na
API além do *signal*, o que o tirou da análise em 19/10/2026 (ADR 0013).

## Preact

**Célula.** Duas notações. Com *hooks*, atribuição × re-renderização,
como o React: o `useState` faz o componente renderizar de novo a partir
de onde foi usado. Com `@preact/signals`, o estado se declara com
`signal(0)`, se lê e se altera por `.value`, e o *signal* passado direto
ao JSX (`{count}`) atualiza o texto sem renderizar o componente de novo,
enquanto `{count.value}` o renderiza. Pela releitura do derivado (ADR
0049), a implementação com *signals* fica em atribuição × granular só
quando escreve `{count}`, `computed`, `<Show>` e `<For>` em todo lugar,
e em atribuição × re-renderização quando o JSX lê o `.value`, como no
`todos.value.map(...)` do próprio guia. Documentação lida em 07/11/2026, sem
cópia: preactjs.com/guide/v10/hooks e /guide/v10/signals (a página
avisa que a versão atual é a 11.2.0).

Fontes revisadas:

- Lee, Ahn e Yi (2025, `lee2025`), Tabela 2 (p. 289:38): o Preact relê
  a especificação, enfileira a alteração e usa *hooks*, como o React; o
  contador na p. 289:38; entre os *frameworks* na p. 289:24. Conferido
  em 07/11/2026. A tabela não fala dos *signals* do Preact.
- Madsen et al. (2020, `madsen2020`), ECOOP, p. 12:24: o Preact como
  biblioteca leve no estilo do React, com o DOM virtual mais fino
  possível sobre o real. Conferido em 07/11/2026.
- Faizah et al. (2026), Indonesian Journal of Applied Informatics, sem
  entrada: Redux, Zustand e os *signals* do Preact dentro do React
  (`@preact/signals-react`, p. 7), em duas aplicações, com memória, CPU,
  tempo de renderização e pacote; os *signals* ganharam em todas as
  medidas (resumo, p. 1). Mede desempenho, e não a notação, e o artigo
  está em indonésio. Conferido em 07/11/2026
  (`acervo/candidatas/2026-11-05-lacuna/faizah2026-redux-zustand-signals.pdf`).

Documentação e literatura cinzenta: Hagemeister e Miller (2022),
*Introducing Signals*, em `docs/plataformas/web.md`, seção "Artigos não
acadêmicos mais citados"; em 26/09/2026, 38,5 milhões de *downloads*
por semana do `preact` e 2,6 milhões do `@preact/signals` (a mesma nota,
seção "Uso").

**O que falta.** Com *hooks*, nada que o React já não dê. Com *signals*,
o Preact daria, numa tecnologia e com o mesmo JSX, o passo da
re-renderização ao granular, que o ADR 0013 recusou ao Lit com
`@lit-labs/signals` porque o `render()` continua a executar: aqui
também o componente continua a renderizar quando lê o `.value`, e o
passo só mudaria a coluna se nenhuma leitura relesse o componente (ADR
0049). Falta a fonte revisada
sobre os *signals* do Preact.

## Qwik

**Célula.** Atribuição × re-renderização, quase sempre. O estado se
declara com `useSignal(0)` ou `useStore({...})` e se altera por
atribuição no tratador (`count.value++`, `state.count++`), e o derivado
se escreve com `useComputed$`, que a documentação compara ao `memo` de
outros *frameworks*. Na página do conceito
(`acervo/paginas-web/qwik2026-reactivity.mdx`), a leitura simples
atualiza só o nó de texto, e a leitura num ramo do JSX, como no
`ComplexCounter`, refaz o componente. Pela releitura do derivado (ADR
0049), a implementação que relê em algum ponto fica na
re-renderização, e o granular só vale para o código sem leitura em
ramo. O que distingue o Qwik é a
"resumability": o servidor serializa no HTML o estado e os tratadores, e
o navegador retoma sem hidratar, carregando o código de cada tratador
marcado com `$()` só quando ele é chamado. Documentação lida em
07/11/2026, sem cópia: qwik.dev/docs/components/state,
/docs/concepts/resumable e /docs/advanced/dollar.

Fontes:

- Botu (2026), trabalho de bacharelado, LUT: a "resumability" e a
  divisão do código em pedaços carregados sob demanda (p. 13); na
  aplicação de notas, o estado em `useSignal` e os tratadores em `$()`
  (p. 26); o Qwik teve a curva de aprendizado mais íngreme, pelos
  conceitos novos (p. 30). Conferido em 07/11/2026. Não é revisado por
  pares.
- Shrinivass (2025), pré-publicação no arXiv, sem entrada: os
  experimentos são no Angular, e o Qwik aparece com o Angular e o Solid
  entre os *frameworks* a que a arquitetura com *signals* serviria (p.
  1 e 9). Conferido em 07/11/2026
  (`acervo/artigos/shrinivass2025-signal-first.pdf`).
- Vepsäläinen, Hellas e Vuorimaa (2023), *The State of Disappearing
  Frameworks in 2023*, WEBIST 2023, v. 1, p. 232-241, DOI
  10.5220/0012174000003584: a "resumability" sobre a hidratação, a
  divisão automática do código e o *runtime* pequeno do Qwik (p. 237).
  Conferido em 07/11/2026, na versão publicada
  (`acervo/candidatas/2026-11-07-alternativas/vepsalainen2023-state-disappearing.publicada.pdf`).
- Vepsäläinen, Hellas e Vuorimaa (2023), *The Rise of Disappearing
  Frameworks in Web Development*, ICWE 2023, Springer, DOI
  10.1007/978-3-031-34444-2_23, que Botu cita (p. 34) para a
  "resumability": o manuscrito aceito do arXiv está em
  `acervo/candidatas/2026-11-07-alternativas/vepsalainen2023-disappearing-frameworks.pdf`,
  ainda não lido; a versão da Springer não tem cópia.

Literatura cinzenta: Hevery (2023), autor do AngularJS e do Qwik, em
`docs/plataformas/web.md`, seção "Artigos não acadêmicos mais citados".

**O que falta.** Uma fonte revisada que compare a notação e a
renderização no servidor, porque a vantagem do Qwik
está no carregamento e na retomada no navegador, e as interfaces do TCC
se montam no navegador, sem renderização no servidor (leitura nossa).

## Astro

**Célula.** Nenhuma. Os componentes `.astro` são *templates* de HTML
sem execução no navegador ("HTML-only templating components with no
client-side runtime"), e a interação vem de ilhas, componentes de
outros *frameworks* (React, Preact, Svelte, Vue, Solid) hidratados um a
um conforme a diretiva `client:*`. O estado no navegador, quando há, é o
do *framework* da ilha, e a célula é a dele. O Astro decide onde e
quando o código roda (no servidor, na construção, no navegador ao
carregar ou ao ficar visível), e a grade do ADR 0021 não tem esse eixo.
Documentação lida em 07/11/2026, sem cópia:
docs.astro.build/en/concepts/islands e
/en/guides/framework-components.

Fontes: Bai (2023), pré-publicação no
arXiv sobre o Million.js, cita o Astro entre os metaframeworks que
melhoram o carregamento do conteúdo estático (p. 1) e que exploram a
geração estática e a renderização no servidor com hidratação parcial
(p. 2). Conferido em 07/11/2026
(`acervo/candidatas/2026-10-15-pr/bai2023-millionjs.pdf`).
A fonte revisada é Vepsäläinen, Hellas e Vuorimaa (2023), no WEBIST,
que descrevem as ilhas do Astro e o `client:load` (p. 235), conferido
em 07/11/2026; as duas cópias estão na seção "Qwik".

**O que falta.** Um eixo novo, ou uma pergunta nova: o Astro compara
arquiteturas de entrega da página, e não notações do estado.

## Menção honrosa: o Foldkit

**Célula.** Mensagem × re-renderização, com o React com `useReducer` e o
Elm (levantamento de 29/10/2026). É a arquitetura do Elm em TypeScript,
sobre o Effect: o modelo é a fonte única do estado, e toda transição
fica visível no `update` (`acervo/paginas-web/foldkit2026-readme.md`,
cópia de 29/10/2026). As assinaturas ligam o modelo a um `Stream` de
mensagens do Effect (`acervo/paginas-web/foldkit2026-subscriptions.html`).

Estado: o primeiro commit é de 21/06/2025 (`b0f63e3`, "Initial commit",
github.com/foldkit/foldkit), a primeira versão no npm, de 12/09/2025, e a
última, a 0.170.0, de 29/10/2026 (registro do npm, consultado em
07/11/2026). O README diz que o Foldkit é "pre-1.0" e está em
desenvolvimento ativo, com a API central estável na prática e
mudanças incompatíveis possíveis nas versões menores.

Fontes: nenhuma revisada; a tecnologia tem menos de um ano e meio.

**O que falta.** A versão 1.0. Em TypeScript, o Foldkit tiraria do
caminho a objeção do Elm (ADR 0001), e o par Foldkit × React com
`useReducer` ficaria na mesma célula, com o Effect e o modelo único de
diferença; o autor o deixou de lado em 29/10/2026 (decisão 5 do
levantamento).

## No acervo, ainda por ler

A varredura de 07/11/2026 (o Codex, sobre o texto extraído de todo o
`acervo/`) achou estas fontes, que ninguém conferiu no PDF; as páginas
são as dela e valem como pista:

- TCCs que comparam o Vue, o Angular ou ambos com o React, por
  desempenho, tamanho do código ou adoção: Amarante (2023, IFMG),
  Cavalcante (2025, UFC), Martins Filho (2023, UFC), Scotti (2019,
  UFMG), em `acervo/tccs/portugues/` e
  `acervo/candidatas/2026-11-05-lacuna/`; Almeida (2022, UFRN), sobre a
  gerência de estado no Angular;
- Lima (2024), tese na UFPE sobre a usabilidade de APIs de PR, com o
  Angular (`acervo/teses/lima2024-pr-api-usability.pdf`);
- Shahoor et al. (2023, `shahoor2023`), ASE, conserto de vazamentos de
  memória em aplicações Angular;
- Jain (2024), IJFMR, o desenvolvimento por componentes, com o Vue e o
  Angular, sem medida controlada;
- Ramos et al. (2016), PLATEAU, levantamento com programadores do
  AngularJS, a versão anterior ao Angular, fora desta lista;
- Pronina e Kyrychenko (2022), COLINS, Redux e *hooks* no React, que
  resume estudos anteriores com o Svelte, o Vue e o Angular (p. 2 e 9).

Das cópias sem linha em `acervo/procedencia.tsv` (Dékány, Grešak,
Luxemburk, Amarante), o autor diz de onde vieram antes de o texto as
citar (ADR 0039).

## Pistas sem PDF

Citadas pelas fontes acima e ainda fora do acervo:

- Vepsäläinen, Hellas e Vuorimaa (2023), ICWE, na versão da Springer,
  sobre os *frameworks* que enviam pouco JavaScript ao navegador (Botu,
  2026, p. 34): o Qwik e, talvez, o Astro; o manuscrito aceito do arXiv
  está no acervo (seção "Qwik").
- Putra et al. (2025), *Technical Performance Comparison of Modern
  Frontend Frameworks: Study on Svelte, React, and Vue*, Brilliance,
  v. 5, n. 1, p. 355-364, DOI 10.47709/brilliance.v5i1.6133 (Grolaux et
  al., 2026, referência 35).
- Salmi (2020), dissertação em Tampere, o Elm contra o JavaScript
  orientado a eventos, e Holappa (2018), bacharelado em Oulu, sobre o
  Elm (Evergreen, 2023, p. 57).

## Histórico

Criada em 07/11/2026, a pedido do autor, com a lista das tecnologias e o
Foldkit em menção honrosa; o autor escolheu a nota nova, e não uma
seção de `docs/plataformas/web.md`, porque esta é de Fontes e aquela,
de Referência. Ainda em 07/11/2026, a grade passou ao critério do ADR
0049, a releitura do derivado: o Qwik saiu da coluna a conferir, o
Preact com *signals* ficou no granular só sem leitura que relê o
componente, o Angular sem *signals* entrou na
re-renderização, e o Elm até a 0.16 passou da acumulação ×
re-renderização aos combinadores.
