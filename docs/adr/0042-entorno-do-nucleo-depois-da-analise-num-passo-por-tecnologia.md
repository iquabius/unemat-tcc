# 0042. O entorno do núcleo depois da análise, num passo por tecnologia

2026-11-06. O leitor do texto não vê como fica a reescrita da interface
inteira numa tecnologia de fluxos, como a troca de tecnologia num projeto
novo, porque os passos do núcleo (ADR 0013) mudam no máximo um eixo de
cada vez e nenhum deles a reescreve numa tecnologia de fluxos.

Critérios:

- cada tecnologia do entorno parte de uma implementação do núcleo, num
  passo só;
- as vizinhas que o texto cita, com código que faz o mesmo que o da
  análise;
- a análise principal sem peso a mais: o entorno vem depois dela e sai
  antes, e nenhuma célula de que uma pergunta dependa fica nele;
- o passo que muda mais de uma coisa se declara, e a diferença nele não
  se atribui a uma variável só.

O entorno do núcleo vem depois da análise, num passo por tecnologia, só
onde o ponto de partida já existe, e fica com uma tecnologia (decisões do
autor em 2026-10-31 e 2026-11-06): no Login e no Placar ao Vivo, as duas
interfaces da terceira rodada (ADR 0029), React com derivados no RxJS → Cycle.js (`@cycle/run` 5.7.0, `@cycle/dom`
23.1.0, `xstream` 11.14.0), sobre o último passo da terceira rodada.

O passo ao Cycle.js muda de uma vez a biblioteca de fluxos, o modelo de
componente, os efeitos, que vão a *drivers* (o Placar ao Vivo num
*driver* escrito à mão, porque o Cycle.js não tem um oficial para ele),
e a montagem da tela, e o texto o declara sem controle, como os casos
de Kiss (2014), em que "the toolkit dominated this evaluation and the
paradigms did not come into play" (p. 23), com a exceção do sexto caso
(p. 48). O contraste com os passos do núcleo mostra a diferença dessa
troca conjunta. São duas implementações.
O Web Component com *signals*, que a cadeia antiga tinha como
construção de controle do par imperativo × granular, sai antes da
v0.13: é raro nos programas reais, e o Solid já ocupa a coluna
granular; o código dele fica no repositório, em `fora/` (ADR 0025;
decisões do autor em 2026-10-31).
O Cycle.js entra no corpo, junto da análise dele, como a saída do `git
diff` quando ela é mais curta que a listagem, senão como a listagem
inteira com as linhas
mudadas realçadas (ADR 0017). O código vai à pasta `entorno/` da
interface, ao lado da `nucleo/` (ADR 0025), e passa pelo teste de
conformidade e pelas capturas da interface. A estrutura de pares se
demonstra antes, na fundamentação, com o `for` contra o `map` e o
`filter` e um contador nos modos de orquestração, sem as DCs.

No corte do ADR 0029, o entorno sai antes de tudo. Vão aos trabalhos
futuros da conclusão, cada um com o par de um passo que formaria: o Elm,
o Foldkit, o Angular com *signals* e o TanStack Query, do entorno
anterior; o redux-saga, a forma sequencial que se usa com o React; o
Effection, o XState, o `Observable` do WICG, o TanStack Form, o *Command*
e o Backbone. O jsx-dom e o React com classes ficam guardados na
cadeia C de tcc-uzy0 (ADR 0013).

Em vez de: o entorno de 2026-10-31, com o Lit e o Solid na primeira
rodada, o Web Component com Effection e o Cycle.js nas três interfaces,
20 implementações e cerca de 71 a 78 páginas; deixava a análise principal
leve e mostrava as vizinhas depois dela, mas a coluna granular e a linha
sequencial só existiam aqui, e sairiam primeiro no corte (falha o
terceiro). O Lit e o Solid sobem ao núcleo, a célula sequencial fica nele
com o Effect (ADR 0013), e o Effection sai.
Em vez de: o entorno da cadeia de 2026-10-25, com o Elm 0.19.3, o
Foldkit, o Angular 22 com *signals* e RxJS, o Cycle.js e o TanStack
Query, nas interfaces em que cada um difere, na primeira e na segunda
rodada, 12 implementações e 26 commits; lia o custo do Elm na mudança de
requisito que Kiss esboçou (p. 91), mas nenhuma parte de uma
implementação do núcleo num passo, o Elm pede outra linguagem e o
domínio reescrito, e o React com `useReducer` já ocupa no núcleo a
célula do MVU (falha o primeiro critério).
Em vez de: o Cycle.js em quatro fases, como uma migração em produção
(o RxJS ao `xstream`, os componentes à `main` com o `@cycle/react`, os
efeitos aos *drivers*, o `@cycle/react` ao `@cycle/dom`); levaria ao
entorno o controle do núcleo, mas com até cerca de 36 páginas e uma
ponte que teve 294 downloads de 2026-09-30 a 2026-10-29 (falha o
terceiro).
Em vez de: o Web Component com *signals* no entorno, na primeira rodada
(decisão da manhã de 2026-10-31); isolaria a propagação granular com a
montagem do Web Component, mas é uma construção de controle rara nos
programas reais (11 arquivos com o `solid-js` na busca de código do
GitHub, em TypeScript, em 2026-10-17), e somaria de 20 a 29 páginas
(falha o terceiro).

Custo: cerca de 9 páginas (estimativa do agente, na tabela do entorno de
`docs/processo/estimativa-de-paginas.md`), fora do Resumo da nota; duas
implementações novas, depois da análise principal e antes do fechamento em 2026-11-20; o
Cycle.js está parado desde 2022 e não tem artigo revisado por pares; a
diferença no passo ao Cycle.js não se atribui a uma variável só; e ele só
se compara com a implementação de que parte.

Fontes: Kiss (2014, p. 23, 48, 56 e 91), em
`docs/paradigma-modelo-e-notacao.md`, argumento (d); versões e
downloads na API e no registro do npm (2026-09-30 a 2026-10-29); a
documentação do Cycle.js, lida em 2026-10-31;
`tmp/pesquisas/2026-10-17-par-imperativo-granular-na-web.md`
(fora do git), com a busca de código; tarefas tcc-uji5, tcc-dpci e
tcc-uzy0.
