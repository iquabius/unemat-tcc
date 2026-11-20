// O cronômetro com Zerar de Meyerovich et al. (2009, p. 2-3, Fig. 1 e 2),
// escrito pelo autor na orquestração por mensagem: o tique e o clique
// viram mensagens que a função pura atualizar, do Código atualizar,
// transforma no valor seguinte; a função despachar, no papel do dispatch,
// grava o valor e escreve a tela. A tela, os nomes e o setInterval são os
// do cronômetro por atribuição (cronometro-atribuicao.ts), para só a
// orquestração mudar entre os dois, e o Zerar tem a mesma ressalva: não
// reinicia o setInterval. É um módulo, que a página do Código
// cronometro-pagina carrega pelo .js que o tsc emite; o import aponta para
// o .js do módulo, como o TypeScript escreve o import entre módulos ESM
// que o navegador carrega (decisões do autor de 2026-11-19). Rodado como
// página inteira no Chromium headless do Playwright de
// interfaces-graficas/ em 2026-11-14: 0, 1, 2 e 3, 0 no clique em Zerar e
// 1, 2 e 3. Como módulo, formatado pelo Prettier 3.9.10, conferido com o
// tsc 6.0.3 em modo estrito e rodado no Chromium do app em 2026-11-19: 0,
// 1, 2 e 3, 0 no Zerar e 1, 2, 3 e 4, sem erro no console.

// #region listagem
import { atualizar, type Mensagem } from "./modulo/atualizar.js";
const botao = document.getElementById("zerar")!;
const caixa = document.getElementById("decorrido")!;

let decorrido = 0;
caixa.textContent = String(decorrido);

function despachar(mensagem: Mensagem) {
  decorrido = atualizar(decorrido, mensagem);
  caixa.textContent = String(decorrido);
}

setInterval(() => despachar({ tipo: "tique" }), 1000);
botao.addEventListener("click", () => despachar({ tipo: "zerar" }));
// #endregion listagem
