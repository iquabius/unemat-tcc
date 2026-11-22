# Placar ao Vivo com pausa: contrato de responsabilidades

As escolhas de projeto que as quatro tecnologias da análise fazem iguais
no Placar ao Vivo (ADR 0048). O comportamento está no `spec.md`; este
arquivo diz quem guarda cada estado, onde fica o derivado, quem recebe o
evento, como o estado chega à tela e quanto cada componente abrange.

## Estado

O componente deve guardar cinco estados: se o painel está em pausa; os
dois últimos lotes juntos, o atual e o anterior, que mudam juntos; a hora
em que chegou o último lote; a hora do último tique do relógio; e o código
do jogo selecionado, nenhum na abertura, que prende a seleção à identidade
do jogo, e não à posição da linha (E7). É a
estrutura do React, que agrupa o que muda junto (react.dev, *Choosing the
State Structure*). A conexão aberta e o relógio são estado da
coordenação, que a tela não mostra: a tela mostra a pausa, e não a
conexão.

- **Web Component**: campos privados da classe, com a conexão aberta no
  lugar da pausa e sem a hora do tique (seção Declarado). Guarda os dois
  lotes, como as outras três: escreve os gols novos da tabela na
  chegada do lote, mas o painel de detalhe os recalcula a cada seleção,
  também entre dois lotes (decisão do autor de 2026-11-10).
- **Lit**: `@state()` para os cinco estados da tela, e campos privados
  para a conexão e o relógio.
- **React**: `useState` para os cinco.
- **Solid**: *signals* para os cinco.

No bolão, o painel deve guardar os palpites editados por código de jogo,
num `Record<string, Gols>` indexado pelo código, como o lote, e não num
`Map` (ADR 0048). O `Palpites` do domínio, que o `totalDoBolao` recebe,
é esse tipo com `Readonly`.

- **Web Component**: altera o `Record` no lugar a cada edição.
- **Lit**, **React** e **Solid**: trocam o `Record` por uma cópia a cada
  edição.

Com filtro, o painel deve guardar os jogos que o último pedido devolveu.

## Derivado

A situação, o texto do "Atualizado há", o placar, o tempo, os gols novos,
o alerta do palpite, o texto do botão de pausa, a marca da linha
selecionada, o painel de detalhe e o "disabled" do "Anterior" e do
"Próximo" devem sair do estado a cada atualização da tela, pela regra
do domínio, e o caminho do estado até a tela se escreve no componente
(ADR 0010). A situação sai da tabela `MENSAGENS`, ou fica vazia,
escolhida pela pausa,
pela reconexão e pela existência de um lote; o "Atualizado há", o
placar, o tempo e os gols novos, das funções `formatarAtualizacao`,
`formatarPlacar`, `formatarTempo` e `golsNovos`; o alerta, de
`noPalpite`, convertido em classe; o texto do botão, da tabela
`ROTULOS`, escolhido pela pausa; a marca da linha, da
comparação do código dela com o selecionado; o painel de detalhe, do
jogo que a busca pelo código selecionado acha em `JOGOS`, com os valores
pelas mesmas funções do domínio; e o "disabled" do "Anterior" e do
"Próximo", de `vizinho` (com filtro, de `vizinhoVisivel`): sem vizinho,
o botão fica desabilitado. A tabela e o painel de detalhe leem o mesmo
código selecionado, sem cópia do jogo.

Os pontos de cada jogo e o total do bolão devem derivar do palpite e
do lote atual: os pontos, de `pontosDoBolao`, e o total, de
`totalDoBolao`, com o texto em volta do número escrito na tela.

- **Web Component**: cada tratador escreve na tela o derivado que o
  evento dele muda, pelas mesmas funções do domínio, e não há uma
  atualização que recalcule tudo. O lote escreve as células da tabela,
  o alerta do palpite, a situação, o "Atualizado há" e o painel de
  detalhe; o tique, o "Atualizado há" (seção Declarado); a seleção, a
  marca da linha, o "disabled" do "Anterior" e do "Próximo" e o painel
  de detalhe; a pausa, o texto do botão e a situação. No bolão, o lote
  escreve também o palpite da tabela, os pontos e o total, e a edição
  de um palpite escreve o próprio campo, com o número guardado
  (`campo.value = String(gols)`), o palpite da tabela, o alerta, os
  pontos, o total e o painel de detalhe. Com filtro, o tratador do campo
  (`filtrar`) não escreve na tela: cancela a espera e o pedido
  anteriores e agenda o novo. A resposta (`mostrarFiltro`) esconde as linhas fora dela e
  mostra ou esconde o "Nenhum jogo encontrado."; depois chama sempre o
  `selecionar`, sem jogo quando o selecionado ficou fora do resultado,
  e ele escreve a marca da linha, o "disabled" do "Anterior" e do "Próximo",
  que muda com a lista visível, e o painel de detalhe.

## Eventos

O lote que chega deve passar o atual a anterior, guardar o novo e a hora
da chegada; o tique do relógio guarda a hora; o botão de pausa inverte a
pausa e fecha ou abre a conexão; o clique numa linha, e o Enter ou o
Espaço com o foco nela, guardam o código do jogo dela; o "Anterior" e o
"Próximo" guardam o do jogo vizinho na lista visível. A entrada na
página abre a conexão e o relógio, e a saída fecha os dois.

- **Web Component** e **Lit**: o tratador do botão fecha ou abre a
  conexão, e o `connectedCallback` e o `disconnectedCallback` cuidam da
  entrada e da saída.
- **React** e **Solid**: um efeito abre a conexão enquanto o painel não
  está em pausa, e a limpeza dele a fecha (seção Declarado).

Com frequência, a lista deve enviar a escolha ao servidor simulado,
que ajusta o intervalo da conexão existente. Com filtro, o painel deve
cancelar o envio agendado e o pedido em andamento quando o campo muda
de novo ou ao sair. O painel aguarda 300 ms antes de pedir o
resultado, e a resposta chega 500 ms depois do pedido. Os lotes permanecem
completos para o bolão e para exibir os placares quando o filtro muda.

## Tela

As linhas da tabela devem mostrar todos os jogos até o filtro receber
uma resposta, e depois mostrar os jogos retornados. A região de status
fica sempre na página. A situação fica vazia quando há lote e o painel
está ativo sem reconexão pendente. O "Anterior" e o "Próximo" ficam sempre na
página, numa barra logo depois da tabela. O painel de detalhe fica
sempre na página, com o código do jogo selecionado ou a mensagem da
falta dele, e os valores e os rótulos só com jogo selecionado.

- **Web Component**: o `dl` do detalhe fica na página com `hidden`,
  porque o esqueleto se monta uma vez.
- **Lit**, **React** e **Solid**: o `dl` sai da página pela condição.

## Componentes

Um componente deve abranger a interface inteira, com a situação, o
"Atualizado há", a tabela, a barra do "Anterior" e do "Próximo", o botão
de pausa e o painel de detalhe, como a grade e a barra de fórmula da
Planilha.

## Declarado

- **Reconexão**: o EventSource simulado deve cuidar da nova tentativa.
  O painel observa o erro com `readyState` em `CONNECTING` e preserva
  os lotes. No Web Component o tratador escreve a situação. No Lit,
  no React e no Solid, o tratador atualiza o estado da reconexão.

- **React** e **Solid**: a conexão vive num efeito que depende da pausa,
  e não no tratador, como no Web Component e no Lit. É a orquestração de
  cada passo, e a diferença se declara no texto (ADR 0013).
- **Web Component**: não guarda a hora do tique, e lê o `Date.now()` a
  cada lote e a cada tique, porque escreve o texto nos dois tratadores;
  nas outras três, só o tique altera a hora, e o domínio dá "0 s" ao lote
  que chega depois do último tique.
