# 0042. O núcleo sem entorno, com o Cycle.js nos trabalhos futuros

10/11/2026. O leitor do texto já tem cerca de 312 páginas sem o anexo
(`docs/processo/estimativa-de-paginas.md`, conta de 10/11/2026), e o
entorno do núcleo, o passo do React com derivados no RxJS ao Cycle.js no
Login e no Placar ao Vivo, somaria cerca de 9 páginas, sem que nenhuma
pergunta nem objetivo do trabalho dependa dele (tcc-cju8).

Critérios:

- a análise sem peso a mais: nenhuma página que uma pergunta ou um
  objetivo não peça;
- o método se sustenta no núcleo sozinho, sem que a falta de outra
  tecnologia vire limitação;
- as vizinhas que o texto cita ficam nomeadas, cada uma com o passo que
  formaria a partir de uma implementação do núcleo.

O trabalho fica só no núcleo, sem entorno (decisão do autor em
10/11/2026): o Cycle.js sai da análise, do texto e do delineamento, como
o item 1 do corte do ADR 0029, e vai aos trabalhos futuros da conclusão,
com o passo que formaria, o React com derivados no RxJS → Cycle.js
(`@cycle/run` 5.7.0, `@cycle/dom` 23.1.0, `xstream` 11.14.0), que muda
de uma vez a biblioteca de fluxos, o modelo de componente, os efeitos e
a montagem da tela. Vão também aos trabalhos futuros, cada um com o par
de um passo que formaria: o Elm, o Foldkit, o Angular com *signals* e o
TanStack Query; o redux-saga, a forma sequencial que se usa com o React;
o Effection, o XState, o `Observable` do WICG, o TanStack Form, o
*Command* e o Backbone. O jsx-dom e o React com classes ficam guardados
na cadeia C de tcc-uzy0 (ADR 0013), e o Web Component com *signals*
ficou em `fora/` (ADR 0025) até sair do repositório, por decisão do
autor de 10/11/2026. A estrutura de pares se demonstra na
fundamentação, com o `for` contra o `map` e o `filter` e um contador nos modos de
orquestração, sem as DCs.

Em vez de: o entorno de 06/11/2026, o Cycle.js depois da análise, no
Login e no Placar ao Vivo, sobre o último passo da terceira rodada, num
passo declarado sem controle, como os casos de Kiss (2014), em que "the
toolkit dominated this evaluation and the paradigms did not come into
play" (p. 23), com a exceção do sexto caso (p. 56); mostrava ao leitor a
reescrita da interface inteira numa tecnologia de fluxos, como a troca
de tecnologia num projeto novo, e o contraste dela com os passos de um
eixo, mas nenhuma pergunta o pedia, e somava cerca de 9 páginas a um PDF
que já passava de 300, com duas implementações de uma biblioteca parada
desde 2022 e sem artigo revisado por pares (falha o primeiro).
Em vez de: o entorno opcional (decisão do autor em 05/11/2026, em
tcc-cju8), o Cycle.js como apoio onde faltasse controle, feito só se o
prazo deixasse; mantinha a porta aberta, mas deixava no texto, nas
tarefas e na conta de páginas um passo que dependia do prazo, e o texto
que o apresentasse leria a falta dele como limitação (falha o segundo).

Custo: o leitor não vê a reescrita da interface inteira numa tecnologia
de fluxos, nem a troca conjunta ao lado dos passos de um eixo, que fica
só nos trabalhos futuros; a célula acumulação × combinadores tem só o
React com derivados no RxJS; e a figura da grade perde a caixa do
Cycle.js, e a da comparação, que só se distinguia por ela, sai.

Fontes: Kiss (2014, p. 23 e 56), em
`docs/paradigma-modelo-e-notacao.md`, argumento (d); versões e
downloads na API e no registro do npm (30/09/2026 a 29/10/2026); a
documentação do Cycle.js, lida em 31/10/2026; tarefas tcc-cju8,
tcc-o9p7, tcc-3y1c, tcc-dpci e tcc-uzy0.
