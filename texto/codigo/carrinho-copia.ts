// O carrinho do Código carrinho-classe com uma função que devolve uma
// cópia, escrito pelo autor: a lista recebida não muda, como a lista de
// círculos da solução funcional de Kiss (2014, p. 46-48), que se troca
// por uma cópia com o círculo atualizado. Formatado pelo Prettier 3.9.10
// e conferido com o tsc 6.0.3 em modo estrito, de interfaces-graficas/,
// em 2026-11-15; no node, vazio ficou [], comUm [50.45] e comDois
// [50.45, 20.99].

// #region listagem
function adicionar(itens: number[], preco: number): number[] {
  return [...itens, preco];
}

const vazio: number[] = [];
const comUm = adicionar(vazio, 50.45);
const comDois = adicionar(comUm, 20.99);
// #endregion listagem
