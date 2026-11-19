// O total dos preços com o laço for e um acumulador, escrito pelo autor
// para o fold da seção "Funções sobre listas", com o nome curto do
// Código precos-for (xs a lista), no limite de 48 colunas que o
// .prettierrc.json desta pasta dá ao par dos preços e aos dois Códigos do
// total (decisão do autor de 2026-11-15). O laço lê cada preço por xs[i],
// como o do Código precos-for, sem o x declarado antes dele e atualizado
// no incremento (decisão do autor de 2026-11-19). Formatado pelo Prettier
// 3.9.10 e conferido com o tsc 6.0.3 em modo estrito, de
// interfaces-graficas/, em 2026-11-15, e de novo com o laço por xs[i] em
// 2026-11-19; no node, o total deu 74.88.

// #region listagem
const xs = [50.45, 0, 20.99, 3.44];
let total = 0;
for (let i = 0; i < xs.length; i++) {
  total = total + xs[i];
} // total = 74.88
// #endregion listagem
