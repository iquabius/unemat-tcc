// O sort contra o toSorted, escrito pelo autor para a seção da PR, logo
// depois do Código cronometro-react: o sort ordena a própria lista e a
// devolve (ECMA-262, 14.ª edição, 23.1.3.30, passo 11), e o toSorted
// devolve uma lista nova (23.1.3.34, passos 4 e 9). Os preços e os nomes
// curtos (xs a lista, x e y os elementos, como na comparefn da ECMA-262)
// são os do par dos preços (decisão do autor de 2026-11-15). O toSorted
// vem antes, para o sort não ter ordenado a lista quando ele roda.
// Formatado pelo Prettier 3.9.10 e conferido com o tsc 6.0.3 em modo
// estrito, de interfaces-graficas/, com target ES2022 e lib ES2023 e DOM
// (docs/plataformas/javascript-por-edicao.md), em 2026-11-16; no node
// 24.21.0, imprimiu false e true.

// #region listagem
const xs = [50.45, 0, 20.99, 3.44];
const ys = xs.toSorted((x, y) => x - y);
console.log(ys === xs); // false: outra lista
const zs = xs.sort((x, y) => x - y);
console.log(zs === xs); // true: a mesma lista
// #endregion listagem
