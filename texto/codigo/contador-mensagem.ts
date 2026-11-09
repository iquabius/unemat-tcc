declare const botao: HTMLButtonElement;
declare const caixa: HTMLOutputElement;

// #region listagem
type Mensagem = { tipo: "incrementar" };

function atualizar(valor: number, mensagem: Mensagem): number {
  switch (mensagem.tipo) {
    case "incrementar":
      return valor + 1;
  }
}

let valor = 0;
botao.addEventListener("click", () => {
  valor = atualizar(valor, { tipo: "incrementar" });
  caixa.textContent = String(valor);
});
// #endregion listagem
