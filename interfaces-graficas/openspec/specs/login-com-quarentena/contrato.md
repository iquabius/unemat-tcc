# Login com Quarentena: contrato de responsabilidades

As escolhas de projeto que as quatro tecnologias da análise fazem iguais
no Login com Quarentena (ADR 0048). O comportamento está no `spec.md`;
este arquivo diz quem guarda cada estado, onde fica o derivado, quem
recebe o evento, como o estado chega à tela e quanto cada componente
abrange.

## Estado

O componente deve guardar cinco estados: o nome e a senha digitados; se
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
- **Solid**: *signals* para os cinco, uma variável para a tentativa e
  uma constante para o canal.

## Derivado

A mensagem da situação, o Entrar habilitado e o tempo de sessão devem
sair do estado a cada atualização da tela, pelas funções do domínio.

## Eventos

O tratador da digitação deve copiar o texto para o estado; o Entrar
cancela a tentativa anterior, para a sessão, oculta a senha e passa a
situação a conectando, e a resposta a passa a conectado ou a falha; o
Exibir alterna a senha visível; o Sair e o fim da sessão a passam a
desconectado, e só o Sair avisa as outras abas; o aviso de outra aba
passa a situação conectado a encerrada noutra aba e não muda as outras.
A sessão começa com os segundos em zero. A saída da página cancela a
tentativa, para o relógio e fecha o canal.

- **Web Component**: o campo já é o estado, e o tratador da digitação
  só habilita o Entrar, sem cópia.
- **Web Component** e **Lit**: o tratador abre e para o relógio, e o
  início da sessão, na resposta, zera os segundos; o canal abre no
  `connectedCallback` e fecha no `disconnectedCallback`.
- **React**: um efeito abre o relógio enquanto a situação é
  "conectado", e a limpeza dele o para (seção Declarado); o Entrar zera
  os segundos, porque o efeito roda depois da pintura; um efeito sem
  dependências abre o canal, e a limpeza dele o fecha.
- **Solid**: o mesmo efeito abre o relógio e zera os segundos; o canal
  abre com o componente e fecha no `onCleanup`.

## Tela

O relógio e o Sair devem sair da tela pela condição, enquanto a situação
não é "conectado"; a região de status fica sempre na página.

- **Web Component**: `hidden` nos nós já montados.
- **Lit**: a condição no *template* (lit.dev, *Conditionals*).
- **React**: a condição no JSX (react.dev, *Conditional Rendering*).
- **Solid**: `<Show>`.

## Componentes

Um componente deve abranger a interface inteira, com os campos, o
Exibir, o Entrar, a situação, o relógio e o Sair.

## Declarado

- **React** e **Solid**: o relógio vive num efeito que depende da
  situação, e não no tratador, como no Web Component e no Lit. É a
  orquestração de cada passo, e a diferença se declara no texto (ADR
  0013).
