// Os preços positivos formatados com o laço for, escrito pelo autor para o
// par dos preços do capítulo 2. Formatado pelo Prettier 3.9.10 e conferido
// com o tsc 6.0.3 em modo estrito, de interfaces-graficas/, em 2026-11-15;
// no node, precosFormatados ficou ["R$ 50,45", "R$ 20,99", "R$ 3,44"].

// #region listagem
function formatarPreco(preco: number): string {
  return "R$ " + preco.toFixed(2).replace(".", ",");
}

const precos = [50.45, 0, 20.99, 3.44];
const precosFormatados: string[] = [];
for (let i = 0; i < precos.length; i++) {
  if (precos[i] > 0) {
    precosFormatados.push(formatarPreco(precos[i]));
  }
}
// #endregion listagem
