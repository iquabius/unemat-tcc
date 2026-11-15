// Os preços do Código precos-for formatados com o filter e o map, escrito
// pelo autor, com os mesmos nomes curtos. A formatarPreco vem de
// precos-for.ts. O .prettierrc.json desta pasta dá ao par o limite de 48
// colunas, que quebra a cadeia um método por linha. Formatado pelo
// Prettier 3.9.10 e conferido com o tsc 6.0.3 em modo estrito, de
// interfaces-graficas/, em 2026-11-15; no node, com a formatarPreco do
// precos-for.ts, xsF ficou ["R$ 50,45", "R$ 20,99", "R$ 3,44"], como no
// laço.
declare function formatarPreco(
  x: number,
): string;

// #region listagem
const xs = [50.45, 0, 20.99, 3.44];
const xsF = xs
  .filter((x) => x > 0)
  .map(formatarPreco);
// #endregion listagem
