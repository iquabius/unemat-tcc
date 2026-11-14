# Reserva de Passagem: contrato de responsabilidades

As escolhas de projeto que as quatro tecnologias da análise fazem iguais
na Reserva de Passagem (ADR 0048). O comportamento está no `spec.md`; este
arquivo diz quem guarda cada estado, onde fica o derivado, quem recebe o
evento, como o estado chega à tela e quanto cada componente abrange.

## Estado

O componente deve guardar quatro estados: o tipo de viagem, a data de
ida, a data de volta e a mensagem da situação, cada um à parte, porque
não mudam juntos (react.dev, *Choosing the State Structure*). O envio em
andamento, que ignora o reenvio, é estado da coordenação, que a tela não
mostra.

- **Web Component**: os campos do formulário e o nó da situação; um
  campo privado só para o envio.
- **Lit**: `@state()` para os quatro, e um campo privado para o envio.
- **React**: `useState` para os quatro, e `useRef` para o envio.
- **Solid**: *signals* para os quatro, e uma variável para o envio.

## Derivado

Os erros das datas, o campo de volta habilitado e o Reservar habilitado
devem sair do estado a cada atualização da tela, pelas funções do
domínio, e não se guardar à parte.

- **Solid**: num `createMemo` ou numa função, que relê o estado.

## Eventos

O tratador de cada campo deve copiar o valor para o estado; o envio
ignora o clique durante outro envio, passa a situação a enviando e, na
resposta, à confirmação da reserva que saiu ou à falha. Editar não
cancela o envio. A saída da página cancela o envio.

- **Web Component**: o campo já é o estado, e o tratador de cada campo
  só valida e habilita, sem cópia.

Nas versões com volta empurrada, ao editar a ida, o tratador da ida
escreve o dia seguinte na volta habilitada se as duas datas forem
válidas e a ida passar da volta. O domínio só fornece a aritmética de
calendário.

## Tela

A mensagem de erro de cada data deve sair da tela pela condição, enquanto
não há erro; a região de status fica sempre na página.

- **Web Component**: `hidden` nos nós já montados.
- **Lit**: a condição no *template* (lit.dev, *Conditionals*).
- **React**: a condição no JSX (react.dev, *Conditional Rendering*).
- **Solid**: `<Show>`.

## Componentes

Um componente deve abranger a interface inteira, com o formulário e a
situação.
