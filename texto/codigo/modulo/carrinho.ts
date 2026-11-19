// A descontoDe que os Códigos precos-for, precos-map e precos-cadeia
// importam, escrita pelo autor para o par dos preços do capítulo 2: o
// desconto de um cupom de 10% num preço, arredondado em centavos (decisão
// do autor de 2026-11-16). Saiu do precos-for.ts para um módulo próprio,
// que as listagens compartilham pelo import (decisão do autor de
// 2026-11-19), e o texto o mostra como listagem própria, o Código
// carrinho (decisão do autor de 2026-11-19).

// #region listagem
// modulo/carrinho.ts
export function descontoDe(x: number): number {
  return Math.round(x * 10) / 100;
}
// #endregion listagem
