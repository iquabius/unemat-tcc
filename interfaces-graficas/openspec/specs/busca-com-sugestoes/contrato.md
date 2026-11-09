# Busca com Sugestões: contrato de responsabilidades

As escolhas de projeto que as quatro tecnologias da análise fazem iguais
na Busca com Sugestões (ADR 0048). O comportamento está no `spec.md`; este
arquivo diz quem guarda cada estado, onde fica o derivado, quem recebe o
evento, como o estado chega à tela e quanto cada componente abrange.

## Estado

O componente deve guardar três estados: o texto do campo; a situação da
busca, uma união de vazio, buscando, sugestões (com as cidades), nenhuma e
falha; e o rótulo da cidade escolhida. É a estrutura do React, que agrupa o
que muda junto e evita estados que se contradizem (react.dev, *Choosing the
State Structure*). A requisição em andamento e o último termo buscado são
estado da coordenação, que a tela não mostra.

- **Web Component**: o texto no campo, e a situação, as sugestões e a
  escolha nos nós já montados; campos privados só para a coordenação.
- **Lit**: `@state()` para os três estados da tela, e campos privados
  para a coordenação.
- **React**: `useState` para os três, e `useRef` para a coordenação.
- **Solid**: sinais para o texto, o termo, a escolha e a lista aberta
  (`aberta`), e o `createResource` para a requisição (seção Declarado).

## Derivado

A mensagem da situação e a lista de sugestões devem sair da situação da
busca a cada atualização da tela, e não se guardar à parte.

## Eventos

O tratador da digitação deve copiar o texto para o estado e chamar a busca,
que ignora o termo repetido, cancela a requisição anterior e altera a
situação; o Esc cancela e volta a situação a vazio; o clique numa sugestão
cancela, escreve o rótulo no texto e na escolha. A saída da página cancela a
requisição.

## Tela

A lista de sugestões e a escolha devem sair da tela pela condição, e a
região de status fica na página, com `hidden` quando não há mensagem.

- **Web Component**: `hidden` nos nós já montados, e a lista se remonta
  com `replaceChildren`.
- **Lit**: a condição no *template* (lit.dev, *Conditionals*).
- **React**: a condição no JSX (react.dev, *Conditional Rendering*).
- **Solid**: `<Show>`.

## Componentes

Um componente deve abranger a interface inteira, com o campo, a
situação, a lista e a escolha.

## Declarado

- **Solid**: o `createResource` guarda o estado da requisição (carregando,
  erro, resultado) e descarta a resposta de uma requisição substituída, e a
  situação sai dele e de um sinal `aberta`. A documentação do Solid o
  recomenda para buscar dados (docs.solidjs.com, *createResource*), e o
  React não o escreve sem API a mais; a diferença vem do passo do React ao
  Solid e se declara no texto (ADR 0013).
