// O filter, o map e o reduce encadeados, escrito pelo autor para a
// composição da seção "Funções sobre listas": o desconto que um cupom
// de 10% dá nos itens a partir de R$ 10, com os preços do Código
// precos-for. Formatado pelo Prettier 3.9.10 e conferido com o tsc 6.0.3
// em modo estrito, de interfaces-graficas/, em 2026-11-15; no node, o
// desconto deu 7.144, e 7.488 sem o filter. Os nomes curtos (xs a
// lista, x o elemento) e o limite de 48 colunas do .prettierrc.json
// desta pasta são os do par dos preços (decisão do autor de
// 2026-11-15). O cupom no lugar do total dos preços positivos, em que
// o filter não mudava a soma, e os comentários das linhas do filter e
// do map são decisões do autor de 2026-11-15. Os comentários da
// listagem ficam sem cifrão, que o mathescape do src_code.sty leria
// como matemática.

// #region listagem
const xs = [50.45, 0, 20.99, 3.44];
const desconto = xs
  .filter((x) => x >= 10) // 10 reais ou mais
  .map((x) => x * 0.1) // 10% de x
  .reduce((total, x) => total + x, 0);
// #endregion listagem
