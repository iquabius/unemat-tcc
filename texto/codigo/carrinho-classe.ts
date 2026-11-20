// O carrinho em POO, escrito pelo autor para a imutabilidade da seção
// "Funções sobre listas": o método altera no lugar a lista do objeto,
// como a solução orientada a objetos de Kiss (2014, p. 46-48) altera o
// círculo selecionado. A lista se chama itens, e não xs, para o nome
// ficar perto do domínio do carrinho (decisão do autor de 2026-11-19).
// Formatado pelo Prettier 3.9.10 e conferido com o tsc 6.0.3 em modo
// estrito, de interfaces-graficas/, em 2026-11-15, e de novo com o nome
// itens em 2026-11-19; no node, carrinho.itens ficou [50.45, 20.99]. O
// x curto para o preço é o do par dos preços (decisão do autor de
// 2026-11-15), e o código fica nas 80 colunas padrão do Prettier
// (decisão do autor de 2026-11-19).

// #region listagem
class Carrinho {
  itens: number[] = [];

  adicionar(x: number): void {
    this.itens.push(x);
  }
}

const carrinho = new Carrinho();
carrinho.adicionar(50.45);
carrinho.adicionar(20.99);
// carrinho.itens = [50.45, 20.99]
// #endregion listagem
