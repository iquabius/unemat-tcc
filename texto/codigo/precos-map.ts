// O desconto de cada item do Código precos-for com o filter e o map,
// escrito pelo autor, com os mesmos nomes curtos. A descontoDe vem de
// precos-for.ts. O .prettierrc.json desta pasta dá ao par o limite de 48
// colunas, que quebra a cadeia um método por linha. Formatado pelo
// Prettier 3.9.10 e conferido com o tsc 6.0.3 em modo estrito, de
// interfaces-graficas/, em 2026-11-16; no node, com a descontoDe do
// precos-for.ts, ds ficou [5.05, 2.1, 0.34], como no laço.
declare function descontoDe(x: number): number;

// #region listagem
const xs = [50.45, 0, 20.99, 3.44];
const ds = xs
  .filter((x) => x > 0)
  .map(descontoDe);
// #endregion listagem
