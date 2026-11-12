# Onde começa cada nível, por tecnologia

Ponto de partida da busca (seção "A busca, nível por nível" da
skill), e não a lista das fontes: cada link se abre e se confere na
hora, com a data, porque os sites mudam de lugar e de versão. A versão
vem sempre do
`package.json` da implementação e do `interfaces-graficas/package-lock.json`;
as que aparecem aqui são as de 2026-11-10 e servem só para avisar
quando um site documentar outra versão maior.

Quais tecnologias estão no núcleo, no entorno e fora é do
`interfaces-graficas/AGENTS.md`, e não desta lista: tecnologia nova ganha
uma seção aqui no ramo que a traz.

Nos níveis 2 a 4, "a conferir" quer dizer que a cobertura daquela
tecnologia não foi conferida ao escrever esta referência: a primeira
busca confere e troca a marca pelo achado.

## Comum a todas: o nível 2

- 7GUIs: eugenkiss.github.io/7guis, a página das implementações, que
  lista as de cada tecnologia, com o autor e o repositório. Três das
  cinco interfaces vêm adaptadas dele (ADR 0002).
- TodoMVC: todomvc.com e o repositório `tastejs/todomvc`, uma pasta por
  tecnologia em `examples/`.
- Component Party: component-party.dev, a mesma construção pequena lado
  a lado em várias tecnologias, com o repositório
  `matschik/component-party`.

Nos três, o exemplo é de terceiros: diga quem o escreveu e para que
versão, e prefira o exemplo oficial do nível 2 da própria tecnologia
quando houver.

## Web Component

- Versão: a plataforma, sem pacote; vale o navegador das capturas
  (Playwright, no `package.json` da raiz das interfaces).
- Nível 1: o MDN, "Using custom elements" e as páginas de
  `HTMLElement`, `connectedCallback` e `disconnectedCallback`; a
  especificação HTML do WHATWG, seção dos *custom elements*, para a
  semântica.
- Nível 2: os exemplos do MDN (repositório `mdn/web-components-examples`);
  7GUIs, TodoMVC e Component Party, a conferir.
- Nível 3: os editores da especificação e o grupo do WICG que discute
  os *custom elements*, a conferir.
- Decisões que fixam a forma: o `createElement` nas partes repetidas
  (ADR 0037) e a página comum que hospeda a interface (ADR 0043).

## Lit

- Versão em 2026-11-10: 3.3.3 (`lit`).
- Nível 1: lit.dev, "Docs", na versão 3.
- Nível 2: o *playground* e os exemplos de lit.dev; os repositórios
  `lit/lit`; 7GUIs, TodoMVC e Component Party, a conferir.
- Nível 3: o blog de lit.dev e as discussões do repositório `lit/lit`.

## React

- Versão em 2026-11-10: 19.3.0 (`react`, `react-dom`).
- Nível 1: react.dev, "Learn" e "Reference"; a página "You Might Not
  Need an Effect" e a de `useSyncExternalStore` tocam a coordenação
  que as interfaces comparam.
- Nível 2: os exemplos de react.dev; 7GUIs, TodoMVC e Component Party,
  a conferir.
- Nível 3: o blog de react.dev e as discussões do repositório
  `facebook/react`.

## Solid

- Versão em 2026-11-10: 1.9.15 (`solid-js`). Confira se
  docs.solidjs.com ainda documenta a versão 1 antes de citar: se o site
  passar à 2, a página da 1 é a que vale.
- Nível 1: docs.solidjs.com, os conceitos (sinais, derivados, efeitos)
  e a referência da API.
- Nível 2: os exemplos de solidjs.com e o repositório `solidjs/solid`;
  7GUIs, TodoMVC e Component Party, a conferir.
- Nível 3: os textos de Ryan Carniato, criador do Solid, e as
  discussões do repositório `solidjs/solid`.

## Effect (terceira rodada)

- Versão: a que o protótipo da ponte e a tarefa da implementação
  fixarem; o pacote ainda não estava no `package-lock.json` em
  2026-11-10.
- Nível 1: effect.website, na versão maior instalada.
- Nível 2: os exemplos do repositório `Effect-TS`, a conferir.
- Nível 3: o blog de effect.website e as discussões dos repositórios
  `Effect-TS`.
- Decisão que fixa a forma: a ponte do Web Component ao Effect, com o
  `Stream.fromEventListener` (`interfaces-graficas/AGENTS.md`).

## RxJS (terceira rodada)

- Versão: a que a tarefa da implementação fixar; o pacote ainda não
  estava no `package-lock.json` em 2026-11-10.
- Nível 1: rxjs.dev, guia e referência da API.
- Nível 2: os exemplos de rxjs.dev e o repositório `ReactiveX/rxjs`,
  a conferir.
- Nível 3: as discussões do repositório `ReactiveX/rxjs`, a conferir.
- Decisões que fixam a forma: a ponte do React com o
  `useSyncExternalStore` e o `BehaviorSubject`, e a do Solid com o
  `from` do `solid-js` (`interfaces-graficas/AGENTS.md`).

## Cycle.js (entorno do núcleo)

- Versão: a do `interfaces-graficas/AGENTS.md` (`@cycle/run` e
  `@cycle/dom`), conferida no `package.json` da pasta quando ela
  existir; o pacote ainda não estava no `package-lock.json` em
  2026-11-10.
- Nível 1: cycle.js.org, documentação e referência.
- Nível 2: os exemplos do repositório `cyclejs/cyclejs`; 7GUIs e
  TodoMVC, a conferir.
- Nível 3: os textos de André Staltz, criador do Cycle.js, a conferir.
