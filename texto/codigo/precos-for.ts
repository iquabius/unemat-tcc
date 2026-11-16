// O desconto de cada item que um cupom de 10% cobre, com o laço for,
// escrito pelo autor para o par dos preços do capítulo 2. O brinde, de
// preço zero, fica fora do cupom, como no filtro dos itens do cupom do
// Medusa (packages/modules/promotion/src/utils/compute-actions/
// line-items.ts, l. 239-241, no commit 057f43d, lido em 2026-11-16), e o
// desconto se arredonda em centavos. Os nomes curtos (xs a lista, x o
// elemento, ds os descontos) e o x declarado antes do laço e atualizado
// no incremento deixam cada linha do código em até 48 colunas, o limite
// que o .prettierrc.json desta pasta dá ao par, para a cadeia do
// precos-map.ts quebrar um método por linha (decisões do autor de
// 2026-11-15). O desconto no lugar dos preços formatados é decisão do
// autor de 2026-11-16. Formatado pelo Prettier 3.9.10 e conferido com o
// tsc 6.0.3 em modo estrito, de interfaces-graficas/, em 2026-11-16; no
// node, ds ficou [5.05, 2.1, 0.34].

// #region listagem
function descontoDe(x: number): number {
  return Math.round(x * 10) / 100;
}

const xs = [50.45, 0, 20.99, 3.44];
const ds: number[] = [];
let x = xs[0];
for (let i = 0; i < xs.length; i++, x = xs[i]) {
  if (x > 0) {
    ds.push(descontoDe(x));
  }
}
// #endregion listagem
