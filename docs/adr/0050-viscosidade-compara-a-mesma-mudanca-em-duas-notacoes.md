# 0050. A viscosidade compara a mesma mudança em duas notações

09/11/2026, revisto em 02/12/2026 e em 05/12/2026. O leitor da
viscosidade não sabe de onde vem a diferença entre as tecnologias.
Pela regra de 06/11/2026, a menor edição de cada mudança, no código
em que ela se faz, mediria a viscosidade, e a rodada da refatoração se
mediria igual. Desse jeito, a saída do `git diff` não separa o modelo
de programação da forma que quem implementou escolheu. Ela também apaga
a ordem das edições, de que a viscosidade de efeito dominó depende. Na
rodada da refatoração, a saída do passo mede o custo de ir de uma
notação a outra, e não o de mudar a de destino.

Critérios:

- a mesma mudança, fixada antes da análise e feita de fato, dos dois
  lados de cada comparação, que diferem numa coisa só: a notação (ADR
  0029);
- as duas viscosidades de Blackwell e Green (2003, p. 115), relatadas
  em separado;
- a forma que quem implementou escolheu pesa o menos possível na
  conta, e o que dela não se separa se declara;
- nenhuma especificação nem teste novo além das duas mudanças
  comparadas;
- a regra decide antes da leitura, e não pelo resultado dela.

A viscosidade compara a mesma mudança em duas notações. Em cada
interface da segunda rodada, a da refatoração, a mudança comparada é
uma:

- na Reserva de Passagem, a volta empurrada para o dia seguinte à
  ida, quando a ida passa dela (desde 05/12/2026, no lugar da
  quarentena do Login, que saiu da segunda rodada; ADR 0029);
- no Placar ao Vivo, o filtro dos jogos de um time, pedido ao servidor
  300 ms depois da última tecla, com o pedido anterior cancelado.

Com o filtro, a espera de 300 ms, que saiu do conjunto com a Busca com
Sugestões (ADR 0002), se mede em cada coluna da segunda rodada e na de
origem; o passo do Web Component ao Effect, com a espera escrita como
`yield*`, que voltava a ter o caso, saiu em 05/12/2026 (ADR 0029).

A mudança se faz sobre o código da primeira rodada no React e no Solid,
as colunas de partida dos passos que saem da primeira rodada, e os
outros três passos partem de colunas novas, que já têm a mudança na
notação delas. Na segunda rodada,
cada passo refatora o código da coluna de origem, sem a mudança, e a
coluna nova faz a mudança na notação dela; a viscosidade a compara com
a mesma mudança na coluna de origem. É a mesma tarefa de manutenção em
versões de comportamento igual, como em Prechelt et al. (2001, p.
1135), Vokáč et al. (2004, p. 151) e Ammerlaan et al. (2015, p. 505). O
teste da coluna de origem serve de rede ao passo, e nada se tira do
código refatorado.

Cada mudança comparada leva dois rótulos, um por viscosidade:

- a de repetição se conta na saída do `git diff` pelos trechos que
  repetem a mesma edição, e não pelas linhas, porque uma edição pode
  ocupar várias (Blackwell e Green 2003, p. 115: "one action per
  heading");
- a edição que se repete para restaurar a consistência conta nas duas;
- a de efeito dominó se lê no registro feito junto com a mudança, com
  as edições na ordem em que se fizeram, a condição que cada uma deixou
  falsa e o que a acusou (o `tsc`, o cenário do teste de conformidade).

A saída do `git diff` apaga a ordem (`docs/duas-comparacoes.md`, seção
"O que o `git diff` apaga: a ordem"), e as duas viscosidades podem
andar em sentidos opostos (Roast e Siddiqi 1996, p. 9).

Cada versão, um nó do grafo das versões, é uma pasta, com o teste dela.
A saída de cada comparação vem do `git diff
--no-index` entre duas pastas e se grava num `.diff`, sem commit nem
ramo por versão no repositório do TCC. A pasta da versão fica ao lado
da pasta da tecnologia, no mesmo grupo, com as mudanças que ela tem
depois de "+" (`nucleo/react+volta/`), e a da primeira
rodada fica onde está: na mesma profundidade, os caminhos relativos ao
domínio, ao estilo e à página comum não mudam, e a saída mostra só a
mudança. Os cenários do teste vão a um módulo por mudança, comum às
pastas que a têm, e a pasta roda os da base e os das mudanças do nome
dela.

A saída que conta é a menor que se achou no uso recomendado:

- a base é fixa: o código da primeira rodada com o contrato de
  responsabilidades (ADR 0048) e, na segunda, o de cada coluna nova,
  refatorado do código da coluna de origem, sem a mudança, e nenhum se
  reescreve para encurtar a saída;
- valem só as formas com o que a tecnologia traz, no uso que a
  documentação dela recomenda, e o contrato continua valendo depois da
  mudança; nas três colunas da segunda rodada com forma de controle
  (GLOSSARY.md), que a documentação não mostra, essa forma fica como o
  passo a fixou, e o resto segue a documentação;
- outro agente tenta encurtar a saída antes da leitura, e o texto diz
  "o menor que se achou";
- se outra forma mudar a ordem entre as tecnologias, o texto registra
  as duas, e a DC não atribui a diferença ao modelo de programação.

Decisões do autor em 06/11/2026, a saída que conta, em 07/11/2026, as
duas bases, a ordem nova e os dois rótulos, e em 08/11/2026, o passo a
partir da versão anterior à mudança, o lugar no corte e a pasta por
versão, em 09/11/2026, o nome da mudança comparada e o filtro dos
jogos no lugar da frequência como a do Placar ao Vivo, e em
10/11/2026, o lugar e o nome das pastas e os cenários por mudança
(tcc-q8bi), e em 29/11/2026, a forma de controle nas três colunas, e
em 01/12/2026, a repetição contada pelos trechos da mesma edição, e em
02/12/2026, a comparação só entre as duas notações, com a rodada do
código que cresce fora da avaliação (ADR 0029), que desfaz as duas
bases e a ordem nova de 07/11/2026 e a frequência de 09/11/2026, e em
05/12/2026, a volta empurrada na Reserva de Passagem, com a Reserva no
lugar do Login na segunda rodada (ADR 0029).

Em vez de: a mesma mudança também em dois tamanhos, sobre o código da
primeira rodada e sobre o código que cresceu na rodada que saiu
(07/11/2026 a 02/12/2026); Green e Petre (1996, p. 162) esperam que a
viscosidade cresça com o programa, sem medir, e as buscas de
06/11/2026 não acharam, pelo título e pelo resumo, fonte que faça a
mesma mudança em dois tamanhos do mesmo programa, mas o tamanho pedia a
rodada do código que cresce, que saiu pelo prazo (ADR 0029).
Em vez de: a menor edição de cada mudança, no código em que ela se faz,
para as duas viscosidades, e a rodada da refatoração medida igual
(06/11/2026); não pedia commit a mais, mas o passo da refatoração
mede a ida de uma notação a outra, e a ordem do efeito dominó se perde
(falha o primeiro e o segundo critério).
Em vez de: uma mudança nova, que nenhuma rodada traz, feita igual em
todas as colunas; a escolha ficaria livre, mas pede especificação,
teste e capturas novos (falha o quarto).
Em vez de: a mudança imaginada, como em Kiss (2014, p. 47), que supõe
o arrastar e o salvar como requisitos novos e descreve a edição nas
duas soluções sem fazê-la; não pede código, mas o juízo do avaliador
fica no lugar da edição (falha o primeiro).
Em vez de: cada versão num commit ou num ramo do repositório do TCC;
a medida passaria a depender de ramos e commits reais no repositório
do texto ("Melhor não depender de ramos ou commits reais no
repositório do tcc", o autor em 08/11/2026).
Em vez de: uma pasta por conjunto de mudanças, com a cópia da
interface inteira, ou a versão numa subpasta da tecnologia; a primeira
guarda o domínio de cada versão, mas a saída traz o domínio, igual em
todas as tecnologias, e as duas mudam a profundidade e, com ela, os
caminhos relativos, que entram na saída (falha o terceiro).
Em vez de: a cópia dos cenários em cada pasta, como o autor propôs em
10/11/2026, para lê-los junto do código; os mesmos cenários ficariam
em cada pasta que tem a mudança, e as cópias teriam de se conferir
umas com as outras.
Em vez de: só a viscosidade de repetição, como Bayrak et al. (2017, p.
466-467), que limitam a medida a ela porque a de efeito dominó é mais
difícil de examinar; é mais simples, mas um rótulo só esconde uma das
duas quando elas andam em sentidos opostos (falha o segundo).
Em vez de: a menor saída que passa no teste de conformidade e nas
capturas, sem outra restrição; é a regra mais simples de declarar, mas
pode premiar um atalho que a documentação não recomenda e medir a
engenhosidade de quem escreveu (falha o terceiro).
Em vez de: a saída na forma que a documentação descreve, sem buscar a
menor; fica mais perto do código real, mas, onde a documentação admite
duas formas, o número depende de quem escreveu (falha o terceiro).
Em vez de: a mudança também sobre o código da primeira rodada no Web
Component (até 05/12/2026), a coluna de origem do passo ao Web
Component com Effect; teria a mudança numa terceira tecnologia, mas,
sem esse passo, nenhuma coluna nova a refaz noutra notação, e ela
ficaria sem comparação (falha o primeiro; decisão do autor de
05/12/2026).

Custo: 4 versões sobre o código da primeira rodada (duas interfaces e
duas tecnologias) e 10 na segunda (uma em cada uma das cinco colunas
novas das duas interfaces), com 14 saídas do `git diff` lidas só na
viscosidade e um registro da ordem para cada uma; uma pasta por versão
dá 44 pastas, contra 30 com uma por implementação (as 20 da primeira
rodada e as 10 colunas novas da segunda), e o teste de cada versão
pede código novo, que divide os testes de hoje na parte que executa e
nos módulos de cenários e escolhe os módulos pelo nome da pasta; se as
pastas não bastarem,
o código vai a um repositório git à parte, como artefato da pesquisa;
o Contador, o Login com
Quarentena e a Planilha ficam sem rótulo de
viscosidade; a volta empurrada tem as sete saídas curtas e quase
iguais entre si, 248 linhas em `src/`, contra 798 da quarentena, e os
rótulos da Reserva têm pouco a mostrar; a viscosidade não diz se cresce com o programa, e o
código que cresce vai aos trabalhos futuros da conclusão; a ordem
registrada é a de quem implementou, um caminho entre outros, e a relação entre os
objetivos indica a ordem sem dar a ótima (Roast e Siddiqi 1996, p. 5);
outro desenho do programa muda a conta, como o Prolog de 13 a 9
inserções ou trocas de linha (p. 7), e "o menor que se achou" não prova
que é o menor possível; a mudança não se refatora: escreve-se na
notação nova, por quem já sabe que ela vem, como na coluna de origem;
no corte, a mudança
feita sobre o código da primeira rodada sai com o Solid da primeira,
mas fica no React (ordem de corte do ADR 0029).

Fontes: `tmp/revisao/2026-11-05-elos-da-cadeia/elo-4.md`, decisões 1 e
3, `elo-5.md`, decisões 1 e 4 e as decisões de 08/11/2026, e
`elo-6.md`, decisão 5 (fora do git);
`tmp/revisao/2026-11-05-elos-da-cadeia/buscas/elo4/` (fora do git), as
buscas de 06/11/2026; Blackwell e Green (2003, p. 115); Green e Petre
(1996, p. 162); Roast e Siddiqi (1996, p. 5, 7 e 9), em
`acervo/candidatas/2026-11-05-lacuna/roast1996-formally-assessing-modifiability.pdf`;
Prechelt et al. (2001, p. 1135), Vokáč et al. (2004, p. 151) e
Ammerlaan et al. (2015, p. 505); Bayrak et al. (2017, p. 466-467); Kiss (2014, p.
47); `docs/duas-comparacoes.md`; ADR 0029 e ADR 0048.
