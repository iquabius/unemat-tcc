// A atualizar que os Códigos cronometro-mensagem e cronometro-acumulacao
// importam, escrita pelo autor para a orquestração por mensagem: recebe o
// valor anterior e a mensagem e devolve o valor seguinte, no papel da
// update da arquitetura do Elm e do reducer do useReducer do React. O tipo
// Mensagem põe à vista o conjunto das mensagens, como o tipo Msg do Elm.
// Saiu das duas listagens para um módulo próprio, que o texto mostra como
// listagem própria, o Código atualizar, como a descontoDe do Código
// carrinho (decisão do autor de 2026-11-19). Formatado pelo Prettier
// 3.9.10 e conferido com o tsc 6.0.3 em modo estrito, de
// interfaces-graficas/, em 2026-11-19, junto dos dois cronômetros que o
// importam.

// #region listagem
// modulo/atualizar.ts
export type Mensagem = { tipo: "tique" } | { tipo: "zerar" };

export function atualizar(decorrido: number, mensagem: Mensagem): number {
  switch (mensagem.tipo) {
    case "tique":
      return decorrido + 1;
    case "zerar":
      return 0;
  }
}
// #endregion listagem
