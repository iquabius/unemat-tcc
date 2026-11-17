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

Na versão com duração, Dias guarda o texto editável, inicialmente "0",
no próprio campo do Web Component e no estado do componente nas outras
tecnologias, pela mesma primitiva que guarda o texto da volta.

## Derivado

Os erros das datas, o campo de volta habilitado e o Reservar habilitado
devem sair do estado a cada atualização da tela, pela regra do domínio,
e não se guardar à parte; o caminho do estado até a tela se escreve no
componente (ADR 0010). O erro da ida sai de `erroDaData`, e o da
volta, de `erroDaVolta`, que junta o da data e o da ordem e dá `null`
com a volta desabilitada (requisito "Campo desabilitado não conta"). O
campo de volta fica habilitado só com o tipo
`TIPOS_DE_VIAGEM.idaEVolta`, pela comparação com o tipo, e as opções do
campo do tipo levam os valores da mesma tabela; o Reservar, só sem
nenhum dos dois erros, juntados no componente.

- **Solid**: num `createMemo` ou numa função, que relê o estado.

Com duração, a disponibilidade de Dias segue a da volta, e seu erro,
de `erroDosDiasHabilitados`, que dá `null` com Dias desabilitado,
também entra no cálculo de Reservar.

## Eventos

O tratador de cada campo deve copiar o valor para o estado; o envio
ignora o clique durante outro envio, passa a situação a enviando e, na
resposta, à confirmação da reserva que saiu ou à falha. Editar não
cancela o envio. A saída da página cancela o envio.

- **Web Component**: o campo já é o estado. Na primeira rodada, o
  tratador de cada campo só valida e habilita, sem cópia.

Nas versões com volta empurrada, ao editar a ida, o tratador da ida
escreve o dia seguinte na volta habilitada se as duas datas forem
válidas e a ida passar da volta. O domínio só fornece a aritmética de
calendário.

Com duração, o tratador da ida conserva a regra da volta empurrada.
Os tratadores da ida, da volta e da ativação de "Ida e volta" calculam
Dias pelas datas resultantes. O tratador de Dias calcula a volta pela
ida e pelo texto digitado. Cada tratador preserva o outro campo quando
o cálculo falha.

## Tela

A mensagem de erro de cada data deve sair da tela pela condição, enquanto
não há erro; a região de status fica sempre na página.

- **Web Component**: `hidden` nos nós já montados.
- **Lit**: a condição no *template* (lit.dev, *Conditionals*).
- **React**: a condição no JSX (react.dev, *Conditional Rendering*).
- **Solid**: `<Show>`.

Com duração, Dias fica ao lado da volta. Seu erro segue a mesma
condição de exibição dos erros das datas.

## Componentes

Um componente deve abranger a interface inteira, com o formulário e a
situação.
