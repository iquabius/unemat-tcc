// O desconto de cada item do Código precos-for com o filter e o map,
// escrito pelo autor, com os mesmos nomes curtos. A descontoDe vem de
// modulo/carrinho.ts, como no precos-for.ts. A cadeia sai com um método
// por linha, pelas 48 colunas do override deste arquivo no
// .prettierrc.yaml da pasta, que diz o motivo.
// Formatado pelo Prettier 3.9.10 e conferido com o tsc 6.0.3 em modo
// estrito, de interfaces-graficas/, em 2026-11-16, de novo com o import,
// com o modulo/* mapeado para modulo/ desta pasta, em 2026-11-19, e nas
// 48 colunas em 2026-11-21; no node, ds ficou [5.05, 2.1, 0.34], como no
// laço.
// #region listagem
import { descontoDe } from "modulo/carrinho";

const xs = [50.45, 0, 20.99, 3.44];
const ds = xs
  .filter((x) => x > 0)
  .map(descontoDe);
// ds = [5.05, 2.1, 0.34]
// #endregion listagem
