// #region listagem
import { fromEvent, scan } from "rxjs";

fromEvent(botao, "click")
  .pipe(scan((valor) => valor + 1, 0))
  .subscribe((valor) => {
    caixa.textContent = String(valor);
  });
// #endregion listagem

declare const botao: HTMLButtonElement;
declare const caixa: HTMLOutputElement;
