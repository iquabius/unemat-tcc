// O total dos preços com o laço for e um acumulador, escrito pelo autor
// para o fold da seção "Funções sobre listas"; os preços são os do
// Código precos-for. Formatado pelo Prettier 3.9.10 e conferido com o tsc
// 6.0.3 em modo estrito, de interfaces-graficas/, em 2026-11-15; no node,
// o total deu 74.88.

// #region listagem
const precos = [50.45, 0, 20.99, 3.44];
let total = 0;
for (let i = 0; i < precos.length; i++) {
  total = total + precos[i];
}
// #endregion listagem
