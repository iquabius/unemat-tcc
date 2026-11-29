# Desktop: os três pares candidatos

Referência. Os três pares candidatos a representar o *desktop*, Swing ×
JavaFX, Windows Forms × WPF e Qt Widgets × QML: que modelo de
programação cada tecnologia cobre, como a notação dela escreve a
coordenação, os valores derivados e a tela, e a pré-análise de cada par
implementado. O *desktop* está fora da análise desde 17/10/2026 (ADR
0001), e a nota fica como referência para os trabalhos futuros da
conclusão (tcc-dpci); o código dos pares implementados saiu do repositório
em 25/10/2026 e fica no commit anterior ao que tirou a pasta
`fora-da-analise/`. Serviu à tarefa "Representar uma plataforma desktop"
(tcc-a0w) e às três que implementavam e pré-analisavam os pares: Swing ×
JavaFX (tcc-dwg), Windows Forms × WPF (tcc-74m) e Qt Widgets × QML
(tcc-jhl). Os números de uso estão em
`tmp/pesquisas/2026-10-08-desktop-java/devlog.md` (coletados em
08/10/2026).

**Conclusão.** Desde 17/10/2026, o *desktop* está fora da análise (ADR
0001): o par que só ele tinha, o imperativo por atualização manual
contra o declarativo por atualização granular com a mesma montagem da
tela, passou à web pelo Web Component com *signals* (ADR 0013), e o que
cada par acrescentaria fica para os trabalhos futuros da conclusão. Os
três pares repetem a mesma divisão: uma tecnologia de eventos, do
imperativo por atualização manual, e outra que liga propriedades, do
declarativo por atualização granular; nenhum cobre o declarativo por
re-renderização. A célula granular era hipótese a conferir: no JavaFX, a
pré-análise de 09/10/2026 sustenta o mecanismo granular, com as
dependências escritas à mão; na QML, a confirma, com o rastreamento
automático. Só Swing × JavaFX, com a tela do JavaFX montada em código
Java, mantém a montagem da tela e isola o modelo de programação (seção
"Swing × JavaFX (Java)"). Que tipos de exigência de coordenação o Swing
× JavaFX cobria está em `docs/exigencias-de-coordenacao.md`, seção
"Cobertura por par", na versão do commit `3ada83b`.

## Swing × JavaFX (Java)

| Tecnologia | Modelo de programação | Coordenação | Montagem da tela | Fontes |
|---|---|---|---|---|
| Swing | imperativo por atualização manual | `addActionListener` e afins | código Java | tutorial "Writing Event Listeners" (Oracle) |
| JavaFX | declarativo por atualização granular, com as dependências escritas à mão (pré-análise abaixo) | *properties* e *bindings*, dependências explícitas | código Java (`javafx`) e FXML (`javafx-fxml`) | tutorial "Using JavaFX Properties and Binding" (Oracle, Release 8); "Introduction to FXML" (OpenJFX); Kiss (2014); Kruk et al. (2017, ICALEPCS) |

- **Uso** (08/10/2026): o Swing tem mais perguntas e aplicativos
  distribuídos; o JavaFX, mais dependentes e repositórios; o *desktop*
  Java é menor que o Android em todas as medidas indiretas.
- **Implementação** (09/10/2026): Formulário e Lista em três tecnologias,
  `casos/<interface>/swing/`, `javafx/` e `javafx-fxml/`, num projeto
  Gradle em `casos/desktop/`; desde 13/10/2026, em
  `casos/fora-da-analise/`, desde 14/10/2026,
  `implementacoes/fora-da-analise/`, com as instruções no `README.org` de
  lá, e em 25/10/2026 saiu do repositório. Decisões do autor em
  09/10/2026: as duas interfaces que conferem a web; testes de
  conformidade sem capturas; o JavaFX em código e em FXML; o domínio do
  Android, em Kotlin, pela JVM. Os testes de conformidade (19 verificações
  no Formulário, 11 na Lista) passam nas seis, no Linux, com o JavaFX 27
  na plataforma Headless.
- **Testes de conformidade sem AssertJ Swing nem TestFX**: cada tecnologia
  tem uma `Tela` de teste escrita à mão, com a mesma API das do Android,
  que acha os campos pelo rótulo e dispensa robô de mouse e teclado.
  Bastou para as verificações dos dois testes, e as duas bibliotecas não
  foram testadas; voltam à mesa se as capturas entrarem.
- **Cuidado**: o "JavaFX" de Maier, Rompf e Odersky (2010) é o JavaFX
  Script, com `bind` na linguagem, não a API Java atual.

### Pré-análise por modelo de programação

Fontes lidas em 09/10/2026: Oracle, "Writing Event Listeners" (The Java
Tutorials, escritos para o JDK 8), páginas "Introduction to Event
Listeners" e "General Information about Writing Event Listeners";
Oracle, "Using JavaFX Properties and Binding" (Release 8); OpenJFX,
"Introduction to FXML" e javadoc de `Bindings` (JavaFX 27); Kiss (2014,
p. 28-29 e 38-39), conferido no PDF. O que não vem delas está marcado
como leitura nossa, a conferir pelo autor. As observações feitas ao
implementar, com data e commit, estão em
`docs/achados-das-implementacoes.md` (09/10/2026), e aqui aparecem
resumidas. As comparações com o Web Component são do código de
16/10/2026; até ali, eram com o jQuery, que ficou fora (ADR 0013).

**Exigências de coordenação evento → estado → tela e estado derivado
(Formulário).**

- **Swing**: cada *listener* chama `validar()`, que recalcula todos os erros
  e escreve na tela (`setText`, `setVisible`, `setEnabled`), como o
  `MainActivity` do Views e o Web Component. O tutorial registra os
  *listeners* com `addXListener` e explica que interfaces com vários
  métodos obrigam a implementar todos, salvo quando a API traz uma
  classe *adapter*. O `DocumentListener`, que avisa a alteração do
  texto, tem três métodos e nenhum *adapter* no JDK 25: a tela escreve
  uma classe anônima com três corpos iguais (leitura nossa: prolixidade e
  viscosidade, sem equivalente no `addEventListener("input")` do Web
  Component nem no `doAfterTextChanged` do Android, que vem de uma
  biblioteca).
- **JavaFX**: não há `validar()`. Cada erro é um
  `Bindings.createStringBinding(cálculo, dependências...)`, e a tela se
  liga a eles (`textProperty().bind`, `visibleProperty().bind`,
  `disableProperty().bind`); o construtor roda uma vez, como o
  componente do Solid (leitura nossa). O tutorial descreve a avaliação
  preguiçosa: a alteração só invalida, e o valor se recalcula quando lido.
  O estado são as propriedades dos próprios controles
  (`nome.textProperty()`), sem o par `value={nome()}` e `onInput` do
  Solid (leitura nossa).
- **Dependências**: Kiss (2014, p. 28) vê as dependências de um
  `createXBinding` "listed explicitly", o que as torna visíveis, e
  (p. 28-29) a repetição delas, já lidas dentro da função, piora a viscosidade: numa
  mudança de requisito, a dependência nova "could be forgotten". A
  implementação confirma: tirar `ida.textProperty()` da lista do
  `erroOrdem` compila, e as 19 verificações do teste de conformidade
  passam, porque o teste nunca muda a ida depois de escolher "Ida e
  volta"; o erro só aparece ao mudar a ida com a volta já preenchida.
  Leitura nossa: é o
  mesmo tipo de erro da lista de dependências do `useMemo` e do
  `useEffect` no React, que o Solid e o Angular com *signals* não têm,
  porque rastreiam sozinhos o que a função lê. O JavaFX fica, assim, com o mecanismo do granular (só o *binding* que lê
  a propriedade invalidada se recalcula) e a notação de dependências do
  React.
- **Os *callbacks* no JavaFX** ficam onde o evento entra no estado: o foco
  (`focusedProperty().addListener`, que marca o campo tocado), o clique
  (`setOnAction`) e a pseudoclasse `:invalido`, que não tem propriedade
  para ligar e acompanha o erro por uma inscrição (`subscribe`) (leitura
  nossa: o Solid liga `aria-invalid={...}` direto). Os dois primeiros têm
  par no Solid (`onBlur`, `onSubmit`); o terceiro é lacuna da notação
  (leitura nossa).

**Exigência de coordenação lista derivada (Lista).**

- **Swing**: `atualizarLista()` filtra e ordena com *streams* e troca o
  conteúdo do `DefaultListModel` (`clear` e `addAll`), como o
  `replaceChildren` do Web Component no Quadro; os três *listeners* a
  chamam.
- **JavaFX**: a lista visível são dois objetos, `FilteredList` e
  `SortedList`, com `predicateProperty` e `comparatorProperty` ligados a
  `createObjectBinding` sobre os controles; a contagem e o aviso de
  vazio se ligam à lista. Não há função que refaça a lista. Kiss (2014,
  p. 38) descreve o processo que as coleções observáveis e filtradas
  põem em marcha como "a small change propagation", e (p. 38-39) a
  dependência criada num *callback* como não expressa, só estabelecida
  no corpo dele; aqui nenhum *callback* liga as listas. Leitura nossa: o
  derivado que o Solid escreve num `createMemo` com `filter` e `sort` se
  divide em dois objetos, cada um com a sua lista de dependências.
- **Montagem dos itens**: igual nas três. A `JList` desenha cada item com um
  *renderer* reaproveitado, e a `ListView`, com células de uma fábrica
  que as reaproveita (`updateItem`), no papel do *adapter* do Views. O
  FXML não tem como repetir um trecho por item, e a célula do
  `javafx-fxml` também é código Java (leitura nossa).

**Montagem da tela: código Java × FXML.**

- `swing` e `javafx` montam a tela com as mesmas chamadas e na mesma
  ordem (criar o controle, `setLabelFor`, adicionar ao painel vertical):
  o par isola o modelo de programação, e é o par controlado do
  imperativo contra o declarativo por atualização granular que a web não
  tem (tarefa "Decidir como a análise atribui as diferenças entre o
  imperativo e os declarativos onde a web não tem par controlado",
  tcc-4ie); na web, o Web Component × Lit põe o imperativo contra o
  declarativo por re-renderização (ADR 0013).
- `javafx` e `javafx-fxml` têm os mesmos *bindings*, com os mesmos nomes,
  e o `diff` entre eles mostra só a montagem: os campos com `@FXML`, o
  `initialize` no lugar do construtor e o tratador ligado por nome
  (`onAction="#reservar"`). É um segundo par, o mesmo modelo de
  programação com duas montagens, como Solid × Angular com *signals*
  (leitura nossa).
- O FXML é, pela documentação, "a scriptable, XML-based markup language
  for constructing Java object graphs". Na implementação, o rótulo que
  nomeia o campo exige o campo declarado dentro do `labelFor` e trazido
  ao painel com `<fx:reference>`, porque a referência por `$nome` não
  enxerga um elemento declarado depois (leitura nossa); o nome do
  tratador e os `fx:id` ligam o XML ao controlador por *strings*,
  conferidas só ao carregar (leitura nossa: dependência oculta). Kiss
  (2014, p. 38, nota 19) não usou FXML porque pioraria o nível de
  abstração e não reduziria a prolixidade, pela verbosidade do XML.

**Linhas da tela.** Contagem preliminar, linhas não vazias e sem
comentários, com os *imports*, do arquivo da tela (sem domínio, estilo
nem `Main`); o *script* do ADR 0017 ainda não existe:

| Interface | Swing | JavaFX (código) | JavaFX (FXML: Java + XML) | Views (Kotlin + *layout*) | Compose |
|---|---|---|---|---|---|
| Formulário | 127 | 117 | 100 + 57 | 79 + 83 | 121 |
| Lista | 123 | 104 | 84 + 33 | 77 + 61 | 65 |

**O que o par acrescenta** (leitura nossa, sobre as fontes acima).

- O par mais controlado do delineamento: Swing e JavaFX em código
  diferem só na coordenação, na mesma linguagem, plataforma e montagem
  da tela.
- Uma tecnologia do declarativo por atualização granular fora da web,
  com uma diferença que a web não mostra: a dependência escrita à mão,
  visível e esquecível, contra o rastreamento automático do Solid e do
  Angular com *signals*.
- Um segundo par de montagens dentro de um modelo de programação (código
  Java × FXML), com os *bindings* idênticos.
- Custos vistos: o domínio Kotlin chamado do Java aparece na tela como
  `DominioKt` e `getProdutos()`; o *plugin* do OpenJFX (0.1.0, de
  2023) obriga a desligar o *cache* de configuração do Gradle 9; as capturas
  idênticas do ADR 0041 não foram tentadas; o Swing não tem *placeholder*
  nos campos.

## Windows Forms × WPF (C#)

| Tecnologia | Modelo de programação | Coordenação | Montagem da tela | Fontes |
|---|---|---|---|---|
| Windows Forms | imperativo por atualização manual | eventos com tratadores ligados por delegados | código C# (gerado pelo *designer*) | "Events Overview", Windows Forms (Microsoft) |
| WPF | declarativo por atualização granular (hipótese) | *data binding* com `INotifyPropertyChanged`, MVVM | XAML | "Data binding overview" (Microsoft); Gossman (2005), origem do MVVM; Fuksa et al. (2025, LNCS) |

- **Uso**: entre quem programa em C#, Windows Forms 23% e WPF 18% (JetBrains,
  State of .NET 2025); no Brasil, C# é a 2ª linguagem principal (2.496
  de 17.046, Código Fonte TV 2026).
- **Precedente pelas DCs**: Mernik et al. (2009, `mernik2009` no
  `refs.bib`), citado em `docs/paradigma-modelo-e-notacao.md`, seção
  "Unidade comparada e evidência: o TCC compara categorias", e Kosar et
  al. (2010, ComSIS), com Mernik entre os autores, comparam XAML e C#
  Forms; no de 2010, com 36 programadores, o XAML teve mais acertos
  (64,34% contra 43,37%), sobretudo nas questões de mudança. Mede a
  montagem da tela, não o *binding*, e os participantes conheciam pouco
  o XAML.
- **Só no Windows** (o autor tem Windows). O Windows Forms também tem *data
  binding* (Microsoft, 2022; no .NET 8, um motor no estilo do WPF): o
  Windows Forms usa só eventos nas três rodadas (decisões do autor em
  14/10/2026 e 15/10/2026, ADR 0001). Na primeira e na segunda rodada, o
  WPF escreve o `INotifyPropertyChanged` e o `ICommand` à mão, com o que o
  WPF e o .NET trazem, e o CommunityToolkit.Mvvm entra só na terceira
  (decisão do autor em 15/10/2026, pela regra do ADR 0031, que saiu em
  31/10/2026, `docs/processo/historico-dos-adrs.md`). Não é o caminho
  mais comum no ecossistema, em que o CommunityToolkit.Mvvm tem 98,6%
  dos downloads das candidatas.

## Qt Widgets × QML (C++ e QML)

| Tecnologia | Modelo de programação | Coordenação | Montagem da tela | Fontes |
|---|---|---|---|---|
| Qt Widgets | imperativo por atualização manual (*signals* e *slots*) | `QObject::connect` | `.ui` do Qt Designer (XML) | "Signals & Slots", Qt 6; Mijailović e Milićev (2014, IJHCS, p. 764-765) |
| QML | declarativo por atualização granular | *property bindings* com rastreamento automático | QML, com expressões em JavaScript | "Property Binding", Qt 6; Vander Zanden et al. (2001, TOPLAS); Raffaillac (2019, tese, p. 74); Paimen e Pohjalainen (2011) |

- **Uso**: nenhuma fonte com método separa Widgets de QML; Qt em 28% de
  quem programa em C++ (JetBrains, State of C++ 2025). Quem programa em
  C++ é quem mais faz *desktop*: 59%, contra C# 53% e Java 21% (JetBrains 2022,
  plataforma por linguagem).
- **Dependências ocultas**: os *signals* e *slots* as escondem (Forster
  et al., CSMR 2013, só o resumo lido). Desde o Qt 6, o C++ também tem
  propriedades *bindable*, que confundem a fronteira; as implementações
  não as usam.
- **Multiplataforma.** C++ é a linguagem mais distante do resto do TCC; as
  expressões da QML são JavaScript.

Mijailović e Milićev (2014, p. 764-765) põem AWT, Swing, Delphi e
similares entre as tecnologias cujo comportamento se baseia "almost
exclusively on event-handlers", com o Qt acrescentando *signals* e
*slots*; e WPF, Silverlight, Qt Quick e a própria API de interface do
Android entre as declarativas, que usam linguagem de expressão para o
*data binding*. Como o Android com Views cai no grupo declarativo pelo
*layout* XML, essa classificação fala da montagem da tela, e não da
coordenação: não basta para pôr o WPF e a QML no declarativo por
atualização granular, que é o que a pré-análise tem de mostrar.

### Implementações

Em 09/10/2026, commit `73a9a11`.

Formulário e Lista, em `casos/<interface>/qt-widgets/` e
`casos/<interface>/qml/`, com o domínio em C++ em
`casos/<interface>/dominio-cpp/` e um projeto CMake único em `casos/qt/`;
desde 13/10/2026, em `casos/fora-da-analise/`, desde 14/10/2026,
`implementacoes/fora-da-analise/`, com a instalação no `README.org` de lá,
e em 25/10/2026 saiu do repositório.
Decisões do autor em 09/10/2026: as duas interfaces que conferem a web;
testes de conformidade já, capturas só se o par entrar; o Qt Widgets monta
a tela num `.ui` e coordena por `connect`, sem propriedades *bindable*; a
QML guarda o estado nas próprias propriedades, com os derivados em
*bindings*, e não num `QObject` com `NOTIFY`. Os testes de conformidade,
em Qt Test, repetem as 19 e as 11 verificações dos testes da web, e passam
nas quatro implementações com o Qt 6.10.2, no Linux.

### Pré-análise por exigência de coordenação

Em 09/10/2026.

O que vem das fontes leva a fonte; o resto é leitura nossa, feita sobre o
código de `73a9a11`, e está marcado assim. As comparações com o Web
Component são do código de 16/10/2026; até ali, eram com o jQuery, que
ficou fora (ADR 0013).

**Evento → estado → tela (Formulário).** No Qt Widgets, cada campo liga o
*signal* `textChanged` ao *slot* `validar`, que relê os textos dos campos,
recalcula todos os erros e envia o resultado para a tela
(`mostrarErro`, `setEnabled`). É a forma do Web Component e do Views:
um tratador que revalida o formulário inteiro e escreve em cada
elemento. A
documentação apresenta os *signals* e *slots* como alternativa aos
*callbacks*, que "may suffer from problems in ensuring the
type-correctness of callback arguments", e diz que o objeto que emite
"does not know or care whether anything is receiving the signals it
emits" (Qt 6, "Signals & Slots", lida em 09/10/2026). Leitura nossa: na
notação, o *slot* continua sendo um *callback* registrado; o que muda é
a checagem de tipos na conexão e o desacoplamento entre quem emite e
quem recebe, não o modo de coordenar. Isso confirma a classificação de
Mijailović e Milićev (2014, p. 764-765), que tratam o Qt como
tecnologia de tratadores de eventos com *signals* e *slots* acrescentados.

Na QML, não há função de validação nem escrita na tela. O estado é o
texto dos próprios campos (`nome.text`), e cada erro é uma propriedade
ligada a uma expressão (`readonly property var erroNome:
Dominio.erroDoNome(nome.text)`); a tela lê as propriedades (`enabled:
!tela.temErro`, `invalida: erro !== null`). "Behind the scenes, the QML
engine monitors the property's dependencies [...] When a change is
detected, the QML engine re-evaluates the binding expression" (Qt 6,
"Property Binding", lida em 09/10/2026). É o mecanismo do `createMemo` do
Solid, com precedente revisado na detecção automática de parâmetros do
Garnet e do Amulet (Vander Zanden et al., 2001). Leitura nossa: isso
confirma a QML na coluna do declarativo por atualização granular, que na
tabela era hipótese, e a separa do JavaFX, que lista as dependências, e
do WPF, que as notifica à mão (seção "O que comparar dentro do
granular").

**Estado derivado e campos dependentes (Formulário).** No Qt Widgets, a
volta habilitada depende do tipo de voo num *slot* próprio, ligado ao
`currentIndexChanged` da seleção, separado do `validar`; quem lê o
`validar` não vê que a volta também se altera ali (leitura nossa:
dependência oculta). Na QML, a regra fica no campo: `enabled:
tela.idaEVolta`.

O "tocado" mostra os dois modelos de programação lado a lado. O
`QLineEdit` não tem *signal* de saída do campo (o `editingFinished` só
sai se o texto foi alterado), e a implementação liga o `focusChanged` da
aplicação inteira, filtrando os campos pelo ponteiro. Na QML, cada campo
tem `property bool tocado` e `onActiveFocusChanged: if (!activeFocus)
tocado = true`: o evento continua escrito como tratador, e só o que
deriva dele é *binding*, como o `onBlur` do Solid. Leitura nossa: o
declarativo por atualização granular não elimina o tratador de evento;
elimina a escrita na tela.

**Lista derivada (Lista).** No Qt Widgets, o *slot* `atualizarLista`
filtra e ordena o catálogo, apaga a `QListWidget` e monta um *widget*
por produto a partir do `ItemProduto.ui`, como o `replaceChildren` do
Web Component no Quadro e o `Adapter` do Views. Na QML, a lista visível
é uma propriedade
ligada à expressão `Dominio.produtos.filter(...).sort(...)`, que lê o
texto da busca e as duas seleções, e o `ListView` a usa como modelo, com
um `delegate` por item, como o `map` do JSX. O `ListView` só monta os
itens que cabem na janela, como o `RecyclerView` e a `LazyColumn`
(observado nos testes de conformidade). Leitura nossa: a lista derivada
se escreve como no Solid, um valor derivado; o que acontece com os itens
quando o modelo se altera (se o `ListView` refaz todos) fica a conferir na
documentação.

**Montagem da tela.** O Qt Widgets separa a estrutura (`.ui`) da
coordenação (C++), como o Views; a QML junta as duas no mesmo
arquivo, como o JSX. O par, portanto, muda a montagem da tela junto com
o modelo de programação, como Views × Compose, e não a isola. O `.ui` é
o formato que o Qt Designer grava: cada propriedade ocupa três ou mais
linhas de XML.

Contagem provisória, feita em 09/10/2026 sobre o código de `29b9994`:
linhas não vazias e sem comentário, sem domínio, estilo, a ponte do
domínio para a QML nem o `main.cpp`, que só abre a janela; o
`MainActivity.kt` do Android entra, porque nele está a coordenação;
ainda sem o *script* do ADR 0017.

| Interface | Qt Widgets (dos quais `.ui`) | QML | Views | Compose | Solid |
|---|---|---|---|---|---|
| Formulário | 307 (224) | 91 | 162 | 121 | 127 |
| Lista | 226 (174, dois `.ui`) | 51 | 138 | 65 | 79 |

Leitura nossa: a diferença de prolixidade vem sobretudo do formato do
`.ui`, e não do modelo de programação. O C++ da coordenação tem 83
linhas no Formulário e 52 na Lista, contra 79 e 77 do Kotlin do Views.

**Achados que pesam em propensão a erros e dependências ocultas.**

- **Qt Widgets, ciclo de vida da conexão**: fechar o Formulário com um campo
  focado caía com `std::bad_alloc`. O `~QWidget` apaga os campos, a troca
  de foco emite o `focusChanged` da aplicação, e o *slot* gravava no
  conjunto de campos tocados, já destruído. A documentação diz que,
  quando o receptor é destruído, "the connection is automatically
  removed, preventing calls to deleted objects" (Qt 6, "Signals &
  Slots"); a conexão, porém, só cai no `~QObject`, depois dos membros e
  dos filhos (observado no Qt 6.10.2). A correção desliga a conexão no
  destrutor, e o teste `fecharComCampoFocado` cai sem ela. Leitura nossa:
  é uma dependência oculta entre um *signal* global e o estado da janela,
  na linha do que Forster et al. (2013, resumo) apontam.
- **Qt Widgets, estado → aparência**: o campo inválido se pinta por uma
  propriedade dinâmica que o QSS seleciona (`QLineEdit[invalido="true"]`),
  mas o QSS só a relê quando o estilo é reaplicado
  (`unpolish`/`polish`). Sem isso, nada avisa: o campo só não fica
  vermelho.
- **Qt Widgets, aparência fora da tela**: o QSS não alcança o espaçamento
  dos *layouts*, que fica no `.ui`, junto da estrutura. No Views, o estilo
  nomeado leva também o espaçamento (`android:divider` e
  `android:padding` em `res/values/estilo.xml`), e o *layout* só o cita
  (no ADR das capturas, `docs/processo/historico-dos-adrs.md`).
- **QML, *binding* desfeito**: "A common cause of bugs in QML applications is
  accidentally overwriting bindings with static values from JavaScript
  statements", e o motor avisa pela categoria `qt.qml.binding.removal`
  (Qt 6, "Property Binding"). Conferido em 09/10/2026, com o Qt 6.10.2:
  `a.text = "digitado"` desfaz `text: "v" + n`, e o aviso sai.
  Observado também, e sem fonte: a edição do campo (`insert`, como a
  digitação) não desfaz o *binding*, e, quando a dependência se altera, o
  texto digitado é sobrescrito sem aviso ("xv1" vira "v2"). As implementações
  não caem nisso, porque o único *binding* em texto editável, `text:
  Dominio.hoje()`, não lê propriedade nenhuma.
- **QML, tipos**: os erros são `property var` (texto ou `null`), sem tipo na
  notação; o `qmllint` acusou acesso não qualificado até cada leitura
  passar pelo `id` da raiz (`tela.visiveis`).

### O que o par acrescenta à comparação

Leitura nossa, de 09/10/2026.

- Uma tecnologia do declarativo por atualização granular fora da web, com
  o mesmo mecanismo do Solid (rastreamento automático do que a expressão
  lê), noutra plataforma e noutro ambiente de execução. JavaFX e WPF
  confeririam a coluna com outro mecanismo (dependências listadas ou
  notificadas à mão).
- Uma tecnologia imperativa com *callbacks* que confirma a coluna: o
  Qt Widgets coordena como o Web Component e o Views, e os *signals* e
  *slots* mudam a checagem de tipos e o acoplamento, não o modo de
  coordenar.
- Não isola o modelo de programação: a montagem da tela muda junto
  (`.ui` contra QML), como em Views × Compose; Swing × JavaFX com a tela
  em código continua o par mais controlado.
- Custo observado: C++, CMake e Qt Test; roda no Linux, no distrobox, sem
  nada no host; capturas idênticas improváveis, porque o QSS e os
  componentes do estilo Basic desenham controles diferentes.
- Alternativa a decidir com o autor (método): QML com o estado num
  `QObject` em C++ exposto (`Q_PROPERTY` com `NOTIFY`) faria par com o
  Qt Widgets sobre o mesmo objeto, e mudaria só a ligação com a tela
  (`connect` contra *binding*). A documentação recomenda essa divisão:
  "Separate the user interface code from the application logic code, by
  implementing the former with QML and JavaScript within QML documents,
  and the latter with C++" (Qt 6, "Overview - QML and C++ Integration",
  lida em 09/10/2026). O custo é que os derivados que morassem no C++
  voltariam a notificar à mão, como no WPF com MVVM; para manter o
  terceiro modelo de programação, ficariam nas expressões da QML. O par
  e o custo são inferência de uma pesquisa de 09/10/2026, não de fonte.

## O que comparar dentro do granular

As três tecnologias declarativas do *desktop* ligam propriedades, mas
diferem em quem mantém as dependências, e é aí que a pré-análise deve
olhar (dependências ocultas, propensão a erros, viscosidade):

- **JavaFX**: dependências explícitas, na API fluente ou listadas em
  `super.bind(...)` e `createXBinding` (tutorial da Oracle, Release 8;
  Kiss 2014, p. 28-29, vê nisso dependências visíveis, mas viscosidade e
  prolixidade piores); na implementação, a dependência esquecida compila e
  passa no teste de conformidade (`docs/plataformas/desktop.md`, seção
  "Swing × JavaFX (Java)");
- **WPF**: o caminho do *binding* vai numa *string* do XAML, resolvida por
  reflexão em tempo de execução, e a fonte notifica à mão pelo
  `INotifyPropertyChanged` (Microsoft, "Data binding overview" e "XAML
  data binding diagnostics");
- **QML**: o motor rastreia sozinho o que a expressão lê, como o Solid
  (Qt 6, "Property Binding"); atribuir um valor pelo JavaScript desfaz o
  *binding*, o que a própria página chama de causa comum de erros (o
  motor pode avisar quando um *binding* se perde por atribuição).

O rastreamento automático tem precedente revisado em Vander Zanden et al.
(2001, TOPLAS, "Automatic Parameter Detection" no Garnet e no Amulet).
Bainomugisha et al. (2013) não citam JavaFX, WPF nem QML: enquadrá-los
como "sibling" ou "cousin" seria inferência do TCC.

## Histórico

Criada em 16/10/2026 com as seções dos três pares de
`docs/plataformas.md`, que no mesmo dia passou a
`docs/plataformas/README.md`.

Em 19/10/2026, a abertura e a conclusão passaram a dizer que o *desktop*
está fora da análise desde 17/10/2026 (ADR 0001), e a seção "O que
comparar dentro do granular" veio sem mudança de
`docs/plataformas/README.md`, que virou o índice das notas de
plataformas.
