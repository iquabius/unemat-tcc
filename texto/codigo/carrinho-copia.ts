// O carrinho do Código carrinho-classe com uma função que devolve uma
// cópia, escrito pelo autor: o carrinho recebido não muda, como a lista
// de círculos da solução funcional de Kiss (2014, p. 46-48), que se
// troca por uma cópia com o círculo atualizado. O carrinho é um tipo,
// Carrinho, com a lista itens, como no Código carrinho-classe, e a
// função, uma arrow fora dele (decisões do autor de 2026-11-19).
// Formatado pelo Prettier 3.9.10 e conferido com o tsc 6.0.3 em modo
// estrito, de interfaces-graficas/, em 2026-11-15, e de novo com o tipo
// Carrinho em 2026-11-19, e nas 80 colunas no mesmo dia; no node, vazio
// ficou { itens: [] }, comUm { itens: [50.45] } e comDois
// { itens: [50.45, 20.99] }. O x curto é o do par dos preços (decisão do
// autor de 2026-11-15), e o código fica nas 80 colunas padrão do
// Prettier (decisão do autor de 2026-11-19).

// #region listagem
type Carrinho = { itens: number[] };

const adicionar = (carrinho: Carrinho, x: number): Carrinho => {
  return { itens: [...carrinho.itens, x] };
};

const vazio: Carrinho = { itens: [] };
const comUm = adicionar(vazio, 50.45);
const comDois = adicionar(comUm, 20.99);
// vazio.itens = [], comUm.itens = [50.45]
// comDois.itens = [50.45, 20.99]
// #endregion listagem
