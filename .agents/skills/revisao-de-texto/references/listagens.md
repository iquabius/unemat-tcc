# Regras das listagens de código

A listagem de código do texto vem de um arquivo em `texto/codigo/`, tem
de rodar antes de ir ao `.org`, salvo as cópias de
`texto/codigo/nucleo/` (seção "Rodar antes de ir ao texto"), e diz na linha "Fonte:" se é cópia,
adaptação ou código do autor. Aqui ficam as regras sobre o que entra no arquivo e na
fonte, decididas pelo autor de 13/11/2026 a 15/11/2026, quando as
listagens da fundamentação entraram no `texto/modelos.org` (tarefa
tcc-9gy2). Como a ferramenta funciona (o `#+INCLUDE` com `:trecho`, o
`:fonte` do `#+ATTR_LATEX`, o coderef, o `:linha` e o que para a exportação) está no
`readme.org`, seção "Listagens de código", e a regra curta, no
`texto/AGENTS.md` (item da listagem de código).

Em 15/11/2026, uma listagem do texto ainda não segue tudo: o
`cronometro-callbacks.js` não registra no cabeçalho como foi conferido.

## O arquivo

- Um arquivo por listagem, com o nome do `#+NAME` sem o `code:`
  (`code:cronometro-react` vem de `cronometro-react.jsx`). Uma listagem
  pode mostrar duas ideias, como a `code:filtro-combinacao`, com a
  espera e o cancelamento. No par lado a lado (`readme.org`, "Duas
  listagens lado a lado"), cada coluna é uma listagem, com o arquivo
  pelo `#+NAME` dela, e o `#+NAME` do Código do par não tem arquivo.
- O cabeçalho, num comentário antes do `#region listagem`, diz de onde o
  código vem, o que mudou do original e por quê, e como ele foi
  conferido: a data, o ambiente e o resultado (o que a tela mostrou, ou
  o `tsc` sem erro). Ele fica fora do texto. A exceção são as cópias
  de `texto/codigo/nucleo/`, que o `bin/listagens-do-nucleo.py` gera
  do código das implementações: o cabeçalho delas diz de onde vêm e
  como se conferem, sem data, porque a conferência se pode refazer a
  cada mudança da fonte: a fonte, pelo teste de conformidade da interface, e
  a cópia, pelo `--conferir` do script (decisão do autor de
  09/12/2026).
- Nas adaptações e no código do autor, os nomes de funções e variáveis
  vão em português, como nas implementações (`decorrido`, `zerar`,
  `intervalo`); um sufixo da biblioteca, como o `B` dos behaviors do
  Flapjax, fica. A variável genérica de lista e a de elemento são curtas
  também ali, `xs` e `x`, e a lista de outra coisa leva a inicial com o
  `s` do plural (`ds`, os descontos), como no `sum(x:xs) = add x (sum
  xs)` de Hudak (1989, p. 383;
  `acervo/hudak1989-functional-languages.pdf`). O nome
  do domínio continua em português (decisão do autor de 16/11/2026).
- Nas adaptações e no código do autor, a função anônima passada como
  argumento se escreve como seta, sem chaves quando o corpo é uma
  expressão (`(x) => x > 0`, com os parênteses que o Prettier
  põe) e com chaves e `return` quando tem comandos. A função com nome
  no nível de cima do arquivo ou do `<script>` e o componente se
  escrevem com a declaração `function` (`function descontoDe`,
  `function Cronometro`, `function atualizar`); dentro de uma função ou
  de um componente, a função com nome é uma seta atribuída a uma
  constante (`const zerar = () => { ... }`, o `decorrido` do Solid, o
  `tratar` do Effect). O gerador
  se escreve com `function*`, que não tem forma de seta. A cópia de uma
  fonte fica como no original (decisões do autor de 15/11/2026). O
  primeiro exemplo do texto, o par dos preços, explica as duas formas.
- Os exemplos que o texto compara têm os mesmos requisitos: os três
  cronômetros da propagação e os quatro da orquestração são o mesmo
  cronômetro com Zerar, de Meyerovich et al., escrito de cada jeito. Eles
  diferem no instante do primeiro segundo depois do Zerar: o sequencial
  do Effect recomeça a espera de 1 s no clique, e os outros seguem o
  relógio (o `setInterval`, o `interval` do RxJS, o `timerB` do
  Flapjax), em que esse segundo pode vir em menos de 1 s. O sequencial de
  Grolaux et al. fica com parar e retomar, como no artigo.

## Cópia, adaptação e código do autor

| | Cópia de uma fonte | Adaptação | Código do autor |
|---|---|---|---|
| Exemplo | `callbacks-aninhados.js`, `cronometro-callbacks.js` | `cronometro-flapjax.html`, `cronometro-react.jsx` | `cronometro-solid.jsx`, `precos-for.ts` |
| Forma | como está no artigo: nomes, indentação e chaves do original, sem Prettier | o Prettier do `package.json` de `interfaces-graficas/`, com as 80 colunas que ele usa por padrão (`--parser html` no HTML); na coluna de um par lado a lado, a linha longa quebra no PDF (`breaklines` de `texto/latex/src_code.sty`), e a quebra no PDF sozinha não justifica formatar o código em menos colunas (decisão do autor de 19/11/2026); a exceção é a forma que lê melhor em qualquer largura e que o Prettier só dá em menos colunas, como a cadeia de métodos com um método por linha do `precos-map.ts`: o arquivo entra num override próprio de `texto/codigo/.prettierrc.yaml`, com o motivo no comentário de cima, e o cabeçalho dele diz as colunas (decisão do autor de 21/11/2026) | Prettier, como na adaptação |
| `:fonte` | `\textcite[p.~N]{chave}.` | `adaptado de \textcite[p.~N]{chave}.` | `elaborado pelo autor.` |
| Citar uma linha | `:linha "rótulo" "padrão"` no `#+INCLUDE`, sem tocar o arquivo | comentário `(ref:rótulo)` no fim da linha, na sintaxe de comentário da linguagem | comentário, como na adaptação |

A fonte sem paginação, como uma página de documentação, sai sem o
`[p.~N]`: `adaptado de \textcite{meta2026i}.` A documentação oficial vem
antes de um exemplo escrito do zero, adaptada quando os requisitos
pedem. O "adaptado de" fica na linha "Fonte:", e não na legenda; a
legenda pode remeter ao código de que a adaptação parte, como a dos
quatro cronômetros da orquestração, que começa por "O cronômetro do
Código N adaptado à orquestração", com o N da `code:cronometro-callbacks`,
seguido do modo. O
rótulo da linha começa por `linha-`.

## A página HTML

- A página aparece quando a tela precisa ficar à vista ou a biblioteca
  não é módulo: os scripts e os elementos, sem as tags `<html>`, `<head>`
  e `<body>`, que o HTML deixa omitir (decisão do autor de 19/11/2026).
  Os elementos que o código usa se acham pelo id na própria página, pelo
  `getElementById` ou pelo id passado à biblioteca (o
  `$E("zerar", "click")` do Flapjax), e não por declarações fora da
  listagem.
- A ordem é o `importmap`, os `<script src>`, o código e os elementos.
  O código vai num `<script type="module">`, que o navegador só roda
  depois de ler a página, e não numa função `loader()` chamada pelo
  `onload` do `<body>`, sempre que der (decisão do autor de 14/11/2026).
  O `importmap` vem antes do primeiro módulo que usa os nomes dele:
  depois, o navegador recusa o `import` ("Failed to resolve module
  specifier"), como num teste de 19/11/2026 no Chromium do app.
- A biblioteca que é módulo entra pelo `importmap`, com a versão fixa no
  endereço (`https://esm.sh/rxjs@7.8.2`, `https://esm.sh/effect@4.1.4`).
  A que não é módulo, como o Flapjax e a StreamAsync, entra por
  `<script src>` com o nome do arquivo (`flapjax-2.1.js`), e a cópia
  fica em `texto/codigo/vendor/`, como veio, com uma linha no
  `README.md` de lá com a origem, a data, a versão e a licença.

## Rodar antes de ir ao texto

Todo exemplo roda antes de entrar no `.org`, e o autor quer ver a tela:
mostre a captura. As cópias de `texto/codigo/nucleo/` ficam de fora:
elas se conferem pelo teste de conformidade e pelo `--conferir` (seção
"O arquivo").

- **TypeScript e JSX:** `tsc` em modo estrito, com um `tsconfig` no
  scratchpad e o `node_modules` ligado ao de `interfaces-graficas/`.
- **HTML:** junte a página e as cópias de `vendor/` de que ela precisa
  numa pasta do scratchpad, sirva-a por HTTP (`python3 -m http.server`)
  e abra a página no Chromium headless do Playwright de
  `interfaces-graficas/`, que lê o mostrador, confere o console e tira a
  captura. O HTTP serve ao exemplo que faz requisições, como o
  `jQuery.ajax` de `callbacks-aninhados.js`, que rodou numa página de
  apoio com o jQuery 3.7.1, e ao painel do app, cuja pré-visualização de
  arquivo local não carrega os scripts.
- O que rodou vai para o cabeçalho do arquivo, com a data e o que a tela
  mostrou ("o mostrador marcou 0, 1, 2 e 3, voltou a 0 no clique em
  Zerar").

## A escolha do exemplo

Qual exemplo entra, de que fonte e com que requisitos é decisão do autor:
proponha as opções antes de escrever o arquivo. O código que o agente
escreve passa antes pela skill `forma-idiomatica`, e a listagem entra no
texto pela passada da porta aberta, como qualquer frase.
