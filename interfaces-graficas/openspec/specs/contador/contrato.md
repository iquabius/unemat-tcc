# Contador: contrato de responsabilidades

As escolhas comuns às quatro tecnologias da análise (ADR 0048).
A especificação viva está no `spec.md`, e a de cada versão se compõe
dos módulos de `versoes/`.

## Estado

Na primeira rodada, o componente deve guardar o valor inicial recebido
de fora dele. Com a lista, deve guardar a coleção ordenada com
identificador e valor por contador e o próximo identificador. Com a
reordenação, deve guardar também o ponteiro ativo, a origem e o alvo
durante o gesto.

- **Web Component**. Campos privados e atributo `valor-inicial`.
- **Lit**. `@state()` para o estado que chega à tela e atributo
  `valor-inicial`.
- **React**. `useState` para o estado que chega à tela e propriedade
  `valorInicial`.
- **Solid**. *Signal* para o valor da primeira rodada e para o gesto,
  `createStore` para a coleção e propriedade `valorInicial`.

## Derivado

Com a lista, a soma deve derivar dos valores, sem estado próprio
(React, *You Might Not Need an Effect*). Com a reordenação, a
indisponibilidade dos botões "Subir" e "Descer" deve derivar da
posição atual do item.

## Eventos

O componente deve tratar o incremento e, com a lista, a adição e a
remoção. Com a reordenação, deve mover o item pelos botões ou pela
sequência de eventos do ponteiro. A lista deve capturar o ponteiro
(MDN, *Pointer events*), e o alvo deve vir da linha sob as
coordenadas, por `elementFromPoint`.

## Tela

O valor deve aparecer no `<output>`. Com a lista, o total deve ficar
em seu próprio `<output>` e cada linha deve acompanhar a identidade
do contador. Cada `<output>` deve ficar com o papel `status`, na
árvore de acessibilidade e sem `aria-live="off"`, e mudar só de
texto, sem receber o foco (requisitos "Valor anunciado", na primeira
rodada, e "Valores anunciados", com a lista; para o anúncio sem o
foco, WCAG 2.2, critério 4.1.3, e ADR 0029). Após
mover por botão, o foco deve ir ao incremento do contador movido
depois de a nova ordem chegar ao DOM.

- **Web Component**. Conserva os nós e atualiza o DOM explicitamente.
- **Lit**. Usa `repeat` com chave pelo identificador.
- **React**. Usa `key` com o identificador.
- **Solid**. Usa `For` com itens de referência estável.

## Componentes

Um componente deve abranger a interface inteira em cada versão.
