# 0013. O núcleo muda no máximo um eixo por passo

07/11/2026, revisto em 20/11/2026, em 21/11/2026, em 05/12/2026 e em
06/12/2026. A
análise busca a causa de cada diferença entre duas implementações, o
modelo de programação ou a tecnologia, e a perde quando as duas diferem
em várias coisas de uma vez. O desenho de 31/10/2026 tinha, na primeira e na
segunda rodada, um passo só na propagação, do Web Component ao React,
que mudava junto a montagem da tela e o modelo de componente, sem
controle no núcleo, e deixava o Lit, a coluna granular e a linha
sequencial no entorno, que sai primeiro no corte.

Critérios:

- cada passo muda no máximo um modo de um eixo; o que muda além disso se
  declara, e um passo de controle, onde houver outra tecnologia na
  mesma célula, separa o que a tecnologia muda do que o modelo de
  programação muda;
- o conjunto lido atravessa o espectro nos dois eixos, do imperativo nos
  dois ao declarativo nos dois, sem depender do que sai primeiro no corte;
- as mesmas tecnologias nas quatro interfaces, com a orquestração por
  atribuição (ADR 0017);
- tecnologias estáveis, no uso que a documentação recomenda.

O núcleo ocupa oito células do modelo de programação (ADR 0021; decisões
do autor em 06/11/2026), com duas tecnologias numa delas, e a fileira
sequencial fica sem código desde 05/12/2026 (ADR 0029):

| | manual | re-renderização | granular | combinadores |
|---|---|---|---|---|
| atribuição | Web Component | Lit, React | Solid | |
| mensagem | | React com `useReducer` | Solid com mensagem | |
| acumulação | | React com RxJS | Solid com RxJS | React com derivados no RxJS |

Com a orquestração por atribuição, quatro tecnologias implementam as
quatro interfaces (ADR 0002), com a orquestração por atribuição, em três passos
na propagação e na montagem:

- Web Component → Lit (3.3.3): a propagação, de manual a re-renderização,
  e parte da montagem da tela; o componente fica numa classe, e, na
  Planilha, o que o Web Component altera no lugar se troca por uma cópia,
  como no Desenhador de Círculos até 09/11/2026 (ADR 0040), que é parte
  da propagação por re-renderização (ADR 0021);
- Lit → React: nenhum eixo, a mesma célula, com a montagem do *template*
  ao JSX e o modelo de componente da classe à função; a estrutura do
  estado e o que some da tela, que também diferiam, o contrato de
  responsabilidades iguala antes da leitura (ADR 0048). É o controle: o
  que difere aqui não se atribui ao modelo de programação;
- React → Solid: a propagação, de re-renderização a granular, com o JSX
  num dialeto um pouco diferente.

Na Reserva de Passagem e no Placar ao Vivo, os passos do ADR 0029
constroem, do código por atribuição, as colunas novas das outras cinco
células, lidas como código pronto, com as outras implementações. O React e o Solid nas três
orquestrações, por atribuição, por mensagem (o React com `useReducer`
e o Solid com mensagem) e por acumulação (os dois com RxJS), formam o
quadrado, em que se lê se a diferença num eixo depende do modo no
outro. As escadas do React e do Solid descem a orquestração com os
mesmos lances, de atribuição a mensagem e a acumulação, e a linha da
acumulação chega aos combinadores. O Web
Component com Effect ficava na ponta da fileira sequencial, a um passo
do Web Component, só na orquestração, até sair, em 05/12/2026, o
primeiro item da ordem de corte do ADR 0029; nenhuma fonte lida diz que
o sequencial é mais imperativo que a atribuição, e a ordem dentro da
faixa é deste trabalho. A forma de cada implementação vai ao
`interfaces-graficas/AGENTS.md`, e usar só o que a tecnologia traz é
regra do ADR 0029.

Na tabela-síntese, cada modelo tem uma coluna, e a de atribuição ×
re-renderização se divide em duas subcolunas, Lit e React, para ficar à
vista que são o mesmo modelo e onde discordam; a discordância se explica
no texto pelo sinal escrito (ADR 0021).

O Web Component fica como o extremo controlado, a plataforma sem
biblioteca, e não como o representante do mercado: o jQuery, na mesma
célula, teve 62.033.370 downloads de 30/09/2026 a 29/10/2026, mas não
tem modelo de componente, e o passo dele ao Lit mudaria a propagação e o
modelo de componente juntos; o texto o cita no delineamento. O passo do
Web Component ao Lit muda também parte da montagem, o que o texto
declara, e o ADR 0021 diz como a análise separa as mudanças desse
passo. Nenhum passo de controle a mais entra no núcleo: o jsx-dom e o
React com classes ficam guardados na cadeia C de tcc-uzy0 (decisão do
autor em 07/11/2026). O Cycle.js e o Angular vão aos trabalhos
futuros (ADR 0042 e tcc-dpci).

Em vez de: o desenho de 31/10/2026, com o quadrado nas colunas manual e
re-renderização (o Web Component, o React e os dois com RxJS) e o Lit, o
Solid e o Web Component com Effection no entorno, 14 implementações na
primeira rodada e cerca de 163 páginas de análise; custava bem menos, mas
o único passo da propagação nas duas primeiras rodadas mudava três coisas,
com o controle fora do núcleo, no Lit do entorno (falha o primeiro
critério), e a coluna granular e a linha sequencial saíam primeiro no
corte (falha o segundo).
Em vez de: a cadeia Web Component com Effect → Lit com Effect → Lit →
React (cadeia B, guardada em tcc-uzy0); tem um Web Component só e preenche
a célula sequencial × re-renderização, mas deixa vazia a atribuição ×
manual, e o Lit com Effect é uma forma rara (decisão do autor).
Em vez de: a cadeia Web Component com jsx-dom e Effect → Web Component
com jsx-dom → React com classes → React (cadeia C, guardada em tcc-uzy0);
é a única em que cada passo muda uma coisa só, sem a montagem, mas o
jsx-dom teve 81.111 downloads de 30/09/2026 a 29/10/2026, e a
documentação do React lista o `Component` em "Legacy React APIs" e não
o recomenda em código novo (falha o último).
Em vez de: o React com classes como passo de controle a mais, entre o
Lit e o React (proposta do autor em 06/11/2026); separaria a montagem
do *template* ao JSX da passagem da classe à função, mas a documentação
não o recomenda em código novo, o passo do Lit a ele muda também a
atribuição ao campo pelo `setState`, e custaria de cerca de 7 a 49
páginas, conforme as interfaces e as rodadas, estimativa do agente
(falha o último).
Em vez de: o jsx-dom como candidato, se a análise não conseguir separar
a montagem (desenho de 06/11/2026); guardava uma saída, mas o gatilho
não tinha critério e se decidiria depois de ver o resultado, e, na
cadeia A, um Web Component com jsx-dom voltaria do JSX ao *template* no
passo ao Lit, sem isolar nada (falha o primeiro).
Em vez de: o núcleo em nove células, com o Web Component com Effect na
sequencial × manual (até 05/12/2026); a análise leria também a
orquestração sequencial, a um passo do Web Component, mas a coluna era
o primeiro item da ordem de corte, e o prazo a tirou (falha o terceiro
critério do ADR 0029; decisão do autor de 05/12/2026).
Em vez de: o Web Component com Effection (4.2.0) na célula sequencial, a
recomendação do agente em 06/11/2026; é uma biblioteca de concorrência
estruturada e efeitos, com a espera escrita como `yield*`, mas teve
74.910 downloads de 30/09/2026 a 29/10/2026, contra 225.217.937 do
`effect` (decisão do autor).
Em vez de: o React com Effect na célula sequencial, no lugar do Web
Component com Effect ou como sétimo passo, a partir do React ou do
Solid (proposta de 08/11/2026); a coluna da re-renderização teria os
quatro modos da orquestração, mas a documentação do `effect` 4.1.2 não
mostra a ponte entre o laço que espera o evento e a tela, e o estado
sairia do componente para um `SubscriptionRef`; os átomos oficiais
(`@effect/atom-react` e `@effect/atom-solid` 4.1.2, todos `unstable`)
deixam o React e o Solid nas células que eles já ocupam, ou nas do
RxJS, e mudariam a biblioteca, e não o modo; a troca tiraria o Web
Component da terceira rodada (a segunda desde 02/12/2026), e o passo
a mais custaria cerca de 11 páginas, as da linha "3. o Web Component com Effect" da conta de
10/11/2026 em `docs/processo/estimativa-de-paginas.md`, estimativa do
agente (falha
o último critério; decisões do autor). O Effect no React e no Solid
vai aos trabalhos futuros da conclusão, como estudo das bibliotecas
(tcc-iitg).
Em vez de: o redux-saga na linha sequencial; é o representante popular
(6.344.445 downloads de 30/09/2026 a 29/10/2026), mas o passo traz o
*store* do Redux junto, e a saga põe em sequência os efeitos, com o estado
ainda alterado por mensagem (falha o primeiro).
Em vez de: a cadeia de pares de 25/10/2026, Web Component → Web Component
com *signals* → Solid → React, com o Lit num ramo a partir do Web
Component; cada passo mudava pouco, mas a cadeia só andava na propagação
e na montagem, e a orquestração não tinha passo (falha o segundo).
Em vez de: o esboço C de 30/10/2026, uma escada pela diagonal do espectro
(Web Component → React → Solid; React → React com `useReducer` → React
com Redux; React com RxJS → Cycle.js); atravessava os dois eixos, mas o
passo ao Redux mudava o lugar do estado e a escrita dos derivados, e o
passo ao Cycle.js, a tela, o modelo de componente e os efeitos (falha o
primeiro).
Em vez de: o jQuery no lugar do Web Component, mais perto do que se
escreve na produção; ele não tem modelo de componente, e nenhum passo de
controle separaria essa mudança da propagação (falha o primeiro).
Em vez de: a causa de toda diferença do passo ao Lit tirada do
contraste com o passo do Lit ao React (desenho de 07/11/2026), recusada
no ADR 0021; era uma regra só para o passo inteiro, mas dava ao passo
de controle uma separação que ele não faz entre as mudanças de um
mesmo passo (falha o primeiro).

Custo: no resumo de 18/11/2026, com as cinco interfaces e as rodadas de
10/11/2026, a análise fica em cerca de 240 páginas, contra cerca de 163
no desenho de 31/10/2026, e o PDF sem anexo, em cerca de 323
(estimativa do agente, sem fonte, em
`docs/processo/estimativa-de-paginas.md`), com o fechamento em
20/11/2026; o tamanho de cada interface, critério do
desenho anterior, deixa de limitar o conjunto, e o limite passa à ordem do
corte do ADR 0029; o passo do Web Component ao Lit muda também parte da
montagem; dois Web Components no núcleo, até 05/12/2026; a conclusão
sobre cada célula vem de uma tecnologia, salvo a de atribuição ×
re-renderização; a orquestração sequencial fica sem leitura desde
05/12/2026 (ADR 0029); o `solid-js` 1.9.15 não tem primitiva como o
`useReducer`, e o Solid com mensagem guarda o estado
num *store* sem `reconcile`, `setEstado(reducer(unwrap(estado), acao))`,
cuja fusão rasa mantém o valor velho da chave que o *reducer* omite, e
por isso o *reducer* devolve sempre todas as chaves (protótipo da
tcc-9pzo e decisão do autor de 10/11/2026);
o passo do imperativo ao granular com a mesma montagem fica sem leitura;
o Web Component sem biblioteca não representa o que se usa na prática,
e a ressalva vai ao delineamento; a atribuição pelos passos supõe que
eles se somam, o que o quadrado testa só nas duas interfaces das
colunas novas.

Fontes: downloads na API do npm (30/09/2026 a 29/10/2026, relidos em
21/11/2026); a documentação
do Effection e do redux-saga, lida em 31/10/2026; a documentação e o
`dist/` do `effect` 4.1.2, lidos em 06/11/2026, e a documentação do
React, "Legacy React APIs", lida em 06/11/2026 e relida em 21/11/2026; a referência da API do Effect v4 e o código do
`effect`, do `@effect/atom-react` e do `@effect/atom-solid` 4.1.2,
lidos em 08/11/2026; os tipos do `solid-js` 1.9.15;
`tmp/pesquisas/2026-10-29-celulas-dos-eixos/levantamento.md` (fora do
git), com o esboço C e a grade; tarefas tcc-uji5, tcc-dpci, tcc-uzy0,
tcc-rlxs, tcc-9pzo, tcc-brbp e tcc-t0k5.
