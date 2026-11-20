// O desconto de cada item que um cupom de 10% cobre, com o laço for,
// escrito pelo autor para o par dos preços do capítulo 2. O brinde, de
// preço zero, fica fora do cupom, como no filtro dos itens do cupom do
// Medusa (packages/modules/promotion/src/utils/compute-actions/
// line-items.ts, l. 239-241, no commit 057f43d, lido em 2026-11-16), e o
// desconto se arredonda em centavos. Os nomes são curtos (xs a lista, ds
// os descontos; decisão do autor de 2026-11-15), e o código fica nas 80
// colunas padrão do Prettier, como as outras listagens: na coluna de um
// par lado a lado, a linha longa quebra no PDF (decisão do autor de
// 2026-11-19). O laço lê cada preço por xs[i], sem o x declarado antes
// dele e atualizado no incremento (decisão do autor de 2026-11-19). O
// desconto no lugar dos preços formatados é decisão do autor de
// 2026-11-16. A descontoDe vem de modulo/carrinho.ts, que as
// listagens do par e a cadeia compartilham (decisão do autor de
// 2026-11-19). Formatado pelo Prettier 3.9.10 e conferido com o tsc 6.0.3
// em modo estrito, de interfaces-graficas/, em 2026-11-16, e de novo com
// o import e o laço por xs[i], com o modulo/* mapeado para modulo/ desta
// pasta, em 2026-11-19; no node, ds ficou [5.05, 2.1, 0.34].

// #region listagem
import { descontoDe } from "modulo/carrinho";

const xs = [50.45, 0, 20.99, 3.44];
const ds: number[] = [];
for (let i = 0; i < xs.length; i++) {
  if (xs[i] > 0) {
    ds.push(descontoDe(xs[i]));
  }
} // ds = [5.05, 2.1, 0.34]
// #endregion listagem
