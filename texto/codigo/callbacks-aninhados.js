// Grolaux, Nguyen e Vanderdonckt (2026, p. 9, Listing 1), copiado como
// está no artigo, com a indentação e as chaves do original: três
// chamadas ao jQuery.ajax, a segunda e a terceira dentro do callback de
// sucesso da primeira. Rodado em 2026-11-14 por um servidor HTTP local,
// com o jQuery 3.7.1 e uma display() que escreve na página: com
// userPreferenceSimpleMode respondendo "true", a página mostrou a
// resposta de getSimpleData, e com "false", a de getFullData.

// #region listagem
jQuery.ajax({url:"userPreferenceSimpleMode",
  success(response) {
    if (response=="true") {
      jQuery.ajax({url:"getSimpleData",
        success(response) {
          display(JSON.parse(response));
        }})
    } else {
      jQuery.ajax({url:"getFullData",
        success(response) {
          display(JSON.parse(response));
        }})
}}})
// #endregion listagem
