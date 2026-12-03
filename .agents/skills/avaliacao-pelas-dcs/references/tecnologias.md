# Onde cada tecnologia escreve a coordenação

Mapa de leitura para o guia (passo 2 da skill), sobretudo nas tecnologias
que o autor conhece pouco, como o Web Component. Diz onde procurar, e
não o que concluir. Cada linha é um ponto de partida: antes de explicar
ao autor o que uma construção faz, confira no código da implementação
e, para a semântica da tecnologia, na documentação oficial, com a data
da leitura. O que não vier de uma das
duas fica marcado "a conferir".

Os seis pontos de cada tecnologia seguem a exigência de coordenação
(`GLOSSARY.md`): o estado, o valor derivado, o evento que muda o estado, o
estado que chega à tela, a assincronia com o ciclo de vida (limpeza ao
sair da tela) e a montagem da tela. O que conta é o código da aplicação:
o `dominio.ts` é compartilhado e fica fora da notação de cada
tecnologia, como os estilos, a configuração e os testes
(ADR 0017).

Os comentários das implementações ("Sem isto, a tentativa continua fora
da página", no Login do React) são notação secundária escrita por quem
implementou, não pela tecnologia. Servem ao leitor para se orientar e
não entram como sinal de nenhuma DC.

O núcleo do ADR 0013 são o Web Component, o Lit, o React e o Solid, na
primeira rodada, e, na segunda, as seis implementações
que os seis passos do Login e do Placar ao Vivo trazem a
partir deles (ADR 0029), em `nucleo/`, que em 16/11/2026 ainda não
têm pasta. O entorno do núcleo, o Cycle.js, foi aos trabalhos futuros
em 10/11/2026 (ADR 0042), e nenhuma interface tem `entorno/`; o item
dele, no fim, fica para quando ele voltar. O título de cada seção diz
a célula, a orquestração × a propagação (ADR 0021), menos o do
Cycle.js, que se leria sem controle. A forma de cada implementação e o
nome da pasta estão no `interfaces-graficas/AGENTS.md`.

## Web Component (atribuição × manual)

- Arquivos: `web-component/src/main.ts` (a classe que estende
  `HTMLElement`) e o `index.html`, que só monta o elemento.
- Estado: campos da classe (`private contador = 0`).
- Derivado: recalculado à mão onde é usado, ou num método que todos
  chamam (`renderizar()`, `validar()`).
- Evento → estado: `addEventListener("click", ...)` no
  `connectedCallback`; o tratador muda o campo e chama a escrita na tela.
  Na Planilha, os mapas das fórmulas e dos valores se alteram no lugar,
  e o passo ao Lit os troca por uma cópia, que vai à propagação, e não
  à orquestração, embora o sinal fique no código que altera o estado
  (ADR 0021;
  `SKILL.md`, passo 1, item 5).
- Estado → tela: atribuições ao DOM (`textContent`, `setAttribute`,
  `hidden`), feitas pelo próprio código, em cada lugar que muda o
  estado.
- Ciclo de vida: `connectedCallback` e `disconnectedCallback`; o
  encerramento (`clearInterval`, `AbortController.abort()`, cancelar a
  inscrição) fica escrito no `disconnectedCallback`.
- Montagem: o esqueleto em *template literal* marcado `/* HTML */`,
  atribuído ao `innerHTML` uma vez; as partes repetidas e os filhos com
  `createElement` e `append` (`interfaces-graficas/AGENTS.md`). O passo
  ao Lit muda também a montagem das partes repetidas (ADR 0013).
- Documentação: developer.mozilla.org, "Using custom elements".

## Lit (atribuição × re-renderização)

A partir do Web Component: a mesma classe e a mesma orquestração; o
`@state()` e o `render()` com o *template* do `html` no lugar das
escritas na tela; pelo contrato de responsabilidades (ADR 0048), o
que some da tela sai pela condição no *template*, como no React, e,
no Login e no Placar ao Vivo, o estado tem a estrutura do React; e o
dado trocado por uma cópia, como os mapas da
Planilha e, até 09/11/2026, a lista do Desenhador de Círculos. O passo
do Lit ao React é o passo de controle, na mesma célula, e muda a
montagem, do *template* ao JSX, e o modelo de componente, da classe à
função (ADR 0013).
Documentação: lit.dev.

## React (atribuição × re-renderização)

- Arquivos: `react/src/main.tsx`; componentes são funções.
- Estado: `useState`; o componente inteiro reexecuta a cada mudança.
- Derivado: expressão comum no corpo, ou `useMemo` com lista de
  dependências escrita à mão.
- Evento → estado: `onClick={() => set...(...)}` no JSX.
- Estado → tela: o JSX devolvido; a reconciliação acha o que mudou.
- Ciclo de vida: `useEffect` que devolve a função de limpeza; a lista de
  dependências diz quando o efeito refaz.
- Montagem: JSX, com `&&`, ternário e `.map` com `key`.
- Documentação: react.dev (pt-br.react.dev para os termos em
  português).

## Solid (atribuição × granular)

A partir do React: o componente executa uma vez; o estado em
`createSignal`, lido chamando (`n()`); o derivado numa função que
lê o *signal* ou num `createMemo`, porque uma constante (`const dobro =
n() * 2`) nunca atualiza (`docs/paradigma-modelo-e-notacao.md`,
seção "As tecnologias por modelo de programação"); as expressões do JSX
que leem *signals* se atualizam sozinhas, e as *props* não se
desestruturam direto, para não perder a leitura (o `splitProps` as
separa sem perdê-la; no `solid-js` 2, o `omit`); o efeito em duas funções,
a que lê os *signals* e a que age e devolve a limpeza, e a limpeza ao
sair da tela no retorno da função do `onSettled` ou do efeito
(`solid-js` 2, desde 03/12/2026); o JSX num dialeto um pouco diferente (`class`, `<Show>`, `<For>`). O
código veio da cadeia de pares (até 30/10/2026), e a orquestração da
Busca (`createResource`), que saiu do conjunto em 09/11/2026 e do
código em 10/11/2026, diferia da do React.
Documentação: docs.solidjs.com.

## Segunda rodada: as seis implementações novas

As implementações ainda não têm código (08/11/2026): cada ponto vem dos
ADRs 0013 e 0029 e fica "a conferir" no código da interface antes do
guia.

- **Web Component com Effect** (sequencial × manual), a partir do Web
  Component: o código espera o próximo evento e segue em ordem, com a
  espera escrita como `yield*`; a montagem e a propagação ficam as do
  Web Component. A ponte pelo `Stream.fromEventListener` e a limpeza ao
  sair da tela se testaram no protótipo do Login de 10/11/2026 e ficam a
  conferir no código da interface (ADR 0029).
  Documentação: effect.website.
- **React com `useReducer`** (mensagem × re-renderização): o tratador
  despacha uma ação, e um *reducer* puro devolve o estado novo, pela
  receita de react.dev, "Extracting State Logic into a Reducer"; é uma
  forma recomendada, e só o lugar dela na sequência dos passos se
  escolheu.
- **React com RxJS** (acumulação × re-renderização): o mesmo *reducer*
  no `scan` de um fluxo de ações; o estado chega ao componente pelo
  `useSyncExternalStore`, a ponte escrita no código, e os derivados
  ficam no corpo do componente, como no React. O *reducer* no `scan` e
  os derivados no corpo são formas de controle, que a documentação não
  mostra, para cada passo mudar uma coisa só. Documentação: rxjs.dev.
- **Solid com mensagem** (mensagem × granular): o *reducer* do React
  escrito à mão no Solid, que não tem primitiva como o `useReducer`
  (ADR 0013), uma forma de controle; a forma do estado está no
  `interfaces-graficas/AGENTS.md`.
- **Solid com RxJS** (acumulação × granular): o mesmo *reducer* no
  `scan`, forma de controle, com a ponte pelo `from` que vem no
  `solid-js` (ADR 0029).
- **React com derivados no RxJS** (acumulação × combinadores): os
  derivados saem do corpo do componente para os operadores do RxJS, que
  nomeiam as fontes; o declarativo nos dois eixos.

## Entorno do núcleo

Nos trabalhos futuros desde 10/11/2026 (ADR 0042); quando voltar, se
lê depois da análise, contra a implementação de que parte.

- **Cycle.js** (`entorno/cycle/`, sem código), a partir do React com
  derivados no RxJS: a `main` receberia as fontes e devolveria fluxos
  para os *drivers*, que fariam os efeitos e a tela (`@cycle/dom`), com
  o `xstream` no lugar do RxJS; o passo mudaria várias coisas de uma vez
  e se leria sem controle. Documentação: cycle.js.org.
