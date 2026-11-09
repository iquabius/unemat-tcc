// A formatarPreco vem de precos-for.ts.
declare function formatarPreco(preco: number): string;

// #region listagem
const precos = [50.45, 0, 20.99, 3.44];
const formatados = precos
  .filter((preco) => preco > 0)
  .map(formatarPreco);
// #endregion listagem
