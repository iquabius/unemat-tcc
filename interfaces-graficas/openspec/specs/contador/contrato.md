# Contador: contrato de responsabilidades

As escolhas de projeto que as quatro tecnologias da análise fazem iguais
no Contador (ADR 0048). O comportamento está no `spec.md`; este arquivo
diz quem guarda cada estado, onde fica o derivado, quem recebe o evento,
como o estado chega à tela e quanto cada componente abrange.

## Estado

O componente deve guardar um estado, o valor do contador, que começa no
valor inicial que a página dá, zero (ADR 0048: a mesma forma nas quatro).

- **Web Component**: um campo privado da classe, com o valor inicial pelo
  atributo `valor-inicial`.
- **Lit**: `@state()`, com o valor inicial pelo atributo
  `valor-inicial`.
- **React**: `useState`, com o valor inicial pela propriedade
  `valorInicial`.
- **Solid**: um *signal*, com o valor inicial pela propriedade
  `valorInicial`.

## Derivado

Nenhum.

## Eventos

O clique no botão deve somar um ao valor.

## Tela

O valor deve aparecer no `<output>`.

## Componentes

Um componente deve abranger a interface inteira, com o valor e o botão.
