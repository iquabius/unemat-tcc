// O desconto de cada item do Código precos-for com o filter e o map,
// escrito pelo autor, com os mesmos nomes curtos. A descontoDe vem de
// modulo/carrinho.ts, como no precos-for.ts. Nas 80 colunas padrão do
// Prettier, a cadeia cabe numa linha (decisão do autor de 2026-11-19).
// Formatado pelo Prettier 3.9.10 e conferido com o tsc 6.0.3 em modo
// estrito, de interfaces-graficas/, em 2026-11-16, de novo com o import,
// com o modulo/* mapeado para modulo/ desta pasta, em 2026-11-19, e nas
// 80 colunas no mesmo dia; no node, ds ficou [5.05, 2.1, 0.34], como no
// laço.
// #region listagem
import { descontoDe } from "modulo/carrinho";

const xs = [50.45, 0, 20.99, 3.44];
const ds = xs.filter((x) => x > 0).map(descontoDe);
// ds = [5.05, 2.1, 0.34]
// #endregion listagem
