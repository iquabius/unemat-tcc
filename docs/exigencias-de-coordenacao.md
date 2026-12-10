# Exigências de coordenação: o que cada interface pede, e que implementações o leem

Referência. Lista, interface por interface, as exigências de coordenação
que as especificações e as decisões definem nos dois eixos
(`GLOSSARY.md`), agrupadas em tipos, e diz em que interface cada tipo
aparece e que implementações o leem. Lida em 15/10/2026 nos `spec.md` de
`interfaces-graficas/openspec/specs/` e nos ADRs 0002 e 0029, revista a
cada mudança do conjunto e, em 08/12/2026, com a avaliação numa leitura
só, sem rodadas nem mudança comparada (ADR 0029); as revisões estão na
seção "Histórico". As mudanças sem especificação entram pelas decisões,
e os tipos delas são leitura do agente, a conferir na especificação. Os
nomes dos tipos são proposta do agente, revista pelo autor em 16/10/2026
e em 19/10/2026; nenhum entrou no `GLOSSARY.md`.

**Conclusão.** A orquestração de eventos tem oito tipos, e o
gerenciamento de estado, nove; a avaliação lê seis e oito deles nas
quatro interfaces (ADR 0002). O estado pesa na Planilha, a orquestração
no Placar ao Vivo, a Reserva de Passagem junta os dois eixos, e o
Contador, a base, não tem exigência própria. As 16 implementações por
atribuição, nas quatro tecnologias do núcleo (ADR 0013), leem todos
esses tipos, e todo par cobre os mesmos: a cobertura vem das
interfaces. As 10 colunas novas, só na Reserva de Passagem e no Placar
ao Vivo (ADR 0029), levam aos modos declarativos da orquestração os seis
tipos da orquestração e cinco do estado, E1, E2, E3, E5 e E8; o E4, o
E6, o E7 e a forma E2 grafo definido pelo usuário, todos da Planilha, se
leem só por atribuição. Ficam numa interface só os tipos O2, O4 (o
Placar ao Vivo), O1, O5, O6, E3 (a Reserva de Passagem), E4, E6 e E7 (a
Planilha), e as formas O3 uma só (o Placar ao Vivo) e E2 grafo definido
pelo usuário (a Planilha).

As formas e os tipos sem interface saíram do conjunto: com a mudança
comparada, em 06/12/2026, a O1 substituição e a O2 espera (o filtro dos
jogos do Placar ao Vivo); com o Login com Quarentena, em 05/12/2026, a
O2 prazo e a O6 "a tentativa seguinte funciona"; com a rodada do código
que cresce, em 02/12/2026, os tipos O7, O8 e E9 e as formas E1 nos dois
sentidos, E7 com remoção, O1 fila e O2 frequência (seção "Histórico").
As tabelas guardam a definição deles, sem interface, como referência
para os trabalhos futuros e para uma troca de exigência.

## Tipos de orquestração de eventos

| Tipo | O que exige | Onde |
|---|---|---|
| O1. Pedido novo com outro em andamento | a política quando o usuário faz um pedido novo com outro em andamento: **substituição**, o novo cancela o anterior, e a resposta cancelada nunca aparece (*switch*); **ignorar**, o pedido novo não sai até a resposta do anterior (*exhaust*); **fila**, os pedidos se aplicam na ordem das ações (*concat*) | ignorar: envio da Reserva de Passagem. Substituição e fila: nenhuma |
| O2. Tempo | **espera** depois da última tecla (*debounce*); **relógio** que a interface mostra; **prazo** que muda o estado sozinho; **frequência** de atualização escolhida pelo usuário | relógio: "Atualizado há" do Placar ao Vivo. Espera, prazo e frequência: nenhuma |
| O3. Ciclo de vida | o que a interface abre (requisição, relógio, inscrição, ouvinte) fecha **com a tela** (limpeza ao sair da tela, ADR 0029) ou **com um estado** (a pausa fecha a conexão), e fica **uma só** depois de sair da tela e voltar | com a tela: Placar ao Vivo e Reserva de Passagem. Com um estado: pausa do Placar ao Vivo. Uma só: Placar ao Vivo, cenário 11 |
| O4. Fonte de fora da interface | eventos que ninguém na tela pediu, combinados com os do usuário | o servidor SSE simulado que envia um lote por segundo: Placar ao Vivo |
| O5. Separação dos eventos | saber de onde veio cada evento e o que ele pode mudar: a alteração que o programa faz conta ou não como a do usuário, e duas fontes não interferem uma na outra | editar não cancela o envio: Reserva de Passagem |
| O6. Falha e recuperação | o que a falha deixa na tela e como a interface volta a funcionar | a falha mantém os dados no formulário: envio da Reserva de Passagem |
| O7. Ação que espera a tela atualizar | uma ação que só funciona depois que a tela mudou, como mover o foco para um elemento que acabou de aparecer | nenhuma |
| O8. Sequência de eventos do ponteiro | um gesto feito de vários eventos combinados no tempo (pressionar, mover, soltar), com o estado do gesto entre eles | nenhuma |

O1 e O6 se sobrepõem no cancelamento, feito por uma das políticas do
O1: o ignorar, no envio da Reserva de Passagem.

## Tipos de gerenciamento de estado

| Tipo | O que exige | Onde |
|---|---|---|
| E1. Derivado de um valor | um valor calculado de outro, que o acompanha a cada alteração; forma: **nos dois sentidos**, cada valor derivado do outro | a data inválida marcada na hora e o botão desabilitado (Reserva de Passagem); a situação do Placar ao Vivo. Nos dois sentidos: nenhuma |
| E2. Derivado de várias partes | um valor que lê várias partes da tela, ou uma restrição que vale para todas; forma: **grafo definido pelo usuário**, em que o próprio usuário escreve de que partes cada valor depende, e só as dependentes se recalculam | o Reservar, que considera as duas datas; a volta não antes da ida (Reserva de Passagem). Grafo definido pelo usuário: as fórmulas da Planilha |
| E3. Partes condicionais | uma parte aparece, fica habilitada ou conta conforme outro valor | a volta habilitada só em "Ida e volta" e o campo desabilitado que não conta para o Reservar (Reserva de Passagem) |
| E4. Estado de interação | o que o usuário já fez na tela, à parte dos dados | a célula selecionada (Planilha) |
| E5. Situação de uma operação | os estados pelos quais uma operação passa, cada um com a sua tela | Placar ao Vivo: aguardando, com lotes, pausado. Envio da Reserva de Passagem: enviando, falha, confirmação |
| E6. Estado compartilhado | partes da tela que leem e alteram o mesmo estado | a grade e a barra de fórmula da Planilha, com a célula selecionada e a fórmula dela |
| E7. Lista e identidade dos itens | a lista na tela acompanha a lista no estado, item por item; forma: **com remoção**, em que o usuário tira um item e os que ficam guardam a identidade e o valor | as oito células da Planilha. Com remoção: nenhuma |
| E8. Histórico | um valor que registra o que já aconteceu | a confirmação até a próxima reserva (Reserva de Passagem); os gols novos desde o último lote mostrado (Placar ao Vivo) |
| E9. Estado salvo fora da interface | salvar, ler e validar o que fica fora da interface | nenhuma |

O reinício com a tela (mostrar começa do zero no Placar ao Vivo)
aparece nos dois eixos: o que se fecha é O3, e o que volta ao valor
inicial é estado. A tabela não o conta à parte.

## Mapa por interface

As quatro interfaces se leem nas 16 implementações por atribuição, e a
Reserva de Passagem e o Placar ao Vivo também nas 10 colunas novas, 5 em
cada, construídas pelos cinco passos do ADR 0029. As implementações de
uma interface seguem a mesma especificação e têm as mesmas exigências.

| Interface | Orquestração | Estado | Implementações |
|---|---|---|---|
| Reserva de Passagem | O1 ignorar, O3 com a tela, O5, O6 (envio) | E1, E2, E3, E5 (envio), E8 (confirmação) | 9: as 4 por atribuição e as 5 colunas novas |
| Placar ao Vivo | O2 relógio, O3 com a tela, com um estado e uma só, O4 (lotes) | E1 (a situação), E5, E8 | 9: as 4 por atribuição e as 5 colunas novas |
| Contador | — (a base) | — (a base) | 4, por atribuição |
| Planilha | — | E2 grafo definido pelo usuário, E4, E6, E7 | 4, por atribuição |

As fontes das exigências que passaram em 09/11/2026 estão no acervo,
mesmo as que saíram depois (o canal, a senha e a seleção, em
04/12/2026; o filtro, em 06/12/2026), com a origem em
`acervo/procedencia.tsv`: o `BroadcastChannel`, na MDN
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
de 09/11/2026, para o sentido dos dias à volta; o salvamento em fila, no post de Day-Richter
sobre o Google Docs, de 23/09/2010
(`acervo/paginas-web/dayrichter2010-new-google-docs.feed.xml`), e no
`queueStrategy` do TanStack DB
(`acervo/paginas-web/tanstack2026-queue-strategy.md`); o arrastar, em
Maier, Rompf e Odersky (2010, p. 1-2) e na WCAG 2.2
(`acervo/paginas-web/w3c2026-dragging-movements.html`); o foco na
reordenação, no APG
(`acervo/paginas-web/w3c2025-listbox-rearrangeable.html`). As da
duração, do salvamento em fila, do arrastar e do foco na reordenação
são das exigências que saíram em 02/12/2026.

## Exigências que dão variedade à comparação

Lista aberta em 07/11/2026, decisão do autor, para escolher as
interfaces que saem do conjunto e as que ficam, e para pesquisar
exigências que entrem no lugar de outras. Cada item diz o que a
exigência precisa ter no conjunto para que a comparação mostre
resultados diferentes, e o primeiro é obrigatório.

1. **Cada tipo lido em pelo menos uma interface (até 04/12/2026, em
   duas).** A mesma exigência, lida em duas interfaces,
   pode dar ao mesmo modelo de programação posições opostas na mesma
   DC; numa interface só, a discordância nunca aparece, e a posição não
   se separa da interface.
   Por isso o item pedia duas interfaces até 04/12/2026, a replicação
   literal de Runeson e Höst (2009, p. 140): o caso se escolhe para
   prever resultado parecido, e a posição que se repete é da exigência.
   Vem da regra de que o avaliador não escolhe a
   evidência, nem antes nem depois do resultado (ADR 0017, primeiro
   critério): quando duas interfaces discordam, a célula da
   tabela-síntese leva a marca "dividida", e as posições, cada uma com
   a interface, vão para a tabela por exigência. O tipo que, depois da
   escolha, ficar numa interface só leva na tabela por exigência a
   marca "uma interface": hoje, o O2 e o O4 (o Placar ao Vivo), o O1, o
   O5, o O6 e o E3 (a Reserva de Passagem) e o E4, o E6 e o E7 (a
   Planilha).

Como o item chegou a essa lista está na seção "Histórico".

## Cobertura por par

As quatro tecnologias do núcleo (ADR 0013) implementam as quatro
interfaces (ADR 0002), e todo par cobre os mesmos tipos. Até 18/10/2026, quando os pares
cobriam subconjuntos das interfaces, esta seção comparava o Web
Component × Lit, o Solid × Angular com *signals*, o Views × Compose e o
Swing × JavaFX; a tabela está na versão desta nota no commit `3ada83b`.

## Exigências de rede de aplicação real, fora do conjunto

Levantadas em 24/10/2026, na pesquisa WebSocket × SSE
(`docs/plataformas/websocket-e-sse.md`) e na conferência do
`websocket-ts`; nenhuma está nas especificações. Para cada uma, a
interface que a receberia, a forma (uma funcionalidade a mais, uma
biblioteca do ecossistema ou uma limitação a declarar) e o custo, como
referência para uma troca de exigência decidida pelo autor ou para os
trabalhos futuros.

- **Fila de mensagens enquanto desconectado** (o *buffer* do
  `partysocket`, "Buffers messages when not connected"; as filas
  `ArrayQueue` e `RingQueue` do `websocket-ts`): só faz sentido com
  mensagens do cliente ao servidor. No conjunto, o lugar seria um
  salvamento da Planilha a cada célula editada, na ordem (O1 fila, que
  a rodada do código que cresce trazia até 02/12/2026): com o servidor
  fora, os pedidos se acumulam e saem na ordem ao voltar; a fila supõe o
  servidor respondendo. Forma: uma funcionalidade a mais na Planilha.
  Custo: o salvamento e a fila, duas funcionalidades.
- **Backpressure** (mensagens mais rápidas que o processamento; MDN,
  *WebSocket*: "The WebSocket API has no way to apply backpressure"): no
  Placar ao Vivo, uma rajada depois da queda (a retomada pelo
  `Last-Event-ID` devolve os lotes perdidos de uma vez) ou a frequência
  de 1 s com a tela lenta. A frequência escolhida pelo usuário (até
  02/12/2026) era a resposta do lado do usuário, e a espera de 300 ms no
  filtro dos jogos (até 06/12/2026), o controle de pressão do lado da
  entrada. Forma: limitação, ou uma mudança no Placar ("a rajada depois
  da reconexão"), sem precedente nas fontes do conjunto.
- **Limite de conexões por domínio** (SSE em HTTP/1.1: seis por
  navegador e domínio, pela MDN; a WHATWG, §9.2.7, sugere um *shared
  worker*): vários painéis ou abas do Placar ao Vivo. A página comum
  (ADR 0043) hospeda um painel; fora do conjunto. Forma: limitação a
  declarar, com o SSE em todas as implementações (ADR 0029).
- **Retomada exata depois da pausa** (o `Last-Event-ID` não acompanha
  um `EventSource` novo): o Placar ao Vivo com SSE; o "Gols novos"
  depende do último lote. Forma: parte de uma reconexão no Placar, como
  a da rodada do código que cresce (tcc-dnk5), que saiu em 02/12/2026.
- **Cache e deduplicação de respostas** (TanStack Query, SWR): a Busca,
  que tinha "o termo repetido" e saiu do conjunto em 09/11/2026 (ADR
  0002). Forma: biblioteca de busca de dados na Busca, a forma de
  ecossistema mais medida (298 milhões de downloads de 12/09/2026 a
  11/10/2026), nos trabalhos futuros desde 31/10/2026 (ADR 0042). Custo:
  uma implementação a mais por tecnologia e uma subseção.

Anotadas na tarefa tcc-l7qe como irmãs da biblioteca do ecossistema e do
padrão de projeto, que o ADR 0029 manda aos trabalhos futuros: o
gerenciador de estado da comunidade; a forma oficial da documentação; a
API nova da plataforma; a máquina de estados tipada no Placar; a busca
de dados com cache na Busca, que saiu do conjunto em 09/11/2026 e
deixou a candidata sem interface.

## Lacunas nas especificações

Levantadas em 15/10/2026 e revistas em 19/10/2026, em 24/10/2026, em
09/11/2026 e em 08/12/2026.

- O Contador, que só tinha a especificação do README da pasta
  `fora-da-analise/`, ganhou a de
  `interfaces-graficas/openspec/specs/contador/` em 23/10/2026.
- Das exigências que passaram em 09/11/2026 sem especificação, nenhuma
  ficou no conjunto: a sessão encerrada noutra aba, a senha mostrada e
  a seleção do jogo saíram em 04/12/2026 (ADR 0002), a tentativa
  seguinte, com o Login, em 05/12/2026, e o filtro dos jogos, com a
  mudança comparada, em 06/12/2026 (ADR 0029). Os tipos que esta nota
  lhes dava vêm das notas da tarefa tcc-kbtu.
- A volta empurrada pela ida (Reserva de Passagem), que saiu com a
  mudança comparada em 06/12/2026, tem precedente no Buson, testado em
  19/10/2026: a volta vai ao dia seguinte à ida quando a ida passa dela.

## Histórico

A nota se organizou pelas rodadas da avaliação até 08/12/2026: a
avaliação teve três rodadas de 10/11/2026 a 02/12/2026 e duas de
02/12/2026 a 06/12/2026, quando passou a uma leitura só (ADR 0029). Até
então, a tabela de cada tipo dizia em que rodada ele aparecia, e o mapa
por interface tinha as colunas da primeira rodada e a da mudança
comparada.

Revisões, pela ordem: em 19/10/2026, com as sete interfaces e as
rodadas dos ADRs 0002 e 0029; em 22/10/2026, com o Contador no lugar do
conversor de moedas (ADR 0002); em 09/11/2026, com as cinco interfaces
e as exigências que passaram a elas (ADR 0002, decisões do autor na
tarefa tcc-kbtu); em 02/12/2026, com o corte da rodada do código que
cresce (ADR 0029); em 04/12/2026, com as exigências que saíram do Login
e do Placar ao Vivo pela medida de linhas (ADR 0002); em 05/12/2026,
com a Reserva de Passagem no lugar do Login na segunda rodada e a volta
empurrada no lugar da quarentena na mudança comparada (ADRs 0029 e
0050) e, no mesmo dia, com o Login fora do conjunto (ADR 0002); e em
08/12/2026, com a leitura só.

O que saiu, e onde estava:

- **Com a mudança comparada, em 06/12/2026** (ADRs 0029 e 0050): no
  Placar ao Vivo, o filtro dos jogos de um time, pedido ao servidor
  300 ms depois da última tecla, com o pedido anterior cancelado (O1
  substituição, O2 espera); na Reserva de Passagem, a volta empurrada
  para o dia seguinte à ida, quando a ida passa dela, que vale como
  valor da volta num campo que o usuário pode ter editado (O5, E1). A
  mudança se fazia sobre o código por atribuição e em cada coluna nova.
- **Com o Login com Quarentena, em 05/12/2026** (ADR 0002): O1
  substituição (a tentativa nova), O2 relógio e prazo (o tempo de
  sessão e a expiração aos 10 s), O3 com a tela e com um estado (a
  sessão), O5 (editar sem cancelar a tentativa nem encerrar a sessão) e
  O6 ("a tentativa seguinte funciona") na orquestração; E1 (o Entrar
  habilitado), E3 (o "Sair" e o tempo de sessão, que só apareciam na
  sessão) e E5 (desconectado, conectando, conectado, falha) no estado.
  O reinício com a tela também valia para ele.
- **Pela medida de linhas, em 04/12/2026** (ADR 0002): o "Sair" feito
  noutra aba da mesma origem, pelo `BroadcastChannel` (O4), e a senha
  mostrada ou oculta (E4), no Login; o jogo selecionado (E4, leitura
  nossa), o painel de detalhe, que dividia a seleção com a lista e
  sobrevivia aos lotes da fonte (E6), a seleção presa à identidade do
  jogo (E7) e o destaque do palpite (E1), no Placar ao Vivo.
- **Com a rodada do código que cresce, em 02/12/2026** (ADR 0029): O7, o
  foco que continua no contador movido depois de "subir" ou "descer",
  que o programa só alcança depois que a lista se refaz (Contador, como
  no *listbox* reordenável do WAI-ARIA APG); O8, arrastar um contador
  para reordenar a lista, com os botões como alternativa (WCAG 2.2,
  critério 2.5.7; Contador); E9, o nome lembrado (Login) e as células
  salvas num servidor simulado (Planilha); E1 nos dois sentidos, a
  duração da viagem e a volta, cada uma escrevendo a outra, na Reserva
  de Passagem (o *Temperature Converter*, Kiss 2014, p. 21); E7 com
  remoção, a lista de contadores (o "managing mutation" do *Crud*, Kiss
  2014, p. 34); O1 fila, o salvamento da Planilha na ordem das edições;
  O2 frequência, no Placar ao Vivo; e a reconexão do Placar ao Vivo e o
  salvamento da Planilha (O6).

Como o primeiro item de "Exigências que dão variedade à comparação"
chegou à lista de hoje: com as sete interfaces de 22/10/2026, ficavam
numa interface só, na primeira rodada, os tipos O4 (o Placar ao Vivo),
E3 (a Reserva de Passagem) e E6 (a Planilha; no Desenhador de Círculos,
só por leitura nossa), e as formas O1 ignorar, O2 prazo, O3 uma só e E2
grafo definido pelo usuário. Em 09/11/2026, o autor tirou a Busca com
Sugestões e o Desenhador de Círculos e passou os três tipos a outra
interface (ADR 0002): O4 e E3 ao Login, E6 ao Placar ao Vivo, e nenhum
tipo da primeira rodada levava a marca "uma interface"; as quatro
formas continuavam numa interface só, e a elas se juntou O1
substituição, que a Busca dividia com o Login; as decisões, as fontes e
as opções recusadas estão nas notas da tarefa tcc-kbtu. Em 04/12/2026,
a medida de linhas por funcionalidade mostrou que o código listado do
Login e do Placar ao Vivo se repetia nas dez colunas das duas rodadas,
e o autor afrouxou o item para "pelo menos uma interface" (ADR 0002):
levavam a marca "uma interface" o O4 e o E4, o E6 e o E7. Em
05/12/2026, com o Login fora, passaram a levá-la também o O2 e o O5, o
O6 e o E3; em 06/12/2026, com a mudança comparada fora, o O1, que
ficou só no envio da Reserva.
