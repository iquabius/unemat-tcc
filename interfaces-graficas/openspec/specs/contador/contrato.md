# Contador: contrato de responsabilidades

As escolhas comuns às quatro tecnologias da análise (ADR 0048).
O comportamento de cada versão está no `spec.md` e em `versoes/`.

## Estado

Na primeira rodada, o componente deve guardar o valor inicial recebido
da página. Com a lista, deve guardar a coleção ordenada com
identificador e valor por contador e o próximo identificador.

- **Web Component**. Campos privados e atributo `valor-inicial`.
- **Lit**. `@state()` para o estado que chega à tela e atributo
  `valor-inicial`.
- **React**. `useState` para o estado que chega à tela e propriedade
  `valorInicial`.
- **Solid**. Sinal para o valor da primeira rodada,
  `createStore` para a coleção e propriedade `valorInicial`.

## Derivado

Com a lista, a soma deve derivar dos valores, sem estado próprio
(React, *You Might Not Need an Effect*).

## Eventos

O componente deve tratar o incremento e, com a lista, a adição e a
remoção.

## Tela

O valor deve aparecer no `<output>`. Com a lista, o total deve ficar
em seu próprio `<output>` e cada linha deve acompanhar a identidade
do contador.

- **Web Component**. Conserva os nós e atualiza o DOM explicitamente.
- **Lit**. Usa `repeat` com chave pelo identificador.
- **React**. Usa `key` com o identificador.
- **Solid**. Usa `For` com itens de referência estável.

## Componentes

Um componente deve abranger a interface inteira em cada versão.
