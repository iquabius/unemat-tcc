# 0029. A avaliação numa leitura só, sem rodadas

06/12/2026, no lugar do desenho em rodadas de 10/11/2026 (três até
02/12/2026, duas depois). O orientador e o leitor do texto recebiam a
maior das análises medidas: com as duas rodadas, a subpergunta da
refatoração e a mudança comparada, o PDF medido em 06/12/2026 deu ≈ 237
páginas sem anexo, 143 delas de análise, contra ≈ 199 e 109 numa
leitura só, sem a mudança comparada. Interfaces pequenas isolam uma
escolha de projeto (Green e Blackwell 1998, p. 62), mas a viscosidade
aumenta com o programa (p. 14), e Kiss (2014) avaliou num tamanho só,
deixando como trabalho futuro estender as implementações com requisitos
novos (p. 103-104).

Critérios:

- toda implementação se lê como código pronto, na mesma forma, e cada
  coluna nova se constrói da de origem sem mudar o comportamento, um
  modo de um eixo de cada vez, com o que muda além disso declarado
  (ADR 0013);
- a avaliação mede o modelo de programação, e não as bibliotecas;
- a análise cabe no prazo, e o que sai dela é o contraste que menos
  responde à QP1;
- o conjunto lido vai do imperativo ao declarativo nos dois eixos e
  leva aos modos declarativos da orquestração o maior número de tipos
  de exigência de coordenação;
- com o prazo apertado, o que sai se decide antes de ver o código.

A avaliação se faz numa leitura só, sem rodadas: as 26 implementações
do núcleo, as 16 com a orquestração por atribuição nas quatro
interfaces e as 10 colunas novas na Reserva de Passagem e no Placar ao
Vivo, se leem como código pronto, por interface (ADR 0017), com as 14
DCs, e todas respondem à QP1 (ADR 0014). Decisões do autor de
06/12/2026, depois de medir em PDF as variantes A, D e E do
delineamento.

As quatro interfaces (ADR 0002) se constroem em quatro tecnologias do
núcleo, o Web Component, o Lit, o React e o Solid (ADR 0013), com a
orquestração por atribuição e a propagação manual, por re-renderização
e granular. Cada implementação usa só o que a tecnologia traz, sem
bibliotecas além das que fazem parte dela (`GLOSSARY.md`, Tecnologia).
Todas seguem duas regras comuns: as mensagens de status se anunciam
sem receber o foco (WCAG 2.2, critério 4.1.3), e vale a limpeza ao sair
da tela (Shahoor et al. 2023; Vilk e Berger 2018, p. 15). O teste de
conformidade confere as duas, a segunda pela página comum (ADR 0043),
menos no Contador e na Planilha, que nada abrem e a cumprem sem
verificação. No Placar ao Vivo, a fonte simulada envia os lotes por
SSE: o domínio simula o `EventSource` do navegador e entrega os lotes
em eventos `message`.

As colunas novas levam aos modos declarativos da orquestração os tipos
de exigência que o Login com Quarentena e o Placar levavam e mais o E2,
o derivado de várias partes (o Reservar, que lê as duas datas, e a
volta não antes da ida), e a forma O1 ignorar, do envio da Reserva
(`docs/exigencias-de-coordenacao.md`, seção "Mapa por interface";
decisão do autor de 05/12/2026, que pôs a Reserva no lugar do Login).
Cada uma se constrói da coluna de origem por um passo, com o teste e as
cenas dela como rede:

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

O passo é o jeito de construir a coluna, e não o que a análise lê:
cada coluna nova entra inteira, como as 16, e não pela saída do `git
diff` contra a de origem, que poria a leitura na ida de uma notação a
outra (`docs/duas-comparacoes.md`, seção "Como cada comparação se
mostra no texto"). Na Reserva e no Placar, as nove implementações se leem em
três grupos pela orquestração: atribuição (o Web Component, o Lit, o
React e o Solid), mensagem (o React com `useReducer` e o Solid com
mensagem) e acumulação (o React com RxJS, o Solid com RxJS e o React
com derivados no RxJS). Duas leituras atravessam a propagação sem
código novo, cada uma dentro do grupo dela, com as listagens lado a
lado (`docs/duas-comparacoes.md`): o React com `useReducer` contra o
Solid com mensagem, e o React com RxJS contra o Solid com RxJS. Com o
React contra o Solid, na atribuição, elas fecham o quadrado do React e
do Solid nas três orquestrações, o teste de interação entre os eixos.

A mudança comparada sai da análise: a volta empurrada para o dia
seguinte à ida, quando a ida passa dela, na Reserva, e o filtro dos
jogos de um time, pedido ao servidor 300 ms depois da última tecla, com
o pedido anterior cancelado, no Placar, com as 14 versões dela, 4 sobre o código do React e do Solid por
atribuição e 10 nas colunas novas. A viscosidade se conta pela
repetição no código pronto, e o efeito dominó vai aos trabalhos futuros
(ADR 0050). O destino das pastas dessas versões em
`interfaces-graficas/` se decide com o código.

O React se liga ao RxJS pelo `useSyncExternalStore`, que vem no React e
deixa a ponte escrita no código, e não pelo `@react-rxjs/core`, uma
biblioteca a mais que a esconde no `bind`; o Solid, pelo `from` que vem
no `solid-js`. Um protótipo do Login testou em 10/11/2026 a ponte do
React, com o estado num `BehaviorSubject` alimentado pelo `scan`
(tcc-uhhg). A biblioteca é o RxJS, e não o xstream, que o Cycle.js usa:
o RxJS teve 465.671.414 downloads de 12/09/2026 a 11/10/2026, contra
1.080.953, e o xstream não tem versão nova desde a 11.14.0, de 2020; o
xstream vai aos trabalhos futuros, junto do Cycle.js (ADR 0042).

Vão aos trabalhos futuros da conclusão, com o peso do *toolkit* que
Kiss achou (p. 56): a biblioteca do ecossistema, o Effect (ADR 0013; a
coluna dele saiu em 05/12/2026), a máquina de estados tipada (o
XState), a API nova da plataforma (o `Observable` do WICG) e os padrões
de projeto (o *Command* no desfazer do Desenhador de Círculos, que saiu
do conjunto em 09/11/2026); a medida das bibliotecas fica em
`docs/plataformas/medida-das-bibliotecas.md`. Vão também o código que
cresce, cujas versões ficam na tag v0.13, e a mudança comparada, com o
efeito dominó.

Só o prazo corta; o resultado da leitura não tira nada, e o texto
declara até onde cada leitura foi. Se o prazo apertar, sai o Solid por
atribuição nas quatro interfaces, fixado antes da análise (decisão do
autor de 06/12/2026): o Solid com mensagem e o Solid com RxJS ficam,
lidos contra o React do mesmo grupo, a célula atribuição × granular
fica sem código, e o quadrado perde o lado da atribuição. O corte poupa
≈ 13 páginas, o PDF sem anexo fica em ≈ 186 (conta do agente: o
Contador ≈ 1,5, o Placar ≈ 3, a Reserva ≈ 3,5 e a Planilha ≈ 4,5), e o
que sai vai aos trabalhos futuros. O Web Component com Effect, o
primeiro item da ordem de corte quando saiu, em 05/12/2026, saiu por
decisão do autor, e a fileira sequencial ficou sem código. Não
saem o Web Component, o Lit e o React, a Reserva de Passagem e o Placar
ao Vivo, e o Solid com mensagem e a leitura dele contra o React com
`useReducer` (decisão do autor em 07/11/2026).

Em vez de: as duas rodadas (02/12/2026 a 06/12/2026; de 10/11/2026 a
02/12/2026, três, com a do código que cresce entre elas), com a primeira nas 16
implementações por atribuição e a segunda nas 10 refatorações e sete
leituras por interface, a QP1.1 e a mudança comparada; mostrava passo a
passo como a diferença muda com a forma do código e lia as duas
viscosidades na mudança feita, mas o PDF medido em 06/12/2026 deu
≈ 237 páginas sem anexo, 143 de análise, com as colunas novas inteiras,
e ≈ 234, 139 de análise, pela saída do `git diff` (falha o terceiro
critério).
Em vez de: a leitura só com a mudança comparada (a variante D, com uma
pergunta e as colunas como código pronto); a viscosidade continuaria a
se ler na edição feita, nas duas faces, mas o PDF medido, com as
colunas pela saída do `git diff`, deu ≈ 230 páginas sem anexo, 138 de
análise, contra ≈ 189 sem a mudança na mesma forma (falha o terceiro).
Só o par React com RxJS → React com derivados no RxJS, com 4 versões,
daria ≈ 201, numa conta pela fração da D-diff, não medida, mas a
viscosidade se leria pela edição feita em quatro implementações, duas
colunas nas duas interfaces, e não pela mesma regra nas 26 (falha o
quarto critério do ADR 0050; decisão do autor de 06/12/2026).
Em vez de: as duas partes sem a mudança comparada, a primeira com as 16
por atribuição e a segunda com as colunas novas; guardava a ordem do
desenho de 10/11/2026, mas o código da Reserva e do Placar se
espalharia pelas duas partes (falha o terceiro critério do ADR 0017), e
o PDF medido, pela saída do `git diff`, deu 102 páginas de análise
contra 98 por interface na mesma forma.
Em vez de: as colunas novas pela saída do `git diff` contra a de origem
(variante E-diff) ou só o Solid com mensagem inteiro; pouparia ≈ 10
páginas (≈ 189 sem anexo, medido, ou ≈ 188, numa conta), mas a saída
põe a leitura na ida de uma notação a outra, e não na coluna como
código pronto (falha o primeiro).
Em vez de: a rodada do código que cresce (10/11/2026 a 02/12/2026), em
que cada interface recebia funcionalidades e requisitos de combinação
de fluxos de eventos iguais nas quatro tecnologias, 12 mudanças em 56
versões; mostrava a diferença quando o código cresce, onde a
viscosidade "will be most apparent" (Green e Petre 1996, p. 161), e
trazia tipos de exigência que nenhuma das 16 tem, mas ocupava ≈ 168 das
≈ 440 páginas do PDF sem anexo, na conta de 02/12/2026 (falha o
terceiro).
Em vez de: só as 16 implementações por atribuição, como Kiss num
tamanho dado; mais barata, mas as quatro tecnologias orquestram por
atribuição, e a análise não compararia modos de orquestração nem leria
o declarativo nos dois eixos (falha o quarto).
Em vez de: as colunas novas nas quatro interfaces; não teria interface
a escolher, mas o Contador e a Planilha não têm exigência própria de
orquestração de eventos, nada para os cinco passos (falha o quarto).
Em vez de: o Login com Quarentena ao lado do Placar ao Vivo
(10/11/2026 a 05/12/2026), uma das duas interfaces em que a combinação
de fluxos de eventos pesa; o Login leva aos modos declarativos as
formas O2 prazo e O6 "a tentativa seguinte funciona", mas nenhum modo
declarativo da orquestração leria o E2 nem a forma O1 ignorar, e a
Reserva e o Placar, juntos, levam todos os tipos que o Login levava
(falha o quarto).
Em vez de: a biblioteca que o ecossistema de cada tecnologia mais usa,
nas colunas novas (decisão de 29/10/2026, com a medida do ADR 0031, que
saiu) ou como outra implementação (proposta do autor em 31/10/2026);
mais perto da produção e do custo de adotar a solução pronta, mas o
TanStack Form e o `react-use-websocket` mudam também o lugar do estado
e a ligação com a tela, e a leitura responderia pela biblioteca, e não
por um eixo do modelo de programação (falha o primeiro e o segundo).
Em vez de: o Redux no lugar do `useReducer`, com os derivados no
`createSelector`; é a forma mais usada da orquestração por mensagem,
mas o passo mudaria o lugar do estado, no *store*, e a escrita dos
derivados ao mesmo tempo (falha o primeiro).
Em vez de: o Solid com mensagem com o estado inteiro num *signal* (até
10/11/2026); um *signal* só, sem API do *store*, mas todo leitor passa a
depender do objeto todo: no protótipo da tcc-9pzo, o efeito da conexão
do Placar rodou a cada tique e fechou a conexão antes do lote, e o
relógio do Login reiniciou a cada tecla; com um `createMemo` por
dependência, o comportamento volta, mas o memo é código de propagação
(falha o primeiro).
Em vez de: o *store* com `reconcile`, uma das duas formas que a página
"Stores" do Solid 2 dá ao estado feito de objetos novos, ao lado da
projeção com chave; casa o estado novo com o anterior, mas o que ele
muda na propagação depende de como o estado chega a ele: no lote do
Placar, com o `solid-js` 2.0.4, o `reconcile` aplicado à raiz recalcula
as mesmas 18 expressões do Solid de origem, e, com uma cópia profunda
do estado antes dele, de 5 a 7 (03/12/2026; no 1.9.15, 5 contra 18, em
10/11/2026), e o passo não garantiria mexer num eixo só (falha o
primeiro).
Em vez de: a coluna nova que também muda o comportamento quando a forma
nova o traz (rejeitada em 17/10/2026); mais perto do uso real, mas
misturaria crescimento e forma (falha o primeiro).
Em vez de: o Solid só no Contador e na Planilha como item do corte;
pouparia menos e guardaria o granular em duas interfaces, mas tiraria o
granular da interface do gerenciamento de estado e romperia as mesmas
tecnologias nas quatro interfaces (falha o terceiro critério do ADR
0013).
Em vez de: não fixar a ordem do corte; daria flexibilidade, mas o corte
se decidiria com o código lido, e o corte deixado para o fim é o risco
de Kiss: "The time unfortunately ran out" (p. 96) (falha o quinto).

Custo: o prazo; 26 implementações, com cenas e capturas, e a análise
medida em 109 páginas, o PDF em ≈ 199 sem anexo e ≈ 213 com o anexo de
14 (variante E-inteiro, 06/12/2026); a análise não lê a ida de uma
notação a outra passo a passo, e a interação entre os eixos se testa só
no quadrado da Reserva e do Placar; sem a mudança comparada, o efeito
dominó fica sem leitura, e a viscosidade se conta pela repetição, em
quantos lugares a decisão aparece, uma aproximação da repetição numa
mudança que não se faz (ADR 0050); a
fileira sequencial fica sem código, e a orquestração sequencial, sem
leitura; a análise não diz se a diferença se mantém quando o código
cresce, e saem com essa rodada os tipos de exigência que só ela
trazia, O7, O8 e E9, as formas E1 nos dois sentidos, E7 com remoção, O1
fila e O2 frequência, e os casos de falha e recuperação da reconexão do
Placar ao Vivo e do salvamento da Planilha
(`docs/exigencias-de-coordenacao.md`); o passo do Web Component ao Lit
muda também parte da montagem, e o do Lit ao React, a montagem e o
modelo de componente (ADR 0013); o React com RxJS escreve os derivados
no corpo do componente, uma forma que nenhuma documentação mostra, para
que o passo seguinte mude só os derivados; a ponte pelo
`useSyncExternalStore`, testada no Login em 10/11/2026, passa nas 23
verificações do teste de conformidade, mas o teste não vê a inscrição
do RxJS esquecida, que só a contagem do protótipo acusou, porque o
`contarAbertos()` do domínio conta só as requisições e os relógios; a
resposta nos modos
declarativos da orquestração vem de duas interfaces, uma de
orquestração e uma de gerenciamento de estado, sem a Planilha; com o
Login fora do conjunto desde 05/12/2026, as formas O2 prazo e O6 "a
tentativa seguinte funciona" saem dele
(`docs/exigencias-de-coordenacao.md`), e a O1 substituição, que só a mudança comparada do Placar levava aos modos
declarativos, sai com ela; nas cinco colunas da Reserva, o "ignorar"
fica no tratador (`if (controlador.current) return;`, no Solid sem o
`.current`), e não no *reducer* nem num `exhaustMap`, e o passo à
acumulação não muda essa política; o custo de manter a dependência ao
longo do tempo e o tempo de aprender a biblioteca, que a análise pela
notação não mede; a acessibilidade conferida pelos atributos e pelo
foco, sem leitor de tela.

Fontes: as medidas dos PDFs das variantes A, D e E do delineamento,
compiladas sobre o ramo principal em 12ec21c2f, em 06/12/2026 (fora do
git); `docs/processo/estimativa-de-paginas.md`, seção "A conta de
02/12/2026: o PDF de 89 páginas e a segunda rodada medida"; WCAG 2.2 e
o WAI-ARIA APG (lidos em 12/10/2026); `docs/exigencias-de-coordenacao.md`,
seção "Mapa por interface"; o HTML Standard, seção 9.2 (24/10/2026); a
documentação do React, "Extracting State Logic into a Reducer" e
`useSyncExternalStore`; downloads do RxJS e do xstream na API do npm
(12/09/2026 a 11/10/2026); `texto/fontes/kiss2014.org`;
`docs/achados-das-implementacoes.md`, seção "03/12/2026, o `reconcile`
no lote do Placar ao Vivo com o `solid-js` 2"; tarefas tcc-vgrx,
tcc-l7qe, tcc-jjzc, tcc-o5er, tcc-wx05, tcc-uji5, tcc-uzy0, tcc-kbtu,
tcc-uhhg, tcc-9pzo, tcc-t0k5 e tcc-0v1i.
