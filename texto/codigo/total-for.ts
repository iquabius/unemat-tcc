// O total dos preços com o laço for e um acumulador, escrito pelo autor
// para o fold da seção "Funções sobre listas", com os nomes curtos do
// Código precos-for (xs a lista, x o elemento) e o x declarado antes do
// laço e atualizado no incremento, no limite de 48 colunas que o
// .prettierrc.json desta pasta dá ao par dos preços e aos dois Códigos do
// total (decisão do autor de 2026-11-15). Formatado pelo Prettier 3.9.10
// e conferido com o tsc 6.0.3 em modo estrito, de interfaces-graficas/,
// em 2026-11-15; no node, o total deu 74.88.

// #region listagem
const xs = [50.45, 0, 20.99, 3.44];
let total = 0;
let x = xs[0];
for (let i = 0; i < xs.length; i++, x = xs[i]) {
  total = total + x;
}
// #endregion listagem
