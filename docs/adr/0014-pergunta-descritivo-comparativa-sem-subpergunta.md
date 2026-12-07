# 0014. A pergunta descritivo-comparativa, sem subpergunta

31/10/2026, revisto em 02/12/2026, em 05/12/2026 e em 06/12/2026. O
orientador e o leitor do texto não tinham como conferir a resposta da
introdução de 2017, com a pergunta em três formulações, uma sobre
software em larga escala, que interfaces pequenas não respondem, e um
objetivo geral sem critério. Com a avaliação numa leitura só (ADR
0029), a subpergunta da refatoração perderia a leitura que comparava
cada passo. E o objetivo da
síntese prometia o que cada modelo de programação facilita, sem dizer
em que atividade, um juízo que as DCs não fazem sozinhas (Blackwell e
Green 2003, p. 115).

Critérios:

- a pergunta pede diferenças, e não qual é melhor, como as DCs;
- diz a unidade comparada, o modelo de programação, e onde está a
  evidência, a notação do código (ADR 0021), com os termos que a
  introdução já pôs antes dela;
- cada pergunta tem na avaliação a leitura que a responde (ADR 0029);
- cada objetivo específico é um passo para responder à pergunta;
- a síntese diz a quem escolhe uma tecnologia o que a diferença pesa
  numa atividade dita, separável do que as DCs descrevem.

A pergunta é descritivo-comparativa, sem subpergunta: uma só, a QP
(redação aceita pelo autor em 31/10/2026, com "requisitos de combinação
de eventos" no lugar de "requisitos de orquestração", porque
orquestração passou a nomear o eixo do código, `GLOSSARY.md`; revista
em 03/11/2026, com os derivados na glosa da propagação e o "código
estendido" no lugar do "código da segunda rodada", em 08/11/2026, com
as quatro tecnologias do núcleo na subpergunta do código que cresce,
ADR 0013, e em 12/11/2026, com
"combinação de fluxos de eventos" no lugar de "combinação de eventos",
porque as fontes do eixo combinam fluxos, `GLOSSARY.md`, e em
13/11/2026, com os eixos da coordenação na QP no lugar dos eixos do
modelo de programação, e na subpergunta da refatoração o estado e a
tela escritos sobre fluxos de eventos no lugar dos nomes dos modos do
fim da escada, a acumulação e os combinadores, e em 02/12/2026, com a
subpergunta do código que cresce fora, junto da rodada dela, e a da
refatoração renumerada para QP1.1, sobre o código da primeira rodada,
e em 06/12/2026, com a QP1.1 fora, decisão do autor):

- (QP) Pelas DCs, como difere a usabilidade da notação do código de
  interfaces gráficas entre modelos de programação que respondem à
  combinação de fluxos de eventos e ao gerenciamento de estado de modos
  que vão do imperativo ao declarativo?

O ponto final da subpergunta que saiu, o estado e a tela escritos sobre
fluxos de eventos, já está no "do imperativo ao declarativo" da QP, e
"sem mudar o comportamento, um modo de cada vez" passa ao método, como
regra de construção das colunas novas (ADRs 0013 e 0029). Nos ADRs,
nas notas e nas tarefas de 02/12/2026 a 06/12/2026, a QP1.1 é a da
refatoração; antes, a subpergunta 1.1 (P1.1 até 01/12/2026) é a do
código que cresce. A pergunta é a QP desde 07/12/2026, a QP1 de
01/12/2026 a 07/12/2026 e a P1 antes (ADR 0046).

É o "How does X differ from Y?" de Easterbrook et al. (2008), que pede
diferenças, como as DCs, que "are not good or bad in themselves"
(Blackwell e Green 2003, cópia). A QP diz o espectro em vez de contar
os modelos, porque o modelo de programação é a célula dos dois eixos
dele, a orquestração e a propagação, e a análise lê oito delas (nove
até 05/12/2026), todas no núcleo (ADRs 0013 e 0021). Ela nomeia os eixos da coordenação, que a
introdução apresenta com as fontes antes da pergunta, e diz o espectro
pelos "modos" com que o modelo responde a cada um; a orquestração, que
responde à combinação de fluxos de eventos, e a propagação, que
responde ao gerenciamento de estado, vão para o método da introdução,
onde o passo do núcleo muda um modo de um eixo (decisão do autor em
13/11/2026). "Larga
escala" fica na motivação.

O objetivo geral compara, segundo as DCs, a usabilidade das notações de
modelos de programação que vão do imperativo ao declarativo, em
interfaces típicas da web, em TypeScript (ADR 0001). Os específicos
implementam as quatro interfaces no Web Component, no Lit, no React e no
Solid e, na Reserva de Passagem e no Placar ao Vivo, as colunas novas,
construídas um modo por passo (ADRs 0002, 0013 e 0029), avaliam as 26
implementações pelas 14 DCs (ADR 0017) e sintetizam em duas camadas (decisão do autor em 07/11/2026). Os
programas de processamento de listas, que não são passo para o objetivo
geral, vão para a fundamentação (`modelos.org`).

A primeira camada, a central, dá por exigência de coordenação a posição
de cada modelo de programação nas DCs e as trocas entre elas, o que as
DCs servem para descrever (Moody 2009, p. 152), e responde à QP. A
segunda, separável e marcada, é a adequação à
atividade: o que essa posição facilita ou dificulta na procura, na
compreensão e na modificação, por DC, sem saldo entre DCs e fora da
tabela-síntese. Ela responde à pergunta fundamental das DCs, se as
atividades pretendidas são "adequately supported" (Blackwell e Green
2003, p. 112), pelo confronto dos perfis (p. 118). Na modificação, o
perfil é o publicado (Green e Blackwell 1998,
p. 42, fig. 19), que Blackwell e Green (2003, p. 118) chamam de
"tentative", com a viscosidade só na face de repetição (ADR 0050); na
procura e na compreensão, sem perfil publicado, o critério é do trabalho, declarado e fixado no plano antes
da leitura, e só nas DCs que ele cobre: a compreensão depende de a
estrutura da notação combinar com a pergunta (Green e Petre 1996, p.
136), e seguir uma dependência custa mais com a trilha longa e
ramificada (Green e Blackwell 1998, p. 17). Onde as fontes se
contradizem, o texto o diz: Moody critica o uso das DCs como critério
de avaliação, e a objeção cai sobretudo no critério do trabalho.
A separação é do trabalho: Kiss (2014, p. 97) traz os dois tipos de
afirmação, misturados.

Em vez de: sintetizar, por exigência, o que cada modelo facilita e o
que dificulta, sem nomear a atividade (decisão do autor em 09/10/2026,
no lugar de "vantagens e desvantagens"); fugia das vantagens, um juízo
que as DCs não fazem, mas facilitar sem atividade ainda é juízo, e a
síntese não separava a posição dele (falha o quinto critério).
Em vez de: o "facilita" numa camada só, pelo perfil da modificação e por
critério declarado na procura e na compreensão;
mantém a promessa a quem escolhe, mas a posição e o juízo dividem a
célula, e o leitor que recusa o critério do trabalho perde a síntese
inteira (falha o quinto).
Em vez de: dizer o que facilita só na modificação, pelo perfil
publicado; usa só critério de fonte, mas a procura e a compreensão, que
pesam nas quatro interfaces, não diriam nada a quem escolhe (falha o
quinto).
Em vez de: só a posição, sem o "facilita" em atividade nenhuma; é o que
as DCs sustentam sem objeção (Moody 2009, p. 152), mas o problema da
introdução traz afirmações com direção, e o leitor ficaria sem a
atividade em que a diferença pesa (falha o quinto).
Em vez de: a QP nos eixos do modelo de programação, "do imperativo ao
declarativo na propagação, do estado aos derivados e à tela, e na
orquestração, do evento ao estado" (03/11/2026 a 12/11/2026; de
31/10/2026 a 03/11/2026, "do estado à tela"); dizia em que eixo do
modelo de programação se lê cada grau, mas pedia antes da pergunta um
parágrafo sem fonte com os dois eixos do modelo, e "eixo" nomeava ali
dois pares, os da coordenação e os do modelo (falha o segundo).
Em vez de: as duas subperguntas, uma sobre o código que cresce e outra
sobre a refatoração dele (31/10/2026 a 02/12/2026; na última redação, a
QP1.1 e a QP1.2, sobre o "código estendido"); a primeira perguntava se a diferença se mantém quando o
código cresce, mas a rodada que a respondia saiu pelo prazo (ADR 0029),
e a subpergunta ficaria sem resposta (falha o terceiro).
Em vez de: a QP entre "os três modelos de programação" e a
subpergunta da refatoração sobre a biblioteca que o ecossistema de cada
tecnologia mais usa (decisões de 25/10/2026 e 29/10/2026); a QP
nomeava os modelos, e a subpergunta media o custo de adotar a solução
pronta, mas os três modelos se nomeavam só pela propagação, e a rodada
da refatoração passou a andar pela orquestração (falha o segundo e o
quinto critério).
Em vez de: a QP com a subpergunta da refatoração (02/12/2026 a
06/12/2026), "(QP1.1) Como muda essa diferença quando o código se
refatora, sem mudar o comportamento, um modo de cada vez, até o estado
e a tela escritos sobre fluxos de eventos?", com rótulos hierárquicos
(num levantamento de 13/10/2026, dez dos 13 trabalhos com perguntas em
dois níveis marcam o nível pela numeração); lia a diferença passo a
passo, de uma coluna à seguinte, mas a avaliação passou a uma leitura
só, sem a rodada que a respondia (ADR 0029), e o ponto final dela já
está na QP (falha o terceiro; decisão do autor de 06/12/2026).
Em vez de: perguntas paralelas, uma por rodada (recusadas de
12/10/2026 a 06/12/2026, ao lado da pergunta só, decidida em
09/10/2026 e que agora volta a ser a decisão); dão às
partes da avaliação o mesmo peso, mas a avaliação não tem mais
rodadas, e a refatoração, que não responde sozinha sobre o modelo de
programação, é só o jeito de construir as colunas novas (falha o
terceiro).
Em vez de: a comparação de 2017, PF e PR contra POO com *callbacks*, e
o objetivo específico, decidido em 26/09/2026, de demonstrar a PF com
processamento de listas; continuaria o projeto aprovado, mas não
distinguia os modos de cada eixo, a pergunta tripla não era
verificável, e as listas não são passo para o objetivo geral (falha o
segundo e o quarto).

Custo: a resposta da QP nos modos declarativos da orquestração sai de
duas interfaces, a Reserva de
Passagem e o Placar ao Vivo (desde 05/12/2026, no lugar do Login, ADR
0029), uma de gerenciamento de estado e uma de orquestração, sem a
Planilha; a QP diz um espectro, mais longo de ler que
três nomes, e não diz em que modos do código ele se lê, que o leitor
encontra fora da pergunta; o que não aparece no código, como o desempenho, fica fora;
o título, a introdução e a análise do Contador em `comparacao.org` se
reescrevem, e as mudanças desde a v0.12 se justificam ao curso
e aos orientadores; a análise não diz como a diferença muda passo a
passo, de uma coluna à seguinte, que a subpergunta perguntava. A
adequação na procura e na compreensão vem de critério do trabalho, e
não de perfil publicado; o perfil da modificação cobre seis das 14 DCs
e é tentativo, e a viscosidade entra nele só pela repetição; a relevância promete
menos que o "facilita" de 09/10/2026; e o capítulo da comparação ganha
uma subseção e uma tabela da segunda camada.

Fontes: `texto/fontes/easterbrook2008.org`; revisão da introdução de
23/09/2026 (Wazlawick); `docs/processo/projeto-de-2017.md`;
`tmp/pesquisas/2026-10-13-rotulos-subperguntas.md` (fora do git);
Blackwell e Green (2003, p. 112, 115 e 118); Green e Blackwell (1998,
p. 17 e 42); Green e Petre (1996, p. 136); Moody (2009, p. 152); Kiss
(2014, p. 97); `tmp/revisao/2026-11-05-elos-da-cadeia/elo-3.md` e as
revisões em `buscas/elo3/` (fora do git), decisões 1 e 6a;
`docs/paradigma-modelo-e-notacao.md`, seção "Unidade comparada e
evidência: o TCC compara categorias"; tarefas tcc-xep, tcc-vgrx e
tcc-uji5.
