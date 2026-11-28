// O total do Código total-for com o reduce, escrito pelo autor, com os
// mesmos nomes curtos e nas 80 colunas padrão do Prettier (decisão do
// autor de 2026-11-19): a seta recebe o valor acumulado, x, e um
// elemento, y, e devolve o valor seguinte, e o 0 é o valor inicial do
// acumulado. A seta (x, y) => x + y, sem o nome total nos parâmetros, é
// decisão do autor de 2026-11-28. Formatado pelo Prettier 3.9.10 e
// conferido com o tsc 6.0.3 em modo estrito, de interfaces-graficas/, em
// 2026-11-15, de novo nas 80 colunas em 2026-11-19 e com a seta nova em
// 2026-11-28; no node, o total deu 74.88, como no Código total-for.

// #region listagem
const xs = [50.45, 0, 20.99, 3.44];
const total = xs.reduce((x, y) => x + y, 0); // total = 74.88
// #endregion listagem
