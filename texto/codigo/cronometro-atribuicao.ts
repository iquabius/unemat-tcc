// O cronômetro com Zerar de Meyerovich et al. (2009, p. 2-3, Fig. 1 e 2),
// escrito pelo autor na orquestração por atribuição: o tratador do tique e
// o do clique gravam o valor na variável e escrevem a tela, como na Fig. 1
// (cronometro-callbacks.js), com os nomes e a tela do cronômetro
// sequencial no Effect (cronometro-sequencial-effect.ts), para só a
// orquestração mudar entre os dois. Ao contrário do Effect, o clique em
// Zerar não reinicia o setInterval: o tique seguinte vem no ritmo dele, e
// o primeiro segundo depois do Zerar pode durar menos de 1 s, como o da
// Fig. 1. Ao contrário da Fig. 1, o Zerar escreve o 0 na tela na hora,
// sem esperar o tique. É um módulo, que a página do Código
// cronometro-pagina carrega pelo .js que o tsc emite; os elementos se
// acham pelo id dela, com o ! que o tsc estrito pede no getElementById
// (decisões do autor de 2026-11-19). Rodado como página inteira no
// Chromium headless do Playwright de interfaces-graficas/ em 2026-11-14:
// 0, 1, 2 e 3, 0 no clique em Zerar e 1, 2 e 3. Como módulo, formatado
// pelo Prettier 3.9.10, conferido com o tsc 6.0.3 em modo estrito e
// rodado no Chromium do app em 2026-11-19: a contagem subiu de 1 em 1,
// voltou a 0 no Zerar e seguiu com 1, 2, 3 e 4, sem erro no console.

// #region listagem
const botao = document.getElementById("zerar")!;
const caixa = document.getElementById("decorrido")!;

let decorrido = 0;
caixa.textContent = String(decorrido);

setInterval(() => {
  decorrido = decorrido + 1;
  caixa.textContent = String(decorrido);
}, 1000);

botao.addEventListener("click", () => {
  decorrido = 0;
  caixa.textContent = String(decorrido);
});
// #endregion listagem
