// A soma var3 = var1 + var2 de Bainomugisha et al. (2013, p. 52:3), escrita
// pelo autor no RxJS 7.8.2, para o ponto de parada do Código pilha-var3: o
// combineLatest junta os dois valores e o map os soma, e var1.next(5) altera
// var1 depois da assinatura. Formatado pelo Prettier 3.9.10 de
// interfaces-graficas/ e conferido em 2026-11-15 no Node 22.17.1, com o rxjs
// 7.8.2 do npm: imprimiu "var3 = 3" e "var3 = 7". A pilha do Código
// pilha-var3 é a da segunda parada num ponto de parada dentro da seta da
// linha da soma (linha 18 do arquivo, coluna 19), lida pelo protocolo do
// depurador do Node (capturar-pilha.mjs, ao lado do protótipo); o Código
// pilha-var3 dá as linhas do programa pela numeração da listagem, 6 e 10.

// #region listagem
import { BehaviorSubject, combineLatest, map } from "rxjs";

const var1 = new BehaviorSubject(1);
const var2 = new BehaviorSubject(2);
const var3 = combineLatest([var1, var2]).pipe(
  map(([a, b]) => a + b), // (ref:linha-soma)
);
var3.subscribe((valor) => console.log("var3 =", valor));

var1.next(5); // (ref:linha-altera)
// #endregion listagem
