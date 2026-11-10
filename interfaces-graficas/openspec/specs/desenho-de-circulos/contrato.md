# Desenhador de Círculos: contrato de responsabilidades

As escolhas de projeto que as quatro tecnologias da análise fazem iguais
no Desenhador de Círculos (ADR 0048). O comportamento está no `spec.md`;
este arquivo diz quem guarda cada estado, onde fica o derivado, quem
recebe o evento, como o estado chega à tela e quanto cada componente
abrange.

## Estado

O componente deve guardar a lista de círculos; o histórico, uma
fotografia da lista a cada passo, com o cursor na de agora (ADR 0040); a
mensagem da situação; e o controle de diálogo: o ponto do ponteiro, o
índice do círculo escolhido pelo botão direito, que vale da abertura do
menu ao fim do ajuste, e o diâmetro com que o diálogo abriu, que a tela
não mostra. O ajuste altera o círculo sem passo, até o diálogo fechar.

- **Web Component**: campos privados da classe, com a lista alterada no
  lugar e uma cópia profunda dela a cada passo.
- **Lit**: `@state()` para o que a tela mostra, inclusive a posição do
  menu, com a lista trocada por uma cópia a cada alteração; o diâmetro
  da abertura num campo privado.
- **React**: `useState` para o que a tela mostra, inclusive a posição do
  menu, com a lista trocada por uma cópia; o diâmetro da abertura num
  `useRef`.
- **Solid**: a lista num *store*, alterada no lugar com `produce`, e uma
  cópia profunda dela a cada passo; sinais para o resto, e uma variável
  para o diâmetro da abertura (ADR 0040).

## Derivado

O círculo selecionado (o escolhido, com o menu ou o diálogo aberto, ou,
sem eles, o sob o ponteiro), o desfazer e o refazer habilitados e o
título do diálogo devem sair do estado a cada atualização da tela.

- **Solid**: o selecionado num `createMemo`.

## Eventos

O clique no canvas deve criar o círculo, se não há um sob o ponteiro, e
registrar o passo, que descarta os desfeitos; o botão direito abre o menu
sobre o círculo; o item do menu abre o diálogo de ajuste; o controle
deslizante altera o diâmetro; o fechamento do diálogo registra o passo,
se o diâmetro mudou; o desfazer e o refazer, pelos botões ou pelos
atalhos, movem o cursor e põem a fotografia dele na lista. A saída da
página tira o ouvinte dos atalhos.

## Tela

O desenho no canvas, que o *template* não monta, deve se refazer depois
da atualização da tela em que os círculos ou o selecionado mudaram; o
resto da tela sai do estado, e a região de status fica sempre na
página.

- **Web Component**: o método que atualiza a tela chama o desenho, a
  cada atualização.
- **Lit**: no `updated()`, depois de todo `render()`, o que inclui o
  dessas mudanças.
- **React**: num `useEffect` que depende dos círculos e do selecionado.
- **Solid**: num `createEffect`, que relê os dois.

## Componentes

Um componente deve abranger a interface inteira, com o canvas, os
botões, a situação, o menu e o diálogo.
