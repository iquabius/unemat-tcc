// #region listagem
function formatarPreco(preco: number): string {
  return "R$ " + preco.toFixed(2).replace(".", ",");
}

const precos = [50.45, 0, 20.99, 3.44];
const formatados: string[] = [];
for (let i = 0; i < precos.length; i++) {
  if (precos[i] > 0) {
    formatados.push(formatarPreco(precos[i]));
  }
}
// #endregion listagem
