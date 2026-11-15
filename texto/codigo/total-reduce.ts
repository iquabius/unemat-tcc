// O total do Código total-for com o reduce, escrito pelo autor: a seta
// recebe o valor acumulado e um preço e devolve o valor seguinte, e o 0
// é o valor inicial do acumulado. Formatado pelo Prettier 3.9.10 e
// conferido com o tsc 6.0.3 em modo estrito, de interfaces-graficas/, em
// 2026-11-15; no node, o total deu 74.88, como no Código total-for.

// #region listagem
const precos = [50.45, 0, 20.99, 3.44];
const total = precos.reduce((total, preco) => total + preco, 0);
// #endregion listagem
