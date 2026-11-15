// O carrinho em POO, escrito pelo autor para a imutabilidade da seção
// "Funções sobre listas": o método altera no lugar a lista do objeto,
// como a solução orientada a objetos de Kiss (2014, p. 46-48) altera o
// círculo selecionado. Formatado pelo Prettier 3.9.10 e conferido com o
// tsc 6.0.3 em modo estrito, de interfaces-graficas/, em 2026-11-15; no
// node, carrinho.itens ficou [50.45, 20.99].

// #region listagem
class Carrinho {
  itens: number[] = [];

  adicionar(preco: number): void {
    this.itens.push(preco);
  }
}

const carrinho = new Carrinho();
carrinho.adicionar(50.45);
carrinho.adicionar(20.99);
// #endregion listagem
