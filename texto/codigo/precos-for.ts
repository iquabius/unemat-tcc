// Os preços positivos formatados com o laço for, escrito pelo autor para o
// par dos preços do capítulo 2. Os nomes curtos (xs a lista, x o
// elemento, xsF a lista formatada) e o x declarado antes do laço e
// atualizado no incremento deixam cada linha do código em até 48 colunas,
// o limite
// que o .prettierrc.json desta pasta dá ao par, para a cadeia do
// precos-map.ts quebrar um método por linha (decisões do autor de
// 2026-11-15). Formatado pelo Prettier 3.9.10 e conferido com o tsc 6.0.3
// em modo estrito, de interfaces-graficas/, em 2026-11-15; no node, xsF
// ficou ["R$ 50,45", "R$ 20,99", "R$ 3,44"].

// #region listagem
function formatarPreco(x: number): string {
  return "R$ " + x.toFixed(2).replace(".", ",");
}

const xs = [50.45, 0, 20.99, 3.44];
const xsF: string[] = [];
let x = xs[0];
for (let i = 0; i < xs.length; i++, x = xs[i]) {
  if (x > 0) {
    xsF.push(formatarPreco(x));
  }
}
// #endregion listagem
