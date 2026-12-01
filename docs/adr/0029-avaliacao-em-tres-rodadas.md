# 0029. A avaliação em três rodadas

10/11/2026, revisto em 24/11/2026. A análise que lê cada implementação
num tamanho só não diz se a diferença entre os modelos de programação
se mantém quando o código cresce ou muda de forma. Interfaces pequenas
isolam uma escolha de projeto (Green e Blackwell 1998, p. 62), mas a
viscosidade aumenta com o programa (p. 14), e Kiss (2014) avaliou num
tamanho só, deixando como trabalho futuro estender as implementações
com requisitos novos (p. 103-104).

Critérios:

- cada rodada parte do código da anterior, e cada passo do núcleo muda
  no máximo um modo de um eixo, com o que muda além disso declarado e, onde
  houver outra tecnologia na mesma célula, um passo de controle que
  separe o que a tecnologia muda do que o modelo de programação muda;
- a primeira rodada mede a propagação, e não as bibliotecas;
- o código cresce à vista, com a mesma mudança, fixada antes da
  análise, em cada tecnologia;
- a terceira rodada leva o código da segunda pelo eixo da orquestração,
  sem mudar o comportamento, até a fileira sequencial e até o declarativo
  nos dois eixos;
- com o prazo apertado, as subperguntas continuam com resposta, e o que
  sai se decide antes de ver o código.

A avaliação se faz em três rodadas, cada uma mais estreita que a
anterior, em etapas sucessivas como as de Kiss (p. 3), cuja última
cobre só uma seleção dos casos, com as 14 DCs em cada uma (ADR 0017).
Cada rodada acrescenta um contraste: a primeira, o da propagação, com
que começa a responder à QP1; a segunda, o do código que cresce; a
terceira, o da orquestração e, num passo, o da propagação dos derivados
(decisão do autor em 24/11/2026).

A primeira constrói as cinco interfaces (ADR 0002) em quatro tecnologias
do núcleo, o Web Component, o Lit, o React e o Solid (ADR 0013), 20
implementações, com a orquestração por atribuição nas quatro e a
propagação manual, por re-renderização e granular. Cada implementação usa só o que a tecnologia traz,
sem bibliotecas além das que fazem parte dela (`GLOSSARY.md`,
Tecnologia). Todas seguem duas regras comuns: as mensagens de status se
anunciam sem receber o foco (WCAG 2.2, critério 4.1.3), e vale a
limpeza ao sair da tela (Shahoor et al. 2023; Vilk e Berger 2018, p.
15). O teste de conformidade confere as duas, a segunda pela página
comum (ADR 0043), menos no Contador e na Planilha, que nada abrem e a
cumprem sem verificação. No Placar ao Vivo, a fonte simulada envia os
lotes por SSE em todas as rodadas, e o navegador refaz sozinho a
conexão que cai.

A segunda muda o comportamento: cada interface recebe, um por versão,
funcionalidades e requisitos de combinação de fluxos de eventos que a
aplicação real que ela reproduz costuma pedir (`docs/metodo-da-avaliacao.md`,
seção "Requisitos típicos de interface para a segunda rodada"), na
ordem da lista abaixo, fixada antes da análise. As 12 mudanças se fazem
primeiro no Web Component e no React, depois no Solid e por último no
Lit, que sai antes do Solid no corte. Latências, tentativas, prazos e intervalos
ficam fixos no domínio. A última mudança do Login e do Placar ao Vivo,
a mudança comparada, se faz também sobre o código da primeira rodada,
e a viscosidade das duas rodadas seguintes se mede nela (ADR 0050).
São 12 mudanças, 56 versões:

- Contador: a lista de contadores, com a remoção e o total derivado;
- Contador: a reordenação dos contadores, arrastando (Maier, Rompf e
  Odersky 2010, p. 1-2) e pelos botões "subir" e "descer" (WCAG 2.2,
  critério 2.5.7), com o foco no contador movido (APG, *listbox*
  reordenável);
- Reserva de Passagem: a volta empurrada ao dia seguinte à ida;
- Reserva de Passagem: a duração da viagem em dias, nos dois sentidos
  com a volta, na forma do *Temperature Converter* (Kiss, p. 21);
- Login: o "lembrar meu nome";
- Login: a quarentena depois de três falhas (Berry e Serrano 2020);
- Placar ao Vivo: a reconexão depois de queda;
- Placar ao Vivo: o bolão, com os pontos e o total derivados;
- Placar ao Vivo: a frequência de 1, 5 ou 10 s, numa requisição à parte;
- Placar ao Vivo: o filtro dos jogos de um time, pedido ao servidor 300
  ms depois da última tecla, com o pedido anterior cancelado (Fritz et
  al. 2016, p. 62, com 400 ms);
- Planilha: a referência circular, sem avaliar o ciclo (Kiss, p. 54);
- Planilha: salvar cada célula editada num servidor simulado, na ordem
  das edições (Day-Richter 2010, no blog do Google Drive), com
  "Salvando…", "Salvo" e a falha.

A segunda rodada fecha com a releitura da listagem final de cada
implementação, 20 leituras: a posição nas 13 DCs além da viscosidade
sai do mesmo objeto da primeira rodada, o programa, e o texto cita o
trecho que sustenta cada posição pelo caminho e pela linha da listagem,
que fica no repositório e não vai inteira ao PDF (decisão do autor em
09/11/2026, que repesa a de 07/11/2026).

A terceira muda só a forma: refatora o código da segunda rodada do
Login e do Placar ao Vivo, as interfaces em que a combinação de fluxos
de eventos pesa, com o teste e as cenas da segunda como rede, um modo
por passo, em seis passos por interface:

- Web Component → Web Component com Effect: a orquestração, de atribuição
  a sequencial, com a espera escrita como `yield*`;
- React → React com `useReducer`: a orquestração, de atribuição a
  mensagem, pela receita de três passos da documentação do React
  ("Extracting State Logic into a Reducer");
- React com `useReducer` → React com RxJS: a orquestração, de mensagem a
  acumulação, com o mesmo *reducer* no `scan` e os derivados no corpo
  do componente;
- Solid → Solid com mensagem: a orquestração, de atribuição a mensagem,
  com o estado num *store* sem `reconcile`, que o *reducer* alimenta e
  que notifica só a chave que mudou, como os *signals* do Solid de origem
  (decisão do autor em 10/11/2026);
- Solid com mensagem → Solid com RxJS: a orquestração, de mensagem a
  acumulação, com o mesmo *reducer* no `scan`;
- React com RxJS → React com derivados no RxJS: a propagação dos
  derivados, do corpo do componente aos combinadores.

São 12 refatorações e, por interface, oito leituras. Cada passo
refatora o código na versão anterior à mudança comparada, a última da
segunda rodada, e a coluna nova faz a mudança comparada na notação
dela e chega ao comportamento da origem, para a viscosidade (ADR
0050). Além dos seis passos, duas leituras atravessam a propagação sem
código novo, com as listagens lado a lado (`docs/duas-comparacoes.md`):
o React com `useReducer` contra o Solid com mensagem, e o React com
RxJS contra o Solid com RxJS. Com o React contra o Solid, que vem da
segunda rodada, elas fecham o quadrado do React e do Solid nas três
orquestrações, o teste de interação entre os eixos.

O React se liga ao RxJS pelo `useSyncExternalStore`, que vem no React e
deixa a ponte escrita no código, e não pelo `@react-rxjs/core`, uma
biblioteca a mais que a esconde no `bind`; o Solid, pelo `from` que vem
no `solid-js`. Dois protótipos do Login testaram em 10/11/2026 as
pontes do React e do Web Component: a do React, com o estado num
`BehaviorSubject` alimentado pelo `scan`, e a do Web Component com
Effect, pelo `Stream.fromEventListener`, com a limpeza ao sair da tela
(tcc-uhhg e tcc-rlxs). A biblioteca é o
RxJS, e não o xstream, que o Cycle.js usa: o RxJS teve
465.671.414 downloads de 12/09/2026 a 11/10/2026, contra 1.080.953, e o
xstream não tem versão nova desde a 11.14.0, de 2020; o xstream vai
aos trabalhos futuros, junto do Cycle.js (ADR 0042). A biblioteca do ecossistema,
o Effect no React e no Solid (ADR 0013), a máquina de estados tipada (o XState), a API nova da plataforma (o
`Observable` do WICG) e os padrões de projeto (o *Command* no desfazer
do Desenhador de Círculos, que saiu do conjunto em 09/11/2026) vão aos
trabalhos futuros da conclusão, com o peso
do *toolkit* que Kiss achou (p. 56); a medida das bibliotecas fica em
`docs/plataformas/medida-das-bibliotecas.md`.

Só o prazo corta; o resultado da leitura não tira nada, e o texto declara
até onde cada leitura foi. Se o prazo apertar, sai nesta ordem, fixada
antes da análise (decisões do autor em 24/10/2026, 25/10/2026,
31/10/2026, 06/11/2026, 07/11/2026, 08/11/2026 e 10/11/2026); nos
itens 1 a 4, o que sai primeiro se faz por último, e o bolão e o
"lembrar meu nome" ficam fora dessa regra. O Cycle.js, o entorno, que
abria a lista, saiu em 10/11/2026 (ADR 0042):

1. o Lit na segunda rodada, até onde o prazo deixar, na ordem da lista, e
   com ele a mudança comparada feita sobre o código da primeira (ADR 0050):
   ele fica na primeira;
2. o Solid na segunda rodada, e com ele a mudança comparada feita sobre o
   código da primeira: ele fica na primeira e na terceira, que volta a ter
   o passo do React ao Solid;
3. o Web Component com Effect, e a fileira sequencial fica sem código;
4. o Solid na primeira rodada: ele fica só na terceira, como refatoração
   do React;
5. o bolão;
6. o "lembrar meu nome".

O bolão e o "lembrar meu nome" saem inteiros, em todas as tecnologias, e o
que sai vai aos trabalhos futuros da conclusão. Não saem o Web Component, o Lit e o React na primeira rodada,
o Web Component e o React na segunda, com a mudança comparada feita sobre o
código da primeira (decisão do autor em 08/11/2026), o Login e o Placar
ao Vivo na terceira (decisão do autor em 10/11/2026, que tirou o Login
da ordem de corte), o Solid com mensagem e a leitura dele contra o
React com `useReducer` (decisão do autor em 07/11/2026) nem o tipo de
exigência que só uma mudança traz: a lista de contadores (a remoção com
a identidade dos que ficam), a reordenação dos contadores (O7 e O8) e a
duração da viagem (os dois sentidos).

Em vez de: o desenho de 31/10/2026, com o Web Component e o React na
primeira e na segunda rodada, 14 implementações e 26 commits, e cinco
passos na terceira, com o Web Component com RxJS, 15 refatorações; custava
bem menos, mas o único passo da propagação nas duas primeiras rodadas
mudava também a montagem e o modelo de componente, com o controle fora do
núcleo, no Lit do entorno (falha o primeiro).
Em vez de: "cada rodada lê um eixo" (31/10/2026 a 24/11/2026); dizia
cada rodada numa palavra, mas o crescimento não é eixo do modelo de
programação, e a frase deixava de fora a propagação que a terceira
rodada lê num passo e nas duas leituras sem código novo (omite o
declarativo nos dois eixos do quarto critério).
Em vez de: o corte também pelo resultado da leitura, com um critério
escrito antes dela, em que o Lit pararia se as mudanças dele e as do React
tocassem os mesmos trechos; pouparia a leitura que nada acrescenta, mas a
parada dependeria do que se leu, e o critério pediria defesa própria
(falha o quinto).
Em vez de: a leitura do React com `useReducer` contra o Solid com
mensagem e o Solid com mensagem logo depois do Cycle.js no corte
(decisão de 06/11/2026); o primeiro passo de código a sair seria o do
Solid com mensagem, cujo *reducer* não tem primitiva no `solid-js`
(ADR 0013), mas o quadrado perderia o lado da orquestração por mensagem, e a
QP1.2 ficaria sem ele (falha o quinto).
Em vez de: a terceira rodada na biblioteca que o ecossistema de cada
tecnologia mais usa, na Reserva de Passagem e no Placar ao Vivo, em 2
pares e 10 refatorações (decisão de 29/10/2026, com a medida do ADR
0031, que saiu); media o custo de adotar a solução pronta no lugar da
própria abstração, mas o TanStack Form e o `react-use-websocket` mudam
também o lugar do estado e a ligação com a tela, e a rodada responderia
pela biblioteca, e não por um eixo do modelo de programação (falha o
quarto critério).
Em vez de: a biblioteca do ecossistema na primeira rodada, como outra
refatoração (proposta do autor em 31/10/2026); mais perto da produção,
mas mede a biblioteca no código em que ela menos aparece, sem a
reconexão nem a lista de contadores, e parte a segunda rodada em duas,
sobre o código à mão e sobre o da biblioteca (falha o segundo).
Em vez de: o Redux no lugar do `useReducer`, com os derivados no
`createSelector`; é a forma mais usada da orquestração por mensagem,
mas o passo mudaria o lugar do estado, no *store*, e a escrita dos
derivados ao mesmo tempo (falha o primeiro).
Em vez de: o Solid com mensagem com o estado inteiro num *signal* (até
10/11/2026); um *signal* só, sem API do *store*, mas todo leitor passa a
depender do objeto todo: no protótipo da tcc-9pzo, o efeito da conexão do Placar
rodou a cada tique e fechou a conexão antes do lote, e o relógio do
Login reiniciou a cada tecla; com um `createMemo` por dependência, o
comportamento volta, mas o memo é código de propagação (falha o
primeiro).
Em vez de: o *store* com `reconcile`, como no tutorial "Immutable
Stores" do Solid; compara o estado em toda a profundidade e notifica
menos, mas a propagação fica mais fina que a do Solid de origem (no
lote do Placar, 5 expressões contra 18), e o passo mexeria nos dois
eixos (falha o primeiro).
Em vez de: a terceira rodada nas cinco interfaces; não teria interface a
escolher, mas a orquestração da Reserva quase não tem o que mudar, e a
do Contador e a da Planilha é uma mudança da segunda rodada cada, pouco
para seis passos (falha o quarto).
Em vez de: uma rodada só, com as interfaces no tamanho da primeira, como
Kiss num tamanho dado; mais barata, mas não mostra a diferença quando o
código cresce, onde a viscosidade "will be most apparent" (Green e
Petre 1996, p. 161) (falha o terceiro).
Em vez de: a terceira rodada que também muda o comportamento quando a
forma nova o traz (rejeitada em 17/10/2026); mais perto do uso real,
mas misturaria crescimento e forma (falha o primeiro).
Em vez de: cortar a terceira rodada primeiro, ou não fixar a ordem;
protegeria a segunda, ou daria flexibilidade, mas a QP1.2 poderia ficar
sem resposta, e o corte deixado para o fim é o risco de Kiss: "The time
unfortunately ran out" (p. 96) (falha o quinto).
Em vez de: o Login na terceira rodada como último item do corte (ordem
de 08/11/2026); daria ao prazo mais um item a cortar, mas a QP1.2
poderia sair de uma interface só (falha o quinto).
Em vez de: a posição da segunda rodada nas 13 DCs só onde a saída do
`git diff` de uma mudança mostra o sinal escrito da DC, com a marca
"sem sinal na rodada" nas outras (guardada em 07/11/2026); não pede
leitura nova, mas a posição da segunda rodada sairia de outro objeto
que a da primeira, e o movimento entre as duas não se separaria da
troca de objeto (falha o primeiro).

Custo: o prazo, com as rodadas antes do fechamento em 20/11/2026; 20
implementações, 56 versões na segunda rodada, com 20 releituras da
listagem final, 12 refatorações e as 12 versões da viscosidade na
terceira, no núcleo, sem código ainda no RxJS nem no Effect; as
mudanças que entraram em 09/11/2026 (a reordenação, a duração, o
filtro e o salvamento) ainda sem especificação; o passo do Web Component ao Lit muda também parte
da montagem, e o do Lit ao React, a montagem e o modelo de componente
(ADR 0013); o React com RxJS escreve os derivados no corpo do
componente, uma forma que nenhuma documentação mostra, para que o passo
seguinte mude só os derivados; as pontes pelo `useSyncExternalStore` e
pelo `Stream.fromEventListener`, testadas no Login em 10/11/2026,
passam nas 23 verificações do teste de conformidade, mas o teste não vê
a inscrição do RxJS esquecida, que só a contagem do protótipo acusou,
porque o `contarAbertos()` do domínio conta só as requisições e os
relógios, e o Effect pede o agendador por microtarefa
(`Scheduler.MixedScheduler("sync")`), por causa do relógio falso do
teste, e o tipo do evento escrito à mão, que o `tsc` não confere; a
ponte pelo `from` do `solid-js` está por testar; o corte só pelo prazo pode ler até o fim o Lit que já não
acrescentava; os requisitos escolhidos antes da análise, mas com parte
das implementações prontas; a QP1.2 concluída de duas interfaces, sem as
de gerenciamento de estado; o custo de manter a dependência ao longo
do tempo e o tempo de aprender a biblioteca, que a análise pela notação
não mede; a acessibilidade conferida pelos atributos e pelo foco, sem
leitor de tela.

Fontes: `docs/metodo-da-avaliacao.md`, seções "Rodadas e crescimento do
código" e "Requisitos típicos de interface para a segunda rodada"; WCAG
2.2 e o WAI-ARIA APG (lidos em 12/10/2026); Berry e Serrano (2020, p.
539); o HTML Standard, seção 9.2 (24/10/2026); a documentação do React,
"Extracting State Logic into a Reducer" e `useSyncExternalStore`;
downloads do RxJS e do xstream na API do npm (12/09/2026 a 11/10/2026);
`texto/fontes/kiss2014.org`; para as mudanças de 09/11/2026, Maier,
Rompf e Odersky (2010, p. 1-2), em `acervo/`, Fritz et al. (2016, p.
62), em `acervo/candidatas/2026-11-04-cancelamento-busca/`, e, em
`acervo/paginas-web/`, a WCAG 2.2, critério 2.5.7
(`w3c2026-dragging-movements.html`), o APG
(`w3c2025-listbox-rearrangeable.html`), a Decolar
(`decolar2026-passagens-aereas.txt`), Day-Richter (2010,
`dayrichter2010-new-google-docs.feed.xml`) e o TanStack DB
(`tanstack2026-queue-strategy.md`); a releitura da listagem final,
`tmp/revisao/2026-11-05-elos-da-cadeia/elo-4.md`, decisão 2 (fora do
git); tarefas tcc-vgrx, tcc-l7qe, tcc-jjzc, tcc-o5er, tcc-wx05,
tcc-uji5, tcc-uzy0, tcc-kbtu, tcc-uhhg, tcc-rlxs, tcc-9pzo e
tcc-t0k5.
