// O filter, o map e o reduce encadeados, escrito pelo autor para a
// composição da seção "Funções sobre listas": o total dos preços
// positivos com 10% de desconto, com os preços do Código precos-for.
// Formatado pelo Prettier 3.9.10 e conferido com o tsc 6.0.3 em modo
// estrito, de interfaces-graficas/, em 2026-11-15; no node, o total deu
// 67.392. Os nomes curtos (xs a lista, x o elemento) e o limite de 48
// colunas do .prettierrc.json desta pasta são os do par dos preços
// (decisão do autor de 2026-11-15). O comentário da linha do map dá a
// conta do desconto (decisão do autor de 2026-11-15).

// #region listagem
const xs = [50.45, 0, 20.99, 3.44];
const total = xs
  .filter((x) => x > 0)
  .map((x) => x * 0.9) // x - 10% de x = 0.9 * x
  .reduce((total, x) => total + x, 0);
// #endregion listagem
