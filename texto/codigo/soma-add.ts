// A adição com nome, add, reutilizada na sum e, por composição com o
// map, na sumMatrix, para a seção "Funções sobre listas". A add e a sum
// são do autor (decisão de 2026-11-28), com os tipos que o tsc estrito
// pede; a sumMatrix segue o summatrix = sum . map sum de Hughes (1990,
// seção 3), em que o map sum soma cada linha e a sum da esquerda soma os
// totais. Nomes em inglês, como nos trechos do autor e nas fontes.
// Formatado pelo Prettier 3.9.10 e conferido com o tsc 6.0.3 em modo
// estrito, de interfaces-graficas/, em 2026-11-28; no node, a sum dos
// preços do Código total-for deu 74.88, e a sumMatrix de [[1, 2], [3, 4,
// 5]] deu 15.

// #region listagem
const add = (x: number, y: number) => x + y;
const sum = (xs: number[]) => xs.reduce(add, 0);
const sumMatrix = (xss: number[][]) => sum(xss.map(sum));
// #endregion listagem
