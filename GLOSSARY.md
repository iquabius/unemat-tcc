# TCC: modelos de programação de interfaces gráficas

Trabalho de conclusão que compara modelos de programação de interfaces
gráficas, do imperativo ao declarativo, pelas Dimensões Cognitivas de
Notações, aplicadas à notação com que cada tecnologia os escreve, com as
mesmas interfaces implementadas no Web Component, no Lit, no React e no
Solid, em três rodadas. Texto em
`texto/`, código em `interfaces-graficas/`, decisões em `docs/adr/`,
definições e fontes dos termos em `docs/paradigma-modelo-e-notacao.md`.

## Language

**Modelo de programação**:
Um modo de coordenar evento, estado e tela, que o trabalho compara pela
notação de cada tecnologia e que aplica conceitos de um ou mais
paradigmas: as técnicas e os princípios de projeto tornados possíveis
por um modelo de computação (Van Roy e Haridi, 2004). Cada modelo de
programação combina um modo de orquestração, do evento ao estado, com um
de propagação, do estado à tela, e cada modo tem um grau entre o
imperativo e o declarativo: o Web Component, com a orquestração por
atribuição e a propagação manual, é imperativo nos dois eixos; o React,
imperativo na orquestração e declarativo na propagação; o React com RxJS,
declarativo nos dois (ADR 0021).
_Avoid_: o imperativo por atualização manual, o declarativo por
re-renderização e o declarativo por atualização granular (os nomes até
2026-10-30: o adjetivo valia para a propagação só, e o Solid, declarativo
nela, é imperativo na orquestração, Bahr, 2025, p. 25); "modelo" sozinho (o modelo de computação, o de execução de uma
tecnologia e o de componente são outros); notação para o que se compara;
paradigma; abordagem; estilo; arquitetura (MVC e MVU organizam a
aplicação); reativo fino, reativo granular ("reativo" só nomeia termos das
fontes revisadas por pares e das dissertações, como a PR); notação de
coordenação e notação da estrutura da tela (os dois eixos de 2026-10-03);
imperativo com *callbacks* (nome até 2026-10-14: designava o mecanismo do
evento, que o React também usa, Sperber e Schlegel, 2025); imperativo
sozinho (lê-se como o paradigma)

**Notação**:
A forma escrita de um modelo de programação numa tecnologia, própria de
cada uma e que muda com as abstrações dela, e não com a linguagem: as
palavras e os sinais
com que o programador escreve, no código-fonte da aplicação, o
tratamento dos eventos, o estado, os valores derivados dele e a tela que
os mostra. É o que as DCs avaliam (Green e Blackwell, 1998; Blackwell e
Green, 2003), e uma diferença entre modelos de programação só conta
numa DC quando aparece nela (ADR 0021).
_Avoid_: notação para o modelo de programação (o Web Component com
*signals* e o Solid, como o Lit e o React, são um modelo e duas
notações); sintaxe (a notação
inclui a estrutura que a forma deixa à vista); "notação de interface
gráfica" (é do código, não da tela)

**Sinal escrito**:
O que se lê no código-fonte de uma implementação, como uma palavra, um
operador ou uma chamada, e em que aparece uma diferença entre duas
notações. A análise atribui cada diferença a uma DC pelo sinal escrito e
diz em que balde ele está, na orquestração, na propagação, na montagem
da tela ou no modelo de componente, mas a causa, entre o modelo de
programação e a tecnologia, sai do contraste nos dois passos, e não do
lugar (ADR 0021).
_Avoid_: sinal para o *signal* do Solid e do Web Component com *signals*
(a abstração); impressão de leitura sem o trecho que a mostra; a ligação
entre a coordenação e a montagem como balde

**Montagem da tela**:
A parte da notação que escreve quais elementos a tela tem, em que
hierarquia e com que textos, e não a aparência, como o *layout*, que
diz onde eles ficam (ADR 0041): HTML num texto, com `createElement` nas partes repetidas
(Web Component e Web Component com *signals*), JSX (React, Solid),
*template* `html`, com `map` nas partes repetidas (Lit). É um dos
quatro baldes em que a análise situa o sinal escrito, ao lado da
orquestração, da propagação e do modelo de componente, e o Lit e o
React diferem nela dentro do mesmo modelo de programação (ADR 0021).
_Avoid_: o buraco que lê o estado e a condição que decide que
elementos existem como montagem (na linha da tela, são propagação; a
tag, também a de dentro da condição, e a lista constante são
montagem); estrutura da tela como notação à parte; sintaxe da tela; marcação
(não cobre `createElement` nem Compose); *layout* para a montagem (no
JavaFX os dois se escrevem juntos, em código; na web, não)

**Aparência**:
O que a tela mostra além dos elementos e dos textos: cores, fontes,
tamanhos e o *layout*. Fica no CSS comum a todas as tecnologias de uma
interface, fora da notação; só o valor que depende do estado, como uma
posição calculada, entra na notação (ADR 0041).
_Avoid_: estilo sozinho (o estilo orientado a eventos e o estilo do
código são outros; fica "folha de estilo" para o arquivo CSS); visual;
*design*

***Layout***:
A parte da aparência que dispõe os elementos na tela: a ordem, o
alinhamento, o espaçamento, as linhas e as colunas. Na web se declara no
CSS, em todas as tecnologias; no Java no *desktop*, se escreve em código,
com contêineres como o `HBox` (Kiss, 2014).
_Avoid_: montagem (a montagem diz quais elementos há); leiaute;
disposição como termo à parte

**Interface**:
Uma das cinco interfaces gráficas especificadas que todas as implementações
seguem: Contador, Reserva de Passagem, Login com Quarentena, Placar ao
Vivo e Planilha (ADR 0002; o conversor de moedas saiu da análise em
2026-10-22, e a Busca com Sugestões e o Desenhador de Círculos, em
2026-11-09). O nome leva maiúscula em cada palavra, menos no artigo e na
preposição (decisão do autor em 2026-10-31), e, onde "a interface"
puder ser qualquer interface gráfica, leva o nome ("a interface da
Reserva de Passagem") ou o número ("as cinco interfaces") (decisão do
autor em 2026-10-14).
_Avoid_: "a interface" para o domínio (fica no plural ou com "gráfica":
"programar interfaces gráficas", decisão do autor em 2026-10-14);
"planilha" em minúscula para a interface (em minúscula, é a planilha
eletrônica em geral, "o modelo da planilha eletrônica", decisão do
autor em 2026-10-24); tarefa (o termo do 7GUIs e de Sim et al., 2003, até 2026-10-14:
colide com a tarefa do bd e com a *task* das DCs, o que se faz com a
notação, que no trabalho seria cada mudança da segunda rodada, Blackwell
e Green, 2003, p. 107);
Circle Drawer (o nome do 7GUIs, usado até 2026-10-31; o nome traduzido,
como os das outras interfaces, por decisão do autor);
a maiúscula só na primeira palavra do nome (até 2026-10-31);
caso e estudo de caso (o estudo de caso é um método que o trabalho não
adota, embora Kiss, 2014, chame cada item de *case study*); problema (o de
Erdweg et al., 2015, e de Nanz et al., 2013: colide com o problema de
usabilidade e o de pesquisa, e pede "solução" no lugar de implementação);
programa; exemplo; cenário; interface em texto corrido para o tipo da POO
(escreve-se a palavra-chave em código: o tipo `Reserva`, declarado com
`interface`); interface para a API; Formulário e Dados ao Vivo para a
Reserva de Passagem e o Placar ao Vivo (nomes até 2026-10-19:
"Formulário" colide com a biblioteca de formulário, e "Dados ao Vivo"
não diz que dados são); conversor de câmbio para o conversor de moedas
(até 2026-10-19: vinha do título da tarefa do bd, e não de uma decisão;
"conversor de moedas" é o nome comum da ferramenta e o *currency
converter* de Kiss, 2014, p. 21, nota 10); planilha do orçamento para a
Planilha (até 2026-10-19: o orçamento do mês é o tema dela, e não o
nome)

***Benchmark* de notação**:
O conjunto das cinco interfaces, implementadas em cada tecnologia e
avaliadas pelas DCs: o *notational benchmark* de Kiss (2014, p. 114), na
definição de *benchmark* de Sim, Easterbrook e Holt (2003, p. 76), em que
as interfaces são a amostra de tarefas (*task sample*) e a avaliação é a
medida de desempenho, qualitativa e feita por uma pessoa (decisão do
autor em 2026-10-14; o rótulo do método está em
`docs/metodo-da-avaliacao.md`). O todo é "o *benchmark* de notação"; na
primeira menção do texto, o conjunto vem antes e o nome depois, como
aposto: "um conjunto de interfaces, um *benchmark* de notação" (decisão
do autor em 2026-11-03).
_Avoid_: *benchmark* de código; *benchmark* para uma interface só;
*benchmark* sozinho onde o leitor possa entender medida objetiva de
desempenho (Tichy, 2014); *benchmark* de notações; conjunto de
interfaces do *benchmark* (o *benchmark* já é o conjunto); "o conjunto"
sozinho, que se lê também como as implementações do núcleo

**Interface base**:
A Reserva de Passagem, o *Flight Booker* adaptado, a interface de que o
trabalho parte (ADR 0002).
_Avoid_: interface principal; tarefa base (até 2026-10-14); caso base

**Delineamento**:
O planejamento da pesquisa, com as formas de controle das variáveis
(Prodanov e Freitas, 2013): o que fica fixo, o que cada passo isola e o
que fica sem controle (`docs/delineamento.md`). Os controles dos passos
do núcleo estão no verbete Passo de controle, forma de controle e forma
recomendada.
_Avoid_: desenho (confunde-se com o desenho da tela); projeto (o projeto de
pesquisa é o documento de 2017)

**Passo de controle, forma de controle e forma recomendada**:
O passo de controle é a passagem a uma tecnologia a mais na mesma
célula, que separa o que a tecnologia muda do que o modelo de
programação muda, sem prometer uma causa única; no núcleo, só o do Lit
ao React (ADR 0013). A forma de controle é uma forma escrita que a
documentação da tecnologia não mostra (a forma recomendada é a que ela
mostra, como o `useReducer`) e que se escolhe para que os passos que
chegam à forma de controle e saem dela mudem uma coisa só (os
derivados no corpo do componente no React com RxJS, o *reducer* que
alimenta um *store* sem `reconcile` no Solid com mensagem e o mesmo
*reducer* no `scan`, no React e no Solid), e o par das duas formas é
deste trabalho.
_Avoid_: "controle" sozinho (colide com o controle de interface, o fluxo
de controle e a inversão de controle); controle artificial (a API é real,
e o artificial é a escolha); forma artificial; forma realista e forma
idiomática para a recomendada (o realismo e o idioma do ecossistema ficam
sem controle)

**Coordenação**:
A relação que o código de uma interface gráfica estabelece entre os
eventos, o estado e a tela, sem a montagem da tela, tema do trabalho,
dividida em dois eixos, a combinação de fluxos de eventos e o
gerenciamento de estado. Nas fontes de interface gráfica, coordenar
cobre os eventos (Meijer, 2012, p. 67; Bainomugisha et al., 2013,
p. 52:2) e os efeitos sobre o estado (Edwards, 2009, p. 925); juntar
os dois e dividi-los em dois eixos é do trabalho.
_Avoid_: coordenação para a montagem da tela; coordenação de eventos
(coordenar cobre também o estado, Edwards, 2009); orquestração para a
coordenação (a orquestração é um eixo do modelo de programação);
tratamento de eventos como eixo (é o vocabulário do imperativo);
coordenação como balde do sinal escrito (é o tema; os quatro baldes são
a orquestração, a propagação, a montagem da tela e o modelo de
componente, ADR 0021)

**Exigência de coordenação**:
O que uma interface exige do modelo de programação, em dois eixos, a
combinação de fluxos de eventos e o gerenciamento de estado: estado derivado (também
por um grafo que o usuário escreve e, na segunda rodada, nos dois
sentidos), assincronia, ciclo de vida de requisições, relógios, conexões e
envios, lista derivada (com a montagem dos itens na tela), estado
compartilhado, histórico e, na segunda rodada, o arraste, um gesto feito de
vários eventos do ponteiro (ADR 0002). É a perspectiva da programação,
enquanto o que a interface deve fazer é o requisito, e cada interface
tem uma proporção própria dos dois eixos, como a aplicação real que ela
reproduz.
_Avoid_: problema de coordenação (até 2026-10-14: "problema" fica para o
de usabilidade e o de pesquisa); requisito de coordenação (confunde-se com
o requisito de combinação de fluxos de eventos); padrão de interface; tratamento de eventos
(é o vocabulário do imperativo, e mediria os modelos de programação com
a régua de um); tempo de vida (até 2026-10-16: "ciclo de vida" é o
termo das documentações do Android e do React em português); assinatura e
assinar, para o *subscribe* (até 2026-10-16: "assinatura" se lê como
mensalidade de serviço, e a documentação do React em português diz
"inscrição" e "inscrever")

**Combinação de fluxos de eventos**:
O eixo da exigência de coordenação que junta no tempo fluxos de eventos de
várias fontes, como os das teclas digitadas e os das requisições de rede:
a espera depois da última tecla, o cancelamento, a ordem das respostas
(Banken, Meijer e Gousios, 2018, p. 753 e 758; Garnock-Jones, 2017,
p. 224-225; Meijer, 2012, p. 67 e 72; Meyerovich et al., 2009, p. 1, 4, 5 e 8).
_Avoid_: combinação de eventos (o nome até 2026-11-12; no processamento
de eventos complexos, é a formação de um evento complexo a partir de
eventos primitivos ou complexos, Espírito Santo, 2015, p. 7);
orquestração de eventos (o nome até 2026-10-30, quando
orquestração passou a nomear o eixo do modelo de programação: a
exigência é o que a interface pede, e a orquestração, como o código o
escreve); coordenação de eventos (coordenar cobre também o estado,
Edwards, 2009); em curso, para a requisição ou a tentativa que espera
resposta (até 2026-10-16: "em andamento" é a forma das telas
brasileiras); combinar no tempo, para o verbo da definição (até
2026-11-12: "juntar" segue o merge de Banken, Meijer e Gousios, 2018,
p. 753, e o mergeE de Meyerovich et al., 2009, p. 4, e não repete o
nome do termo); combinadores, para o eixo (são a forma de escrever das
bibliotecas de fluxos, Mogk, 2015, e servem aos dois eixos: o
`debounceTime` responde à combinação de fluxos de eventos, e o
`combineLatest` escreve um derivado da propagação)

**Gerenciamento de estado**:
O eixo da exigência de coordenação que diz quanto depende de cada estado:
os valores derivados e as partes da tela que mudam com ele, em quantos
sentidos, e se o histórico se guarda (o *management of state changes* de
Bainomugisha et al., 2013, p. 52:2; *state management* nos estudos sobre
React, RxJS e Redux, `docs/estado-eventos-e-complexidade.md`). A interface
pede, e a propagação diz como o código o escreve.
_Avoid_: gestão de estado; gerência de estado; propagação (é o eixo do
modelo de programação)

**Rodada**:
Uma das três etapas da avaliação, cada uma mais estreita que a
anterior, chamadas pelo ordinal (a primeira, a segunda e a terceira
rodada), que respondem, nessa ordem, à pergunta de pesquisa, a P1, e
às subperguntas P1.1 e P1.2 (ADR 0014). A primeira constrói as cinco
interfaces no núcleo e compara a propagação; a segunda muda o
comportamento, com funcionalidades e requisitos de combinação de fluxos de
eventos acrescentados a cada interface; a terceira refatora o Login e o Placar
ao Vivo na versão anterior à mudança comparada, a última da
segunda, um modo por passo, até o declarativo nos dois eixos, e cada
coluna nova faz a mudança comparada na notação dela (ADRs 0029 e 0050).
_Avoid_: o rótulo da pergunta para a rodada, em qualquer lugar (os
rótulos ficam para as perguntas, e o ordinal, para as rodadas);
vertente (até 2026-10-30, a refatoração da terceira rodada para
a biblioteca do ecossistema, que foi aos trabalhos futuros); fase (é do
roteiro); iteração (é do *snowballing*); rodada para
a passada da revisão do texto ou o ciclo de busca da revisão
bibliográfica (até 2026-10-26, "rodada de corte", "rodada sobre o diff" e
"rodada de busca", que davam à palavra três sentidos, dois deles no PDF);
"a rodada da P1", "a rodada da P2" e P2 e P3 para as rodadas (até
2026-10-13, quando as subperguntas passaram a P1.1 e P1.2 e "a rodada da
P1" ficou ambígua com a avaliação inteira); R1, R2 e R3 (rótulos de
2026-10-13, desfeitos no mesmo dia)

**Ciclo de busca**:
Cada vez que a revisão bibliográfica busca, faz a triagem e segue o
*snowballing* até não achar trabalho novo, chamada pelo ordinal: o
primeiro, o segundo e o terceiro ciclo. Dentro do ciclo, cada passo do
*snowballing* é uma iteração (Wohlin, 2014), e cada pesquisa numa base é
uma consulta.
_Avoid_: rodada (é da avaliação; "rodada de busca" até 2026-10-26); busca
para o ciclo inteiro (as buscas por palavras-chave e pela lacuna ficam
dentro dele); etapa (é o título do apêndice da revisão e a coluna das tabelas
dele)

**Passada**:
Uma leitura inteira de um bloco do texto, ou de um ramo, com um fim só:
a passada de corte, a passada sobre o `git diff` antes do commit, a primeira e
a segunda passada da checagem adversarial, a de cada revisão do ramo.
A passada do LaTeX (do LuaLaTeX, do pdflatex) é outra coisa, o termo
corrente do LaTeX: cada execução do motor sobre o `.tex`, das que o
latexmk repete enquanto os auxiliares mudam; o motor se nomeia na
primeira menção (decisão do autor de 2026-11-19).
_Avoid_: rodada (é da avaliação; "rodada de corte", "rodada sobre o
diff" e as rodadas da revisão do ramo até 2026-10-26); revisão sozinha
(serve também à bibliográfica e à do ramo)

**Revisão humana**:
A leitura em que o autor confere se o que os agentes de IA escreveram ou
corrigiram se sustenta na fonte citada, antes da aprovação; a checagem de
fatos automática a guia, apontando os trechos a ler com mais cuidado
(decisão do autor em 2026-11-01). O texto se lê no `git diff`, no Magit
ou no Cursor, no PDF do `latexdiff`, no Evince, ou impresso; o meio não
muda o que se confere.
_Avoid_: revisão manual ("manual" qualifica a escrita, como na
propagação manual); revisão sozinha (serve também à bibliográfica e à do
ramo)

**Texto não aprovado**:
O que o `git diff HEAD -- texto/` mostra no checkout principal: o que o
autor escreveu, ou pediu ao agente que editasse, e ainda não passou pela
passada sobre o `git diff` nem pelo aprovo dele (ADR 0023). O HEAD é o texto
aprovado; a parte que o autor escreveu, posta no índice antes das
correções do agente, é a versão do autor.
_Avoid_: rascunho (o nome até 2026-11-01, herdado dos arquivos de
sessão do agente em `tmp/`, sugere texto que o agente redige); texto não
revisado (a passada sobre o `git diff` não basta, falta o aprovo do autor);
texto do autor (o agente também edita o `.org`, a pedido do autor)

**Latexdiff ao vivo**:
O PDF do `latexdiff` do HEAD, ou de outro commit, contra a árvore de
trabalho, que o `bin/latexdiff-ao-vivo.sh` refaz a cada mudança salva
que vê no texto, no código das listagens ou no LaTeX, e abre no Evince:
contra o HEAD, mostra marcado o texto não aprovado dos capítulos e dos
apêndices, e pode marcar também o do capítulo commitado sem o `.tex`
reexportado. O que se marca à parte (as
figuras, as tabelas inteiras novas ou apagadas, as listagens, a
descrição de um verbete do glossário) e o que
muda sem marca, como as siglas, o resto de um verbete, a classe, os
estilos e as imagens, estão no `readme.org`, seção "Acompanhar o
latexdiff ao vivo".
_Avoid_: diff ao vivo (o nome até 2026-11-07: "diff" fica para o `git
diff`, o formato `.diff` e o nome do `latexdiff`)

**Pedido**:
O texto com que uma sessão abre outra ou chama um subagente: o que
fazer, onde, o que já se sabe e o que a sessão aberta commita e quando
(`AGENTS.md`, seção "Commits"; decisão do autor em 2026-11-08).
_Avoid_: brief e briefing (estrangeirismos; "brief" até 2026-11-08);
instruções (o nome nas skills de 2026-11-02 a 2026-11-08, que esbarra
em "instruções para agentes", o `AGENTS.md`)

**Função pura**:
A função que, chamada com os mesmos argumentos, dá sempre os mesmos
resultados, como a função matemática, e não muda (Van Roy, 2009, p. 26).
Não tem estado, que introduz o tempo no programa.
_Avoid_: função matemática, como sinônimo (é a origem da ideia, não o
termo); "sem efeito colateral" como a definição (a única fonte lida que
o diz, Hughes, 1990, p. 2, o põe no resumo de costume da PF, feito de
ausências, que para ele diz o que ela não é)

**Função de ordem superior**:
A função que recebe outra como argumento (Van Roy e Haridi, 2004,
p. 177) ou a devolve como resultado, o que eles chamam de instanciação,
uma das técnicas da programação de ordem superior (p. 178). A função
que recebe um *callback* é sempre de ordem superior, mas o próprio
*callback* pode não ser, e uma função de ordem superior pode nunca ser
*callback*: a `compose`, que recebe duas funções e devolve outra, é de
ordem superior, e passa a ser *callback* quando outra função a recebe
para chamar.
_Avoid_: *callback* (é o papel da função passada); função de alta ordem

**Callback**:
A função passada como argumento a outra, que deve chamá-la, logo ou mais
tarde (Gallaba et al., 2015, p. 2). É o papel da função numa chamada, e
não um tipo de função: a `formatarPreco` passada ao `map` é *callback*,
e o `map`, que a recebe, é de ordem superior. É síncrono quando a função
que o recebe o chama antes de retornar, e assíncrono quando a chamada
fica para depois (Gallaba et al., 2015, p. 2).
_Avoid_: função de ordem superior (é a que recebe o *callback*); função
de retorno, retorno de chamada

**Estado**:
O que introduz no programa uma noção abstrata de tempo, que a função
matemática, chamada com os mesmos argumentos, não tem; o estado com nome
é uma sequência de valores no tempo com um nome só (Van Roy, 2009,
p. 26-27). No programa que trata eventos, é o que
ele guarda sobre os eventos anteriores e consulta, junto com o evento que
chega, para calcular a saída; cada evento pode alterá-lo (Benveniste et
al., 2003, p. 65). No imperativo, é implícito e se altera
por comandos, e por isso a ordem dos comandos importa; no declarativo,
não há estado implícito (Hudak, 1989, p. 361). Na interface, determina a
aparência e o comportamento da tela (Oney, Myers e Brandt, 2012, p. 230).
_Avoid_: memória (é a do computador); *statefull*

**Alteração de estado**:
O que um evento faz ao estado da interface: o *callback* ou o *setter*
grava um valor novo, a função `update` devolve o estado seguinte, ou o
estado se define de novo sobre o fluxo de eventos; o modo de escrevê-la é
o eixo da orquestração. Os valores derivados e a tela se atualizam
depois, pelo programador ou pelo ambiente de execução: o evento altera o
estado, e a atualização o leva à tela.
_Avoid_: mudança de estado (o estado se altera; mudança é o objetivo que
o código ou a especificação cumpre); atualização do estado (atualização é
a dos derivados e da tela); modificação (a atividade das DCs)

**Função atualizadora**:
A função que o *setter* recebe no lugar do valor novo e que devolve o
estado seguinte a partir do anterior, no React e no Solid, como a que o
`setSituacao((atual) => ...)` do React do Login recebe; é a tradução do
*updater function* na referência do `useState` em pt-br.react.dev.
_Avoid_: função de atualização (a forma da documentação antiga do React
em português; textos brasileiros, como os da Alura e do Hora de Codar,
chamam o próprio *setter* de "função de atualização de estado", e a
atualização é a dos derivados e da tela)

**Atualização**:
O que leva uma alteração de estado aos valores derivados e à tela: na
propagação manual, o programador a escreve; nas outras, o ambiente de
execução a faz. O modo de escrevê-la é o eixo da propagação.
_Avoid_: atualização para o estado (alteração de estado);
re-renderização para toda atualização (é a do React e do Compose)

**Propagação**:
O eixo do modelo de programação que diz como se escreve a dependência dos
valores derivados e da tela em relação ao estado. Quatro modos: manual, em
que o programador escreve a atualização, o imperativo; por
re-renderização, em que o código em que se escreve o derivado roda de
novo a cada renderização, e o derivado é uma constante no componente;
granular, em que esse código não roda de novo a cada renderização, e
o derivado tem marca própria (`createMemo`, `computed`, `$derived`) ou
se escreve numa função, que roda quando é lida; e por
combinadores, em que a dependência se escreve com operadores sobre
fluxos que nomeiam as fontes. Os três últimos são declarativos, e a
re-renderização e o granular têm o mesmo grau: diferem no tipo, pela
releitura do derivado, e a implementação que relê em algum ponto fica
na re-renderização (ADR 0049). A família de sinais é o que a coluna
deixa à vista, e a marca da leitura (a chamada, o `.value` ou nenhuma),
efeito da linguagem hospedeira. Os nomes são os das documentações (ADR
0021), e "por combinadores" vem da interface de combinadores das
bibliotecas de PR, em que o derivado se escreve com funções como `map` e
`lift` (Mogk, 2015, seção 2; Lima, 2024, p. 28-30, que põe o Rx entre
os combinadores de eventos). É a *change propagation* da PR
(Bainomugisha et al., 2013).
_Avoid_: atualização para o eixo (a atualização é o que a propagação leva
à tela); gerenciamento de estado (é o eixo da exigência de coordenação)

**Orquestração**:
O eixo do modelo de programação que diz como se escreve o caminho do
evento ao estado. Quatro modos: por atribuição, o *callback* que atribui
ou chama o *setter*, e sequencial, o código que espera os eventos em
ordem, os dois imperativos; por mensagem, tratada por uma função `update`
pura, e por acumulação, o estado definido sobre o fluxo de eventos, sem
*setter*, os dois declarativos.
_Avoid_: alteração para o eixo (a alteração de estado é o que a
orquestração produz); combinação de fluxos de eventos (é o eixo da
exigência de coordenação, que se chamou orquestração de eventos até
2026-10-30 e combinação de eventos até 2026-11-12)

**Funcionalidade**:
O que a segunda rodada acrescenta a uma interface e muda o que o
usuário percebe ou pode fazer, por qualquer sentido ou tecnologia
assistiva: a lista de contadores do Contador, mas também o foco que se move
ou a mensagem anunciada ao leitor de tela (requisito de acessibilidade,
com o critério da WCAG).
_Avoid_: *feature*; recurso; "o que o usuário vê" (exclui quem não vê a
tela); requisito não funcional para a acessibilidade

**Requisito de combinação de fluxos de eventos**:
O que a segunda rodada acrescenta a uma interface e deixa as cenas
iguais, mudando como se combinam fluxos de eventos de várias fontes, como a
espera de 300 ms do filtro dos jogos no Placar ao Vivo.
_Avoid_: requisito de orquestração (o nome até 2026-10-30: a orquestração
é o modo de escrever, e o requisito é o que a interface pede); requisito
de combinação de eventos (o nome até 2026-11-12, com o do eixo);
requisito não funcional (a mudança é de comportamento)

**Limpeza ao sair da tela**:
Regra comum da primeira rodada: quando a interface sai da tela, ela
encerra o que iniciou (relógios, conexões, requisições, ouvintes), e o
teste de conformidade confere que nada sobrou. Quem a viola deixa um
vazamento: o ouvinte, o relógio ou a inscrição que fica depois que o
componente sai do DOM segura o que capturou e impede o coletor de
recolhê-lo (Vilk e Berger, 2018, p. 15; Shahoor et al., 2023); para as
conexões e as requisições, a fonte é só a documentação de cada tecnologia.
_Avoid_: "nada vivo depois de sair da tela" (decalque de *alive*);
descarte (tradução automática de *dispose*); desmontar sozinho
(vocabulário do React); tarefa órfã (tarefa é a do bd); assinatura (é
inscrição, como em "Exigência de coordenação")

**Página comum**:
O módulo em TypeScript puro, `interfaces-graficas/pagina.ts`, que hospeda
a interface em todas as tecnologias: monta-a no contêiner e a tira da página
pela rota do hash, para o teste conferir a limpeza ao sair da tela. A
interface montada nela é a ilha, no sentido da arquitetura de ilhas, e
cada implementação só traz o gancho de montagem, o par montar e desmontar
no idioma da tecnologia (ADR 0043).
_Avoid_: esqueleto (nome da tarefa até 2026-10-24: sugere um visual, que
a página não tem); roteador como nome do módulo (o hash é o mecanismo, e
não o papel); desmontar para a limpeza (é "sair da tela")

**Ecossistema**:
As bibliotecas que a comunidade de uma tecnologia usa junto dela.
_Avoid_: ecossistema para as ferramentas de *build*, teste ou edição;
ecossistema para a API da plataforma (a validação de restrições, o FACE),
que é o que a tecnologia traz desde a primeira rodada

**Ambiente de execução**:
A parte da tecnologia que, em tempo de execução, faz as atualizações que o
código declara (o *runtime*).
_Avoid_: ambiente sozinho; ambiente para o sistema de edição das DCs
(ambiente de edição, Green e Blackwell, 1998)

**Plataforma**:
O ambiente em que a interface roda e cujas APIs uma tecnologia usa. A
análise fica na web, em TypeScript; o Android e o desktop ficam para os
trabalhos futuros (ADR 0001).
_Avoid_: plataforma para o *framework*; replicação para o Android (nome de
2026-09-26, trocado em 2026-10-09); porte para o domínio de outra
plataforma (é o domínio dela, na linguagem dela)

**Tecnologia**:
O que uma implementação usa para escrever a interface no navegador: a
plataforma e as bibliotecas em que se escreve um dos eixos do modelo de
programação, tomadas juntas, como o Web Component (só a plataforma) e o
React; fora da web, as Views, o Compose, o Swing e o JavaFX. A biblioteca
de um passo não troca a tecnologia: o React com RxJS é o React, e o Web
Component com Effect é o Web Component (decisão do autor em 2026-11-04;
o Effect entrou no lugar do Effection em 2026-11-06). Em cada uma, um ou
mais modelos de programação se escrevem numa notação própria: no React, a orquestração se escreve por atribuição
(`useState`) ou por mensagem (`useReducer`) sem biblioteca a mais, e a
implementação se nomeia então também pelo modo ("o React com
`useReducer`"). A documentação classifica cada peça como biblioteca,
*framework*, *toolkit* ou plataforma, e o texto usa essas categorias só
para descrevê-la.
_Avoid_: biblioteca, *framework* ou *toolkit* como nome genérico (o
React se diz "library", o Solid, "framework", e o *framework* do React é
o Next.js, *full-stack*); *stack* e pilha (anglicismo; pilha é a
estrutura de dados); "impõe um modelo de programação" (até 2026-10-30)
e "torna possível um modelo de programação" (até 2026-11-04), porque
quem o torna possível é o modelo de computação;
variante
(as do Android são tecnologias como as da web); tecnologia nativa (no
Android, nativa é a interface do sistema, e as duas são)

**Categoria**:
A classe em que se põe uma tecnologia por um critério. O trabalho usa dois
critérios, independentes: o modo de coordenar evento, estado e tela, que dá
o modelo de programação, o que se compara (cada coluna da tabela-síntese é
uma categoria, e não um artefato); e o controle entre a aplicação e o
código reutilizado, que dá biblioteca, *framework* ou *toolkit* (Fayad e
Schmidt, 1997), com que a documentação classifica o produto. Essas
palavras classificam a tecnologia, e não a nomeiam: o nome é React ou
Solid.
_Avoid_: nomear para a categoria (o nome é o da tecnologia, ou o que o
trabalho dá a cada modelo de programação: "atribuição × manual" é o nome
de uma categoria); rotular para a categoria ou para o
nome dela (o rótulo é o valor que se atribui a um item, como /mantida/ na
tabela-síntese ou a classificação do método)

**Biblioteca**:
Código reutilizável que a aplicação chama, sem lhe ceder o controle
(Fayad e Schmidt, 1997): o React, como a documentação dele se chama, e
o RxJS da terceira rodada. A definição falha quando a biblioteca
recebe funções da aplicação: o React chama os componentes.
_Avoid_: biblioteca para o que se compara (modelo de programação) ou como
nome genérico das tecnologias

***Framework***:
Aplicação semicompleta e reutilizável que chama o código da aplicação, a
inversão de controle (Johnson e Foote, 1988; Fayad e Schmidt, 1997): o
Solid se apresenta assim.
_Avoid_: *framework* como nome genérico das tecnologias; arcabouço

***Toolkit***:
Na interface gráfica, a coleção de *widgets* entre o sistema de janelas e
a aplicação, que chama as rotinas da aplicação (Myers, 1991; Myers, 1994):
o Compose se apresenta assim.
_Avoid_: *toolkit* como sinônimo de biblioteca; kit de ferramentas

**Implementação**:
Uma interface numa tecnologia: na primeira e na segunda rodada, as cinco
interfaces em cada tecnologia do núcleo; na terceira, o Login e o Placar
ao Vivo refatorados para outra célula do modelo de programação
(ADRs 0013 e 0029).
_Avoid_: versão (é o nó do grafo, com um conjunto de mudanças), exemplo;
solução (pede "problema" para a interface)

**Versão**:
Uma interface numa coluna, com um conjunto das mudanças da segunda
rodada: um nó do grafo das versões da interface, nomeado pela coluna e
por esse conjunto, como "o React em {reconexão, bolão}" (decisões do
autor em 2026-11-08). Cada versão é uma pasta, com o teste dela, e cada
comparação sai do `git diff --no-index` entre duas versões (ADR 0050).
_Avoid_: número de versão (v1.0, v2.1: a versão em {filtro}, feita
sobre o código da primeira rodada, fica fora da linha, e o corte
desloca os números); implementação para cada nó (a implementação é a
interface numa tecnologia ou numa coluna nova, e as versões são os nós
dela no grafo); commit ou ramo por versão (ADR 0050)

**Núcleo**:
As tecnologias que a análise lê nas três rodadas, o Web Component, o
Lit, o React e o Solid, com os passos da terceira rodada, em que cada
passo muda no máximo um modo de um eixo do modelo de programação (ADR
0013). As implementações do núcleo, em
`interfaces-graficas/<interface>/nucleo/`, são as que a análise pelas
DCs lê, e as de `reserva/`, a pasta opcional ao lado, quando houver,
ficam de fora (ADR 0025).
_Avoid_: cadeia de pares (o desenho até 2026-10-30, com cinco
tecnologias em fila); conjunto analisado para as implementações do
núcleo (o nome até 2026-11-03, que não dizia conjunto de quê);
recorte da análise (o recorte é o da pesquisa, ADR 0014); escopo;
amostra (a amostra de tarefas são as interfaces do *benchmark* de
notação)

**Passo**:
A passagem de uma implementação para a seguinte, a partir de outra que já
existe, que muda no máximo um modo de um eixo (ADR 0013). O quadrado é
o conjunto de seis implementações que cruza dois modos da propagação,
a re-renderização do React e o granular do Solid, com três da
orquestração, por atribuição, por mensagem e por acumulação, e lê se a
diferença num eixo depende do modo no outro; a escada, os passos
seguidos num eixo só.
_Avoid_: par para o passo do núcleo (o par é o de duas tecnologias da
cadeia de pares, até 2026-10-30); vertente (a refatoração para a
biblioteca do ecossistema, até 2026-10-30); espelho (o lado do quadrado
nos esboços de 2026-10-29 e 2026-10-30)

**Código autoral**:
O código que o autor escreveu à mão no CodeSandbox, em *sandboxes* como
o `cronometro-com-rxjs-5`, antes das implementações que os agentes de IA
geraram a partir de alguns deles, guardado como registro em
`interfaces-graficas/autorais/` (ADR 0025).
_Avoid_: implementação autoral (sugere que passa pelo teste e pelas
capturas); referência (é o tipo de nota de `docs/`); original

**Domínio**:
As regras de uma interface que não dependem da tela (datas, mensagens,
servidores simulados, fontes de dados, a cotação, a análise e a avaliação
das fórmulas), compartilhadas pelas implementações. A propagação da
Planilha fica em cada implementação, porque escrever uma alteração de
estado é parte da notação, a regra do ADR 0010.
_Avoid_: lógica de negócio e regras de negócio, que pressupõem um negócio:
a validação de datas da Reserva de Passagem não é regra de negócio de
ninguém (a *business logic* de Karagkasidis, 2008, é o domínio aqui)

**Teste de conformidade**:
As verificações da especificação de uma interface, executadas contra cada
implementação; cada item é uma verificação, com o nome de um cenário.
_Avoid_: rotina (o nome até 2026-10-11); roteiro e roteiro de teste (o
roteiro é o plano de trabalho)

**Especificação**:
O que todas as implementações de uma interface seguem, escrito em
requisitos e cenários no OpenSpec (*spec*); a viva é a de agora, com as
mudanças já arquivadas (ADR 0030).
_Avoid_: capacidade (*capability*, o nome do OpenSpec para o que a
especificação descreve, que aqui é sempre uma interface); README como
especificação (é a apresentação da interface)

**Requisito**:
Uma regra da especificação, que a interface deve cumprir, com um ou mais
cenários. É o que se decide ao desenhar a interface, como na engenharia de
software; o que ela pede ao modelo de programação é a exigência de
coordenação.
_Avoid_: requisito sozinho para o que a segunda rodada acrescenta (funcionalidade ou
requisito de combinação de fluxos de eventos); restrição, que só o 7GUIs usa

**Cenário**:
Um exemplo de um requisito, com o estado de partida, a ação e o
resultado, que o teste de conformidade confere numa verificação de mesmo
nome.
_Avoid_: cena (o estado a capturar); cenário como sinônimo de interface;
caso de teste

**Mudança**:
Um objetivo que começa falso e termina verdadeiro, no código ou na
especificação; a versão nova é o que cada tecnologia escreve para
cumpri-lo.
Os casos têm nome: a mudança entre rodadas, cada funcionalidade e
requisito de combinação de fluxos de eventos da segunda rodada; a mudança dentro de
uma rodada, que edita a especificação direto; a mudança no OpenSpec
(*change*), que se propõe e se arquiva, a entre rodadas e a especificação
de uma interface nova (ADR 0030); a refatoração, em que o comportamento
fica igual; e a mudança comparada, a última da segunda rodada no Login
e no Placar ao Vivo (a quarentena e o filtro dos jogos),
feita também sobre o código da primeira rodada e em cada coluna nova da
terceira, em que a viscosidade se lê (ADR 0050; o nome, decisão do autor
em 2026-11-09). É o termo da engenharia de software em português para
*change* (gerência de mudanças, análise de impacto de mudanças) e o da
viscosidade, "resistência à mudança" (`docs/paradigma-modelo-e-notacao.md`,
seção "Mudança, alteração e modificação"; `docs/duas-comparacoes.md`,
cuidados "Mudança" e "A refatoração como mudança").
_Avoid_: alteração (é a do estado; o Git, o VS Code e o GitHub em
português chamam assim o que entra num commit, e o trabalho diz commit);
modificação (a atividade das DCs); acréscimo (não cobre a refatoração da
terceira rodada); proposta para a mudança inteira (a proposta é o
documento do porquê); versão (é o nó do grafo, e a mudança, a aresta);
mudança para o que se escreve numa tecnologia (é a versão nova dela); mudança para o que acontece com a
diferença entre rodadas. O estranho não é o substantivo, e sim o que o cerca: "onze mudanças,
acrescentadas uma por commit" (mudança acrescentada), que virou "feitas";
"os nomes da mudança entre rodadas", que virou "o que acontece com a
diferença de uma rodada a outra" (2026-10-13); última mudança e mudança
medida para a mudança comparada (a primeira diz a posição na ordem, e
não o papel; a segunda sugere número; os nomes até 2026-11-09); a volta
de X e a mudança refeita (os nomes de trabalho até 2026-11-08, quando a
mudança ainda se tirava do código refatorado antes de se refazer)

**Delta spec**:
A parte de uma mudança que diz, requisito a requisito, o que se
acrescenta, muda, retira ou renomeia na especificação viva; arquivada, ela
se funde na especificação.
_Avoid_: diff da especificação; especificação parcial

**Roteiro**:
O plano de trabalho do TCC no Beads: as fases, os épicos e as tarefas do bd.
_Avoid_: roadmap; beads como nome do plano (Beads é a ferramenta); roteiro
para as verificações de uma interface (teste de conformidade)

**Marco**:
Um ponto do texto que o autor nomeia para mostrar, numerado como `v0.N`,
com o nome, a data e os PDFs dele (ADR 0024). No git, cada marco é uma tag
anotada; a palavra `tag` fica para os comandos e para o objeto do git.
_Avoid_: tag para o marco na prosa (até 2026-11-05); etiqueta; marca (é a
da revisão do ramo); fase (é do roteiro, e uma fase pode ter vários marcos)

**Cena**:
Um estado da interface a capturar, com o mesmo nome em todas as
tecnologias.
_Avoid_: cenário (o exemplo de um requisito, que o teste confere)

**Captura**:
A imagem de uma cena numa implementação, idêntica entre as tecnologias.
_Avoid_: screenshot, print

**DC**:
Dimensão Cognitiva de Notações (Green, 1989; Blackwell e Green, 2003). O
trabalho percorre as 14 canônicas em cada rodada (ADR 0017): nível de
abstração, proximidade de descrição, consistência, concisão, operações
mentais difíceis, dependências ocultas, expressividade de papel, notação
secundária, viscosidade, propensão a erros, compromisso prematuro,
avaliação progressiva, visibilidade e provisoriedade.
_Avoid_: critério, métrica; expressividade sozinha (confunde-se com o
poder de expressão da linguagem, Kiss, 2014, p. 98)

**Usabilidade**:
A da notação: as propriedades dela que pesam quando o programador entende
e muda o programa, o que as DCs descrevem, sem que ela seja simplesmente
melhor ou pior, porque o quanto serve depende do uso (Green e Petre, 1996,
p. 134); o que ela facilita ou dificulta numa atividade dita é a
adequação à atividade. A usabilidade da interface que o programa produz,
inclusive a *affordance* e o *signifier* de Norman, fica fora do
trabalho, como em Kiss (2014, p. 5).
_Avoid_: usabilidade sozinha onde o leitor possa entender a da tela;
ergonomia; o quanto ela facilita, sem a atividade (a definição até
2026-11-07)

**Avaliação**:
O ato de aplicar as DCs ao código das implementações, feito pelo autor,
dimensão a dimensão e em cada rodada, sem participantes: uma avaliação
analítica, feita por especialista (Blandford e Green, 2008), como a de
Kiss (2014). Descreve a posição de cada notação em cada DC, sem dizer
qual é melhor, porque as dimensões "are not good or bad in themselves"
(Blackwell e Green, 2003); o que a posição facilita ou dificulta numa
atividade fica à parte, na adequação à atividade. Comparar fica para o
objetivo e para a análise.
_Avoid_: juízo; análise (a seção que compara os modelos de programação);
avaliação para o que ela encontra (posição); avaliar no lugar de
comparar (ADR 0014); *feature analysis* e triagem de Kitchenham (1996),
que saíram em 2026-10-08

**Posição**:
Onde um modelo de programação fica numa DC, pela notação de cada
tecnologia, com a interface de onde vem a evidência: o que a avaliação diz
dele na dimensão, "how it lies on each dimension" (Blackwell e Green,
2003). É a célula da tabela-síntese, salvo onde ela leva a marca
"dividida", quando duas interfaces apontam em sentidos opostos, que
não é posição (ADR 0017). Da primeira rodada para a segunda, a
posição sobe, desce ou fica igual, e a diferença entre os modelos na DC
fica mantida, ampliada, reduzida, anulada, invertida ou surgida. Na
terceira, a posição se compara com a da coluna de que o passo parte, e
a diferença, entre os lados do quadrado com a mesma orquestração (ADR
0017). Subir não é melhorar: nenhuma dimensão é boa ou má em si.
_Avoid_: conclusão (o termo até 2026-10-14; fica para o uso comum e para o
capítulo); veredito e juízo (dizem qual é melhor); aumenta e diminui para
a posição (rótulos até 2026-10-14); resultado (nome do capítulo 4);
interação para o que acontece com a diferença entre rodadas (termo da
estatística, que o trabalho não testa); mudança entre rodadas para o que
acontece com a diferença (a mudança entre rodadas é cada funcionalidade e
requisito da segunda rodada, verbete Mudança)

**Perfil**:
O conjunto das posições de um modelo de programação nas 14 DCs, a coluna
da tabela-síntese; comparável ao perfil que cada atividade pede (Green e
Petre, 1996; Blackwell e Green, 2003).
_Avoid_: perfil para uma DC só (posição); perfil do programador (as
*personas* das DCs, Green et al., 2006)

**Adequação à atividade**:
O que a posição de um modelo de programação numa DC facilita ou dificulta
numa atividade dita, a procura, a compreensão ou a modificação, pelo perfil
dela ou pelo critério declarado da primeira rodada; diz-se por DC, sem
saldo entre DCs, e fica à parte da tabela-síntese (decisão do autor em
2026-11-07). Vem da pergunta fundamental das DCs, se as atividades
pretendidas são "adequately supported" pela estrutura da notação
(Blackwell e Green, 2003, p. 112), e do confronto dos perfis (p. 118).
_Avoid_: ajuste à atividade (traduz o *fit* do ajuste cognitivo e se lê
como o ato de ajustar); efeito na atividade (sugere medida); juízo pela
atividade; facilita ou dificulta sem dizer a atividade

**Conceito**:
Elemento primitivo de programação de que se compõem os paradigmas (Van Roy,
2009, p. 12-13): registro, *closure*, estado nomeado, concorrência. Os
conceitos são a matéria-prima das abstrações (Van Roy e Haridi, 2004, p.
xviii), e o trabalho distingue dois níveis: os conceitos que o TypeScript
oferece, os mesmos em todas as tecnologias, e a parte deles que cada
modelo de programação usa, com as abstrações que as bibliotecas
constroem sobre ela (decisão do autor de 2026-11-14).
_Avoid_: conceito para tema da revisão (tema) ou para recurso de uma
tecnologia, como a reconciliação do React ou o *signal* (abstração)

**Abstração**:
Construção que a tecnologia ou o programador acrescenta à linguagem e que
muda a notação (Green e Blackwell, 1998): o *callback* registrado, o
componente reexecutado, o *signal*, o *hook*. A abstração linguística
ganha sintaxe própria, traduzida para a linguagem núcleo; o *signal* é
abstração sem sintaxe própria, escrito como chamada de função (Van Roy e
Haridi, 2004); o trabalho o lê como uma abstração de dados com estado
nomeado, como o objeto de Van Roy (2009, p. 30), e não como um conceito
da linguagem, embora Salvaneschi et al. (2017) o chamem de "language
concept" (decisão do autor de 2026-11-14).
_Avoid_: conceito (o elemento primitivo de que se compõem os paradigmas);
recurso; abstração para o modelo de programação

**Paradigma**:
Uma abordagem da programação baseada numa teoria matemática ou num
conjunto coerente de princípios (Van Roy, 2009, p. 10), com um conjunto de
conceitos organizado numa linguagem núcleo (p. 12); noção imprecisa, que o
modelo de computação torna precisa (Van Roy e Haridi, 2004). No trabalho, só PF, PR e POO, no capítulo de programação.
_Avoid_: paradigma para o que se compara (modelo de programação), embora a
documentação do Android chame assim o declarativo; paradigma declarativo

**Modelo de computação**:
Sistema formal que define uma linguagem e como uma máquina abstrata
executa as sentenças dela (Van Roy e Haridi, 2004). É o mesmo nas
tecnologias web, todas em TypeScript, e os modelos de programação se
constroem sobre ele.
Não é o modelo de programação: o modelo de computação diz como a
linguagem executa, e o de programação, como o programador coordena nela
evento, estado e tela; as tecnologias comparadas mudam o segundo sobre o
mesmo primeiro.
_Avoid_: "modelo" sozinho; modelo de computação para o mecanismo de uma
tecnologia, como a re-renderização (é parte do modelo de programação)

**Modelo de componente**:
A forma com que uma tecnologia define um componente da tela: no Web
Component, uma classe que estende `HTMLElement`, com os métodos que o
navegador chama ao pôr e tirar o elemento da tela; no React, uma função
que recebe as propriedades e devolve a tela. Muda no passo do Lit ao
React, de uma classe a uma função, e é um dos quatro baldes em que a
análise situa o sinal escrito (ADR 0021). Leva também a forma de alterar
o estado do componente: o *setter* contra a atribuição a um campo.
_Avoid_: modelo de programação para o modelo de componente (o Lit e o
Web Component usam classes em modelos de programação diferentes);
"modelo" sozinho; arquitetura de componentes

**PF, PR, PFR**:
Programação funcional, reativa e funcional reativa, os paradigmas do
capítulo de programação. PFR é a de Elliott e Hudak (1997), com tempo
contínuo; PR cobre também o tempo discreto.

**Aplicação interativa**:
O programa com interface gráfica que responde às ações do usuário: o
aplicativo de celular, o programa de computador e o *site*. Na
literatura de PR, as mesmas aplicações se chamam reativas (Salvaneschi
et al., 2017), e nas linguagens síncronas, reativo é o programa que
responde no ritmo do ambiente (Berry, 1989).
_Avoid_: programa com tela (a tela é do dispositivo); aplicação reativa
("reativo" fica para a PR, e o nome se confunde com a PR, a PFR e o
sentido das linguagens síncronas)

**Fluxo de controle**:
A ordem em que os passos de um programa são executados (Moseley e Marks,
2006). O *callback* a parte em vários trechos; na PR, o ambiente de
execução a deriva das dependências declaradas.
_Avoid_: fluxo sozinho; fluxo de controle para o fluxo de eventos (é um
valor, não uma ordem)

**Síncrono, assíncrono**:
Síncrona é a chamada em que quem chama espera o resultado; assíncrona, a
que devolve o controle na hora e entrega o resultado depois, por
*callback*, *promise* ou evento (Adya et al., 2002; Gallaba et al., 2015).
_Avoid_: síncrono sem o objeto: a chamada síncrona não é a reação
síncrona do tratador que roda até o fim (Berry e Serrano, 2020) nem a
programação síncrona de Esterel e Lustre, de instantes lógicos;
assíncrono por paralelo ou por várias *threads*; não bloqueante por
assíncrono (Van Roy e Haridi, 2004)

**Concorrente**:
Diz-se das partes de um programa sem ordem dada entre si, logicamente
independentes (Van Roy e Haridi, 2004). Operações assíncronas pendentes
são concorrentes mesmo numa *thread* só (Berry e Serrano, 2020).
_Avoid_: paralelo (execução simultânea no *hardware*); independente como
termo à parte; concorrente como oposto de assíncrono; concorrência sem
qualificador onde o leitor possa entender *threads*: "concorrência
lógica" para a ausência de ordem, "concorrência com *threads*" para a da
linguagem (Gokhale et al., 2021, dizem que o JavaScript não tem esta)

**Inversão de controle**:
O *toolkit* ou o *framework* chama o código do programa quando um evento
ocorre, em vez de o programa chamá-lo (Myers, 1994).
_Avoid_: inversão de controle para a inversão de dependência do *Observer
Pattern*, em que o observador se registra no observável (Salvaneschi et
al., 2017)

**Fluxo de eventos**:
Sequência de valores que chegam com o tempo, enviados pela fonte; os
operadores de coleção, como filtrar e transformar, aplicam-se a ela
(Bainomugisha et al., 2013, p. 52:4; Banken, Meijer e Gousios, 2018,
p. 753; Leger, Fukuda e Figueroa, 2021, p. 962; Meyerovich et al., 2009,
p. 4; Salvaneschi et al., 2017, p. 1126).
_Avoid_: *stream* sem tradução; fluxo de dados (é a computação guiada
pelos valores, não o valor); empurrar e empurrados (até 2026-10-16:
decalque de *push*); mandar e mandados (de 2026-10-16 a 2026-11-10:
informal, e "mandar" também é ordenar; a fonte envia)

**Composição de funções**:
Liga a saída de uma função à entrada de outra (Hughes, 1990). O verbo é
compor: no RxJS, os operadores se compõem pelo combinador `pipe`, que
mantém o nome em inglês (Zimmerle e Gama, 2025).
_Avoid_: *function piping* (nenhuma fonte legível do acervo usa a expressão);
encadeamento para o `pipe` do RxJS; tubo, duto, canalizar

**Encadeamento**:
Cada operação se chama sobre o que a anterior devolveu: o *method
chaining* com que o Bacon.js compõe operadores (Zimmerle e Gama, 2025) e
a cadeia de *promises* (Madsen et al., 2017).
_Avoid_: encadeamento por composição de funções, que é o conceito;
"encadeamento" serve de tradução do `pipe` fora da comparação entre
bibliotecas de PR, mas nela separa o Bacon.js do RxJS

**Canal**:
Por onde um programa de PFR recebe entradas, como o teclado ou um botão; o
evento é a chegada de um dado ao canal (Bahr, 2025; Disch et al., 2026).
O texto não usa o termo.
_Avoid_: canal por evento ou por fluxo de eventos; canal sozinho onde se
entenda a comunicação entre processos do CSP (Van Roy e Haridi, 2004)

**Tarefa do bd**:
Um item de trabalho no Beads (`bd`); não é decisão (ADR) nem achado para a
análise.
_Avoid_: tarefa para a interface (o nome até 2026-10-14); item do bd
serve de sinônimo
