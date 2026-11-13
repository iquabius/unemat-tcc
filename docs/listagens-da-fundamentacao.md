# As listagens que faltam na fundamentação

Referência: os conceitos que a análise (`texto/comparacao.org`) usa e que
a fundamentação (`texto/modelos.org`) introduz ou deveria introduzir, com a
listagem de código que cada um pede, a origem da amostra e a amostra.

**Conclusão.** Em 2026-11-12, sobre o `main` em `81701aa8`, a
fundamentação tem cinco listagens: o `for` e o `map` (`code:precos-for`,
`code:precos-map`) e o Contador em três modos da orquestração
(`code:contador-atribuicao`, `code:contador-mensagem`,
`code:contador-acumulacao`). Nenhuma mostra a propagação, que a primeira
rodada lê: os quatro modos (manual, por re-renderização, granular, por
combinadores) e o derivado só aparecem em prosa. A orquestração
sequencial, o *setter* e a combinação de fluxos de eventos também não
têm listagem, e a combinação de fluxos de eventos nem entra no
`modelos.org`: vem da introdução direto à análise. Das 17 linhas da
tabela, 10 pedem listagem nova; das outras sete, quatro já estão
cobertas, uma pede a troca da listagem que existe, e duas, uma decisão
do autor.

As amostras de origem (a) vêm das implementações da primeira rodada, as
únicas no `main` nesta data: a terceira rodada (Effect, `useReducer`,
RxJS) ainda não tem código, e por isso a orquestração sequencial, a
acumulação nas tecnologias e os combinadores têm só a fonte (b) ou o
rascunho (c). Os rascunhos não foram compilados: o `effect` não está
em nenhum `package.json` de `interfaces-graficas/`, e o `rxjs` só no do
cronômetro autoral, na versão 5.5.12, e não no das implementações. Passam pela
skill `forma-idiomatica` antes de ir ao texto.

## A cadeia

Os conceitos na ordem em que o `modelos.org` os traz, com o que a análise
faz com eles. "Sem apoio" marca o elo em que a análise usa o conceito sem
que a fundamentação o prepare com código, ou sem que o prepare de todo.

1. ***Callback*** ("Eventos, estado e *callbacks*", l. 53-62). A análise
   o usa no tratador do Web Component (`comparacao.org`, l. 91-95). Tem
   listagem, a `code:contador-atribuicao`, mas ela só vem na seção
   "Programação reativa", na l. 434, longe da definição.
2. **Orquestração por atribuição** (l. 117-122). Coberta pela
   `code:contador-atribuicao`.
3. **Orquestração sequencial** (l. 123-129). O cronômetro de Grolaux et
   al. (2026) fica em prosa. **Sem apoio**: a análise leva o Web
   Component a ela pelo Effect (`comparacao.org`, l. 309-310 e 515-516),
   e o `modelos.org` só nomeia o Effect de passagem (l. 460), sem dizer
   como ele escreve a espera do evento.
4. **Imperativo e declarativo em cada eixo** (l. 173-181). O jQuery e o
   React de Abramov (2019) ficam em prosa. **Sem apoio**: a análise cita
   o cronômetro do Flapjax, em que o tratador altera o valor e não o leva
   à tela (`comparacao.org`, l. 96-98), e a fundamentação não mostra o
   código dele.
5. ***Fold*** e `map` (l. 271-291). Cobertos pela `code:precos-map`; o
   *fold* reaparece no `scan` da `code:contador-acumulacao`.
6. **Derivado** (`var3 = var1 + var2`, l. 329-337). **Sem apoio**: a
   análise fala de derivados em 18 linhas (o total derivado, o estado
   derivado, os derivados no RxJS) e a fundamentação só tem a soma em
   prosa. A mesma soma tem listagem publicada nas duas formas, com
   *signal* e com o *Observer Pattern*, em Salvaneschi et al. (2017,
   p. 1127, Fig. 1), fonte que o `modelos.org` já cita.
7. ***Signal* e propagação granular** (l. 372-380). **Sem apoio**: a
   análise descreve o derivado do Solid como função e a leitura por
   chamada (`comparacao.org`, l. 253-266), sem listagem antes.
8. **Fluxo de eventos** (l. 372-387). Coberto pelo `fromEvent` da
   `code:contador-acumulacao`.
9. **Propagação por combinadores** (l. 381-384). **Sem apoio**: é o
   último passo da terceira rodada (`comparacao.org`, l. 318-320 e
   525-526).
10. **Orquestração por acumulação** (l. 381-384 e 443-453). Coberta pela
    `code:contador-acumulacao`, mas sem o "mesmo *reducer* no `scan`"
    que a análise repete três vezes (`comparacao.org`, l. 317, 520 e
    524): a listagem passa ao `scan` uma função própria, e não a
    `atualizar` da `code:contador-mensagem`.
11. **Propagação por re-renderização** (l. 389-396). **Sem apoio**: a
    análise mostra o contador do React só em prosa (`comparacao.org`,
    l. 243-245, que cita Lee et al., 2025, p. 289:2 e 289:4).
12. **A mesma montagem em dois modelos** (JSX no React e no Solid,
    l. 252-257). Sem listagem; a mesma dupla do elo 11 e do elo 7 a
    mostraria.
13. **Orquestração por mensagem** (l. 430-441). Coberta pela
    `code:contador-mensagem`. O `useReducer` e o *reducer* do Solid
    sobre um *signal* ficam para as listagens da análise.
14. ***Setter* e função atualizadora**. **Sem apoio**: a palavra
    *setter* não aparece no `modelos.org`; a orquestração por atribuição
    só se mostra pela atribuição a uma variável, e a análise diz que no
    React e no Solid o tratador "altera o *signal* por uma função"
    (`comparacao.org`, l. 243-245 e 267-269).
15. **Combinação de fluxos de eventos**. **Sem apoio**: o termo vem da
    introdução (`intro.org`, l. 28-32) e não entra no `modelos.org`
    (nenhum `gls:combinacao`), e a análise escolhe por ele as interfaces
    da terceira rodada (`comparacao.org`, l. 461-462 e 507-509). Três
    formas pedem código: o cancelamento da tentativa anterior, a espera
    depois da última tecla e a junção de fontes.
16. **Ciclo de vida e limpeza ao sair da tela**. **Sem apoio**: é regra
    da primeira rodada (`comparacao.org`, l. 579-582 e 589-590), e a
    fundamentação só cita o `useEffect` pelas dificuldades dele
    (l. 412-421). Decidir se a fundamentação o trata ou se ele fica
    para a análise.
17. **A acumulação ligada à tela no React e no Solid**. **Sem apoio**:
    a `code:contador-acumulacao` escreve no DOM pelo `subscribe`, com a
    propagação manual, e o núcleo combina a acumulação com a
    re-renderização e com o granular. A ponte entre o fluxo e o
    componente não aparece em nenhum dos dois capítulos.

A montagem da tela (`createElement`, `map` no *template*, JSX) e o
sinal escrito ficam fora da tabela: a análise os mostra nas listagens de
cada interface, e a fundamentação só precisa da definição que já tem.

## A tabela

Cada rótulo tem, abaixo da tabela, uma seção com a amostra ou o
rascunho. A origem (a) é o código de `interfaces-graficas/`, (b) uma
fonte do `acervo/` lida no PDF, (c) um rascunho deste levantamento.

| Rótulo | Conceito | Entra em (`modelos.org`) | Usado em (`comparacao.org`) | Origem | Situação |
|---|---|---|---|---|---|
| `lst:callback` | *callback* do clique | "Eventos, estado e *callbacks*", l. 53-62 | "As tecnologias e os passos", l. 91-95 | a: `contador/nucleo/web-component/src/main.ts:21-31`; b: Grolaux et al. (2026), p. 11, *Listing* 5 | existe (`code:contador-atribuicao`), mas tarde |
| `lst:orq-atribuicao` | orquestração por atribuição | "Eventos, estado e *callbacks*", l. 117-122 | "As tecnologias e os passos", l. 91-95; "As rodadas", l. 449 | listagem atual | coberta |
| `lst:orq-setter` | *setter* e função atualizadora | "Programação reativa", l. 389-396 e 412-415 | "As tecnologias e os passos", l. 243-245 e 267-269 | a: `contador/nucleo/react/src/main.tsx:6,13` e `contador/nucleo/solid/src/main.tsx:6,13`; b: Lee et al. (2025), p. 289:2 | falta |
| `lst:orq-sequencial` | orquestração sequencial | "Eventos, estado e *callbacks*", l. 123-129 | "As tecnologias e os passos", l. 309-310; "As rodadas", l. 515-516 | b: Grolaux et al. (2026), p. 9, *Listing* 4, e p. 11, *Listings* 5 e 6; c: contador com `async`/`await` | falta |
| `lst:orq-sequencial-effect` | a sequencial no Effect | não entra (só l. 460) | "As tecnologias e os passos", l. 309-310 | c: contador com `Effect.gen` | falta; elo sem apoio |
| `lst:orq-mensagem` | orquestração por mensagem | "Programação reativa", l. 434-441 | "As tecnologias e os passos", l. 311-314 | listagem atual | coberta |
| `lst:orq-acumulacao` | acumulação com o mesmo *reducer* | "Programação reativa", l. 443-453 | "As tecnologias e os passos", l. 315-317; "As rodadas", l. 519-524 | c: `scan(atualizar, 0)`; a: `autorais/cronometro-com-rxjs-5/src/index.js:15-33`; b: Grolaux et al. (2026), p. 12, *Listings* 10 e 11 | trocar a listagem atual |
| `lst:fluxo-eventos` | fluxo de eventos | "Programação reativa", l. 372-387 | "As tecnologias e os passos", l. 315-320 | listagem atual (`fromEvent`) | coberta |
| `lst:prop-manual` | propagação manual e o derivado escrito em cada tratador | "Imperativo e declarativo", l. 173-178; "Programação reativa", l. 329-332 | "As tecnologias e os passos", l. 91-98 | b: Meyerovich et al. (2009), p. 2, Fig. 1; Salvaneschi et al. (2017), p. 1127, Fig. 1(b); a: `placar-ao-vivo/nucleo/web-component/src/main.ts:138,163,167,185` | falta |
| `lst:prop-rerender` | re-renderização e o derivado como constante | "Programação reativa", l. 389-396 | "As tecnologias e os passos", l. 222-245 | a: `contador/nucleo/react/src/main.tsx:5-19`; `placar-ao-vivo/nucleo/react/src/main.tsx:72-76`; `placar-ao-vivo/nucleo/lit/src/main.ts:104-109` | falta |
| `lst:prop-granular` | *signal*, propagação granular e o derivado como função | "Programação reativa", l. 372-380; "Paradigma e modelo de programação", l. 252-257 | "As tecnologias e os passos", l. 253-266 | a: `contador/nucleo/solid/src/main.tsx:5-18`; `placar-ao-vivo/nucleo/solid/src/main.tsx:71-72`; b: Salvaneschi et al. (2017), p. 1127, Fig. 1(a); Lee et al. (2025), p. 289:39, apêndice C.4 | falta |
| `lst:prop-combinadores` | propagação por combinadores | "Programação reativa", l. 381-384 | "As tecnologias e os passos", l. 318-320; "As rodadas", l. 525-526 | b: Meyerovich et al. (2009), p. 3, Fig. 2; c: `combineLatest` da situação do Placar | falta |
| `lst:comb-cancelamento` | combinação: cancelar a tentativa anterior | não entra | "As interfaces e as exigências de coordenação", l. 46-48 e 55-62; "As rodadas", l. 507-509 | a: `login-com-quarentena/nucleo/web-component/src/main.ts:101-115`; b: Meijer (2012), p. 72; c: `switchMap` | falta; elo sem apoio |
| `lst:comb-espera` | combinação: esperar depois da última tecla | não entra | "As rodadas", l. 488-491 (filtro de 300 ms) | b: Meijer (2012), p. 73 | falta; elo sem apoio |
| `lst:comb-juncao` | combinação: juntar fontes num fluxo | não entra | "As rodadas", l. 461-462 | b: Meyerovich et al. (2009), p. 4; a: `autorais/cronometro-com-rxjs-5/src/index.js:4-15` | falta; elo sem apoio |
| `lst:ciclo-de-vida` | limpeza ao sair da tela | não entra (o `useEffect`, l. 412-421) | "Os controles e o teste de conformidade", l. 579-582 e 589-590 | a: `placar-ao-vivo/nucleo/web-component/src/main.ts:146-149`, `react/src/main.tsx:34-44`, `solid/src/main.tsx:34-45` | decisão do autor |
| `lst:acumulacao-na-tela` | a acumulação ligada ao componente | não entra | "As tecnologias e os passos", l. 315-317 | c: `from` do Solid; `useEffect` com `subscribe` no React | decisão do autor |

## As amostras

### `lst:callback`

A `code:contador-atribuicao` já mostra o *callback* do clique. A decisão
é de lugar: antecipá-la para a seção "Eventos, estado e *callbacks*",
junto da definição de Gallaba et al. (2015), ou remeter a ela dali. No
código, o mesmo *callback* está em
`contador/nucleo/web-component/src/main.ts`, l. 21-31:

```ts
this.querySelector("button")!.addEventListener("click", () =>
  this.tratarClique(),
);
// ...
private tratarClique() {
  this.contador = this.contador + 1;
  this.renderizar();
}
```

(b) Grolaux et al. (2026), p. 11, *Listing* 5: o *callback* do clique,
na forma mínima, que os autores põem ao lado da forma sequencial
(`lst:orq-sequencial`).

```js
button.addEventListener("click", (e) => {
        // do something
    });
```

### `lst:orq-atribuicao`

Coberta: `texto/codigo/contador-atribuicao.ts`. É a menor que serve.

### `lst:orq-setter`

(a) O Contador no React e no Solid, `contador/nucleo/react/src/main.tsx`,
l. 6 e 13, e `contador/nucleo/solid/src/main.tsx`, l. 6 e 13: o
tratador não atribui, chama o *setter*, e a leitura do Solid se marca
pela chamada.

```tsx
// React
const [contador, setContador] = useState(valorInicial);
// ...
onClick={() => setContador(contador + 1)}

// Solid
const [contador, setContador] = createSignal(props.valorInicial);
// ...
onClick={() => setContador(contador() + 1)}
```

(b) A função atualizadora, em Lee et al. (2025), p. 289:2, o contador
que a análise cita (`comparacao.org`, l. 243-245):

```jsx
function Counter({ x }) {
  const [s, setS] = useState(() => x);
  const h = () => setS((s) => s+1);
  return <button onClick={h}> {s}
    </button>; }
```

No código das interfaces, a função atualizadora aparece no Login do
React, `login-com-quarentena/nucleo/react/src/main.tsx`, l. 51-53, a
que o `GLOSSARY.md` cita em "Função atualizadora".

### `lst:orq-sequencial`

(b) Grolaux et al. (2026), p. 9, *Listing* 4: o cronômetro que o
`modelos.org` descreve na l. 125-127, em JavaScript, com a biblioteca
StreamAsync dos autores (`stream` não é do navegador).

```js
(async () => {
  let counter = 0;
  while (true) {
    for await (const e of stream({ interval: 1000 }, { dom:
        '#stop', event: 'click', hint: 'stop' })) {
      if (e.hint == 'stop') break;
      document.getElementById("counter").innerText =
          counter++;
    }
    await stream({ dom: '#start', event: 'click' }).next();
  }
})()
```

(b) Grolaux et al. (2026), p. 11, *Listing* 6: o mesmo clique do
*Listing* 5 esperado num laço, a dupla mínima do *callback* e da
sequencial.

```js
for await (const e of stream({ dom: button, event: "click" })) {
    // do the same
}
```

(c) Rascunho: o Contador na orquestração sequencial, com a tela escrita
como nas três listagens do Contador, para a série ficar nos quatro
modos. O código espera o clique e segue em ordem.

```ts
function proximoClique(alvo: HTMLElement): Promise<void> {
  return new Promise((retomar) =>
    alvo.addEventListener("click", () => retomar(), { once: true }),
  );
}

async function contar() {
  let valor = 0;
  while (true) {
    await proximoClique(botao);
    valor = valor + 1;
    caixa.textContent = String(valor);
  }
}

contar();
```

### `lst:orq-sequencial-effect`

(c) Rascunho: o mesmo Contador no Effect, a forma da terceira rodada.
O `Effect.async` devolve a remoção do ouvinte, que o Effect roda se a
espera for interrompida. Conferir a API na documentação da versão que
for fixada.

```ts
import { Effect } from "effect";

const proximoClique = (alvo: HTMLElement) =>
  Effect.async<void>((retomar) => {
    const tratar = () => retomar(Effect.void);
    alvo.addEventListener("click", tratar, { once: true });
    return Effect.sync(() => alvo.removeEventListener("click", tratar));
  });

const contar = Effect.gen(function* () {
  let valor = 0;
  while (true) {
    yield* proximoClique(botao);
    valor = valor + 1;
    caixa.textContent = String(valor);
  }
});

Effect.runFork(contar);
```

### `lst:orq-mensagem`

Coberta: `texto/codigo/contador-mensagem.ts`. É a menor que serve.

### `lst:orq-acumulacao`

(c) Rascunho: a `code:contador-acumulacao` com a mesma `atualizar` da
`code:contador-mensagem` no `scan`, como a análise faz no passo da
mensagem à acumulação. O clique vira a mensagem antes, pelo `map`. A
troca é na listagem que existe, e não uma listagem nova.

```ts
import { fromEvent, map, scan } from "rxjs";

fromEvent(botao, "click")
  .pipe(
    map((): Mensagem => ({ tipo: "incrementar" })),
    scan(atualizar, 0),
  )
  .subscribe((valor) => {
    caixa.textContent = String(valor);
  });
```

(b) Grolaux et al. (2026), p. 12, *Listings* 10 e 11: a contagem dos
cliques com o `scan` do RxJS e a mesma contagem com o laço sequencial e
a atribuição. Os autores a usam para comparar as duas formas; o
original do *Listing* 11 tem um parêntese a menos, mantido aqui.

```js
fromEvent(document, 'click').pipe(scan(count => count + 1, 0),
    filter(n => n % 3 === 0)).subscribe(console.log);
```

```js
let count=0;
for await (const e of stream({dom:document.body, event:"click"}) {
    count++;
    if (count % 3 == 0) console.log(count);
}
```

(a) O cronômetro autoral, `autorais/cronometro-com-rxjs-5/src/index.js`,
l. 15 e 20-33, em RxJS 5 (encadeamento de métodos, e não o `pipe` do
RxJS 7): o `scan` recebe uma função do estado e da mensagem para o
estado seguinte, sobre três fontes juntadas pelo `merge`. Mostra a
acumulação com várias fontes, mas é maior que o Contador.

```js
const event$ = Rx.Observable.merge(duration$, reset$, count$);
// ...
const cronometro$ = event$
  .startWith({
    duration: 5,
    elapsed: 0
  })
  .scan((state, curr) => {
    const shouldCount = state.elapsed < state.duration;
    const newElapsed = shouldCount ? state.elapsed + 1 : state.elapsed;
    const newDuration =
      state.duration >= state.elapsed ? state.duration : state.elapsed;
    return curr.count
      ? { ...state, duration: newDuration, elapsed: newElapsed }
      : { ...state, ...curr };
  }, {});
```

### `lst:fluxo-eventos`

Coberta pelo `fromEvent(botao, "click")` da `code:contador-acumulacao`.
A fonte de fora (Meijer, 2012, p. 73, que o `modelos.org` cita na
l. 385-387) não pede listagem: no Placar ao Vivo, ela é o `EventSource`
de `placar-ao-vivo/nucleo/web-component/src/main.ts`, l. 152-155, se o
autor quiser mostrá-la.

### `lst:prop-manual`

(b) Meyerovich et al. (2009), p. 2, Fig. 1: o cronômetro em JavaScript
com *callbacks*. O `resetElapsed` altera o valor e não o leva à tela, o
erro que a análise cita na l. 96-98. Na mesma página, os autores seguem
a trilha de nove passos até a origem do valor exibido, o que ilustra
as dependências ocultas da análise (`comparacao.org`, l. 694-705).

```js
var timerID = null;
var elapsedTime = 0;
function doEverySecond() {
  elapsedTime += 1;
  document.getElementById("curTime")
    .innerHTML = elapsedTime; }
function startTimer() {
  timerId = setInterval("doEverySecond()", 1000); }
function resetElapsed() {
  elapsedTime = 0; }

<body onload="startTimer()">
<input id="reset" type="button" value="Reset"
  onclick="resetElapsed()"/>
<div id="curTime"> </div>
</body>
```

(b) Salvaneschi et al. (2017), p. 1127, Fig. 1(b): a soma `c = a + b`
com o *Observer Pattern*, em Scala, em que um observador em cada
entrada escreve de novo a soma. É o `var3 = var1 + var2` de
Bainomugisha et al. (2013, p. 52:3) em código, e faz par com a
Fig. 1(a) (`lst:prop-granular`).

```scala
val a = Observable(1)
val b = Observable(2)
val c = a + b

  a.addObserver( _ =>{
     c = a + b
  })
  b.addObserver( _ =>{
     c = a + b
  })
  println(c.get()) // 3
  a.set(4)

  println(c.get()) // 6
```

(a) O derivado escrito em cada tratador: a situação do Placar ao Vivo
no Web Component, `placar-ao-vivo/nucleo/web-component/src/main.ts`,
l. 138, 163, 167 e 185. Quatro tratadores escrevem a mesma situação, e
a dependência dela da pausa e do lote não se escreve em lugar nenhum.
A mesma situação abre as três listagens seguintes, para a série mostrar
um derivado nos quatro modos da propagação.

```ts
// connectedCallback
this.situacao.textContent = MENSAGENS.aguardando;
// alternarPausa, ao pausar
this.situacao.textContent = MENSAGENS.pausado;
// alternarPausa, ao retomar
this.situacao.textContent = this.lotes.atual ? "" : MENSAGENS.aguardando;
// receber
this.situacao.textContent = "";
```

### `lst:prop-rerender`

(a) O Contador do React, `contador/nucleo/react/src/main.tsx`, l. 5-19:
o componente devolve a tela com o valor, sem a atualização escrita.

```tsx
function Contador({ valorInicial }: { valorInicial: number }) {
  const [contador, setContador] = useState(valorInicial);

  return (
    <main className="contador">
      <output>{contador}</output>
      <button
        aria-label="Incrementar"
        onClick={() => setContador(contador + 1)}
      >
        +
      </button>
    </main>
  );
}
```

(a) O derivado como constante, que o componente calcula de novo a cada
renderização: a situação do Placar no React,
`placar-ao-vivo/nucleo/react/src/main.tsx`, l. 72-76. No Lit,
`placar-ao-vivo/nucleo/lit/src/main.ts`, l. 104-109, a mesma constante
fica dentro do `render()`.

```tsx
const situacao = pausado
  ? MENSAGENS.pausado
  : lotes.atual
    ? ""
    : MENSAGENS.aguardando;
```

### `lst:prop-granular`

(a) O Contador do Solid, `contador/nucleo/solid/src/main.tsx`, l. 5-18.
Lado a lado com o do React, mostra também a mesma montagem em JSX em
dois modelos (`modelos.org`, l. 252-257): só a leitura por chamada,
`contador()`, e o `createSignal` diferem.

```tsx
function Contador(props: { valorInicial: number }) {
  const [contador, setContador] = createSignal(props.valorInicial);

  return (
    <main class="contador">
      <output>{contador()}</output>
      <button
        aria-label="Incrementar"
        onClick={() => setContador(contador() + 1)}
      >
        +
      </button>
    </main>
  );
}
```

(a) O derivado como função, que só roda de novo quando a pausa ou o
lote se alteram: a situação do Placar no Solid,
`placar-ao-vivo/nucleo/solid/src/main.tsx`, l. 71-72.

```tsx
const situacao = () =>
  pausado() ? MENSAGENS.pausado : lotes().atual ? "" : MENSAGENS.aguardando;
```

(b) Salvaneschi et al. (2017), p. 1127, Fig. 1(a): a mesma soma com
*signals* do REScala, em que a dependência se escreve uma vez e a soma
se recalcula quando `a` se altera.

```scala
val a = Var(1)
val b = Var(2)
val c = Signal{ a() + b() }

println(c.getVal())   // 3
a()=4

println(c.getVal())   // 6
```

O contador do Solid também está em Lee et al. (2025, p. 289:39,
apêndice C.4), ao lado do mesmo contador no React e em outras
tecnologias, com um `console.log('counter')` no corpo do componente.

### `lst:prop-combinadores`

(b) Meyerovich et al. (2009), p. 3, Fig. 2: o mesmo cronômetro com
*behaviors*. O `elapsedB` se define como a diferença de dois valores
que variam no tempo, e o `insertValueB` o liga à tela; a atualização
não se escreve.

```js
var nowB = timerB(1000);
var startTm = nowB.valueNow();
var clickTmsB = $E("reset", "click").snapshotE(nowB)
                  .startsWith(startTm);
var elapsedB = nowB - clickTmsB;
insertValueB(elapsedB, "curTime", "innerHTML");

<body onload="loader()">
<input id="reset" type="button" value="Reset"/>
<div id="curTime"> </div>
</body>
```

(c) Rascunho: a situação do Placar com o `combineLatest`, o operador
que a análise nomeia (`comparacao.org`, l. 318-320), com os fluxos que
nomeiam as duas fontes.

```ts
import { combineLatest, map, type Observable } from "rxjs";

declare const pausado$: Observable<boolean>;
declare const lotes$: Observable<{ atual?: Lote }>;

const situacao$ = combineLatest([pausado$, lotes$]).pipe(
  map(([pausado, lotes]) =>
    pausado ? MENSAGENS.pausado : lotes.atual ? "" : MENSAGENS.aguardando,
  ),
);
```

### `lst:comb-cancelamento`

(a) O Entrar do Login no Web Component,
`login-com-quarentena/nucleo/web-component/src/main.ts`, l. 101-115:
a orquestração por atribuição guarda o `AbortController` da tentativa
em andamento num campo e o cancela antes da nova, a máquina de estados
própria de Krishnaswami e Benton (2011) que o `modelos.org` cita na
l. 119-122.

```ts
private tentar() {
  this.mostrarSenha(false);
  this.controlador?.abort();
  this.pararSessao();
  const controlador = new AbortController();
  this.controlador = controlador;
  this.situacao.textContent = MENSAGENS.conectando;
  autenticar(this.nome.value, this.senha.value, controlador.signal).then(
    (valida) => {
      if (valida) this.iniciarSessao();
      else this.situacao.textContent = MENSAGENS.falha;
    },
    ignorarCancelamento,
  );
}
```

(b) Meijer (2012), p. 72: o "*dictionary suggest*" em C# com o Rx, em
que o `Switch` passa a receber só a resposta da chamada mais recente e
ignora as anteriores ainda em andamento.

```cs
TextChanges(input)
.Select(word=>Completions(word))
.Switch()
.Subscribe(ObserveChanges(output));
```

(c) Rascunho: o mesmo cancelamento do Login com o `switchMap` do RxJS,
em que a inscrição na tentativa anterior se cancela quando chega o
clique seguinte. O `autenticar$` é o `autenticar` do domínio envolvido
num `Observable` que aborta a requisição ao perder a inscrição.

```ts
import { fromEvent, switchMap, type Observable } from "rxjs";

declare function autenticar$(nome: string, senha: string): Observable<boolean>;

fromEvent(entrar, "click")
  .pipe(switchMap(() => autenticar$(nome.value, senha.value)))
  .subscribe((valida) => {
    situacao.textContent = valida ? MENSAGENS.conectado : MENSAGENS.falha;
  });
```

### `lst:comb-espera`

(b) Meijer (2012), p. 73: o mesmo programa com a espera de 10 ms depois
da última alteração distinta, o `Throttle` do Rx .NET (no RxJS, o
`debounceTime`), que é a forma do filtro de 300 ms da segunda rodada.

```cs
TextChanges(input)
.DistinctUntilChanged()
.Throttle(TimeSpan.FromMilliSeconds(10))
.Select(word=>Completions(word))
.Switch()
.Subscribe(ObserveChanges(output));
```

### `lst:comb-juncao`

(b) Meyerovich et al. (2009), p. 4: a mesma função de salvar um
rascunho com três políticas, a última pelo `mergeE` de um relógio e de
um clique.

```js
mkSaveBox(timerE(60000))
mkSaveBox($E(btn, "click"))
mkSaveBox(mergeE(timerE(60000),
                 $E(btn, "click")))
```

(a) O cronômetro autoral, `autorais/cronometro-com-rxjs-5/src/index.js`,
l. 4-15: três fontes, o controle deslizante, o botão e o relógio, num
fluxo só.

```js
const duration$ = Rx.Observable.fromEvent(durationRange, "input").map(_e => ({
  duration: durationRange.value
}));
// ...
const reset$ = Rx.Observable.fromEvent(resetButton, "click").mapTo({
  elapsed: 0
});

const count$ = Rx.Observable.interval(1000).map(_ => ({ count: true }));

const event$ = Rx.Observable.merge(duration$, reset$, count$);
```

### `lst:ciclo-de-vida`

(a) A conexão do Placar ao Vivo nas três formas da primeira rodada: o
Web Component a fecha num método que o navegador chama,
`placar-ao-vivo/nucleo/web-component/src/main.ts`, l. 146-149; o React,
na limpeza do efeito, `placar-ao-vivo/nucleo/react/src/main.tsx`,
l. 34-44; o Solid, no `onCleanup`,
`placar-ao-vivo/nucleo/solid/src/main.tsx`, l. 34-45.

```ts
// Web Component
disconnectedCallback() {
  this.conexao?.close();
  this.pararRelogio?.();
}
```

```tsx
// React
useEffect(() => {
  if (pausado) return;
  const conexao = new EventSource(URL_DOS_PLACARES);
  conexao.addEventListener("message", (mensagem) => {
    const lote = lerLote(mensagem);
    setLotes(({ atual }) => ({ anterior: atual, atual: lote }));
    setChegada(Date.now());
  });
  return () => conexao.close();
}, [pausado]);

// Solid
createEffect(() => {
  if (pausado()) return;
  const conexao = new EventSource(URL_DOS_PLACARES);
  conexao.addEventListener("message", (mensagem) => {
    const lote = lerLote(mensagem);
    setLotes(({ atual }) => ({ anterior: atual, atual: lote }));
    setChegada(Date.now());
  });
  onCleanup(() => conexao.close());
});
```

Decisão do autor: a fundamentação trata o ciclo de vida, com uma destas
listagens, ou ele fica só nas listagens da análise.

### `lst:acumulacao-na-tela`

(c) Rascunho: a ponte entre o fluxo e o componente. No Solid, o `from`
transforma o fluxo num *signal*; no React, o efeito se inscreve e
grava cada valor pelo *setter*. A forma do React traz de volta o
*setter* que a acumulação tira, o que a análise do passo da mensagem à
acumulação teria de dizer.

```tsx
// Solid
const valor = from(valor$);

// React
const [valor, setValor] = useState(0);
useEffect(() => {
  const inscricao = valor$.subscribe(setValor);
  return () => inscricao.unsubscribe();
}, []);
```

Decisão do autor: a forma depende de como a terceira rodada ligar o RxJS
ao componente, ainda sem código.
