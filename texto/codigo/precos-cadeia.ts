// O filter, o map e o reduce encadeados, escrito pelo autor para a
// composição da seção "Funções sobre listas": o total dos preços
// positivos com 10% de desconto, com os preços do Código precos-for.
// Formatado pelo Prettier 3.9.10 e conferido com o tsc 6.0.3 em modo
// estrito, de interfaces-graficas/, em 2026-11-15; no node, o total deu
// 67.392.

// #region listagem
const precos = [50.45, 0, 20.99, 3.44];
const total = precos
  .filter((preco) => preco > 0)
  .map((preco) => preco * 0.9)
  .reduce((total, preco) => total + preco, 0);
// #endregion listagem
