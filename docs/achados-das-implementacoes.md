# Achados das implementações, à espera da análise

Achados. Observações feitas ao implementar as interfaces, com data e
commit, para entrar na análise em `texto/comparacao.org` (tarefa no `bd`). Cada
item diz a que Dimensão Cognitiva (DC) parece servir, ou por que não
serve a nenhuma; a classificação é provisória.

## 26/09/2026, Android (commits `58277f3` a `274f7e9`)

- **Lista, o que cada notação exige** (nível de abstração, prolixidade): no
  Views, `RecyclerView`, um `Adapter` com `ViewHolder` e um *layout* por
  item, e o código avisa a mudança com `notifyDataSetChanged()`, que refaz
  tudo como o `.empty().append()` do jQuery (`ListAdapter` com `DiffUtil`
  fica como alternativa). No Compose, a `LazyColumn` recebe a lista derivada
  com `items(visiveis, key = { it.id })`, como o `map` com `key` do React. As
  opções do `Spinner` que vêm do domínio precisam de um `ArrayAdapter` no
  código.
- **`fitsSystemWindows` apagou o `padding`** (propensão a erros, dependências
  ocultas): na Lista do Views, o atributo trocou o `padding` de 16dp da mesma
  view pelo espaço das barras do sistema, sem aviso. A comparação com a
  captura do Compose mostrou o erro; a correção foi usar margem.
- **Formulário, o que cada notação traz pronto** (nível de abstração): o
  Compose não tem `onBlur` (o `onFocusChanged` avisa também o estado
  inicial, sem foco, e a tela precisa lembrar quais campos já tiveram foco)
  nem `<select>` (o `Selecao.kt` monta um com `DropdownMenu` e estado
  próprio, enquanto a web e o Views, com `Spinner`, trazem o componente
  pronto). O Views não tem estado "inválido": o código marca o campo com
  `isActivated`, e o seletor de estilo o pinta de vermelho, no papel do
  `aria-invalid`. O `Spinner` avisa a seleção inicial ao aparecer, como se
  o usuário tivesse escolhido.
- **Alinhamento implícito** (dependências ocultas, propensão a erros):
  no Contador, o mesmo *layout* de duas colunas, sem opção de alinhamento
  escrita, saía diferente nas duas variantes. O `LinearLayout`
  do Views alinha os filhos pela linha de base do texto por padrão
  (`mBaselineAligned = true`), e o número parecia centralizado porque
  acompanhava o "+" do botão; a `Row` do Compose alinha pelo topo
  (`verticalAlignment = Alignment.Top` na assinatura). No Views o valor
  padrão não aparece no XML; no Compose fica na assinatura da função. A correção foi
  escrever o alinhamento nos arquivos de estilo, como a web faz com
  `place-items: center`; no Views isso exige
  `android:baselineAligned="false"`.
- **Seleção de estilo** (no ADR das capturas, `docs/processo/historico-dos-adrs.md`): o Views seleciona por estilo nomeado,
  como o CSS por classe; o Compose não tem seletores, e cada elemento cita o
  estilo, o que leva a componentes estilizados.
- **Domínio Kotlin × JavaScript em entradas-limite** (ADR 0010): anos de 0
  a 99 (o `Date` do JavaScript lê como 1900 a 1999; o `LocalDate` aceita);
  espaços fora do ASCII (o `\s` e o `trim()` do JavaScript reconhecem o
  espaço não separável, o `\u2028` e o `\uFEFF`; na JVM o `\s` só conhece
  os do ASCII, e o `trim()` do Kotlin apara `\u001C` a `\u001F` e não apara
  o `\uFEFF`). Teste `igualAoDaWeb` em `DominioTest.kt`, com `@Ignore`.

## 26/09/2026, web (commit `b7ddafb`)

- **`[hidden]` perde para `display: grid`** (propensão a erros): na Busca, o
  Web Component e o jQuery escondiam a `<ul>` vazia com o atributo `hidden`,
  mas a regra `display: grid` do CSS vence o `display: none` que o navegador
  aplica a `[hidden]`, e a lista vazia ocupava espaço. As versões
  declarativas não renderizam a lista e não caem nisso. Correção:
  `[hidden] { display: none !important; }` no `estilo.css` da Busca.

## 26/09/2026, Angular com *signals* (commits `2fc6a3a` a `ccc4db6`)

As cinco implementações espelham as do Solid (ADR 0013); cada item diz em
que o Angular obrigou a escrever diferente.

- **O `resource` descarta, mas nem sempre aborta** (dependências ocultas,
  propensão a erros, operações mentais difíceis; commit `7e1a4ed`): na
  Busca, o `resource()` aborta pelo `abortSignal` o *loader* anterior quando
  os `params` se alteram para outro termo, mas, quando eles viram `undefined`
  (termo curto), só descarta a resposta, e a requisição segue até o fim; as
  outras cinco tecnologias a abortam. A tela e o roteiro não mostram a
  diferença: ela só apareceu contando os abortos no navegador. A
  implementação grava `undefined` no recurso (`cidades.set(undefined)`),
  cujo `set()` aborta o *loader*, nos mesmos pontos em que o Solid chama
  `controlador.abort()`. Nada disso está nos `params` nem no *loader*: está
  no código-fonte do Angular 22.2 (`loadEffect` e `set` em `ResourceImpl`).
  O erro de uma requisição abortada também é descartado, então o
  `foiCancelada` do domínio fica sem uso, e o `batch` do Solid não tem
  equivalente: o Angular agenda a atualização da tela sozinho.
- **O *template* tipa o alvo do evento no `<input>`, não no `<select>`**
  (propensão a erros; commits `b87a333` e `21bcd64`): com a checagem
  estrita de *templates* do `ng new`, `$event.target.value` compila num
  `<input>` (o alvo é `HTMLInputElement`) e falha num `<select>` (o alvo é
  `EventTarget | null`). Os `<select>` usam `$any($event.target).value`,
  que desliga a checagem; o Solid tipa `e.currentTarget` em todos e só
  precisa do `as TipoDeVoo`.
- **O *template* só enxerga membros da classe** (prolixidade, viscosidade;
  commits `21bcd64` e `ccc4db6`): cada função ou constante do domínio
  usada no *template* é repassada como campo (`protected readonly
  formatarPreco = formatarPreco;`): quatro na Lista, dois a quatro por
  componente no Carrinho. No JSX do Solid, o `import` basta. No código da
  classe, cada leitura de *signal* leva `this.` (`this.tipo()`), que o
  Solid, com funções e variáveis locais, não tem.
- **Estado compartilhado sem *store*** (nível de abstração; commit
  `ccc4db6`): o Angular não tem o `createStore` com `reconcile`; o
  Carrinho guarda o estado inteiro num `signal`, e o `effect` que salva no
  `localStorage` e o `computed` do resumo dependem dele todo, não só dos
  itens. São o `track item.id` do `@for` e a igualdade por referência que
  mantêm as linhas do painel. O contexto do Solid vira um serviço em
  `providers` da `Loja` e `inject()` nos componentes, e o `effect`
  precisa nascer num contexto de injeção (construtor ou campo).
- **Sintaxe do *template* no lugar dos componentes de controle**
  (proximidade de descrição, prolixidade): `@if (x; as erro)` e `@else if`
  no lugar de `<Show when fallback>`, `@for` com `track` obrigatório no
  lugar de `<For>`, que usa a referência, e `@let` para o valor de cada
  linha, que no Solid é uma variável dentro da função do `<For>`. O
  Angular 22 liga atributos ARIA direto (`[aria-invalid]`,
  `aria-label="Adicionar {{ p.nome }}"`), sem o `attr.` do `angular-rxjs`.
- **Componente raiz sem *inputs*** (modelo de componente; commit
  `2fc6a3a`): o `bootstrapApplication` não passa *inputs*, então o valor
  inicial do Contador é um campo da classe, onde o Solid recebe
  `props.valorInicial`.
- **O RxJS continua instalado** (commit `2fc6a3a`): o `@angular/core`
  22.2.0 declara `rxjs` como `peerDependency` obrigatória, e o npm o
  instala mesmo sem nenhum `import` dele. O Angular 22 também traz
  `debounced()` no `@angular/core`; as implementações usam `setTimeout`,
  como o Solid.

## 09/10/2026, *desktop* em pré-análise (commits `0704352` a `04b5995`)

Swing, JavaFX montado em código e JavaFX com FXML, no Formulário e na
Lista; o *desktop* ainda não é plataforma do TCC
(`docs/plataformas/desktop.md`, seção "Swing × JavaFX (Java)").

- **A dependência esquecida passa na rotina** (dependências ocultas,
  propensão a erros, viscosidade): no JavaFX, tirar `ida.textProperty()`
  da lista do `createStringBinding` do erro de ordem das datas compila, e
  as 19 verificações do Formulário passam, porque a rotina nunca altera a
  ida depois de escolher "Ida e volta"; o erro só aparece ao alterar a ida
  com a volta preenchida. Kiss (2014, p. 29) prevê que a dependência nova
  "could be forgotten". O Swing não tem a lista: `validar()` recalcula
  tudo a cada evento.
- **A pseudoclasse não tem propriedade** (expressividade): o JavaFX liga
  texto, visibilidade e habilitação por `bind`, mas a pseudoclasse
  `:invalido`, no papel do `aria-invalid`, só muda por
  `pseudoClassStateChanged`, e a tela a acompanha com um `subscribe`. O
  `addListener` da primeira versão não rodava com o valor inicial.
- **O `DocumentListener` não tem *adapter*** (prolixidade, viscosidade): o
  Swing avisa a alteração do texto por uma interface de três métodos, sem
  classe *adapter* no JDK 25, e a tela escreve os três corpos iguais.
- **O FXML não enxerga o que vem depois** (propensão a erros): o rótulo
  que nomeia o campo (`labelFor="$nome"`) não acha um campo declarado
  depois dele, e o campo nasce dentro do `labelFor` e entra no painel por
  `<fx:reference>`. Os `fx:id` e o `onAction="#reservar"` ligam o XML ao
  controlador por nome, conferido só ao carregar.
- **O FXML não repete trecho por item** (expressividade): a célula da
  lista do `javafx-fxml` é a mesma classe Java do `javafx`, criada pela
  fábrica de células.
- **Foco ao abrir a janela** (propensão a erros, nos testes): o JavaFX foca
  o primeiro campo ao abrir a janela, e o navegador não foca nenhum; a
  `Tela` de teste passa o foco à raiz para que nenhum campo saia tocado
  sem a rotina pedir.

## 12/10/2026, leitura do código para o redesenho das interfaces (commits `7abf5e1` e `19ab817`)

Leitura de subagentes durante a revisão do *benchmark* de notação, sem
teste que a confirme. As medidas dos protótipos estão em
`docs/metodo-da-avaliacao.md`, seção "*Benchmark* de notação e
requisitos do código que cresce".

- **A rotação perde o estado de modos diferentes no Android**
  (dependências ocultas, propensão a erros): no Compose, o Formulário
  guarda todos os campos com `remember`
  (`casos/formulario/android-compose/src/main/java/tcc/formulario/compose/MainActivity.kt:46-50`),
  que não sobrevive à recriação da `Activity`, e a rotação apagaria o
  formulário inteiro; o `rememberSaveable` sobreviveria. No Views, os
  campos com `android:id` guardam o próprio texto, mas o conjunto
  `tocados`
  (`casos/formulario/android-views/src/main/java/tcc/formulario/views/MainActivity.kt:25`)
  se perde, e a restauração do texto provavelmente dispara o
  `doAfterTextChanged` com `tocados` vazio, escondendo os erros que
  estavam à vista. Falta confirmar com `ActivityScenario.recreate()` e
  `StateRestorationTester`.
- **A espera de 300 ms ficou na Busca da primeira rodada até 17/10/2026**
  (commits `e6b75d4` a `0c98a60`, que a tiraram): o ADR 0002
  (11/10/2026) a tirou da primeira rodada para acrescentá-la na segunda
  rodada (a do código que cresce, que saiu em 02/12/2026), mas o item 1 do `casos/busca-com-sugestoes/README.org` e as
  implementações ainda a têm (por exemplo,
  `casos/busca-com-sugestoes/react/src/main.tsx:29-58`, onde o estado
  `pedido` existe por causa dela). Ela ocupa cerca de 4 linhas de
  coordenação no Web Component, 9 no React e 5 no Solid; tirá-la muda a
  linha de base da primeira rodada e a saída do `git diff` da segunda
  rodada. No React, saíram com ela o `pedido` e o `useEffect`.

## 13/10/2026, Quadro de tarefas na web (commits `39d85b9` e seguinte)

- **O store do Solid altera no lugar o objeto que recebe** (dependências
  ocultas, propensão a erros): `createStore(carregarQuadro())` adota o
  objeto e o altera a cada `setEstado`. Sem quadro salvo, o domínio
  devolvia a constante do quadro inicial, que o store foi alterando; o
  conteúdo inválido vindo de outra aba, que volta ao inicial, deixava o
  quadro como estava, e só o teste de conformidade, que reabre o Quadro
  sem recarregar a página, mostrou o erro. No React, o `useReducer` só
  guarda o objeto, e no Angular o `signal` também; nada na chamada do
  Solid diz que o argumento passa a ser do store. A correção ficou no
  domínio, que devolve um objeto novo a cada leitura.

## 17/10/2026, Dados ao Vivo no Android (commits `4f44d7c` a `4335773` e seguinte)

- **Em segundo plano, o Views fecha a inscrição e o Compose a mantém**
  (dependências ocultas, propensão a erros): no Views, a inscrição se
  escreve no `onStart` e no `onStop` da `Activity`
  (`implementacoes/dados-ao-vivo/android-views/src/main/java/tcc/dadosaovivo/views/MainActivity.kt`),
  e com a `Activity` parada `contarInscricoes()` dá 0. No Compose, o
  `DisposableEffect(pausado)` fecha a inscrição quando o painel sai da
  composição, e a composição continua com a `Activity` parada: a
  contagem dá 1, os lotes seguem chegando a uma tela que ninguém vê, e
  ao voltar os gols novos contam desde o último lote recebido em
  segundo plano, e não desde o último que o usuário viu. Nada na
  chamada do efeito diz até onde ele vive. O `SegundoPlanoTest.kt` de
  cada tecnologia prende a diferença, com a `Activity` levada ao estado
  `CREATED` e de volta. O ADR 0001 previa o escopo diferente (a
  composição contra o ciclo de vida da `Activity`); igualar pediria o
  `LifecycleStartEffect`, ou um `DisposableEffect` que observe o ciclo
  de vida, no Compose, ou tirar o `onStop` do Views.
- **A rotação recomeça o painel igual nas duas tecnologias**: a
  `Activity` recriada fecha a inscrição da tela antiga e abre uma nova,
  e o painel volta sem a pausa, sem os valores e na página, mesmo se
  estava escondido; o estado está em campos da `Activity` no Views e em
  `remember` no Compose, e os dois se perdem (`RotacaoTest.kt` de cada
  tecnologia).
- **O Compose não tem tabela** (montagem da tela, nível de
  abstração): o Views escreve a tabela com o `TableLayout` da
  plataforma, que dá às colunas a largura do maior conteúdo, como a
  tabela do HTML; no Compose, a `Tabela` do `Estilo.kt` é um `Layout`
  escrito à mão, com uma `Linha` que põe o fundo antes das células para
  a `Tabela` achar onde cada linha começa. A tela do Compose fica tão
  curta quanto a do React (`Tabela`, `Linha`, `Celula`), mas o que o
  HTML e o Views trazem prontos passa ao arquivo de estilo.
- **Domínio Kotlin × JavaScript no placar de antes de 1970** (ADR 0010):
  o `placaresEm` do Kotlin tira o minuto com `Math.floorMod`, entre 0 e
  99, e o `%` do JavaScript dá resto negativo; num instante negativo, a
  web responde o minuto -1 do FLA × PAL, e o Kotlin, 99. Teste
  `igualAoDaWeb` em `implementacoes/dados-ao-vivo/dominio-kotlin/test/DominioTest.kt`,
  com `@Ignore`.
- **O negrito da linha destacada pede código na tela do Views**
  (aparência, prolixidade): os seletores de `res/color/` e `res/drawable/`
  trocam a cor e o fundo pelo estado da view, mas não o peso da fonte, e
  nenhum caminho só em XML o faz da API 26 à 37. O `receber()` da
  `MainActivity` ativa a linha, para o fundo, e põe o negrito em cada
  célula com `setTypeface`; no Web Component, o `classList.toggle` leva o
  fundo e o negrito pelo CSS, e no Compose o negrito é um parâmetro da
  `Linha`. É a forma mais comum em programas reais: numa busca no código
  do GitHub em 17/10/2026, `isSelected`, `Typeface.BOLD` e
  `onBindViewHolder` aparecem juntos em 331 arquivos Kotlin, como no
  Thunderbird, no Signal e no app da Wikipedia; a subclasse de `TextView`
  que troca a fonte pelo estado, a primeira versão do ramo, quase não
  aparece; e o `setTextAppearance` entre dois estilos, que o `TabLayout`
  do Material usa por dentro, é raro. Decisão do autor em 17/10/2026,
  pela forma mais comum, contra a subclasse, que deixaria o código da
  tela igual ao do Web Component, com só a linha ativada.

## 17/10/2026, *desktop* de volta à análise (commits `3e6606b` a `279f8ae`)

Swing e JavaFX, com a tela do JavaFX em código, no Formulário.

- **O `JLabel` não quebra linha** (expressividade, prolixidade): a
  confirmação de ida e volta pede 891 px numa coluna de 384, e o `JLabel`
  a cortava com reticências na janela. O Swing escreve o parágrafo de
  várias linhas como `JTextArea`, só de leitura e fora da ordem do Tab
  (`setEditable(false)`, `setFocusable(false)`), e a quebra fica no
  `Estilo`; o JavaFX o escreve como `Label`, com a quebra no `estilo.css`.
  A tela do Swing tem duas chamadas a mais que a do JavaFX, as do
  `setEditable` e do `setFocusable`, por causa do *toolkit*, não do
  modelo de programação: a análise as desconta.
- **Sem janela, o Swing não mede na escala da imagem** (nos testes): o
  texto medido na escala 1 e pintado na 2 perde o fim de cada rótulo e
  de cada campo, e as capturas do desktop saem na escala 1.
- **A dica do Swing é uma chave em texto** (propensão a erros,
  dependências ocultas; commits `bba93aa` a `fdd0cfe`): o JavaFX põe a
  dica "DD/MM/AAAA" com `setPromptText`, que o compilador confere; o
  `JTextField` não tem dica, e a tela do Swing a marca com
  `putClientProperty("dica", ...)`, que o `Estilo` lê e pinta. Uma chave
  escrita errada na tela ou no `Estilo` some com a dica sem erro nenhum.
  As duas telas têm duas linhas, uma por campo; a diferença é do
  *toolkit*, e o FlatLaf, na terceira rodada de então (a da biblioteca
  do ecossistema, que saiu), a mantém com a chave dele
  (`JTextField.placeholderText`).

## 17/10/2026, Login no Android (commits `edcbcf8` a `10fc5f6` e seguinte)

- **O campo de senha** (montagem da tela, nível de abstração): no Views,
  é um atributo do layout, `android:inputType="textPassword"`, como o
  `type="password"` da web. No Compose, o `BasicTextField` de valor (o
  mesmo do Formulário, no papel do *input* controlado do React) recebe
  `visualTransformation = PasswordVisualTransformation()` e o teclado
  `KeyboardType.Password`, no parâmetro `senha` da `Entrada` do
  `Estilo.kt`. A documentação do Compose (*Configure text fields*,
  página atualizada em 16/10/2026) recomenda os campos de estado
  (`TextFieldState`) e, para senha, o `SecureTextField`, e o
  `PasswordVisualTransformation` sai obsoleto no Compose 1.13.0-alpha03,
  com os campos de `VisualTransformation`; no 1.12.1, o do BOM
  2026.09.00, ainda não é. Trocar pelo `BasicSecureTextField` mudaria o
  modelo do campo (um `TextFieldState` no lugar do valor e do
  `onValueChange`) só na senha, e o Nome e o Formulário ficariam no outro.
- **O cancelamento ao sair da tela se escreve no Views e vem do escopo no
  Compose** (dependências ocultas, propensão a erros): no Views, a
  tentativa e o relógio são `Job`s do `lifecycleScope`, que só os cancela
  ao destruir a `Activity`; o `esconder()` cancela os dois à mão, no
  papel do `disconnectedCallback`, e sem esses `cancel()` o teste de
  conformidade falha (verificação 13). No Compose, a tentativa nasce no
  `rememberCoroutineScope()` do painel e o relógio no
  `LaunchedEffect(situacao)`; a saída do painel da composição cancela os
  dois sem uma linha na tela. Pôr a tentativa num escopo que não é o do
  painel (um `GlobalScope`) faz falhar a verificação 14. A preempção (a
  tentativa nova que cancela a anterior) se escreve igual nas duas, um
  `tentativa?.cancel()` antes de lançar a nova, como o `abort()` da web.
- **A espera do domínio é trocável, e não o despachante** (teste): o
  `autenticar` e o `iniciarRelogio` esperam pela variável `esperar` do
  domínio, que no aplicativo é o `delay` e no teste a regra
  `RelogioFalso` troca por uma espera que só o `avancar(ms)` retoma. O
  despachante de teste das corrotinas, a forma comum, prenderia o tempo
  ao relógio do teste do Compose, que o `waitForIdle` faz andar.
- **A captura copiava um quadro antigo** (ambiente de teste, fora da
  análise): com a API 37, o Robolectric 4.17 desenha de verdade, e o
  `captureScreenRoboImage` copia a superfície da janela (`PixelCopy`).
  No Login em Views, a cópia às vezes devolvia a tela de antes da última
  alteração, conforme quantos quadros a cena desenhara, e o `--conferir`
  acusava mudança sem mudança no código; o teste de conformidade, que lê
  as views, passava. O `capturar()` de
  `implementacoes/android/captura/Captura.kt` passou a desenhar a janela
  num `Bitmap` (commit `7bd5984`); das capturas do Android já
  versionadas, só a `android-compose-inicial` do Formulário mudou, em
  pixels do texto desabilitado, sem diferença visível.

## 17/10/2026, Busca no Android (commits `5e7b9c0` e `08673d6`, do ramo excluído)

A Busca no Views e no Compose ficou no ramo busca-no-android, que não
foi mesclado: com o Android fora da análise (ADR 0001), o autor
pediu em 19/10/2026 que o ramo fosse excluído. Eram dois commits,
`5e7b9c0` ("Implementa a Busca com sugestões no Views") e `08673d6`
("Implementa a Busca com sugestões no Compose"), e o segundo trazia no
`docs/achados-das-implementacoes.md` dele mais seis achados da Busca no
Android. Este, registrado aqui em 23/10/2026, é o que a tarefa
dos trabalhos futuros cita como o que o Android muda em relação à web
(tcc-dpci):

- **A mudança do campo por código dispara a busca no Views**
  (dependências ocultas, propensão a erros): na escolha de uma sugestão,
  o `setText` do campo chama o `TextWatcher` do `doAfterTextChanged`,
  que buscaria o rótulo da cidade, e a busca nova mostraria "Buscando…"
  e depois "Nenhuma cidade encontrada." ao lado do destino escolhido. Na
  web, o `.value` do Web Component não dispara o `input`, e no React e
  no Compose o estado novo não chama o `onChange` nem o `onValueChange`.
  O Views guarda o observador num campo, tira-o antes do `setText` e o
  põe de volta depois, um campo e duas linhas a mais que só existem por
  causa do *listener*; sem eles, falha a verificação "8 escolha não
  dispara busca". As outras formas são um sinal lido no observador, um
  estado a mais na `Activity`, ou o rótulo no último termo antes do
  `setText`, que muda o comportamento: colar de novo, num evento só, o
  termo de antes da escolha voltaria a buscar.

## 10/11/2026, a seleção do jogo no Placar ao Vivo na web (a partir do commit "Seleciona o jogo no Placar ao Vivo do Web Component")

Duas formas do MDN ficam recusadas em toda pasta que implementa a
seleção, porque a especificação (notas de 10/11/2026 da tcc-n2nx) pede
outra coisa; o `README.org` de cada pasta aponta para cá. Não servem a
uma DC, porque os dois atributos são do HTML, e não da notação:

- **A marca da linha selecionada**: o MDN pede o
  `aria-selected` numa `row` selecionada, e a especificação pede o
  `aria-current="true"`, que o autor escolheu com a alternativa à vista.
- **O foco na linha**: o MDN desaconselha o
  `tabindex` em conteúdo não interativo, e a especificação pede o
  `tabindex="0"` em cada linha, para o Enter e o Espaço a selecionarem.

O texto que citar a diferença a declara como escolha da especificação,
e não da notação.

## 03/12/2026, o Solid no `solid-js` 2 (a partir do commit "Passa o Solid ao solid-js 2")

As sete pastas do Solid passaram do `solid-js` 1.9.15 ao 2.0.4, com o
`@solidjs/web` 2.0.4 e o `@solidjs/vite-plugin` 3.0.1, que substitui o
`vite-plugin-solid` (decisão do autor de 03/12/2026). O `solid-js` 2 saiu
em 17/11/2026 (`npm view solid-js time`, lido em 03/12/2026). As
capturas ficaram as mesmas, e o teste de conformidade passa no build
de produção e no de desenvolvimento (`NODE_ENV=development npm run
conformidade -- <interface>/<pasta>`), que liga as guardas do
`solid-js` 2. O comportamento muda com os eventos que um script
despacha na mesma tarefa (abaixo).

### Receita, escrita antes da primeira pasta

- **Objetivo:** cada pasta do Solid compila e roda no `solid-js` 2.0.4,
  na forma que a documentação do `solid-js` 2 recomenda, com o mesmo
  comportamento, o mesmo contrato e as mesmas capturas.
- **Cenários que a conferem:** todos os das sete pastas, pelo `npm run
  conformidade`, e, nas partes que o `solid-js` 2 obriga a reescrever, os
  da limpeza ao sair da tela ("14 sair na tentativa cancela a
  requisição" e "13 sair na sessão fecha o relógio e o canal", no
  Login; "2 sair fecha a conexão e para o relógio", no Placar ao Vivo;
  "9 sair durante o envio cancela a requisição", na Reserva de
  Passagem), os do Exibir ("15 Exibir mostra a senha" e "15 Exibir de
  novo oculta a senha") e os da barra de fórmula da Planilha ("2
  selecionar mostra a fórmula na barra" e "14 trocar de célula
  descarta o rascunho").
- **Passos, na ordem:** as dependências e o plugin do Vite em cada
  `package.json` e `vite.config.ts`, e o `npm install`; o `render` do
  `@solidjs/web`; o `createEffect` em duas funções; a classe e o
  `aria-*`; o teste de cada pasta no build de produção e no de
  desenvolvimento; as capturas e os `.diff` das comparações; a
  limpeza que vive com a tela no `onSettled`, num passo à parte,
  depois da decisão do autor.

### Fontes

- docs.solidjs.com, *From Solid 1.x*
  (<https://docs.solidjs.com/migration/from-solid-1>, lida em
  03/12/2026). O rodapé diz "Released under the MIT License", com o
  link ao `LICENSE` do repositório da biblioteca (`solidjs/solid`);
  em 10/11/2026, o rodapé não dizia licença, e o repositório da
  documentação (`solidjs/solid-docs`) não tinha arquivo de licença
  (seção "Fontes" da mudança da seleção do jogo em
  `interfaces-graficas/placar-ao-vivo/nucleo/solid/README.org`).
  Valida o `from` novo e a leitura que só muda depois da microtarefa
  ou do `flush()`.
- O `CHEATSHEET.md` do pacote `solid-js` 2.0.4, no `node_modules` das
  pastas do Solid (lido em 03/12/2026), sob a licença MIT do pacote
  (campo `license` do `package.json`). Valida o efeito em duas
  funções (`:99`), o `onSettled` com a limpeza devolvida e o
  `onCleanup` reservado (`:156`), o `flush()` (`:85` e `:164`), o
  *setter* do *store* (`:746`), o `snapshot` (`:707`) e a função
  atualizadora (`:69`).
- react.dev, *useState*, seção "Updating state based on the previous
  state" (<https://react.dev/reference/react/useState>, lida em
  03/12/2026), e *flushSync*
  (<https://react.dev/reference/react-dom/flushSync>, lida em
  03/12/2026), sob
  a CC BY 4.0 (registrada na seção "Fontes" da mudança da seleção do
  jogo em `interfaces-graficas/placar-ao-vivo/nucleo/react/README.org`).
  Validam a leitura do estado pelo tratador entre dois cliques e o
  `flushSync`.

### O que mudou na notação, que a análise lê

- **O efeito em duas funções** (nível de abstração, dependências
  ocultas): o `createEffect` de uma função só saiu ("Two-arg form is
  the only form", `CHEATSHEET.md`). A primeira função lê os *signals*,
  e a segunda age e devolve a limpeza:
  `createEffect(situacao, (atual) => { ... return iniciarRelogio(...); })`,
  no lugar do `onCleanup` dentro do efeito. A dependência fica na
  primeira função, separada da que age, como no vetor do `useEffect`
  do React.
- **A limpeza ao sair da tela no `onSettled`** (dependências ocultas,
  proximidade de mapeamento): o `CHEATSHEET.md` (`:156`) reserva o `onCleanup` à
  limpeza dentro das computações e pede, para o que vive com o
  componente, o `onSettled` "with a returned cleanup" (decisão do autor
  de 03/12/2026, com o `onCleanup` no corpo do componente como
  alternativa recusada). A função do `onSettled` devolve a limpeza:
  `onSettled(() => () => controlador?.abort())`, no Login e na Reserva.
  O canal do Login nasce dentro do `onSettled`, como no
  `useEffect(..., [])` do React, e por isso fica numa variável que a
  função preenche, e não numa constante.
- **A escrita aparece na leitura só depois da microtarefa ou do
  `flush()`** (propensão a erros, dependências ocultas): "A read
  immediately after a setter returns the last committed value" (guia
  de migração; `CHEATSHEET.md:85`). O `selecionar`
  da Planilha escrevia a seleção e relia a fórmula pela função
  `formula`, que lê a seleção pelo *signal*, e mostrava a da célula
  anterior; dois cenários do
  teste o pegaram (2 e 14). A correção lê a fórmula pelo nome recebido,
  como o React e o Lit já faziam.
- **Dois cliques que um script despacha na mesma tarefa somam um**
  (propensão a erros): pelo
  mesmo motivo, o tratador que lê o *signal* para escrever o valor
  seguinte (`setContador(contador() + 1)`, `setSenhaVisivel(!senhaVisivel())`,
  `setPausado(!pausado())`) perde um de dois cliques que um script
  despacha na mesma tarefa (`botao.click(); botao.click()`), sem o
  `flush()` entre eles. Medido no Contador em 03/12/2026 (no Exibir e
  no Pausar, pelo mesmo mecanismo, sem medida), num script do Playwright fora do git: o Solid
  2 e o React (`setContador(contador + 1)`) ficam em 1, e o Lit e o Web
  Component, em 2; o duplo clique real, pelo Playwright, soma 2 em
  todos. O react.dev diz que "React always makes sure that for
  intentional user actions, like clicks, the `age` state variable
  would be updated before the next click", e que a função atualizadora
  serve "if you do multiple updates within the same event"; o
  `CHEATSHEET.md` mostra `setCount(c => c + 1); // updater form` (`:69`). O
  código fica com a leitura do *signal*, como o React (decisão do autor
  de 03/12/2026), e o Solid 2 passa a ter, nisso, o comportamento do
  React. A decisão vale, sem medida, para os outros tratadores que leem
  um *signal* escrito por outro evento da mesma tarefa: o Enter da
  Planilha logo depois de selecionar outra célula, o `tentar()` do
  Login logo depois da digitação e duas setas do `andar` do Placar ao
  Vivo sem filtro (decisão do autor de 03/12/2026).
- **O foco depois da escrita pede o `flush()`** (dependências ocultas,
  propensão a erros): o `andar` do Placar ao Vivo com filtro escreve a
  seleção e passa o foco ao outro botão, que só se habilita quando a
  tela mostra a seleção nova. Com dois resultados (o filtro "C"), o
  outro botão ainda estava desabilitado no `focus()`, e o foco se
  perdia no Solid 2 e no React com filtro, e não no Solid 1.9 nem no
  Web Component (medido em 03/12/2026, num script do Playwright fora
  do git). O cenário "o anterior que fica desabilitado passa o foco ao
  próximo entre dois resultados" do filtro o confere, e o conserto
  mostra a seleção antes do `focus()`: `flush()` no Solid
  (`CHEATSHEET.md:164`) e `flushSync(() => setSelecionado(codigo))` no
  React, que o react.dev dá para "integrating with third-party code
  like browser APIs" (decisão do autor de 03/12/2026). Só as pastas
  com filtro chegam a dois resultados.
- **A leitura no corpo do componente avisa** (`STRICT_READ_UNTRACKED`,
  só no build de desenvolvimento): o rascunho da Planilha começava com
  `createSignal(formula())`, e agora começa com o valor inicial da
  primeira célula, como o React.
- **O `false` num `aria-*` tira o atributo**: nos tipos do
  `@solidjs/web` 2.0.4, o `aria-checked` aceita `"true"`, `"false"`,
  `"mixed"`, `false` ou `undefined`, e os dois últimos o removem
  (`types/jsx.d.ts:301`, `:305` e `:360`), enquanto o Solid 1 escrevia
  `aria-checked="false"`.
  O código passou a `senhaVisivel() ? "true" : "false"`, como o Lit da
  Reserva; o React segue com o booleano.
- **Sem `classList`**: a classe condicional vai no `class` com objeto,
  `class={{ alerta: noPalpite(jogo, placar()) }}`.

### O que o teste pegou

Os cenários 2 e 14 da Planilha, acima. Os defeitos de propósito, na
mesma sessão: sem a limpeza do `abort()` no Login, "14 sair na
tentativa cancela a requisição" falha; sem o `close()` da conexão no
Placar ao Vivo, "2 sair fecha a conexão e para o relógio" e "3 voltar
começa aguardando" falham. Os da limpeza no `onSettled` e o do foco
estão no `README.org` de cada pasta.

### A ponte do Solid ao RxJS no `solid-js` 2

O `from` ainda existe, mas não devolve mais o *signal*: devolve um
iterável assíncrono que uma computação consome (guia de migração,
"`from`: same name, and it now returns an async iterable for a
computation to consume"). A forma da documentação é o memo,
`createMemo(() => from(estado$))`, e ele guarda o estado inteiro num
valor só, como o `from` da 1.9: a alteração de uma chave notifica quem
lê qualquer chave.

O `solid-js` 2 tem formas que alimentam um *store* e notificam só a
chave que se alterou, medidas num protótipo em 03/12/2026 (fora do git), com uma
fonte que emite `{ a: 1, b: 1 }` e depois `{ a: 2, b: 1 }`:

- `createStore(() => from(estado$), inicial)`, o *store* derivado da
  fonte, e `createProjection(() => from(estado$), inicial, { key: null
  })`: depois da segunda emissão, só o efeito que lê `a` roda. O
  `CHEATSHEET.md` põe o *store* derivado ao lado da reconciliação por
  chave, que é da projeção, e não do *setter*;
- a inscrição à mão no `onSettled`, com `setEstado(() => novo)`; com a
  inscrição no corpo do componente, uma fonte que emite ao se
  inscrever, como o `BehaviorSubject`, tenta escrever no *store*
  dentro do corpo do componente, e a guarda do `solid-js` 2 interrompe
  a escrita com `REACTIVE_WRITE_IN_OWNED_SCOPE` no build de
  desenvolvimento.

O *setter* que devolve um objeto novo troca o primeiro nível, e não o
funde: a chave que o objeto novo omite sai do *store*. Com o `solid-js`
2.0.4, `setEstado(() => ({ a: 2 }))` sobre `{ a: 1, b: 1 }` deixa
`{ a: 2 }`; o rascunho alterado no lugar
(`setEstado((rascunho) => { Object.assign(rascunho, { a: 2 }); })`)
e o objeto novo com todas as chaves guardam o `b` (medido em Node, fora do git, em 03/12/2026). Na 1.9, o
`setEstado(objeto)` fundia o primeiro nível e guardava a chave omitida,
que é o que a forma fixada para o Solid com mensagem supõe
(`interfaces-graficas/AGENTS.md`, `solid-reducer/`).

O `unwrap` dessa forma (`setEstado(reducer(unwrap(estado), acao))`)
virou `snapshot` no `solid-js` 2 (`CHEATSHEET.md:707`), e o *setter*
recebe uma função, que altera o rascunho ou devolve o objeto novo
(`:746`):
`setEstado(() => reducer(snapshot(estado), acao))`, que, com o *reducer*
que devolve sempre todas as chaves, não perde nenhuma. A escolha entre
as formas fica com as colunas do Solid da rodada da refatoração
(tcc-e0ef e tcc-prmz).

## 03/12/2026, o `reconcile` no lote do Placar ao Vivo com o `solid-js` 2 (commit `06dccc195`)

A medida é da versão do Placar ao Vivo com o alerta do palpite e o
painel de detalhe, que saíram do Solid em 04/12/2026 (commit
`48cb74175`), pela decisão do ADR 0002, e não foi refeita no Placar sem eles: os
números abaixo contam o alerta e o lote com o detalhe aberto.

No `solid-js` 2.0.4, o `reconcile` na forma do `CHEATSHEET.md` não
afina o lote do Placar ao Vivo: o lote recalcula 18 expressões com ele
e sem ele, como no Solid de origem. Só com uma cópia profunda do estado
antes do `reconcile` o lote cai a 5 a 7 expressões: 5 no lote de 4,5 s,
como as 5 que o protótipo da tcc-9pzo mediu em 10/11/2026 no `solid-js`
1.9.15 (18 contra 5). A
medida não muda o código: o Solid com mensagem segue sem o
`reconcile`. Não serve a uma DC: é a propagação que a forma
recomendada teria, e não o que a notação mostra.

Contagem das expressões que rodam de novo a cada ação, nas mesmas da
medida de 10/11/2026 (situação, atualização e, por linha, placar,
tempo, gols novos e alerta):

| Ação | origem (`solid/`) | `solid-reducer/` | com `reconcile` | `reconcile` com cópia | `createStore` derivado |
|---|---|---|---|---|---|
| lote (3,5 s) | 18 | 18 | 18 | 7 | 18 |
| lote (4,5 s) | 18 | 18 | 18 | 5 | 18 |
| lote com o detalhe aberto (10,5 s) | 18 | 18 | 18 | 6 | 18 |
| tique | 1 | 1 | 1 | 1 | 1 |
| pausar | 3 | 3 | 3 | 3 | 3 |
| retomar | 3 | 3 | 3 | 3 | 3 |

No lote de 3,5 s, a forma com cópia recalcula os minutos dos quatro
jogos, a atualização e os gols novos de dois jogos; pela leitura de
quem mediu, são os dois que marcaram no lote de 2 s, cujos gols novos
mudam de valor de verdade. Em 10/11/2026, o mesmo lote deu 5 com o
`reconcile` (os minutos e a atualização, sem gols novos), e nada
explica ainda a diferença.

As formas medidas, a partir das pastas `solid/` e `solid-reducer/` do
Placar ao Vivo no commit `06dccc195`:

- com `reconcile`: o `reconcile` dentro do *setter* com rascunho,
  adaptado da seção "Stores" do `CHEATSHEET.md` do `solid-js` 2.0.4,
  que o aplica a uma sub-árvore com a chave
  (`reconcile(serverTodos, "id")(s.todos)`;
  `acervo/solidjs2026i-cheatsheet.md`, l. 187-189); aqui, à raiz e sem
  chave, porque o estado não tem lista:
  `setEstado((rascunho) => { reconcile(reducer(snapshot(estado),
  acao))(rascunho); })`;
- `reconcile` com cópia: o mesmo, com `structuredClone` no estado que o
  *reducer* devolve; só a cópia muda;
- `createStore` derivado: o estado cru num `createSignal` e
  `createStore(() => bruto())`, a forma de função que o `CHEATSHEET.md`
  indica para a reconciliação por chave (l. 188).

Causa provável, que não se leu no código do `@solidjs/signals`: o
*reducer* devolve `{ anterior: estado.lotes.atual, atual: acao.lote }`,
e o lote atual passa a ser também o anterior; se o `reconcile` do 2.0.4
adota o objeto que recebe como base do *proxy*, o mesmo objeto fica na
base de dois caminhos, e o lote seguinte notifica a tabela inteira. A
hipótese se apoia só na diferença entre a forma com cópia e a sem ela.
Nos 2 s iniciais, as formas com `reconcile` e o *store* derivado
recalculam 6 placares e 6 alertas contra 8 da origem, como no 1.9; a
perda começa no lote seguinte.

Método: o da tcc-9pzo
(`tmp/prototipos/2026-11-10-solid-mensagem/medir.mjs`), Playwright 1.63
com o relógio falso, uma contagem em cada célula e no efeito da
conexão, zerada antes de cada ação. Cada forma roda no seu Vite, a
partir da pasta do ramo principal copiada, com a contagem posta por
script, e não escrita à mão como em 10/11/2026. A interface da segunda
rodada tem a seleção e o detalhe, e o compilador do `solid-js` 2 põe
os atributos de um elemento num efeito só: nas formas sem cópia, o
`aria-current` da linha roda de novo com a classe do alerta, 4
expressões a mais em cada lote. A tabela conta só as expressões de
10/11/2026 e deixa de fora o `aria-current` e as três células do
detalhe: no lote com o detalhe aberto, as de fora somam 7 nas formas
sem cópia e 2 na forma com cópia.
Aos 9,5 s, todas as formas mostram o mesmo placar e uma conexão, sem
erro na página. A medida e os scripts ficaram fora do git.

## 05/12/2026, a Reserva de Passagem nas colunas da segunda rodada (a partir do commit "Refatora a Reserva do React para o useReducer")

Duas decisões valem para mais de uma das cinco colunas que a Reserva
ganhou para a comparação com o Login (tcc-0v1i). Não servem a uma DC:
são formas comuns às colunas, e não o que uma notação mostra contra a
outra.

O estado inicial sai de uma função, `inicial()`, e não de uma constante
`INICIAL`, como no Login: as duas datas começam no dia de hoje, e a
constante leria o dia uma vez só, ao carregar o módulo, e não ao abrir a
tela. No React com `useReducer`, a função vai ao terceiro argumento,
`useReducer(reducer, null, inicial)`, pela seção "Avoiding recreating
the initial state" da referência do `useReducer` em react.dev; no React
com RxJS e nos derivados, a loja nasce de
`useState(() => criarLoja(inicial()))`; no Solid com mensagem, o
*store* nasce de `createStore(inicial())`; e no Solid com RxJS, uma
chamada só dá o mesmo objeto à loja e ao *store* derivado,
`const semente = inicial();`. Pastas: `react-reducer/`, `react-rxjs/`,
`react-rxjs-derivados/`, `solid-reducer/` e `solid-rxjs/`.

O envio que ignora o reenvio (O1 "ignorar") fica no tratador, pela
guarda `if (controlador.current) return;` no React e `if (controlador)
return;` no Solid, em todas as colunas, como na origem. A forma do RxJS
para essa política, um `exhaustMap` sobre um fluxo de envios, levaria a
coordenação do envio e a limpeza ao fluxo: uma segunda mudança na
orquestração, no mesmo passo, e o par com o Login, que deixa a
substituição no tratador (`controlador.current?.abort();` no React e
`controlador?.abort();` no Solid), se perderia. No Login e na Reserva,
o passo à acumulação muda o caminho do estado, e
não a política do pedido novo. Pastas: `react-rxjs/` e `solid-rxjs/`,
com a remissão de `react-rxjs-derivados/`.
