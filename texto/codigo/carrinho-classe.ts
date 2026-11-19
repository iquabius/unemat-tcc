// O carrinho em POO, escrito pelo autor para a imutabilidade da seção
// "Funções sobre listas": o método altera no lugar a lista do objeto,
// como a solução orientada a objetos de Kiss (2014, p. 46-48) altera o
// círculo selecionado. O método se chama concatenar, como a função do
// Código carrinho-copia (decisão do autor de 2026-11-19). Formatado pelo
// Prettier 3.9.10 e conferido com o tsc 6.0.3 em modo estrito, de
// interfaces-graficas/, em 2026-11-15, e de novo com o nome concatenar
// em 2026-11-19; no node, carrinho.xs ficou [50.45, 20.99]. Os nomes
// curtos (xs a lista, x o elemento) e o limite de 48 colunas do
// .prettierrc.json desta pasta são os do par dos preços (decisão do
// autor de 2026-11-15).

// #region listagem
class Carrinho {
  xs: number[] = [];

  concatenar(x: number): void {
    this.xs.push(x);
  }
}

const carrinho = new Carrinho();
carrinho.concatenar(50.45);
carrinho.concatenar(20.99);
// carrinho.xs = [50.45, 20.99]
// #endregion listagem
