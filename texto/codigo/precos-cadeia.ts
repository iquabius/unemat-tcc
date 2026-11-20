// O filter, o toSorted, o slice, o map e o reduce encadeados, escrito
// pelo autor para a composição da seção "Funções sobre listas": o
// desconto de um cupom de 10% que vale para os dois itens mais baratos,
// com os preços do Código precos-for e a descontoDe de
// modulo/carrinho.ts, que ele também importa. A regra segue a
// alocação ONCE do Medusa
// (packages/modules/promotion/src/utils/compute-actions/line-items.ts,
// l. 86-88 e 118-124, no commit 057f43d, lido em 2026-11-16), que
// ordena os itens do cupom pelo preço crescente e para quando acaba a
// cota de unidades (max_quantity); aqui, a cota é de dois itens, sem
// contar a quantidade de cada um. Sem o filter, o brinde, de preço
// zero, tomaria uma das duas vagas. Formatado pelo Prettier 3.9.10 e
// conferido com o tsc 6.0.3 em modo estrito, de interfaces-graficas/,
// com a lib ES2023 do toSorted, em 2026-11-16, e de novo com o import,
// com o modulo/* mapeado para modulo/ desta pasta, em 2026-11-19; no
// node, o desconto deu 2.44, e 0.34 sem o filter. Os nomes curtos (xs
// a lista, x e y os elementos) são os do par dos preços (decisão do
// autor de 2026-11-15), e o código fica nas 80 colunas padrão do
// Prettier (decisão do autor de 2026-11-19). O cupom
// dos dois itens mais baratos no lugar do cupom dos itens a partir de
// R$ 10 é decisão do autor de 2026-11-16. Os
// comentários da listagem ficam sem cifrão, que o mathescape do
// src_code.sty leria como matemática.
// #region listagem
import { descontoDe } from "modulo/carrinho";

const xs = [50.45, 0, 20.99, 3.44];
const desconto = xs
  .filter((x) => x > 0) // sem o brinde
  .toSorted((x, y) => x - y) // por preço
  .slice(0, 2) // os dois primeiros
  .map(descontoDe)
  .reduce((total, x) => total + x, 0);
// desconto = 2.44
// #endregion listagem
