# 0029. A avaliação em duas rodadas

10/11/2026, revisto em 24/11/2026, em 02/12/2026 e em 05/12/2026. A
análise que lê cada implementação numa forma só não diz se a diferença
entre os modelos de programação se mantém quando o código muda de
forma, e a que lê também o código que cresce não cabe no prazo: com as três
rodadas de 10/11/2026, a conta de 02/12/2026 deu ≈ 440 páginas no PDF
sem anexo (`docs/processo/estimativa-de-paginas.md`). Interfaces
pequenas isolam uma escolha de projeto (Green e Blackwell 1998, p. 62),
mas a viscosidade aumenta com o programa (p. 14), e Kiss (2014) avaliou
num tamanho só, deixando como trabalho futuro estender as
implementações com requisitos novos (p. 103-104).

Critérios:

- cada rodada parte do código da anterior, e cada passo do núcleo muda
  no máximo um modo de um eixo, com o que muda além disso declarado e, onde
  houver outra tecnologia na mesma célula, um passo de controle que
  separe o que a tecnologia muda do que o modelo de programação muda;
- a primeira rodada mede a propagação, e não as bibliotecas;
- a análise cabe no prazo, e o que sai dela é o contraste que menos
  responde à QP1;
- a segunda rodada leva o código da primeira pelo eixo da orquestração,
  sem mudar o comportamento, até o declarativo nos dois eixos (até
  05/12/2026, também até a fileira sequencial), e leva aos modos
  declarativos o maior número de tipos de exigência de coordenação
  (desde 05/12/2026);
- com o prazo apertado, as subperguntas continuam com resposta, e o que
  sai se decide antes de ver o código.

A avaliação se faz em duas rodadas, a segunda mais estreita que a
primeira, em etapas sucessivas como as de Kiss (p. 3), cuja última
cobre só uma seleção dos casos, com as 14 DCs em cada uma (ADR 0017).
Cada rodada acrescenta um contraste: a primeira, o da propagação, com
que começa a responder à QP1; a segunda, o da orquestração e, num
passo, o da propagação dos derivados (decisões do autor em 24/11/2026
e 02/12/2026). A rodada do código que cresce, que ficava entre as duas,
saiu em 02/12/2026: nos ADRs, nas notas e nas tarefas que descrevem o
desenho de 10/11/2026 a 02/12/2026, a "segunda rodada" é a dela, e a
"terceira", a segunda de agora.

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
lotes por SSE nas duas rodadas, e o navegador refaz sozinho a
conexão que cai.

A segunda muda só a forma: refatora o código da primeira rodada da
Reserva de Passagem e do Placar ao Vivo, com o teste e as cenas da
primeira como rede, um modo por passo, em cinco passos por interface.
As duas levam aos modos declarativos da orquestração os tipos de
exigência que o Login com Quarentena e o Placar levavam e mais o E2, o
derivado de várias partes (o Reservar, que lê as duas datas, e a volta
não antes da ida), e a forma O1 ignorar, do envio da Reserva
(`docs/exigencias-de-coordenacao.md`, seção "Mapa por interface";
decisão do autor de 05/12/2026, que pôs a Reserva no lugar do Login).
Os passos:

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

São 10 refatorações e, por interface, sete leituras. A mudança
comparada, a volta empurrada para o dia seguinte à ida, quando a ida
passa dela, na Reserva de Passagem, e o filtro dos jogos de um time no Placar ao Vivo, pedido ao
servidor 300 ms depois da última tecla, com o pedido anterior cancelado
(Fritz et al. 2016, p. 62, com 400 ms), se faz sobre o código da
primeira rodada no React e no Solid, e cada coluna
nova a faz na notação dela, para a viscosidade (ADR 0050). Além dos
cinco passos, duas leituras atravessam a propagação sem código novo, com
as listagens lado a lado (`docs/duas-comparacoes.md`): o React com
`useReducer` contra o Solid com mensagem, e o React com RxJS contra o
Solid com RxJS. Com o React contra o Solid, que vem da primeira rodada,
elas fecham o quadrado do React e do Solid nas três orquestrações, o
teste de interação entre os eixos.

O React se liga ao RxJS pelo `useSyncExternalStore`, que vem no React e
deixa a ponte escrita no código, e não pelo `@react-rxjs/core`, uma
biblioteca a mais que a esconde no `bind`; o Solid, pelo `from` que vem
no `solid-js`. Dois protótipos do Login testaram em 10/11/2026 as
pontes do React e do Web Component: a do React, com o estado num
`BehaviorSubject` alimentado pelo `scan`, e a do Web Component com
Effect, pelo `Stream.fromEventListener`, com a limpeza ao sair da tela
(tcc-uhhg e tcc-rlxs); a do Web Component saiu com a coluna dele, em
05/12/2026 (abaixo). A biblioteca é o
RxJS, e não o xstream, que o Cycle.js usa: o RxJS teve
465.671.414 downloads de 12/09/2026 a 11/10/2026, contra 1.080.953, e o
xstream não tem versão nova desde a 11.14.0, de 2020; o xstream vai
aos trabalhos futuros, junto do Cycle.js (ADR 0042). A biblioteca do ecossistema,
o Effect (ADR 0013; a coluna dele saiu em 05/12/2026), a máquina de estados tipada (o XState), a API nova da plataforma (o
`Observable` do WICG) e os padrões de projeto (o *Command* no desfazer
do Desenhador de Círculos, que saiu do conjunto em 09/11/2026) vão aos
trabalhos futuros da conclusão, com o peso
do *toolkit* que Kiss achou (p. 56); a medida das bibliotecas fica em
`docs/plataformas/medida-das-bibliotecas.md`. O código que cresce vai
também aos trabalhos futuros: as versões da rodada dele saem do ramo
principal e ficam na tag v0.13, menos as quatro da mudança comparada
sobre a primeira rodada no React e no Solid.

Só o prazo corta; o resultado da leitura não tira nada, e o texto declara
até onde cada leitura foi. Se o prazo apertar, sai nesta ordem, fixada
antes da análise (decisões do autor de 24/10/2026 a 10/11/2026, com os
itens da rodada que saiu tirados em 02/12/2026), e o que sai primeiro se
faz por último:

1. o Web Component com Effect, e a fileira sequencial fica sem código;
   saiu em 05/12/2026, por decisão do autor, como o primeiro da ordem:
   tinha 172 linhas listadas por inteiro no Login e 162 no Placar ao
   Vivo, e 189 e 113 na saída do `git diff` contra o Web Component;
2. o Solid na primeira rodada, e com ele a mudança comparada feita
   sobre o código dele: ele fica só na segunda, como refatoração do
   React.

O que sai vai aos trabalhos futuros da conclusão. Não saem o Web
Component, o Lit e o React na primeira rodada, a mudança comparada
feita sobre o código da primeira no React, a Reserva de Passagem e
o Placar ao Vivo na segunda (a interface ao lado do Placar saiu da
ordem de corte por decisão do autor em 10/11/2026, quando era o
Login), o Solid com mensagem e a leitura dele
contra o React com `useReducer` (decisão do autor em 07/11/2026).

Em vez de: as três rodadas, com a do código que cresce entre as duas
(10/11/2026 a 02/12/2026), em que cada interface recebia, um por
versão, funcionalidades e requisitos de combinação de fluxos de eventos
iguais nas quatro tecnologias, 12 mudanças em 56 versões, e a mudança
comparada se fazia também sobre o código da primeira, nos dois
tamanhos; mostrava a diferença quando o código cresce, onde a
viscosidade "will be most apparent" (Green e Petre 1996, p. 161), e
trazia tipos de exigência que nenhuma interface da primeira rodada tem,
mas ocupava ≈ 168 das ≈ 440 páginas do PDF sem anexo, e o corte dela
poupa ≈ 154, na conta de 02/12/2026 (falha o terceiro).
Em vez de: tirar a rodada da refatoração, que pouparia ≈ 94 páginas na
mesma conta, ou as duas, ≈ 262; a primeira guarda as 56 versões prontas
e o código que cresce, e a segunda poupa mais, mas as quatro
tecnologias do núcleo orquestram por atribuição, e só a refatoração
varia a orquestração, o contraste que responde à combinação de fluxos
de eventos da QP1 (falha o quarto).
Em vez de: o desenho de 31/10/2026, na numeração de então, com o Web
Component e o React na primeira e na segunda rodada, 14 implementações e 26 commits, e cinco
passos na terceira, com o Web Component com RxJS, 15 refatorações; custava
bem menos, mas o único passo da propagação nas duas primeiras rodadas
mudava também a montagem e o modelo de componente, com o controle fora do
núcleo, no Lit do entorno (falha o primeiro).
Em vez de: "cada rodada lê um eixo" (31/10/2026 a 24/11/2026); dizia
cada rodada numa palavra, mas o crescimento não é eixo do modelo de
programação, e a frase deixava de fora a propagação que a rodada da
refatoração lê num passo e nas duas leituras sem código novo (omite o
declarativo nos dois eixos do quarto critério).
Em vez de: a leitura do React com `useReducer` contra o Solid com
mensagem e o Solid com mensagem logo depois do Cycle.js no corte
(decisão de 06/11/2026); o primeiro passo de código a sair seria o do
Solid com mensagem, cujo *reducer* não tem primitiva no `solid-js`
(ADR 0013), mas o quadrado perderia o lado da orquestração por mensagem, e a
subpergunta da refatoração ficaria sem ele (falha o quinto).
Em vez de: a rodada da refatoração na biblioteca que o ecossistema de
cada tecnologia mais usa, na Reserva de Passagem e no Placar ao Vivo,
em 2 pares e 10 refatorações (decisão de 29/10/2026, com a medida do
ADR 0031, que saiu); media o custo de adotar a solução pronta no lugar
da própria abstração, mas o TanStack Form e o `react-use-websocket`
mudam também o lugar do estado e a ligação com a tela, e a rodada
responderia pela biblioteca, e não por um eixo do modelo de programação
(falha o quarto critério).
Em vez de: a biblioteca do ecossistema na primeira rodada, como outra
refatoração (proposta do autor em 31/10/2026); mais perto da produção,
mas mede a biblioteca no lugar da propagação (falha o segundo).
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
Em vez de: o *store* com `reconcile`, uma das duas formas que a página
"Stores" do Solid 2 dá ao estado feito de objetos novos, ao lado da
projeção com chave; casa o estado novo com o anterior, mas o que ele
muda na propagação depende de como o estado chega a ele: no lote do
Placar, com o `solid-js` 2.0.4, o `reconcile` aplicado à raiz recalcula as
mesmas 18 expressões do Solid de origem, e, com uma cópia profunda do
estado antes dele, de 5 a 7 (03/12/2026; no 1.9.15, 5 contra 18, em
10/11/2026), e o passo não garantiria mexer num eixo só (falha o
primeiro).
Em vez de: o Login com Quarentena na segunda rodada, ao lado do Placar
ao Vivo (10/11/2026 a 05/12/2026), uma das duas interfaces em que a
combinação de fluxos de eventos pesa; o Login leva aos modos
declarativos as formas O2 prazo e O6 "a tentativa seguinte funciona",
e a quarentena, a mudança comparada dele, mexe no estado, nas ações, no
relógio e na marcação, e as sete saídas do `git diff` dela têm 798
linhas, só em `src/` e sem os cabeçalhos, contra 248 da volta
empurrada, com mais a mostrar à viscosidade; mas nenhum modo
declarativo da orquestração leria o E2 nem a forma O1 ignorar, e a
Reserva e o Placar, juntos, levam todos os tipos que o Login levava
(falha o quarto).
Em vez de: a rodada da refatoração nas cinco interfaces; não teria
interface a escolher, mas o Login só repetiria nos modos declarativos
tipos que a Reserva e o Placar já levam, e o Contador e a Planilha não
têm exigência própria de orquestração de eventos na primeira rodada,
nada para os cinco passos (falha o terceiro, no Login, e o quarto, no
Contador e na Planilha).
Em vez de: uma rodada só, com as interfaces no tamanho da primeira, como
Kiss num tamanho dado; mais barata, mas as quatro tecnologias
orquestram por atribuição, e a análise não compararia modos de
orquestração nem leria o declarativo nos dois eixos (falha o quarto).
Em vez de: a rodada da refatoração que também muda o comportamento
quando a forma nova o traz (rejeitada em 17/10/2026); mais perto do uso
real, mas misturaria crescimento e forma (falha o primeiro).
Em vez de: não fixar a ordem do corte; daria flexibilidade, mas o corte
deixado para o fim é o risco de Kiss: "The time unfortunately ran out"
(p. 96) (falha o quinto).
Em vez de: o quarto critério com a fileira sequencial (até 05/12/2026),
que pedia à rodada o Web Component com Effect; a análise leria também
a orquestração sequencial, mas a coluna era o primeiro item da ordem de corte, e o
prazo a tirou (falha o terceiro; decisão do autor de 05/12/2026).
Em vez de: tirar o Web Component com Effect só dos PDFs das variantes
de 05/12/2026, com o código no ramo principal; guardaria a coluna
pronta, mas o código continuaria fora da análise, com o teste, as
capturas e as comparações a manter no prazo (falha o terceiro; decisão
do autor de 05/12/2026).
Em vez de: o Login na rodada da refatoração como último item do corte
(ordem de 08/11/2026); daria ao prazo mais um item a cortar, mas a
resposta à subpergunta da refatoração poderia sair de uma interface só
(falha o quinto).

Custo: o prazo; 20
implementações, 10 refatorações e 14 versões da viscosidade, 4 sobre o
código da primeira rodada e 10 nas colunas novas, no núcleo; a fileira
sequencial fica sem código, e a orquestração sequencial, sem leitura,
vai aos trabalhos futuros; a análise não diz se a diferença se
mantém quando o código cresce, e 52 das 56 versões prontas da rodada
que saiu ficam fora dela, e as outras 4 passam à viscosidade; saem com
essa rodada os tipos de exigência que só ela trazia, O7, O8 e E9, as
formas E1 nos dois sentidos, E7 com remoção, O1 fila e O2 frequência, e
os casos de falha e recuperação da reconexão do Placar ao Vivo e do
salvamento da Planilha (`docs/exigencias-de-coordenacao.md`); o passo
do Web Component ao Lit muda também parte da montagem, e o do Lit ao React, a
montagem e o modelo de componente (ADR 0013); o React com RxJS escreve
os derivados no corpo do componente, uma forma que nenhuma
documentação mostra, para que o passo seguinte mude só os derivados; a
ponte pelo `useSyncExternalStore`, testada no Login em 10/11/2026,
passa nas 23 verificações do teste de conformidade, mas o teste não vê
a inscrição do RxJS esquecida, que só
a contagem do protótipo acusou, porque o `contarAbertos()` do domínio
conta só as requisições e os relógios; a ponte pelo `from` do
`solid-js` está por testar; a QP1.1
concluída de duas interfaces, uma de orquestração e uma de
gerenciamento de estado, sem a Planilha; com a Reserva no lugar do
Login, as formas O2 prazo e O6 "a tentativa seguinte funciona" ficam
só na fileira da atribuição, e a O1 substituição, nos modos
declarativos, só na mudança comparada do Placar; nas cinco colunas da
Reserva, o "ignorar" fica no tratador
(`if (controlador.current) return;`, no Solid sem o `.current`), e não
no *reducer* nem num `exhaustMap`, e o passo à acumulação não muda essa
política; a volta empurrada é curta e quase igual entre as colunas, e
as viscosidades de repetição e de efeito dominó têm pouco a mostrar
nela; as pastas da segunda rodada do Login ficam no repositório, fora
da análise; o
custo de manter a dependência ao longo do tempo e o tempo de aprender
a biblioteca, que a análise pela notação não mede; a acessibilidade
conferida pelos atributos e pelo foco, sem leitor de tela.

Fontes: `docs/metodo-da-avaliacao.md`, seção "Rodadas e crescimento do
código"; `docs/processo/estimativa-de-paginas.md`, seção "A conta de
02/12/2026: o PDF de 89 páginas e a segunda rodada medida"; WCAG 2.2 e
o WAI-ARIA APG (lidos em 12/10/2026); `docs/exigencias-de-coordenacao.md`,
seção "Mapa por interface"; as saídas da mudança comparada em
`interfaces-graficas/*/comparacoes/`, contadas em 05/12/2026; o
HTML Standard, seção 9.2 (24/10/2026); a documentação do React,
"Extracting State Logic into a Reducer" e `useSyncExternalStore`;
downloads do RxJS e do xstream na API do npm (12/09/2026 a 11/10/2026);
`texto/fontes/kiss2014.org`; `docs/achados-das-implementacoes.md`,
seção "03/12/2026, o `reconcile` no lote do Placar ao Vivo com o
`solid-js` 2"; Fritz et al. (2016, p. 62), em
`acervo/candidatas/2026-11-04-cancelamento-busca/`; tarefas tcc-vgrx,
tcc-l7qe, tcc-jjzc, tcc-o5er, tcc-wx05, tcc-uji5, tcc-uzy0, tcc-kbtu,
tcc-uhhg, tcc-rlxs, tcc-9pzo, tcc-t0k5 e tcc-0v1i.
