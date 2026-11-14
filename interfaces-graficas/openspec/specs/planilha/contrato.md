# Planilha: contrato de responsabilidades

As escolhas de projeto que as quatro tecnologias da análise fazem iguais
na Planilha (ADR 0048). O comportamento está no `spec.md`; este arquivo
diz quem guarda cada estado, onde fica o derivado, quem recebe o evento,
como o estado chega à tela e quanto cada componente abrange.

## Estado

O componente deve guardar a fórmula e o valor de cada célula, em `Map`
pelo nome da célula, os dependentes de cada célula (as que a citam, as
arestas do grafo), a célula selecionada e o rascunho, o texto do campo.
Os valores se guardam, e não se derivam a cada atualização da tela, para
a alteração reavaliar só os dependentes; os dependentes se guardam e se
refazem quando uma fórmula muda, para limitar a avaliação de valores.
É a forma do Web Component, que o React escreve sem API a mais.

Na versão com salvamento, o componente deve guardar a fila por montagem.

- **Web Component**: campos privados da classe, alterados no lugar, e o
  rascunho no texto do campo.
- **Lit**: `@state()` para os mapas da fórmula e do valor, trocados por
  uma cópia (ADR 0040), para a selecionada e para o rascunho; os
  dependentes, que a tela não mostra, num campo privado alterado no
  lugar.
- **React**: `useState` para os mapas da fórmula e do valor, trocados por
  uma cópia, para a selecionada e para o rascunho; os dependentes, que a
  tela não mostra, num `useRef` alterado no lugar (react.dev, *Referencing
  Values with Refs*).
- **Solid**: um *signal* por fórmula, num `Map`, um `createMemo` por
  valor e *signals* para a selecionada e o rascunho; os dependentes e a
  ordem da propagação ficam com o ambiente de execução (seção
  Declarado).

## Derivado

A mensagem de erro da selecionada deve sair do valor dela a cada
atualização da tela.

## Eventos

O Enter deve aplicar o rascunho à selecionada, se a fórmula mudou:
refazer os dependentes e reavaliar a célula e, na ordem das dependências,
cada dependente uma vez, só o que cita uma célula que mudou de valor. O
Esc volta o rascunho à fórmula da selecionada, e o clique numa célula a
seleciona e descarta o rascunho.

Na versão com ciclo, a detecção deve ficar na implementação. O domínio
fornece a marca e a mensagem. Uma célula que perde a marca deve voltar
a avaliar mesmo quando os valores das suas referências permanecem iguais.

Na versão com salvamento, o Enter deve enfileirar a edição aplicada.
A fila chama o servidor simulado do domínio com um pedido por vez. Ao
sair da tela pela página comum, o componente cancela o pedido ativo e
descarta a fila.

## Tela

As oito linhas da tabela devem sair das células do domínio, e a região de
status fica sempre na página.

Na versão com salvamento, o componente deve anunciar o andamento e o
resultado em uma região de status própria.

## Componentes

Um componente deve abranger a interface inteira, com a barra da fórmula,
a tabela e a mensagem.

## Declarado

- **Solid**: o `createMemo` de cada valor guarda as células que a
  avaliação leu e para no valor igual. Na versão com ciclo, a detecção
  percorre as fórmulas e atualiza as marcas e a fórmula num mesmo
  `batch`. Os memos leem também a marca da própria célula, que pode
  acionar a reavaliação. Guardar os dependentes à mão
  repetiria o que o Solid faz, contra o que a documentação dele descreve
  para o derivado (docs.solidjs.com, *createMemo*); a propagação granular
  é a mudança do passo do React ao Solid (ADR 0013).
