# Onde cada tecnologia escreve a coordenação

Mapa de leitura para o guia (passo 2 da skill), sobretudo nas tecnologias
que o autor conhece pouco, como o Web Component. Diz onde procurar, e
não o que concluir. Cada linha é um ponto de partida: antes de explicar
ao autor o que uma construção faz, confira no código da implementação
e, para a semântica da tecnologia, na documentação oficial, com a data
da leitura. O que não vier de uma das
duas fica marcado "a conferir".

Os seis pontos de cada tecnologia seguem a exigência de coordenação
(`GLOSSARY.md`): o estado, o valor derivado, o evento que muda o estado, o
estado que chega à tela, a assincronia com o ciclo de vida (limpeza ao
sair da tela) e a montagem da tela. O que conta é o código da aplicação:
o `dominio.ts` é compartilhado e fica fora da notação de cada
tecnologia, como os estilos, a configuração e os testes
(ADR 0017).

Os comentários das implementações ("Sem isto, o envio continua fora da
página", na Reserva de Passagem do React) são notação secundária escrita por quem
implementou, não pela tecnologia. Servem ao leitor para se orientar e
não entram como sinal de nenhuma DC.

O núcleo do ADR 0013 são o Web Component, o Lit, o React e o Solid, nas
quatro interfaces, e as cinco colunas novas que os cinco passos
constroem, a partir do React e do Solid, na Reserva de Passagem e no
Placar ao Vivo, todas em `nucleo/` e lidas como código pronto (ADR
0029); o Web Component com Effect, a sexta, saiu em 05/12/2026. O
trabalho fica no núcleo, sem entorno: o Cycle.js foi aos trabalhos
futuros em 10/11/2026 (ADR 0042). O título de cada seção de
tecnologia diz a célula, a orquestração × a propagação (ADR 0021); na
das cinco colunas novas, cada item a diz. A forma de cada
implementação e o nome da pasta estão no
`interfaces-graficas/AGENTS.md`.

## Web Component (atribuição × manual)

- Arquivos: `web-component/src/main.ts` (a classe que estende
  `HTMLElement`) e o `index.html`, que carrega o módulo e declara o
  elemento (no Contador e na Planilha) ou o contêiner em que o
  `main.ts` o cria (na Reserva de Passagem e no Placar ao Vivo).
- Estado: campos da classe (`private contador = 0`).
- Derivado: o cálculo se escreve onde o valor é usado, ou num método
  que a montagem e os tratadores chamam (`validar()`, na Reserva de
  Passagem, chamado ao montar, a cada edição das datas e na mudança
  do tipo, e não no envio).
- Evento → estado: `addEventListener` no `connectedCallback` (o
  `"click"` no Contador; o `"input"`, o `"change"` e o `"submit"` na
  Reserva de Passagem) ou num método que ele chama (o `"message"` do
  Placar ao Vivo, em `conectar()`). Do tratador à tela: no Contador, o
  `tratarClique` altera o campo e chama `renderizar()`; na Planilha, o
  tratador do Enter chama `aplicar`, que, se a fórmula mudou, altera os
  mapas e chama a escrita na tela; no Placar ao Vivo, o do `"message"`
  chama `receber()`, que altera os lotes e escreve na tela; na Reserva
  de Passagem, o `tratarEnvio` altera o campo e escreve na tela ele
  mesmo.
  Na Planilha, os mapas das fórmulas e dos valores se alteram no lugar,
  e o passo ao Lit os troca por uma cópia, que vai à propagação, e não
  à orquestração, embora o sinal fique no código que altera o estado
  (ADR 0021;
  `SKILL.md`, passo 1, item 5).
- Estado → tela: atribuições ao DOM (`textContent`, `hidden`) e
  chamadas como `setAttribute`, escritas no próprio código: na
  montagem, no `connectedCallback`; no tratador que altera o estado ou
  num método que ele chama (`renderizar()`, no Contador); e, no Placar
  ao Vivo, também a cada tique do relógio (`mostrarAtualizacao()`).
- Ciclo de vida: `connectedCallback` e `disconnectedCallback`; o
  encerramento se escreve no `disconnectedCallback`: na Reserva de
  Passagem, `this.controlador?.abort()`; no Placar ao Vivo,
  `this.conexao?.close()` e a parada do relógio, cujo `clearInterval`
  fica no `dominio.ts`.
- Montagem: o esqueleto em *template literal* marcado `/* HTML */`,
  atribuído ao `innerHTML` uma vez; as partes repetidas e os filhos com
  `createElement` e `append` (`interfaces-graficas/AGENTS.md`). O passo
  ao Lit muda também a montagem das partes repetidas (ADR 0013).
- Documentação: developer.mozilla.org, "Using custom elements".

## Lit (atribuição × re-renderização)

A partir do Web Component: o componente continua uma classe, que
estende `LitElement`, e a orquestração continua a atribuição; o
`@state()` e o `render()` com o *template* do `html` no lugar das
escritas na tela; pelo contrato de responsabilidades (ADR 0048), o
que some da tela sai pela condição no *template*, como no React, e,
no Placar ao Vivo, o estado tem a estrutura do React; e o
dado trocado por uma cópia, como os mapas da
Planilha e, até 09/11/2026, a lista do Desenhador de Círculos. O passo
do Lit ao React é o passo de controle, na mesma célula, e muda a
montagem, do *template* ao JSX, e o modelo de componente, da classe à
função (ADR 0013).
Documentação: lit.dev.

## React (atribuição × re-renderização)

- Arquivos: `react/src/main.tsx`; componentes são funções.
- Estado: `useState`; a função do componente reexecuta a cada
  renderização, que pode juntar várias alterações de estado.
- Derivado: expressão comum no corpo (`const erroIda =
  erroDaData(ida);`, na Reserva de Passagem); nenhuma implementação
  usa o `useMemo`.
- Evento → estado: o tratador no JSX, como
  `onClick={() => setContador(contador + 1)}` no Contador.
- Estado → tela: o JSX devolvido; a reconciliação acha o que mudou.
- Ciclo de vida: `useEffect` que devolve a função de limpeza; a lista de
  dependências diz quando o efeito refaz.
- Montagem: JSX, com `&&`, ternário e `.map` com `key`.
- Documentação: react.dev (pt-br.react.dev para os termos em
  português).

## Solid (atribuição × granular)

A partir do React: o componente executa uma vez; o estado em
`createSignal`, lido chamando (`pausado()`, no Placar ao Vivo); o
derivado numa função que lê o *signal* ou num `createMemo`, porque
uma constante (o exemplo da nota é `const dobro = n() * 2`) nunca
atualiza (`docs/paradigma-modelo-e-notacao.md`,
seção "As tecnologias por modelo de programação"); as expressões do JSX
que leem *signals* se atualizam sozinhas, e as *props* não se
desestruturam direto, para não perder a leitura (o `splitProps` as
separa sem perdê-la; no `solid-js` 2, o `omit`); o efeito em duas funções,
a que lê os *signals* e a que age e devolve a limpeza, e a limpeza ao
sair da tela no retorno da função do `onSettled` ou do efeito
(`solid-js` 2, desde 03/12/2026); o JSX num dialeto um pouco diferente (`class`, `<Show>`, `<For>`). O
código veio da cadeia de pares (até 30/10/2026), e a orquestração da
Busca (`createResource`), que saiu do conjunto em 09/11/2026 e do
código em 10/11/2026, diferia da do React.
Documentação: docs.solidjs.com.

## As cinco colunas novas

Cada passo vem dos ADRs 0013 e 0029; a forma recomendada e a forma de
controle, do `GLOSSARY.md` (verbete Passo de controle, forma de
controle e forma recomendada); e as chamadas que cada item cita, do
código da Reserva de Passagem e do Placar ao Vivo. Cada ponto fica "a
conferir" no código da interface antes do guia.

- **React com `useReducer`** (mensagem × re-renderização): o tratador
  despacha uma ação, e um *reducer* puro devolve o estado novo, pela
  receita de react.dev, "Extracting State Logic into a Reducer"; é uma
  forma recomendada, e só o lugar dela na sequência dos passos se
  escolheu.
- **React com RxJS** (acumulação × re-renderização): o mesmo *reducer*
  no `scan` de um fluxo de ações; o estado chega ao componente pelo
  `useSyncExternalStore`, a ponte escrita no código, e os derivados
  ficam no corpo do componente, como no React. O *reducer* no `scan` e
  os derivados no corpo são formas de controle, que a documentação não
  mostra, para cada passo mudar uma coisa só. Documentação: rxjs.dev.
- **Solid com mensagem** (mensagem × granular): o *reducer* do React
  escrito à mão no Solid, que não tem primitiva como o `useReducer`
  (ADR 0013), uma forma de controle; a forma do estado está no
  `interfaces-graficas/AGENTS.md`.
- **Solid com RxJS** (acumulação × granular): o mesmo *reducer* no
  `scan`, forma de controle, com a ponte pelo `from` que vem no
  `solid-js` (ADR 0029).
- **React com derivados no RxJS** (acumulação × combinadores): os
  derivados saem do corpo do componente para o fluxo do RxJS, em que o
  `map(derivar)` recebe a saída do `scan` e a função `derivar` lê os
  campos do estado de que cada derivado depende; o declarativo nos
  dois eixos.
