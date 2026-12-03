# Contador: contrato de responsabilidades

As escolhas comuns às quatro tecnologias da análise (ADR 0048).
O comportamento está no `spec.md`.

## Estado

O componente deve guardar o valor inicial recebido de fora dele.

- **Web Component**. Campos privados e atributo `valor-inicial`.
- **Lit**. `@state()` para o estado que chega à tela e atributo
  `valor-inicial`.
- **React**. `useState` para o estado que chega à tela e propriedade
  `valorInicial`.
- **Solid**. *Signal* para o valor e propriedade `valorInicial`.

## Derivado

Nenhum.

## Eventos

O componente deve tratar o incremento.

## Tela

O valor deve aparecer no `<output>`, que deve ficar com o papel
`status`, na árvore de acessibilidade e sem `aria-live="off"`, e mudar
só de texto, sem receber o foco (requisito "Valor anunciado"; para o
anúncio sem o foco, WCAG 2.2, critério 4.1.3, e ADR 0029).

## Componentes

Um componente deve abranger a interface inteira.
