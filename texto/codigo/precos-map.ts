// Os preços do Código precos-for formatados com o filter e o map, escrito
// pelo autor. A formatarPreco vem de precos-for.ts. Formatado pelo
// Prettier 3.9.10 e conferido com o tsc 6.0.3 em modo estrito, de
// interfaces-graficas/, em 2026-11-15; no node, com a formatarPreco do
// precos-for.ts, precosFormatados ficou ["R$ 50,45", "R$ 20,99",
// "R$ 3,44"], como no laço.
declare function formatarPreco(preco: number): string;

// #region listagem
const precos = [50.45, 0, 20.99, 3.44];
const precosFormatados = precos.filter((preco) => preco > 0).map(formatarPreco);
// #endregion listagem
