# Abstrações da PR e da PFR: *behaviors*, *signals*, eventos e as distinções entre eles

Fontes. Como cada tecnologia da PR e da PFR nomeia e modela o
*behavior* e o evento, e as quatro distinções que separam as
tecnologias: o tempo contínuo e o discreto, o *signal* só de leitura e
o gravável, a primitiva de uma linguagem e a abstração de uma
biblioteca, e o nome contra o que a abstração é.

**Conclusão.** Em 29/11/2026, só o Fran e o Yampa modelam o *behavior*
como função do tempo contínuo. Nas outras tecnologias da tabela que têm
*behavior*, ele tem valor em qualquer instante, mas só muda em
instantes discretos, como os degraus de Reynders, Piessens e Devriese
(2020, p. 6:4). O Elm, da versão 0.17 em diante, trocou os *signals*
por outra coisa, e a nota não achou *behavior* nele; no RxJS, uma
abstração próxima do *behavior* se obtém com operadores como o
`startWith` e o `reduce` ou com o `BehaviorSubject`, abstração
secundária. O nome não diz de que lado de cada distinção a abstração
cai: *signal* nomeia o *behavior* contínuo de Courtney (2003), o
discreto do Elm de 2013 e o *signal* gravável do Solid e do Angular, e
o mesmo *behavior* se chama `Property` no Bacon.js. Por isso a
comparação entre tecnologias se faz pelo tempo e por quem escreve o
valor, e não pelo nome (seção "O mesmo nome dos dois lados de uma
distinção").

**Fontes centrais.** Zimmerle e Gama (2025, `zimmerle2025`,
p. 1509-1510), com `peso = {central}` no `refs.bib`: os nomes *behavior*
e *signal*, a `Property` e o `EventStream` do Bacon.js e o `Observable`
do RxJS. Também centrais, a nota cita Bainomugisha et al. (2013,
`bainomugisha2013`), no tempo do Fran e no nome do Scala.React, e Lee,
Ahn e Yi (2025, `lee2025`), nas primitivas. Pesam mais nesta nota, com
`peso = {apoio}`,
Czaplicki e Chong (2013, `czaplicki2013`, p. 411), o contraste explícito
entre o *signal* contínuo da maioria das linguagens de PFR e o discreto
do Elm, e Bahr (2025, `bahr2025`, p. 25), o *signal* só de leitura da
PFR contra o gravável do Solid, do Angular e da proposta TC39.

**Leitura.** Em 29/11/2026, o agente leu cada trecho desta nota, em
todas as seções, na cópia de `acervo/`, com a página: todos estão
**conferidos**, no sentido da legenda de `docs/README.md`, salvo onde a
nota diz **sem entrada**, sem cópia ou **leitura nossa**. Os trechos
que o texto já cita estão também em `texto/fontes/<chave>.org`, que é a
cópia canônica; a tabela os repete pela exceção da regra 1 de
`docs/README.md`, seção "Onde guardar um trecho novo".

O texto trata o assunto em `texto/modelos.org`, no commit `fdba5e67b`:

- a definição dos *behaviors* e dos eventos, o tempo contínuo e o
  discreto e a figura `fig:tempo-continuo-discreto`, no parágrafo que
  começa por "A [[gls:pr]] traz duas" (l. 790-814);
- os nomes nas bibliotecas, no parágrafo que começa por "Nas
  bibliotecas de [[gls:pr]], as duas" (l. 944-958);
- as primitivas do Flapjax e do Elm, na frase que cita `lee2025`
  p. 289:24-289:25 (l. 1015-1016).

O verbete PF, PR, PFR do `GLOSSARY.md` diz o que entra na PFR e na PR.
As definições gerais da PR estão em
`docs/bibliografia/programacao-funcional-e-reativa.md`, e o *signal*
como abstração sem sintaxe própria, em
`docs/paradigma-modelo-e-notacao.md`, seção "Notação nas DCs: o que
conta e onde as DCs param".

## As abstrações por tecnologia

Em 29/11/2026, a página é a impressa, salvo nas fontes sem numeração ou
com numeração própria, em que a nota diz "PDF p.": o relatório de
Maier, Rompf e Odersky (2010), o de Salvaneschi, Hintz e Mezini (2014) e a
cópia de Cooper e Krishnamurthi (2006). A cópia de Salvaneschi et al.
(2017) é a do autor, numerada de 1, e a nota dá as duas páginas, como
`docs/bibliografia/programacao-funcional-e-reativa.md`. A de Czaplicki e
Chong (2013) também é numerada de 1: as p. 411, 412 e 415 da publicação,
que a nota cita, são as p. 1, 2 e 5 dela (**cópia**). A coluna
"Tempo" diz quando o *behavior* muda; "discreto" qualifica os instantes
de mudança, que podem ser irregulares, e não o tipo do valor. A coluna
"Evento" dá o nome da abstração do evento e onde ele está; os trechos
estão na seção "O evento de cada tecnologia".

| Tecnologia | *Behavior* | Tempo | Trecho do *behavior* | Fonte e página | Evento |
|---|---|---|---|---|---|
| Fran | *behavior* | contínuo: o tempo é o domínio | "Values, called behaviors, that vary over continuous time are the chief values of interest" | Elliott e Hudak 1997 (`elliott1997`), p. 264 | `Event` (p. 264) |
| Fran e Yampa | *behavior* | contínuo, com integral e derivada | "dedicated operations working on continuously changing values, such as integral and derivative, which are lacking in other languages" | Bainomugisha et al. 2013 (`bainomugisha2013`), p. 52:4 | — |
| Yampa | *signal* e *signal function* | contínuo | "Time is continuous, and is represented as a non-negative real number"; `Signal a = Time → a` e `SF a b = Signal a → Signal b` | Courtney 2003 (`courtney2003`), p. 109 | `Event a` (p. 112) |
| Scala.React | `Signal` | discreto, embora o artigo diga "continuous" | "Trait Signal is the continuous counterpart of trait Events"; o modelo de tempo, na seção "Tempo contínuo e tempo discreto" | Maier, Rompf e Odersky 2010 (`maier2010`), PDF p. 5; o nome, em Bainomugisha et al. 2013, p. 52:21 | `Events` e `EventSource` (PDF p. 3) |
| REScala | `Signal` e `Var` | discreto: a mudança de uma dependência dispara a reavaliação | "any subsequent change of them triggers a reevaluation of s" | Salvaneschi, Hintz e Mezini 2014 (`salvaneschi2014a`), PDF p. 4, § 3.1 | `Event`, declarado por `evt` (PDF p. 5) |
| REScala | `Signal` e `Var` | discreto | "Any change to a source on which a signal depends results in the language runtime automatically recomputing the expression defining the reactive value" | Salvaneschi et al. 2017 (`salvaneschi2017`), p. 1126 (p. 2 da cópia) | — |
| FrTime | *behavior* | discreto, embora os autores digam "continuous" | "a signal that is defined at every point in time, or continuous"; em nota, "the language only applies f to the argument initially and each time it changes" | Cooper e Krishnamurthi 2006 (`cooper2006`), PDF p. 2 | *event stream* (PDF p. 2) |
| Flapjax | *behavior* | discreto: o último valor fica disponível entre as mudanças | "continuously yielding the most recent value on the stream"; "`timerB(1000)` creates a behavior that updates every second" | Meyerovich et al. 2009 (`meyerovich2009`), p. 10 e 3 | *event stream* (p. 3) |
| Elm, até a versão 0.16 | *signal* | discreto | "In Elm, signals change only when a discrete event occurs"; "In Elm, all signals are discrete" | Czaplicki e Chong 2013 (`czaplicki2013`), p. 411 e 412 | nenhuma própria: o evento é o valor novo de um *signal* de entrada (p. 415, **leitura nossa**) |
| Elm, da versão 0.17 em diante | nenhum | — | no anúncio do Elm 0.17, "everything related to signals has been replaced with something simpler and nicer" | Czaplicki 2016, `acervo/czaplicki2016-farewell-frp.elm`, l. 59-60; `czaplicki2016` no `refs.bib` desde 01/12/2026 | — |
| Bacon.js | `Property` | discreto: guarda o último valor emitido, quando há um | "if the Property has previously emitted the value `x` to its subscribers and that is the latest value emitted, it will deliver this value to the new subscriber" | `acervo/paginas-web/baconjs2026-readme.md`, l. 376-378; **sem entrada** no `refs.bib` | `EventStream` (l. 124) |
| RxJS | `BehaviorSubject`, secundário | discreto: o Rx não modela valores contínuos | Rx e Bacon.js "do not attempt to model continuous time-changing values"; "Some Observables are guaranteed to emit synchronously, such as `BehaviorSubject`" | Salvaneschi et al. 2017, p. 1126 (p. 2 da cópia); `acervo/paginas-web/angular2026-rxjs-interop.md`, l. 48, **sem entrada** no `refs.bib` | `Observable` (Zimmerle e Gama 2025, p. 1510) |
| Solid | *signal* | discreto: muda quando o *setter* é chamado | o *getter* "returns the current value and tracks dependencies when called within a reactive context", e o *setter* "updates the signal's value and notifies all dependent computations" | `acervo/paginas-web/solidjs2026-create-signal.mdx`, l. 103-104; **sem entrada** no `refs.bib` (não é `solidjs2026`, que é a página de *fine-grained reactivity*) | nenhuma própria: o tratador do DOM chama o *setter* (l. 118, **leitura nossa**) |
| Angular | `signal` e `computed` | discreto: o `signal` muda pelo `set` ou pelo `update` | "Change the value of this signal by calling its `set` method" | `acervo/paginas-web/angular2026-essentials-signals.md`, l. 18; **sem entrada** no `refs.bib` | não achado no acervo |
| Proposta TC39 | *signal* | discreto, segundo Bahr | os *signals* desse grupo são graváveis pelo *setter* (seção "*Signal* só de leitura e *signal* gravável") | Bahr 2025, p. 25; a proposta mesma está sem cópia no acervo (referência de Bahr na p. 27) | — |
| Rizzo e Async RaTT | `Sig A` | discreto e assíncrono: cada valor novo vem quando o relógio do passo bate (Bahr não diz "discrete"; **leitura nossa**, pela definição da coluna) | `Sig A` tem "the signal's current value v : A, a clock θ, and a delayed computation f that produces a new value of type Sig A as soon as θ ticks" | Bahr 2025, p. 2 e 4 | a entrada num canal `Chan A` (p. 6 e 12) |
| Async Rattus e Widget Rattus | `Sig a` | discreto e assíncrono | "a signal produces a sequence of values v0, v1, ..., each triggered by a corresponding clock"; a introdução parte de `type Sig a = Time → a` e chama a forma modal de "(discrete) signals" | Disch et al. 2026 (`disch2025`), p. 102, 93 e 94 | a entrada num canal; no Widget Rattus, `AppEvent` (p. 96 e 110) |

O RxJS não tem uma abstração chamada `Signal`: o `toSignal` é do
Angular, cujo pacote "offers APIs that help you integrate RxJS and
Angular signals" (`acervo/paginas-web/angular2026-rxjs-interop.md`,
l. 3).

## O evento de cada tecnologia

Em 29/11/2026, o evento tem abstração própria em quase toda tecnologia
da tabela, com nomes diferentes; nas outras, ele é a mudança de um
*signal* de entrada ou a chamada de um tratador:

- **Fran**: "Like behaviors, events are first-class values. Events may
  refer to happenings in the real world (e.g. mouse button presses)"
  (Elliott e Hudak, 1997, p. 264); no levantamento, "Fran represents
  continuous time-varying values as behaviors while discrete values are
  represented as events" (Bainomugisha et al., 2013, p. 52:13).
- **Yampa**: "To model discrete events, we introduce the Event type",
  `data Event a = EvOcc a | NoOcc` (Courtney, 2003, p. 112).
- **Scala.React**: "Member clicks is publicly an instance of trait
  Events that extracts the immutable interface of EventSource" (Maier,
  Rompf e Odersky, 2010, PDF p. 3).
- **REScala**: `evt click: Event[(Int, Int)] = mouse.click` (Salvaneschi
  e Mezini, 2014, PDF p. 5); Salvaneschi et al. (2017, p. 1126, p. 2 da
  cópia) definem os eventos da PFR como "event streams (i.e., discrete
  time-changing values)".
- **FrTime**: "In addition to behaviors, there are signals called event
  streams that carry sequences of discrete values" (Cooper e
  Krishnamurthi, 2006, PDF p. 2).
- **Flapjax**: "an event stream is a potentially infinite stream of
  discrete events whose new events trigger additional computation"
  (Meyerovich et al., 2009, p. 3).
- **Elm de 2013**: "An event occurs when the signal represented by a
  source node produces a new value. Input signal events are triggered
  by the external environment, for example, mouse clicks or key
  presses" (Czaplicki e Chong, 2013, p. 415). Que o Elm não tenha tipo
  próprio de evento é **leitura nossa**: o artigo só tipa os *signals*.
- **Bacon.js**: "Each EventStream represents a stream of events"
  (`baconjs2026-readme.md`, l. 124).
- **RxJS**: "RxJS, on the other hand, puts more emphasis on the Events
  abstraction (named Observable)" (Zimmerle e Gama, 2025, p. 1510).
- **Solid**: o exemplo do `createSignal` liga o clique ao *setter*,
  `onClick={() => setCount(count() + 1)}`
  (`solidjs2026-create-signal.mdx`, l. 118); que o Solid não tenha
  abstração própria de evento é **leitura nossa**.
- **Angular**: não achado no acervo. O RFC dos *signals* do Angular
  (`acervo/rickabaugh2023-angular-signals-rfc.txt`) fala do
  `EventEmitter`, mas a cópia não tem linha em `acervo/procedencia.tsv`
  e não se cita antes de o autor dizer de onde ela veio (ADR 0039).
- **Rizzo**: "A Rizzo program receives inputs from its environment via
  channels. A channel of type Chan A can receive data of type A", e o
  evento é a chegada de um dado ao canal (Bahr, 2025, p. 6); o Async
  RaTT "distinguishes between push and pull channels" (p. 12).
- **Async Rattus e Widget Rattus**: "An Async Rattus program may receive
  data from several input channels such as the keyboard or a button on
  a GUI" (Disch et al., 2026, p. 96); no Widget Rattus, o clique do
  botão produz `AppEvent click ()` (p. 110).

O canal como entrada de um programa de PFR, e o que isso pede de
`texto/modelos.org`, está em
`docs/bibliografia/programacao-funcional-e-reativa.md`, seção
"Vocabulário de composição e de canal".

## Tempo contínuo e tempo discreto

Em 29/11/2026, três fontes do acervo explicitam a distinção, cada uma
num grau de detalhe:

- Bainomugisha et al. (2013, p. 52:2) a põem entre as duas abstrações:
  "behaviors for representing continuous time-varying values and events
  for representing discrete values". O "discrete values" se lê como os
  valores que ocorrem em instantes discretos, e não como um tipo de
  valor; é a leitura que `texto/modelos.org` adota no parágrafo que
  começa por "A [[gls:pr]] traz duas".
- Czaplicki e Chong (2013, p. 411) a põem entre linguagens: "Semantics
  of most FRP languages assume that signals change continuously", e,
  no mesmo resumo, "In Elm, signals change only when a discrete event
  occurs".
- Reynders, Piessens e Devriese (2020) a põem dentro do *behavior*:
  "Discrete behaviors only change at discrete times, which behave as
  right continuous step functions" (p. 6:4), e os não discretos "may
  change continuously over time or at unknown times" (p. 6:12). É o
  trecho que sustenta, no texto, o *behavior* discreto como função em
  degraus.

Salvaneschi et al. (2017, p. 1140, p. 16 da cópia) usam o par para
separar as duas abstrações do REScala: sem *signals*, a linguagem "does
not distinguish between continuous (signals) and discrete (events)
time-changing values". Aqui, "continuous" quer dizer que o valor existe
entre os eventos, como no FrTime e no Flapjax, e não que ele muda
continuamente. Esse uso de "continuous" para o valor sempre disponível
engana com facilidade na leitura das fontes: Maier, Rompf e Odersky
(2010) chamam o `Signal` de "continuous counterpart" dos eventos (PDF
p. 5) e, quatro páginas adiante, dizem do Scala.React que "Its model of
time is thus a discrete one" (PDF p. 9).

## *Signal* só de leitura e *signal* gravável

Em 29/11/2026, a fonte revisada que separa os dois é Bahr (2025, p. 25):
as linguagens de PFR usam "mutable cells merely as an efficient
underlying implementation of read-only signals", enquanto o SolidJS, o
Vue, o Angular, o Svelte e a proposta TC39 "expose signals as writable
cells that can be mutated through setters – typically from event
callbacks". A distinção não é de tempo: os dois são discretos. É de
quem escreve o valor: no só de leitura, o valor sai das fontes de que
o *signal* depende; no gravável, o programa o escreve pelo *setter*.
O trecho canônico, com o link para o parágrafo, está em
`texto/fontes/bahr2025.org`.

As documentações mostram os dois lados na mesma API:

- no Angular, o `signal` muda pelo `set` e pelo `update`, e o
  `computed` "is read-only; it does not have a `set` or an `update`
  method" (`angular2026-essentials-signals.md`, l. 18-23 e 41);
- no Solid, o `createSignal` devolve o par *getter* e *setter*
  (`solidjs2026-create-signal.mdx`, l. 99-104);
- no REScala, a `Var` é a fonte "updated imperatively", e o `Signal`
  depende dela (Salvaneschi et al., 2017, p. 1126, p. 2 da cópia);
- no Scala.React, a `Var`, com o método `update`, é a "mutable
  subclass" do `Signal` (Maier, Rompf e Odersky, 2010, PDF p. 5).

O texto usa o lado gravável em `texto/modelos.org`, na frase que começa
por "No Solid e no Angular, os /signals/ são células" (l. 948-950), com
Bahr (2025, p. 25). No `GLOSSARY.md`, "célula" é a célula da tabela dos
modelos de programação; por isso, fora da citação de Bahr, a nota diz
*signal* gravável, e não célula gravável.

## Primitiva da linguagem e abstração da biblioteca

Em 29/11/2026, as tecnologias da tabela se dividem em dois grupos pelo
lugar da abstração, e o Flapjax está nos dois:

- **primitiva de uma linguagem**: o *behavior* do Fran e do FrTime e o
  *signal* do Elm de 2013, uma "functional reactive programming
  language" (Czaplicki e Chong, 2013, p. 411); Lee, Ahn e Yi (2025,
  p. 289:24-289:25) põem os *signals* do Flapjax e das primeiras versões
  do Elm entre as "reactive primitives", contra os *hooks* do React;
- **abstração de uma biblioteca ou de um *framework***: o *behavior* do
  Flapjax "in library mode" (Meyerovich et al., 2009, p. 15), a
  `Property` do Bacon.js, o `Observable` do RxJS e os *signals* do Solid
  e do Angular; Bahr (2025, p. 25) põe o Yampa na "FRP as a Library",
  com uma interface restrita.

Dentro da biblioteca, a abstração pode ser a principal ou a secundária.
No RxJS, a principal é o fluxo de eventos (`Observable`), e "a close
abstraction can be obtained by using either operators like startWith
and reduce or a variation of Subject (i.e., BehaviorSubject), a
secondary Rx abstraction explored only in specific circumstances"
(Lima, 2024, p. 71; o mesmo em Zimmerle e Gama, 2025, p. 1510).

A classificação entre linguagem embutida e biblioteca, com Mernik et al.
(2005), está em `docs/paradigma-modelo-e-notacao.md`, seção "Linguagem
embutida e biblioteca"; esta seção não a repete.

## O mesmo nome dos dois lados de uma distinção

Em 29/11/2026, as fontes dão *behavior* e *signal* como nomes da mesma
abstração:

- Zimmerle e Gama (2025, p. 1509): "time-varying values, called
  Behaviors or Signals, and discrete values, known as Events or Event
  Streams";
- Bahr (2025, p. 1): "the notion of a signal [...] (or behaviour [...]),
  which represents a time-varying value";
- Disch et al. (2026, p. 93): "time varying values, called signals or
  behaviours";
- Bainomugisha et al. (2013, p. 52:21): "Behaviors in Scala.React are
  known as signals";
- Zimmerle e Gama (2025, p. 1510) e Lima (2024, p. 71): "Behaviors
  (called Property in the API) and Events (called EventStream)" no
  Bacon.js.

Nenhuma dessas passagens diz o tempo do *behavior*: Zimmerle e Gama
chamam os eventos de discretos e deixam em aberto quando o *behavior*
muda (p. 1509). A equivalência é de nome, e o tempo sai da coluna
"Tempo" da tabela. Sem essa ressalva, a frase "o *behavior* também se
chama *signal*" leva ao Solid a definição do *behavior* contínuo do
Fran. `texto/modelos.org` faz essa ressalva logo depois, ao dizer que
os *signals* do Solid e do Angular só mudam quando o *setter* é chamado
(l. 946-950), e o `decorrido` do cronômetro em Solid não é função do
tempo como o *behavior* do Fran, na frase que começa por "Apesar do
nome, =decorrido=" (l. 972-974).

## Histórico

Criada em 29/11/2026 a partir de dois levantamentos de 28/11/2026 feitos
pelo Codex nas correções da checagem da v0.13, guardados em
`tmp/pesquisas/2026-11-28-behaviors-continuos-e-discretos/`, fora do
git; tudo o que se aproveitou deles está nesta nota, relido no acervo.
A coluna "Evento" e a seção "O evento de cada tecnologia" saíram de uma
busca do Codex do mesmo dia, também relida no acervo. A nota deixou de
fora três cópias que os levantamentos usavam:
`acervo/paginas-web/google2026-angular-signals.txt` e
`acervo/rickabaugh2023-angular-signals-rfc.txt`, sem linha em
`acervo/procedencia.tsv`, e
`acervo/candidatas/2026-11-21-mvc-e-design-patterns/mogk2018-rescala-experience.pdf`,
ainda não lida. O `set` e o `update` do Angular vêm da cópia
`angular2026-essentials-signals.md`, que tem linha, e o evento do
REScala, de Salvaneschi, Hintz e Mezini (2014).
