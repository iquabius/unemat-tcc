# Exigências de coordenação: o que cada interface pede, e em que rodada

Referência. Lista, interface por interface, as exigências de coordenação
que as especificações e as decisões definem nos dois eixos
(`GLOSSARY.md`), agrupadas em tipos, e diz em que rodada cada tipo
aparece. Lida em 2026-10-15 nos `spec.md` de
`interfaces-graficas/openspec/specs/` e nos ADRs 0002 e 0029 e no do Android (hoje no histórico dos ADRs), e
revista em 2026-10-19 com as sete interfaces e as rodadas dos ADRs 0002 e
0029, em 2026-10-22 com o Contador no lugar do conversor de moedas (ADR
0002), e em 2026-11-09 com as cinco interfaces e as exigências que
passaram a elas (ADR 0002, decisões do autor na tarefa tcc-kbtu); as
mudanças sem especificação entram pelas decisões, e os tipos
delas são leitura do agente, a conferir na especificação. Os nomes dos tipos são proposta do agente,
revista pelo autor em 2026-10-16 e em 2026-10-19; nenhum entrou no
`GLOSSARY.md`.

**Conclusão.** A orquestração de eventos tem oito tipos nas cinco
interfaces, e o gerenciamento de estado, nove. Na primeira rodada, o
estado pesa em duas interfaces (a Reserva de Passagem e a Planilha), a
orquestração em duas (o Login e o Placar ao Vivo), e o Contador, a
base, não tem exigência própria; na segunda, a orquestração passa a
pesar também na Planilha, pelo salvamento em fila, e o Contador ganha
O7 e O8 na reordenação. As quatro tecnologias do núcleo (ADR 0013)
implementam as cinco interfaces (ADR 0002), e todo par cobre os mesmos
tipos: a cobertura vem das interfaces. Depois da escolha de 2026-11-09,
cada tipo da primeira rodada aparece em pelo menos duas interfaces;
nessa rodada, ficam numa interface só as formas O1 substituição (o
Login; o filtro do Placar ao Vivo a traz na segunda rodada), O1 ignorar
(o envio da Reserva de Passagem), O2 prazo (o Login; a nova conexão do
Placar ao Vivo o traz na segunda rodada), O3 uma só (o Placar ao Vivo) e E2 grafo definido pelo usuário (a
Planilha). Dos tipos que só a segunda rodada traz, O7 e O8 ficam numa
interface, a reordenação dos contadores, e E9 fica em duas, o Login e
a Planilha. A forma nos dois sentidos, que vinha do conversor, aparece
na segunda rodada, na duração da viagem da Reserva de Passagem.

## Tipos de orquestração de eventos

| Tipo | O que exige | Onde (rodada) |
|---|---|---|
| O1. Pedido novo com outro em andamento | a política quando o usuário faz um pedido novo com outro em andamento: **substituição**, o novo cancela o anterior, e a resposta cancelada nunca aparece (*switch*); **ignorar**, o pedido novo não sai até a resposta do anterior (*exhaust*); **fila**, os pedidos se aplicam na ordem das ações (*concat*) | substituição: Login, tentativa nova (1ª); filtro dos jogos do Placar ao Vivo, termo novo (2ª). Ignorar: envio da Reserva de Passagem (1ª). Fila: salvamento da Planilha, a cada célula editada (2ª) |
| O2. Tempo | **espera** depois da última tecla (*debounce*); **relógio** que a interface mostra; **prazo** que muda o estado sozinho; **frequência** de atualização escolhida pelo usuário | espera: filtro dos jogos do Placar ao Vivo, 300 ms (2ª). Relógio: tempo de sessão do Login (1ª); "Atualizado há" do Placar ao Vivo (1ª); contagem regressiva da quarentena (2ª). Prazo: expiração aos 10 s do Login (1ª); fim da quarentena (2ª); nova conexão em 2 s no Placar ao Vivo (2ª). Frequência: Placar ao Vivo (2ª) |
| O3. Ciclo de vida | o que a interface abre (requisição, relógio, inscrição, ouvinte) fecha **com a tela** (limpeza ao sair da tela, ADR 0029) ou **com um estado** (o relógio vive enquanto a sessão vive; a pausa fecha a conexão), e fica **uma só** depois de sair da tela e voltar | com a tela: Login, com o ouvinte do canal entre as abas; Placar ao Vivo e Reserva de Passagem (1ª). Com um estado: sessão do Login; pausa do Placar ao Vivo (1ª); reconexão cancelada por pausar ou sair da tela (2ª). Uma só: Placar ao Vivo, cenário 11 (1ª) |
| O4. Fonte de fora da interface | eventos que ninguém na tela pediu, combinados com os do usuário | o servidor SSE simulado que manda um lote por segundo: Placar ao Vivo (1ª). O "Sair" feito noutra aba da mesma origem, que chega pelo `BroadcastChannel` e encerra a sessão desta: Login (1ª) |
| O5. Separação dos eventos | saber de onde veio cada evento e o que ele pode mudar: a alteração que o programa faz conta ou não como a do usuário, e duas fontes não interferem uma na outra | editar não cancela a tentativa nem encerra a sessão: Login (1ª). O canal não entrega a mensagem ao objeto que a mandou, e o "Sair" local e o de outra aba são caminhos distintos: Login (1ª). Editar não cancela o envio: Reserva de Passagem (1ª). O nome lembrado volta preenchido e já habilita o Entrar: Login (2ª). A volta que o programa empurra para depois da ida vale como valor da volta, num campo que o usuário pode ter editado: Reserva de Passagem (2ª). Os dias que o programa escreve ao mudar a volta, e a volta que ele escreve ao mudar os dias, num campo que o usuário pode ter editado: Reserva de Passagem (2ª) |
| O6. Falha e recuperação | o que a falha deixa na tela e como a interface volta a funcionar | a falha mantém os dados no formulário: envio da Reserva de Passagem (1ª). A tentativa seguinte funciona: Login (1ª). A quarentena depois de três falhas seguidas: Login (2ª). A reconexão depois de queda: Placar ao Vivo (2ª). A falha ao salvar uma célula: Planilha (2ª) |
| O7. Ação que espera a tela atualizar | uma ação que só funciona depois que a tela mudou, como mover o foco para um elemento que acabou de aparecer | depois de "subir" ou "descer", o foco continua no contador movido, que o programa só alcança depois que a lista se refaz na posição nova: Contador (2ª), como no exemplo de *listbox* reordenável do WAI-ARIA APG |
| O8. Sequência de eventos do ponteiro | um gesto feito de vários eventos combinados no tempo (pressionar, mover, soltar), com o estado do gesto entre eles | arrastar um contador para reordenar a lista, com os botões "subir" e "descer" como alternativa sem arrastar (WCAG 2.2, critério 2.5.7): Contador (2ª) |

O1 e O6 se sobrepõem no cancelamento, feito por uma das três políticas
do O1: a substituição no Login e no filtro do Placar ao Vivo, o ignorar
na Reserva de Passagem e a fila na Planilha. No nome lembrado
do Login, a alteração feita pelo programa tem de contar como a do
usuário (O5).

## Tipos de gerenciamento de estado

| Tipo | O que exige | Onde (rodada) |
|---|---|---|
| E1. Derivado de um valor | um valor calculado de outro, que o acompanha a cada alteração; forma: **nos dois sentidos**, cada valor derivado do outro | a data inválida marcada na hora e o botão desabilitado (Reserva de Passagem, 1ª); o Entrar habilitado do Login; o destaque do palpite e a situação do Placar ao Vivo (1ª). A volta empurrada para o dia seguinte à ida, quando a ida passa dela (Reserva de Passagem, 2ª). Nos dois sentidos: a duração da viagem em dias e a volta, cada uma escrevendo a outra (volta = ida + dias; dias = volta − ida), e o texto inválido num campo não muda o outro (Reserva de Passagem, 2ª; o *Temperature Converter*, Kiss 2014, p. 21) |
| E2. Derivado de várias partes | um valor que lê várias partes da tela, ou uma restrição que vale para todas; forma: **grafo definido pelo usuário**, em que o próprio usuário escreve de que partes cada valor depende, e só as dependentes se recalculam | o Reservar, que considera as duas datas; a volta não antes da ida (Reserva de Passagem, 1ª); o total da lista de contadores (Contador, 2ª); os pontos e o total do bolão, do palpite digitado e do placar que a fonte manda (Placar ao Vivo, 2ª). Grafo definido pelo usuário: as fórmulas da Planilha (1ª); a referência circular, que não se avalia (Planilha, 2ª) |
| E3. Partes condicionais | uma parte aparece, fica habilitada ou conta conforme outro valor | a volta habilitada só em "Ida e volta" e o campo desabilitado que não conta para o Reservar (Reserva de Passagem, 1ª); o "Sair" e o tempo de sessão, que só aparecem na sessão (Login, 1ª, por releitura; Oney, Myers e Brandt 2012, p. 235); os dias, que não contam no "Só ida" (Reserva de Passagem, 2ª) |
| E4. Estado de interação | o que o usuário já fez na tela, à parte dos dados | a célula selecionada (Planilha, 1ª); a senha mostrada ou oculta (Login, 1ª); leitura nossa: o jogo selecionado, que é também estado de interação (Placar ao Vivo, 1ª) |
| E5. Situação de uma operação | os estados pelos quais uma operação passa, cada um com a sua tela | Login: desconectado, conectando, conectado, falha, e de conectado a desconectado sem ação na aba, pelo "Sair" de outra aba (1ª); quarentena (2ª). Placar ao Vivo: aguardando, com lotes, pausado (1ª); reconectando (2ª). Envio da Reserva de Passagem: enviando, falha, confirmação (1ª). Salvamento da Planilha: "Salvando…", "Salvo", falha (2ª) |
| E6. Estado compartilhado | partes da tela que leem e alteram o mesmo estado | a grade e a barra de fórmula da Planilha, com a célula selecionada e a fórmula dela (1ª); a lista dos jogos e o painel de detalhe do Placar ao Vivo, com o jogo selecionado, que sobrevive aos lotes da fonte (1ª) |
| E7. Lista e identidade dos itens | a lista na tela acompanha a lista no estado, item por item; forma: **com remoção**, em que o usuário tira um item e os que ficam guardam a identidade e o valor | as linhas dos jogos no Placar ao Vivo, com a seleção presa à identidade do jogo, e não à posição; as oito células da Planilha (1ª); a linha com palpite editável (Placar ao Vivo, 2ª); os contadores que trocam de lugar na reordenação e guardam a identidade e o valor (Contador, 2ª). Com remoção: a lista de contadores (Contador, 2ª), o "managing mutation" do *Crud* (Kiss 2014, p. 34) |
| E8. Histórico | um valor que registra o que já aconteceu | a confirmação até a próxima reserva (Reserva de Passagem, 1ª); os gols novos desde o último lote mostrado (Placar ao Vivo, 1ª); as falhas seguidas (Login, 2ª) |
| E9. Estado salvo fora da interface | salvar, ler e validar o que fica fora da interface | o nome lembrado (Login, 2ª); as células salvas num servidor simulado, na ordem das edições (Planilha, 2ª) |

O reinício com a tela (mostrar começa do zero no Login e no Placar ao
Vivo) aparece nos dois eixos: o que se fecha é O3, e o que volta ao
valor inicial é estado. A tabela não o conta à parte.

## Mapa por interface

| Interface | Orquestração (1ª) | Orquestração (2ª) | Estado (1ª) | Estado (2ª) |
|---|---|---|---|---|
| Reserva de Passagem | O1 ignorar, O3 com a tela, O5, O6 (envio) | O5 (a volta empurrada e a duração) | E1, E2, E3, E5 (envio), E8 (confirmação) | E1 (a volta empurrada), E1 nos dois sentidos (a duração), E3 (os dias no "Só ida") |
| Login | O1 substituição, O2 relógio e prazo, O3 com a tela e com um estado, O4 (a sessão encerrada noutra aba), O5, O6 (a tentativa seguinte) | O2 relógio e prazo, O5, O6 (quarentena) | E1, E3 (o "Sair" e o tempo de sessão), E4 (a senha mostrada), E5 | E5, E8, E9 |
| Placar ao Vivo | O2 relógio, O3 com a tela, com um estado e uma só, O4 (lotes) | O1 substituição e O2 espera (o filtro), O2 prazo e frequência, O3 com um estado, O6 | E1, E4 (leitura nossa), E5, E6 (a lista e o painel), E7, E8 | E2 (bolão), E5, E7 |
| Contador | — (a base) | O7 e O8 (a reordenação) | — (a base) | E2 (o total), E7 com remoção (a lista de contadores) e na reordenação |
| Planilha | — | O1 fila, O6 (o salvamento) | E2 grafo definido pelo usuário, E4, E6, E7 | E2 (a referência circular), E5 e E9 (o salvamento) |

As fontes das exigências que passaram em 2026-11-09 estão no acervo,
com a origem em `acervo/procedencia.tsv`: o `BroadcastChannel`, na MDN
(`acervo/paginas-web/mdn2025-broadcast-channel.html`, seção
"Conclusion") e no blog do Chrome
(`acervo/paginas-web/bidelman2016-broadcastchannel.html`); a senha
mostrada, no `@govbr-ds/core` 3.7.0
(`acervo/paginas-web/govbr2026-input-buttons.html`) e na GOV.UK
(`acervo/paginas-web/govuk2026-password-input.html`, seção "Showing and
hiding passwords"); a seleção do jogo, em Satyanarayan et al. (2014, p.
674-675, "Brushing & Linking" e "Overview+Detail"); o filtro com espera, em
Fritz et al. (2016, p. 62, fig. 5), em
`acervo/candidatas/2026-11-04-cancelamento-busca/`; a duração, na
Decolar, que mostra a duração calculada da volta num balão do
calendário (`acervo/paginas-web/decolar2026-passagens-aereas.txt`), e
os dois sentidos, em Kiss (2014, p. 21), sem precedente real, na busca
de 2026-11-09, para o sentido dos dias à volta; o salvamento em fila, no post de Day-Richter
sobre o Google Docs, de 2010-09-23
(`acervo/paginas-web/dayrichter2010-new-google-docs.feed.xml`), e no
`queueStrategy` do TanStack DB
(`acervo/paginas-web/tanstack2026-queue-strategy.md`); o arrastar, em
Maier, Rompf e Odersky (2010, p. 1-2) e na WCAG 2.2
(`acervo/paginas-web/w3c2026-dragging-movements.html`); o foco na
reordenação, no APG
(`acervo/paginas-web/w3c2025-listbox-rearrangeable.html`).

## Exigências que dão variedade à comparação

Lista aberta em 2026-11-07, decisão do autor, para escolher as
interfaces que saem do conjunto e as que ficam, e para pesquisar
exigências que entrem no lugar de outras. Cada item diz o que a
exigência precisa ter no conjunto para que a comparação mostre
resultados diferentes, e o primeiro é obrigatório.

1. **Cada tipo da primeira rodada em pelo menos duas interfaces.** A
   mesma exigência, lida em duas interfaces, pode dar ao mesmo modelo
   de programação posições opostas na mesma DC; numa interface só, a
   discordância nunca aparece, e a posição não se separa da interface.
   É a replicação literal de Runeson e Höst (2009, p. 140): o caso se
   escolhe para prever resultado parecido, e a posição que se repete é
   da exigência. Vem da regra de que o avaliador não escolhe a
   evidência, nem antes nem depois do resultado (ADR 0017, primeiro
   critério): quando duas interfaces discordam, a célula da
   tabela-síntese leva a marca "dividida", e as posições, cada uma com
   a interface, vão para a tabela por exigência. O tipo que, depois da
   escolha, ficar numa interface só leva na tabela por exigência a
   marca "uma interface".

Com as sete interfaces de 2026-10-22, ficavam numa interface só, na
primeira rodada, os tipos O4 (o Placar ao Vivo), E3 (a Reserva de
Passagem) e E6 (a Planilha; no Desenhador de Círculos, só por leitura
nossa), e as formas O1 ignorar, O2 prazo, O3 uma só e E2 grafo
definido pelo usuário.

Em 2026-11-09, o autor tirou a Busca com Sugestões e o Desenhador de
Círculos e passou os três tipos a outra interface (ADR 0002): O4 e E3
ao Login, E6 ao Placar ao Vivo. Nenhum tipo da primeira rodada leva a
marca "uma interface". As quatro formas continuam numa interface só na
primeira rodada, e a elas se junta O1 substituição, que a Busca dividia
com o Login; as formas que só a Busca e o Desenhador traziam na segunda
rodada passaram às que ficam (ADR 0029), menos o item ativo do
*combobox*, porque o E4 já está na Planilha e no Login na primeira. As decisões, as fontes e as opções
recusadas estão nas notas da tarefa tcc-kbtu.

## Cobertura por par

As quatro tecnologias do núcleo (ADR 0013) implementam as cinco
interfaces (ADR 0002), e todo par cobre os mesmos tipos. Até 2026-10-18, quando os pares
cobriam subconjuntos das interfaces, esta seção comparava o Web
Component × Lit, o Solid × Angular com *signals*, o Views × Compose e o
Swing × JavaFX; a tabela está na versão desta nota no commit `3ada83b`.

## Exigências de rede de aplicação real, fora do conjunto

Levantadas em 2026-10-24, na pesquisa WebSocket × SSE
(`docs/plataformas/websocket-e-sse.md`) e na conferência do
`websocket-ts`; nenhuma está nas especificações. Para cada uma, a
interface que a receberia, a forma (mudança da segunda rodada, ramo da
terceira ou limitação) e o custo, como referência para uma troca de
exigência decidida pelo autor.

- **Fila de mensagens enquanto desconectado** (o *buffer* do
  `partysocket`, "Buffers messages when not connected"; as filas
  `ArrayQueue` e `RingQueue` do `websocket-ts`): só faz sentido com
  mensagens do cliente ao servidor. No conjunto, o lugar é o salvamento
  da Planilha a cada célula editada, na ordem (segunda rodada, O1
  fila): com o servidor fora, os pedidos se acumulam e saem na ordem ao
  voltar; a fila supõe o servidor respondendo. Forma: uma
  funcionalidade a mais na Planilha. Custo: a interface já tem duas
  mudanças.
- **Backpressure** (mensagens mais rápidas que o processamento; MDN,
  *WebSocket*: "The WebSocket API has no way to apply backpressure"): no
  Placar ao Vivo, uma rajada depois da queda (a retomada pelo
  `Last-Event-ID` devolve os lotes perdidos de uma vez) ou a frequência
  de 1 s com a tela lenta. A frequência escolhida pelo usuário (segunda
  rodada) é a resposta do lado do usuário; no filtro dos jogos, a
  espera de 300 ms é o controle de pressão do lado da entrada. Forma:
  limitação, ou uma mudança no Placar ("a rajada depois da
  reconexão"), sem precedente nas fontes do conjunto.
- **Limite de conexões por domínio** (SSE em HTTP/1.1: seis por
  navegador e domínio, pela MDN; a WHATWG, §9.2.7, sugere um *shared
  worker*): vários painéis ou abas do Placar ao Vivo. A página comum
  (ADR 0043) hospeda um painel; fora do conjunto. Forma: limitação a
  declarar, com o SSE em todas as rodadas (ADR 0029).
- **Retomada exata depois da pausa** (o `Last-Event-ID` não acompanha
  um `EventSource` novo): o Placar ao Vivo com SSE; o "Gols novos"
  depende do último lote. Forma: parte da mudança de reconexão da
  segunda rodada (tcc-dnk5).
- **Cache e deduplicação de respostas** (TanStack Query, SWR): a Busca,
  que tinha "o termo repetido" na primeira rodada e saiu do conjunto em
  2026-11-09 (ADR 0002). Forma: ramo de biblioteca de busca de dados na
  Busca, a forma de ecossistema mais medida (298 milhões de downloads
  de 2026-09-12 a 2026-10-11), nos trabalhos futuros desde 2026-10-31
  (ADR 0042). Custo: um ramo a mais, cinco saídas do `git diff` e uma
  subseção.

Candidatas a irmãs dos ramos da terceira rodada (a biblioteca do
ecossistema e o padrão de projeto), anotadas na tarefa tcc-l7qe: o
gerenciador de estado da comunidade; a forma oficial da documentação;
a API nova da plataforma; a máquina de estados tipada no Login e no
Placar; a busca de dados com cache na Busca, que saiu do conjunto em
2026-11-09 e deixou a candidata sem interface.

## Lacunas nas especificações

Levantadas em 2026-10-15 e revistas em 2026-10-19, em 2026-10-24 e em
2026-11-09.

- A lista de contadores (2ª) não tem especificação; o Contador da
  primeira rodada, que só tinha a do README da pasta
  `fora-da-analise/`, ganhou a de
  `interfaces-graficas/openspec/specs/contador/` em 2026-10-23. Os tipos
  que esta nota lhe dá vêm das decisões de 2026-10-22.
- As exigências que passaram em 2026-11-09 não têm especificação: na
  primeira rodada, a sessão encerrada noutra aba, a senha mostrada e o
  cenário da tentativa seguinte (Login) e a seleção do jogo (Placar ao
  Vivo); na segunda, a duração da viagem (Reserva de Passagem), o
  salvamento em fila (Planilha), a reordenação (Contador) e o filtro
  dos jogos (Placar ao Vivo). Os tipos que esta nota lhes dá vêm das
  notas da tarefa tcc-kbtu.
- A volta empurrada pela ida (Reserva de Passagem, 2ª) tem precedente
  no Buson, testado em 2026-10-19: a volta vai ao dia seguinte à ida
  quando a ida passa dela.
