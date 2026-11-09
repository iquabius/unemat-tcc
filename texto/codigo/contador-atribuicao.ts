declare const botao: HTMLButtonElement;
declare const caixa: HTMLOutputElement;

// #region listagem
let valor = 0;
botao.addEventListener("click", () => {
  valor = valor + 1;
  caixa.textContent = String(valor);
});
// #endregion listagem
