# Placar ao Vivo com pausa: contrato de responsabilidades

As escolhas de projeto que as quatro tecnologias da análise fazem iguais
no Placar ao Vivo (ADR 0048). O comportamento está no `spec.md`; este
arquivo diz quem guarda cada estado, onde fica o derivado, quem recebe o
evento, como o estado chega à tela e quanto cada componente abrange.

## Estado

O componente deve guardar quatro estados: se o painel está em pausa; os
dois últimos lotes juntos, o atual e o anterior, que mudam juntos; a hora
em que chegou o último lote; e a hora do último tique do relógio. É a
estrutura do React, que agrupa o que muda junto (react.dev, *Choosing the
State Structure*). A conexão aberta e o relógio são estado da
coordenação, que a tela não mostra: a tela mostra a pausa, e não a
conexão.

- **Web Component**: campos privados da classe, com a conexão aberta no
  lugar da pausa e sem a hora do tique (seção Declarado). Guarda os dois
  lotes, como as outras três, e escreve os gols novos da tabela na
  chegada do lote.
- **Lit**: `@state()` para os quatro estados da tela, e campos privados
  para a conexão e o relógio.
- **React**: `useState` para os quatro.
- **Solid**: *signals* para os quatro.

Com filtro, o painel deve guardar os jogos que o último pedido devolveu.

## Derivado

A situação, o texto do "Atualizado há", o placar, o tempo, os gols novos
e o texto do botão de pausa devem sair do estado a cada atualização da
tela, pela regra do domínio, e o caminho do estado até a tela se
escreve no componente (ADR 0010). A situação sai da tabela `MENSAGENS`,
ou fica vazia, escolhida pela pausa e pela existência de um lote; o
"Atualizado há", o placar, o tempo e os gols novos, das funções
`formatarAtualizacao`, `formatarPlacar`, `formatarTempo` e `golsNovos`;
e o texto do botão, da tabela `ROTULOS`, escolhido pela pausa.

- **Web Component**: cada tratador escreve na tela o derivado que o
  evento dele muda, pelas mesmas funções do domínio, e não há uma
  atualização que recalcule tudo. O lote escreve as células da tabela,
  a situação e o "Atualizado há"; o tique, o "Atualizado há" (seção
  Declarado); a pausa, o texto do botão e a situação. Com filtro, o
  tratador do campo (`filtrar`) não escreve na tela: cancela a espera e
  o pedido anteriores e agenda o novo. A resposta (`mostrarFiltro`)
  esconde as linhas fora dela e mostra ou esconde o "Nenhum jogo
  encontrado.".

## Eventos

O lote que chega deve passar o atual a anterior, guardar o novo e a hora
da chegada; o tique do relógio guarda a hora; o botão de pausa inverte a
pausa e fecha ou abre a conexão. A entrada na página abre a conexão e o
relógio, e a saída fecha os dois.

- **Web Component** e **Lit**: o tratador do botão fecha ou abre a
  conexão, e o `connectedCallback` e o `disconnectedCallback` cuidam da
  entrada e da saída.
- **React** e **Solid**: um efeito abre a conexão enquanto o painel não
  está em pausa, e a limpeza dele a fecha (seção Declarado).

Com filtro, o painel deve cancelar o envio agendado e o pedido em
andamento quando o campo muda de novo ou ao sair. O painel aguarda
300 ms antes de pedir o resultado, e a resposta chega 500 ms depois do
pedido. Os lotes permanecem completos para exibir os placares quando o
filtro muda.

## Tela

As linhas da tabela devem mostrar todos os jogos até o filtro receber
uma resposta, e depois mostrar os jogos retornados. A região de status
fica sempre na página. A situação fica vazia quando há lote e o painel
está ativo.

## Componentes

Um componente deve abranger a interface inteira, com a situação, o
"Atualizado há", a tabela e o botão de pausa.

## Declarado

- **React** e **Solid**: a conexão vive num efeito que depende da pausa,
  e não no tratador, como no Web Component e no Lit. É a orquestração de
  cada passo, e a diferença se declara no texto (ADR 0013).
- **Web Component**: não guarda a hora do tique, e lê o `Date.now()` a
  cada lote e a cada tique, porque escreve o texto nos dois tratadores;
  nas outras três, só o tique altera a hora, e o domínio dá "0 s" ao lote
  que chega depois do último tique.
