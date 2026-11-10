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
  lugar da pausa, só o último lote, porque escreve os gols novos na
  chegada do lote, e sem a hora do tique (seção Declarado).
- **Lit**: `@state()` para os quatro estados da tela, e campos privados
  para a conexão e o relógio.
- **React**: `useState` para os quatro.
- **Solid**: sinais para os quatro.

## Derivado

A situação, o texto do "Atualizado há", o placar, o tempo, os gols novos,
o alerta do palpite e o texto do botão de pausa devem sair do estado a
cada atualização da tela, pelas funções do domínio.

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

## Tela

As quatro linhas da tabela devem sair dos jogos do domínio, e a região de
status fica sempre na página, com a situação vazia quando há lote e o
painel não está em pausa.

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
