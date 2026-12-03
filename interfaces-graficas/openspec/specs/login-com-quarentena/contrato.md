# Login com Quarentena: contrato de responsabilidades

As escolhas de projeto que as quatro tecnologias da análise fazem iguais
no Login com Quarentena (ADR 0048). O comportamento está no `spec.md`;
este arquivo diz quem guarda cada estado, onde fica o derivado, quem
recebe o evento, como o estado chega à tela e quanto cada componente
abrange.

## Estado

O componente da primeira rodada deve guardar cinco estados: o nome e a senha digitados; se
a senha está visível; a situação, uma das chaves das mensagens do
domínio (desconectado, conectando, conectado, falha, encerrada noutra
aba); e os segundos da sessão. É a estrutura do React, que agrupa o que
muda junto e evita estados que se contradizem (react.dev, *Choosing the
State Structure*): a sessão aberta não é um estado à parte, e sim a
situação "conectado". A tentativa em andamento e o relógio da sessão são
estado da coordenação, que a tela não mostra, como o canal do aviso às
outras abas, que abre com a tela.

- **Web Component**: o nome e a senha nos campos, a senha visível no
  `type` do campo e no `aria-checked` do Exibir, a situação e a sessão
  nos nós já montados, e os segundos num campo privado, com a
  coordenação.
- **Lit**: `@state()` para os cinco estados da tela, inclusive os
  segundos, que o Web Component guarda como estado da coordenação e que
  a tela mostra; campos privados para a coordenação.
- **React**: `useState` para os cinco, e `useRef` para a tentativa e o
  canal.
- **Solid**: *signals* para os cinco e uma variável para a tentativa e
  outra para o canal, que o `onSettled` preenche.

Na versão com quarentena, a coordenação guarda a contagem de falhas,
e a tela recebe os segundos restantes. No Web Component os segundos
ficam num campo privado. React e Solid usam o estado da tela e
acrescentam a chave "quarentena" à situação. Nas colunas da rodada da
refatoração com *reducer* e com RxJS, a contagem fica no estado do
*reducer*, porque a ação da resposta, que a altera, passa por ele
(decisão do autor de 03/12/2026).

## Derivado

A mensagem da situação, o Entrar habilitado e o tempo de sessão devem
sair do estado a cada atualização da tela, pela regra do domínio, e o
caminho do estado até a tela se escreve no componente (ADR 0010): a
mensagem sai da tabela `MENSAGENS`, escolhida pela situação; o Entrar,
da negação de `podeEntrar` no `disabled`; o tempo, de `tempoDeSessao`.
A versão com quarentena deve derivar o bloqueio e a mensagem dos
estados da situação e da contagem regressiva: o bloqueio, de
`podeEntrarEmQuarentena`, com o terceiro argumento lido do estado que
diz se a quarentena corre; a mensagem, de `mensagemDaQuarentena`
enquanto ela corre e de `MENSAGENS` fora dela.

- **Web Component**: cada tratador escreve a mensagem que o evento dele
  dá, pela constante de `MENSAGENS` ou por `mensagemDaQuarentena`, e o
  bloqueio lê os segundos restantes.
- **Lit**, **React** e **Solid**: a mensagem indexa `MENSAGENS` pela
  situação; no React e no Solid, com quarentena, escolhe num ternário
  entre ela e `mensagemDaQuarentena`, e o bloqueio compara a situação
  com "quarentena". No Solid, o ternário fica numa função, que lê o *signal*
  uma vez para o tipo se estreitar.

## Eventos

O tratador da digitação deve copiar o texto para o estado; o Entrar
cancela a tentativa anterior, para a sessão, oculta a senha e passa a
situação a conectando, e a resposta a passa a conectado ou a falha; o
Exibir alterna a senha visível; o Sair e o fim da sessão a passam a
desconectado, e só o Sair avisa as outras abas; o aviso de outra aba
passa a situação conectado a encerrada noutra aba e não muda as outras.
A sessão começa com os segundos em zero. A saída da página cancela a
tentativa, para o relógio e fecha o canal.

- **Web Component** e **Lit**: o tratador para o relógio, e o início
  da sessão, na resposta, o abre e zera os segundos; o canal abre no
  `connectedCallback` e fecha no `disconnectedCallback`. No Web
  Component, o campo já é o estado, e o tratador da digitação só
  habilita o Entrar, sem cópia.
- **React**: um efeito abre o relógio enquanto a situação é
  "conectado", e a limpeza dele o para (seção Declarado); o Entrar zera
  os segundos, porque o efeito roda depois da pintura; um efeito sem
  dependências abre o canal, e a limpeza dele o fecha.
- **Solid**: o mesmo efeito abre o relógio e zera os segundos; o canal
  abre no `onSettled` e fecha na limpeza que a função dele devolve.

As falhas devem mudar só na resposta da tentativa ou no fim da
quarentena. O Web Component abre o relógio na resposta da tentativa e
o fecha ao sair da tela. React e Solid ligam o relógio
à situação e registram a limpeza no efeito.

## Tela

O relógio e o Sair devem sair da tela pela condição, enquanto a situação
não é "conectado"; a região de status fica sempre na página.
A contagem da quarentena deve usar a região de status existente.

- **Web Component**: `hidden` nos nós já montados.
- **Lit**: a condição no *template* (lit.dev, *Conditionals*).
- **React**: a condição no JSX (react.dev, *Conditional Rendering*).
- **Solid**: `<Show>`.

## Componentes

Um componente deve abranger a interface inteira, com os campos, o
Exibir, o Entrar, a situação, o relógio e o Sair.

## Declarado

- **React** e **Solid**: o relógio vive num efeito que depende da
  situação, e não na resposta da tentativa, como no Web Component e no
  Lit. É a orquestração de cada passo, e a diferença se declara no texto
  (ADR 0013).
