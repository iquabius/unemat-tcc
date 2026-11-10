# 0029. A avaliação em três rodadas

2026-11-08. A análise que lê cada implementação num tamanho só não diz
se a diferença entre os modelos de programação se mantém quando o
código cresce ou muda de forma. Interfaces pequenas isolam uma escolha
de projeto (Green e Blackwell 1998, p. 62), mas a viscosidade aumenta
com o programa (p. 14), e Kiss (2014) avaliou num tamanho só, deixando
como trabalho futuro estender as implementações com requisitos novos
(p. 103-104).

Critérios:

- cada rodada parte do código da anterior, e cada passo do núcleo muda
  no máximo um modo de um eixo, com o que muda além disso declarado e, onde
  houver outra tecnologia na mesma célula, separado por um passo de
  controle, para que a diferença tenha uma causa;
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
Cada rodada lê um eixo: a primeira, a propagação; a segunda, o
crescimento; a terceira, a orquestração (decisão do autor em
2026-10-31).

A primeira constrói as sete interfaces (ADR 0002) em quatro tecnologias
do núcleo, o Web Component, o Lit, o React e o Solid (ADR 0013), 28
implementações, com a orquestração por atribuição nas quatro e a
propagação manual, por re-renderização e granular. Cada implementação usa só o que a tecnologia traz,
sem bibliotecas além das que fazem parte dela (`GLOSSARY.md`,
Tecnologia). Todas seguem duas regras comuns: as mensagens de status se
anunciam sem receber o foco (WCAG 2.2, critério 4.1.3), e vale a
limpeza ao sair da tela (Shahoor et al. 2023; Vilk e Berger 2018, p.
15). O teste de conformidade confere as duas, a segunda pela página
comum (ADR 0043), menos no Contador e na Planilha, que nada abrem e a
cumprem sem verificação. No Placar ao Vivo, a fonte simulada manda os
lotes por SSE em todas as rodadas, e o navegador refaz sozinho a
conexão que cai.

A segunda muda o comportamento: cada interface recebe, um por versão,
funcionalidades e requisitos de combinação de eventos que a aplicação
real que ela reproduz costuma pedir (`docs/metodo-da-avaliacao.md`,
seção "Requisitos típicos de interface para a segunda rodada"), na
ordem da lista abaixo, fixada antes da análise. As 13 mudanças se fazem
primeiro no Web Component e no React, depois no Solid e por último no
Lit, que sai antes do Solid no corte. Latências, tentativas, prazos e intervalos
ficam fixos no domínio. A última mudança da Busca, do Login e do Placar
ao Vivo, a mudança comparada, se faz também sobre o código da primeira
rodada, e a viscosidade das duas rodadas seguintes se mede nela (ADR
0050). São 13 mudanças, 64
versões:

- Contador: a lista de contadores, com a remoção e o total derivado;
- Reserva de Passagem: a volta empurrada ao dia seguinte à ida;
- Busca: o *combobox* operável pelo teclado (WCAG 2.1.1; APG);
- Busca: a espera de 300 ms depois da última tecla;
- Login: o "lembrar meu nome";
- Login: a quarentena depois de três falhas (Berry e Serrano 2020);
- Placar ao Vivo: a reconexão depois de queda;
- Placar ao Vivo: o bolão, com os pontos e o total derivados;
- Placar ao Vivo: a frequência de 1, 5 ou 10 s, numa requisição à parte;
- Planilha: a referência circular, sem avaliar o ciclo (Kiss, p. 54);
- Desenhador de Círculos: arrastar os círculos, com o arraste no desfazer;
- Desenhador de Círculos: salvar num servidor simulado, na ordem das mudanças;
- Desenhador de Círculos: o campo numérico do diâmetro, nos dois sentidos.

A terceira muda só a forma: refatora o código da segunda rodada da
Busca, do Login e do Placar ao Vivo, as interfaces em que a combinação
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
  com o *reducer* escrito sobre um sinal;
- Solid com mensagem → Solid com RxJS: a orquestração, de mensagem a
  acumulação, com o mesmo *reducer* no `scan`;
- React com RxJS → React com derivados no RxJS: a propagação dos
  derivados, do corpo do componente aos combinadores.

São 18 refatorações e, por interface, oito leituras. Cada passo
refatora o código na versão anterior à mudança comparada, a última da
segunda rodada, e a coluna nova faz a mudança comparada na notação
dela e chega ao comportamento da origem, para a viscosidade (ADR 0050). Além dos seis
passos, duas leituras atravessam a propagação sem código novo, pelo `git diff --no-index` entre
as pastas: o React com `useReducer` contra o Solid com mensagem, e o React
com RxJS contra o Solid com RxJS, que fecha o quadrado do React, do Solid
e dos dois com RxJS, o teste de interação entre os eixos. O outro lado do
quadrado, o React contra o Solid, vem da segunda rodada.

O React se liga ao RxJS pelo `useSyncExternalStore`, que vem no React e
deixa a ponte escrita no código, e não pelo `@react-rxjs/core`, uma
biblioteca a mais que a esconde no `bind`; o Solid, pelo `from` que vem
no `solid-js`. Um protótipo confere cada ponte antes da rodada, a do React
com o `BehaviorSubject`, e o do Web Component com Effect confere o
`Stream.fromEventListener` e a limpeza ao sair da tela. A biblioteca é o
RxJS, e não o xstream, que o Cycle.js usa: o RxJS teve
465.671.414 downloads de 2026-09-12 a 2026-10-11, contra 1.080.953, e o
xstream não tem versão nova desde a 11.14.0, de 2020; o xstream entra
no entorno, junto do Cycle.js (ADR 0042). A biblioteca do ecossistema,
o Effect no React e no Solid (ADR 0013), a máquina de estados tipada (o XState), a API nova da plataforma (o
`Observable` do WICG) e os padrões de projeto (o *Command* no desfazer
do Desenhador de Círculos) vão aos trabalhos futuros da conclusão, com o peso
do *toolkit* que Kiss achou (p. 56); a medida das bibliotecas fica em
`docs/plataformas/medida-das-bibliotecas.md`.

Só o prazo corta; o resultado da leitura não tira nada, e o texto declara
até onde cada leitura foi. Se o prazo apertar, sai nesta ordem, fixada
antes da análise (decisões do autor em 2026-10-24, 2026-10-25,
2026-10-31, 2026-11-06, 2026-11-07 e 2026-11-08); nos itens 1 a 5, o
que sai primeiro se faz por último, e o bolão, o "lembrar meu nome" e
o Login ficam fora dessa regra:

1. o Cycle.js, o entorno (ADR 0042);
2. o Lit na segunda rodada, até onde o prazo deixar, na ordem da lista, e
   com ele a mudança comparada feita sobre o código da primeira (ADR 0050):
   ele fica na primeira;
3. o Solid na segunda rodada, e com ele a mudança comparada feita sobre o
   código da primeira: ele fica na primeira e na terceira, que volta a ter
   o passo do React ao Solid;
4. o Web Component com Effect, e a fileira sequencial fica sem código;
5. o Solid na primeira rodada: ele fica só na terceira, como refatoração
   do React;
6. o bolão;
7. o "lembrar meu nome";
8. o Login na terceira rodada.

O bolão e o "lembrar meu nome" saem inteiros, em todas as tecnologias, e o
que sai vai aos trabalhos futuros da conclusão. Não saem o Web Component, o Lit e o React na primeira rodada,
o Web Component e o React na segunda, com a mudança comparada feita sobre o
código da primeira (decisão do autor em 2026-11-08), a Busca e o Placar
ao Vivo na terceira, o Solid com mensagem e a leitura dele contra o
React com `useReducer` (decisão do autor em 2026-11-07) nem o tipo de exigência
que só uma mudança traz: a lista de contadores (a remoção com a identidade dos que ficam) e o campo do
diâmetro (os dois sentidos).

Em vez de: o desenho de 2026-10-31, com o Web Component e o React na
primeira e na segunda rodada, 14 implementações e 26 commits, e cinco
passos na terceira, com o Web Component com RxJS, 15 refatorações; custava
bem menos, mas o único passo da propagação nas duas primeiras rodadas
mudava também a montagem e o modelo de componente, com o controle fora do
núcleo, no Lit do entorno (falha o primeiro).
Em vez de: o corte também pelo resultado da leitura, com um critério
escrito antes dela, em que o Lit pararia se as mudanças dele e as do React
tocassem os mesmos trechos; pouparia a leitura que nada acrescenta, mas a
parada dependeria do que se leu, e o critério pediria defesa própria
(falha o quinto).
Em vez de: a leitura do React com `useReducer` contra o Solid com
mensagem e o Solid com mensagem logo depois do Cycle.js no corte
(decisão de 2026-11-06); o primeiro passo de código a sair seria o do
*reducer* sobre um sinal, que não tem primitiva no `solid-js` nem
protótipo (ADR 0013), mas o quadrado perderia o lado da orquestração por mensagem, e a
P1.2 ficaria sem ele (falha o quinto).
Em vez de: a terceira rodada na biblioteca que o ecossistema de cada
tecnologia mais usa, na Reserva de Passagem e no Placar ao Vivo, em 2
pares e 10 refatorações (decisão de 2026-10-29, com a medida do ADR
0031, que saiu); media o custo de adotar a solução pronta no lugar da
própria abstração, mas o TanStack Form e o `react-use-websocket` mudam
também o lugar do estado e a ligação com a tela, e a rodada responderia
pela biblioteca, e não por um eixo do modelo de programação (falha o
quarto critério).
Em vez de: a biblioteca do ecossistema na primeira rodada, como outra
refatoração (proposta do autor em 2026-10-31); mais perto da produção,
mas mede a biblioteca no código em que ela menos aparece, sem a
reconexão nem a lista de contadores, e parte a segunda rodada em duas,
sobre o código à mão e sobre o da biblioteca (falha o segundo).
Em vez de: o Redux no lugar do `useReducer`, com os derivados no
`createSelector`; é a forma mais usada da orquestração por mensagem,
mas o passo mudaria o lugar do estado, no *store*, e a escrita dos
derivados ao mesmo tempo (falha o primeiro).
Em vez de: a terceira rodada nas sete interfaces; não teria interface a
escolher, mas o Contador, a Reserva, a Planilha e o Desenhador de Círculos pesam
no gerenciamento de estado, e a orquestração deles quase não tem o que
mudar (falha o quarto).
Em vez de: uma rodada só, com as interfaces no tamanho da primeira, como
Kiss num tamanho dado; mais barata, mas não mostra a diferença quando o
código cresce, onde a viscosidade "will be most apparent" (Green e
Petre 1996, p. 161) (falha o terceiro).
Em vez de: a terceira rodada que também muda o comportamento quando a
forma nova o traz (rejeitada em 2026-10-17); mais perto do uso real,
mas misturaria crescimento e forma (falha o primeiro).
Em vez de: cortar a terceira rodada primeiro, ou não fixar a ordem;
protegeria a segunda, ou daria flexibilidade, mas a P1.2 poderia ficar
sem resposta, e o corte deixado para o fim é o risco de Kiss: "The time
unfortunately ran out" (p. 96) (falha o quinto).

Custo: o prazo, com as rodadas antes do fechamento em 2026-11-20; 28
implementações, 64 versões na segunda rodada, 18 refatorações e as 18
versões da viscosidade na terceira, no núcleo, sem código ainda
no RxJS nem no Effect; o passo do Web Component ao Lit muda também parte
da montagem, e o do Lit ao React, a montagem e o modelo de componente
(ADR 0013); o React com RxJS escreve os derivados no corpo do
componente, uma forma que nenhuma documentação mostra, para que o passo
seguinte mude só os derivados; as pontes pelo `useSyncExternalStore`,
pelo `from` do `solid-js` e pelo `Stream.fromEventListener` estão por
testar; o corte só pelo prazo pode ler até o fim o Lit que já não
acrescentava; os requisitos escolhidos antes da análise, mas com parte
das implementações prontas; a P1.2 concluída de três interfaces, sem as
de gerenciamento de estado; o custo de manter a dependência ao longo
do tempo e o tempo de aprender a biblioteca, que a análise pela notação
não mede; a acessibilidade conferida pelos atributos e pelo foco, sem
leitor de tela.

Fontes: `docs/metodo-da-avaliacao.md`, seções "Rodadas e crescimento do
código" e "Requisitos típicos de interface para a segunda rodada"; WCAG
2.2 e o WAI-ARIA APG (lidos em 2026-10-12); Berry e Serrano (2020, p.
539); o HTML Standard, seção 9.2 (2026-10-24); a documentação do React,
"Extracting State Logic into a Reducer" e `useSyncExternalStore`;
downloads do RxJS e do xstream na API do npm (2026-09-12 a 2026-10-11);
`texto/fontes/kiss2014.org`; tarefas tcc-vgrx, tcc-l7qe, tcc-jjzc,
tcc-o5er, tcc-wx05, tcc-uji5 e tcc-uzy0.
