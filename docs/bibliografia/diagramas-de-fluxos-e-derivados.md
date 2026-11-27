# Formas de ilustrar os combinadores e os valores derivados

Tipo: Fontes.

**Conclusão.** Na revisão de 12/11/2026, duas formas servem às figuras
de `texto/modelos.org` e `texto/comparacao.org`, as duas em TikZ puro,
sem pacote novo:

- **para os combinadores sobre fluxos de eventos, o diagrama de
  bolinhas** (*marble diagram*): uma linha do tempo por fluxo de
  eventos, o operador numa caixa entre a entrada e a saída. É a forma
  da documentação do ReactiveX e do RxJS, definida numa fonte revisada
  por pares por Banken, Meijer e Gousios (2018, p. 753), e Meijer
  (2012, p. 72) já a usa para o *switch* e a espera depois da última
  tecla, os dois do filtro dos jogos do Placar ao Vivo;
- **para os valores derivados, o grafo de dependência**, com o estado
  e os derivados nos nós (Bainomugisha et al., 2013, p. 52:3), e, para
  mostrar o que a propagação recalcula depois de uma mudança, a
  **sequência de grafos**, um quadro por passo (Salvaneschi e Mezini,
  2016, p. 797).

As duas formas se completam: o diagrama de bolinhas mostra o tempo e
esconde a estrutura; o grafo mostra a estrutura e esconde o tempo.
Banken, Meijer e Gousios (2018, p. 755-756) chegam ao mesmo par no
RxFiddle, um grafo de fluxo de dados para a visão de conjunto e o
diagrama de bolinhas para o detalhe de cada fluxo. Os esboços dos dois
casos estão em `tmp/prototipos/2026-11-12-diagramas-de-fluxos/`
(`esbocos.tex`, que compila no TeX Live do host com as bibliotecas e
as cores de `texto/latex/tcc.tex`).

Fontes centrais desta nota: Banken, Meijer e Gousios (2018,
`banken2018`) e Zimmerle e Gama (2025, `zimmerle2025`, p. 1523, os
participantes acham o diagrama de bolinhas útil), os dois já centrais
no `refs.bib`; Bainomugisha et al. (2013, `bainomugisha2013`);
Salvaneschi e Mezini (2016, `salvaneschi2016`, periférico). As cópias novas estão em
`acervo/candidatas/2026-11-13-diagramas-de-fluxos/`, com a origem em
`acervo/procedencia.tsv`. A legenda (**conferido**, **cópia**, **fora
do `refs.bib`**) é a de `docs/README.md`.

## As formas, uma a uma

Leitura de 12/11/2026. "Serve a" diz se a forma ilustra os
combinadores (o eixo da combinação de fluxos de eventos e o modo de
propagação por combinadores), os derivados (o eixo da propagação) ou
os dois.

| Forma | Mostra | Esconde | Serve a | Fonte |
|---|---|---|---|---|
| Diagrama de bolinhas | o tempo no eixo horizontal; o que o operador descarta, acrescenta, transforma ou atrasa; o término e o erro | o código, o estado, a estrutura do programa inteiro; fica ilegível com muitos eventos | combinadores | Banken, Meijer e Gousios (2018, p. 753); Zimmerle e Gama (2025, p. 1523); Meijer (2012, p. 70-72); ReactiveX e RxJS |
| Diagrama de bolinhas em ASCII | o mesmo, em texto, alinhado por coluna | as formas e as cores; o tempo é contado em caracteres | combinadores | RxJS, "Testing RxJS Code with Marble Diagrams"; Peelen (2016, p. 16) |
| Diagrama de bolinhas dinâmico | os valores reais de uma execução, animados, fluxo por fluxo | o que não cabe numa página impressa | combinadores, só como referência | Banken, Meijer e Gousios (2018, p. 756) |
| Grafo de fluxo de dados | quais fluxos e quais operadores se ligam, da fonte ao consumidor | quando cada evento passa | os dois | Banken, Meijer e Gousios (2018, p. 756); Cooper e Krishnamurthi (2006, p. 299); Czaplicki e Chong (2013, p. 416) |
| Grafo de dependência | o estado e os derivados como nós, a dependência como aresta | o tempo, a ordem da propagação | derivados | Bainomugisha et al. (2013, p. 52:3); Blackheath e Jones (2016, p. 11 e 17) |
| Sequência de grafos | o grafo em vários instantes: que nó muda, que nós se recalculam | a escala do tempo; ocupa largura | derivados | Salvaneschi e Mezini (2016, p. 797); Bainomugisha et al. (2013, p. 52:8) |
| Tabela no tempo | uma linha por *signal*, uma coluna por atualização, o valor em cada célula | a estrutura do grafo, que a ferramenta mostra só ao passar o ponteiro | derivados | Hoffswell, Satyanarayan e Heer (2016, PDF p. 5) |
| Árvore de renderização | que componente renderiza qual | os valores derivados, que ficam dentro do componente | derivados, no modo por re-renderização | React, "Understanding Your UI as a Tree" |
| Diagrama de tempo digital | sinais de dois níveis no tempo, como "esperando" e "pronto" | os valores que não são dois níveis | combinadores, num detalhe | pacote `tikz-timing` (CTAN) |

### Diagrama de bolinhas

**Definição revisada.** Banken, Meijer e Gousios (2018, p. 753,
**conferido**, `acervo/banken2018-debugging-reactive.pdf`, PDF p. 2):
o nome vem da forma dos glifos nas imagens da documentação oficial do
Rx; o diagrama tem uma ou mais linhas do tempo com os eventos que
entram e saem dos Observables; o *next* é um círculo, o erro uma cruz,
o término uma linha vertical; o desenvolvedor entende o operador pela
diferença entre as linhas, "where events might be skipped, added,
transformed or delayed", e o tempo no eixo x mostra o que um instante
só não mostra. A figura 1c (p. 754) é um exemplo.

**Limite.** O mesmo artigo diz que o diagrama serve a poucos eventos,
menos de 20, e propõe outra interface para os fluxos de muitos eventos
(p. 760, **conferido**). Descheemaeker et al. (2021, PDF p. 11,
**conferido**, preprint, **fora do `refs.bib`**) acrescentam que ele
mostra o que o programa faz, e não o desempenho.

**Origem e documentação.** A página "Observable" do ReactiveX diz que
a documentação acompanha as explicações com "marble diagrams" e traz
a figura que ensina a lê-los: a linha do tempo da esquerda para a
direita, os itens, a linha vertical do término, o X do erro e a caixa
do operador entre a entrada e a saída
(`reactivex2026-observable.html` e `.legenda.png`, **conferido**). A
página "RxJS Operators" diz que o diagrama tem as entradas, o operador
com os parâmetros e a saída, que o tempo corre para a direita e que o
diagrama serve também no quadro branco e nos testes, em ASCII
(`rxjs2026-operators.md`, seção "Marble diagrams", e a figura
`rxjs2026-operators.anatomia.svg`, **conferido**). A primeira
ocorrência no Rx.NET da Microsoft não se achou: o levantamento de
12/11/2026 não confirmou se as *Rx Design Guidelines* de 2010 trazem o
diagrama (**sem PDF**).

**Uso para o caso do TCC.** Meijer (2012, **conferido**,
`acervo/meijer2012-mouse-database.pdf`, da seção "Practice" da CACM)
desenha a `Where` e a `Select` (figuras 5 e 6, p. 70), o `Switch`
(figura 9), a chamada assíncrona a `Completions` a cada mudança do
campo, com a resposta anterior abandonada (figura 10), e o `Throttle`
(figura 11), todas na p. 72. O texto da p. 72 diz que o `Throttle`
espera "at least N milliseconds since the last change", o
`debounceTime` de hoje, e que, sem o `Switch`, as respostas "could come
back in arbitrary order". É o filtro do Placar ao Vivo inteiro, numa
fonte que a regra de `texto/AGENTS.md` aceita para ilustrar fora da
introdução, mas não para sustentar sozinha uma afirmação da análise:
ao lado dela vai Banken, Meijer e Gousios (2018).

**Uso na prática.** Alabor e Stolze (2020, **conferido**,
**fora do `refs.bib`**, versão dos autores sem paginação) dizem que a
comunidade do RxJS documenta o comportamento do Observable com o
diagrama e que as bibliotecas de teste o usam (PDF p. 2), e os
engenheiros entrevistados o acharam útil para entender o Observable
(PDF p. 5 e 6). Zimmerle e Gama (2025, **conferido**,
`acervo/zimmerle2025-pr-api-usability.pdf`) põem o diagrama no
treinamento dos participantes (p. 1512) e registram que todos o acham
"a reasonably helpful mechanism to understand RP", com a ressalva de
que os do Bacon.js não têm esse apoio na documentação (p. 1523); na
p. 1513, dizem que o diagrama é usado sobretudo pela família ReactiveX.
É a fonte revisada por pares, e central no TCC, que sustenta o uso do
diagrama na figura. Banken, Meijer e Gousios (2018, p. 755) registram que
um contribuidor do RxJS propõe desenhar à mão o diagrama para depurar.

**Esboço.** O filtro dos jogos do Placar ao Vivo
(`docs/exigencias-de-coordenacao.md`, O1 e O2: espera de 300 ms e
substituição), em quatro linhas: as teclas `f`, `l`, `a` e, depois de
uma pausa, `m`; a caixa `debounceTime(300)`; o termo, com `fla` 300 ms
depois do `a` e `flam` 300 ms depois do `m`; a caixa
`switchMap(buscar)`, com uma linha curta para cada requisição e um X
na de `fla` no instante em que `flam` chega; os jogos, só com a
resposta de `flam`. A ordem das respostas se mostra no mesmo desenho,
com a resposta de `fla` chegando depois da de `flam` na versão sem
`switchMap`.

### Diagrama de bolinhas em ASCII

A página "Testing RxJS Code with Marble Diagrams" define a sintaxe
(`rxjs2026-marble-testing.md`, **conferido**): `-` é um quadro de
tempo, uma letra é um valor, `|` o término, `#` o erro, `^` o ponto de
inscrição e, nos diagramas de inscrição, `!` o cancelamento dela; `a
9ms b` avança o tempo pela unidade. Peelen (2016, p. 16,
**conferido**, dissertação, **fora do `refs.bib`**) mostra a mesma
ideia num exemplo do `Select` e acrescenta que os eventos alinhados na
vertical acontecem ao mesmo tempo.

Serve como listagem no texto, quando a figura não cabe, e é a forma
que o teste de conformidade usaria se ele passasse a escrever o tempo
assim. Esboço do filtro, um caractere por 100 ms:

```text
teclas   -f-l-a---m----
termo    ------F---G---      F = "fla", G = "flam"
buscar F       ----!         cancelada quando G chega
buscar G           --J       J = jogos de "flam"
jogos    -------------J
```

O Swirly (https://github.com/timdp/swirly, licença MIT) desenha essa
sintaxe em SVG ou PNG; nenhum conversor para TikZ se achou no
levantamento de 12/11/2026, e o SVG entraria no LaTeX só como imagem
convertida, fora do padrão das figuras do texto.

### Diagrama de bolinhas dinâmico

Banken, Meijer e Gousios (2018, p. 756, **conferido**) estendem o
diagrama com animação: ele se atualiza ao vivo e se empilha para
mostrar o dado no fluxo inteiro, e no depurador genérico usa só três
formas, o ponto verde do *next*, a cruz do erro e a linha do término.
Não serve a uma figura impressa; serve para citar o diagrama como
ferramenta de depuração, e não só de ensino.

### Grafo de fluxo de dados

Banken, Meijer e Gousios (2018, p. 755-756, **conferido**) propõem o
grafo de fluxo de dados (*Data Flow Graph*) para a visão de conjunto,
"how different flows are created, combined and used", e o diagrama de
bolinhas para o detalhe de um fluxo; a figura 2 (p. 756) simplifica o
grafo dos Observables e dos Observers num só. Meyerovich et al. (2009,
p. 10, **conferido**) descrevem o Flapjax como grafos de fluxo de
dados das fontes aos consumidores, pelos quais o valor de um evento é
"pushed", sem figura do grafo. Cooper e Krishnamurthi (2006, p. 299,
**conferido**) desenham o grafo de `(+ 3 seconds)` e de `(* 2 (+ 3
seconds))` (figuras 2 e 3), e Czaplicki e Chong (2013, p. 416,
**conferido**) os grafos de sinais do Elm, com o nó `async` que tira
um subgrafo da ordem global (figura 8).

Serve aos dois: no RxJS, os nós são os operadores do `pipe`; no Solid,
os *signals* e os `createMemo`. Para o filtro: `input` → `debounceTime`
→ `switchMap(buscar)` → `jogos`, e a seta do servidor entrando no
`switchMap`.

### Grafo de dependência

Bainomugisha et al. (2013, p. 52:3, **conferido**, versão publicada)
desenham a dependência de `var3` sobre `var1` e `var2` (figura 1) e a
chamam de grafo de dependência no texto da mesma página. Blackheath e
Jones (2016, **conferido**, `acervo/blackheath2016-frp.cap1.pdf`, só o
capítulo 1) desenham a reserva de voo com os campos de data como
nuvens e a regra de validade entre eles (figura 1.5, p. 11) e tiram do
desenho as relações "depends on" invertendo as setas do fluxo
(figura 1.8, p. 17).

É a forma do derivado parado. Para o filtro: `jogos` e `termo` como
estado, `jogosVisíveis` como derivado, `tela` embaixo. A borda
tracejada marca o derivado; a cor fica para o modo de propagação, como
as cores de `texto/latex/tcc.tex` marcam os modelos de programação.

### Sequência de grafos

Salvaneschi e Mezini (2016, p. 797, **conferido**,
`acervo/candidatas/2026-11-07-notacao-e-execucao/salvaneschi2016-debugging-reactive.pdf`,
PDF p. 2) desenham a evolução do grafo de dependência em dez quadros
(figura 2): os passos 1 a 7 criam os nós e as dependências, e os
passos 8 a 10 mostram a reavaliação depois que um `Var` muda, com os
nós recalculados realçados. Bainomugisha et al. (2013, p. 52:8,
**conferido**) usam a mesma ideia em três quadros para o *glitch*, o
instante em que um derivado mostra o valor velho de uma dependência
(figura 3).

É a forma que separa os modos de propagação. No modo granular, a
sequência do filtro realça `termo`, depois `jogosVisíveis` e `tela`, e
`jogos` fica sem realce. No modo por re-renderização, o quadro depois
da mudança realça o componente inteiro, com todos os derivados dele,
porque o código em que se escreve o derivado roda de novo a cada
renderização (`GLOSSARY.md`, "Propagação"). No manual, o realce segue
as linhas que o programador escreveu, e um derivado esquecido fica sem
realce, com o valor velho.

### Tabela no tempo

Hoffswell, Satyanarayan e Heer (2016, PDF p. 5, **conferido**,
**cópia**, **fora do `refs.bib`**) mostram, no depurador do Vega, uma
linha do tempo em que cada *signal* é uma linha e cada atualização
(*pulse*) uma coluna, com o valor na célula; passar o ponteiro realça
as células das dependências, e a ordem das linhas segue a propagação
dentro de uma atualização (figura 3). A forma junta o tempo do
diagrama de bolinhas com os nós do grafo, mas esconde as arestas.

Serve a uma figura em forma de tabela, que o LaTeX faz sem TikZ: as
linhas `termo`, `jogosVisíveis` e `tela`, as colunas "antes", "tecla
`m`" e "300 ms depois", e em cada célula o valor ou "—" onde nada se
recalcula.

### Árvore de renderização

A documentação do React (`react2026-ui-tree.md`, **conferido**)
desenha a árvore de renderização: os componentes ligados por
"renders", e a variante com "renders?" tracejado na renderização
condicional; diz que a árvore representa uma passada de renderização.
Os derivados não aparecem: ficam dentro do componente. Serve ao
contraste com o grafo de dependência, e não como forma do derivado:
mostra a unidade que a re-renderização refaz. A documentação do Solid
(fine-grained reactivity, signals, memos e derived signals) não tem
figura, pelo levantamento de 12/11/2026 (**sem PDF**, não guardada).

### Diagrama de tempo digital

O pacote `tikz-timing` (CTAN, versão 0.7f de 20/12/2017, LPPL 1.3c,
pelo levantamento de 12/11/2026) desenha formas de onda digitais com
TikZ. Serve a um detalhe, como o sinal "esperando a tecla" que sobe a
cada tecla e desce 300 ms depois da última; não serve aos valores. Não
está instalado no TeX Live do host em 12/11/2026 (`kpsewhich
tikz-timing.sty` vazio), e o mesmo desenho sai em TikZ puro com uma
linha em degraus.

## Como desenhar no LaTeX do TCC

Em 12/11/2026, o TeX Live do host não tem o `tikz-timing`, o
`pgf-umlsd` nem o `tikz-dependency`, e o `texto/latex/tcc.tex` já
carrega o TikZ com `positioning`, `fit`, `decorations.pathreplacing`,
`arrows.meta`, `patterns`, `patterns.meta` e `backgrounds`. Os dois
esboços de `tmp/prototipos/2026-11-12-diagramas-de-fluxos/esbocos.tex`
usam só isso: a bolinha é um `circle`, a linha do tempo um `->`, a
caixa do operador um nó retangular, a cruz duas linhas, a chave dos
300 ms a `brace` do `decorations.pathreplacing`. A figura entra no
`.org` como as outras, num `#+begin_figure` com o `#+begin_export
latex` dentro (`texto/AGENTS.md`), depois do protótipo.

## Fora desta nota

- Poker (Descheemaeker et al., 2021) e o `tikz-dependency`: lidos só
  no que citam o diagrama de bolinhas ou no catálogo do CTAN; não
  servem a figura do TCC.
- A dissertação de Alabor (2022, OST) e a tese de Erich (2018,
  Tsukuba), que o levantamento de 12/11/2026 achou com seções sobre o
  diagrama de bolinhas: **sem PDF**.

## Histórico

- 12/11/2026: nota criada pela revisão das formas de ilustrar os
  combinadores sobre fluxos de eventos e os valores derivados, a
  partir de Banken, Meijer e Gousios (2018), com o levantamento dos
  links feito pelo Codex e os trechos lidos nas cópias do acervo.
