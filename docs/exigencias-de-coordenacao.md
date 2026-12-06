# Exigências de coordenação: o que cada interface pede, e em que rodada

Referência. Lista, interface por interface, as exigências de coordenação
que as especificações e as decisões definem nos dois eixos
(`GLOSSARY.md`), agrupadas em tipos, e diz em que rodada cada tipo
aparece. Lida em 15/10/2026 nos `spec.md` de
`interfaces-graficas/openspec/specs/` e nos ADRs 0002 e 0029 e no do Android (hoje no histórico dos ADRs), e
revista em 19/10/2026 com as sete interfaces e as rodadas dos ADRs 0002 e
0029, em 22/10/2026 com o Contador no lugar do conversor de moedas (ADR
0002), e em 09/11/2026 com as cinco interfaces e as exigências que
passaram a elas (ADR 0002, decisões do autor na tarefa tcc-kbtu),
em 02/12/2026 com o corte da rodada do código que cresce (ADR 0029), e
em 04/12/2026 com as exigências que saíram do Login e do Placar ao
Vivo pela medida de linhas (ADR 0002), e em 05/12/2026 com a Reserva de
Passagem no lugar do Login na segunda rodada e a volta empurrada no
lugar da quarentena na mudança comparada (ADRs 0029 e 0050) e, no
mesmo dia, com o Login fora do conjunto (ADR 0002); as
mudanças sem especificação entram pelas decisões, e os tipos
delas são leitura do agente, a conferir na especificação. Os nomes dos tipos são proposta do agente,
revista pelo autor em 16/10/2026 e em 19/10/2026; nenhum entrou no
`GLOSSARY.md`.

**Conclusão.** A orquestração de eventos tem oito tipos, e o
gerenciamento de estado, nove; a avaliação lê seis e oito deles nas
quatro interfaces. Na primeira rodada, o estado pesa na Planilha, a
orquestração no Placar ao Vivo, a Reserva de Passagem junta os dois
eixos, e o Contador, a base, não tem exigência própria; a
segunda rodada, a da refatoração, leva a Reserva de Passagem e o Placar
ao Vivo aos modos declarativos sem mudar o comportamento, e só a
mudança comparada da viscosidade (ADR 0050), a volta empurrada pela ida
na Reserva e o filtro dos jogos no Placar, traz exigências além das da
primeira. Com a Reserva no lugar do Login (05/12/2026, ADR 0029), os
modos declarativos leem todos os tipos que liam e mais o E2; perdem as
formas O2 prazo e O6 "a tentativa seguinte funciona", e a O1
substituição fica neles só no filtro. Com o Login fora do conjunto
(05/12/2026, ADR 0002), as formas O2 prazo e O6 "a tentativa seguinte
funciona" saem também da primeira rodada, e a O1 substituição fica só
na mudança comparada do filtro. As quatro tecnologias do núcleo (ADR 0013)
implementam as quatro interfaces (ADR 0002), e todo par cobre os mesmos
tipos: a cobertura vem das interfaces. Cada tipo da primeira rodada
aparece em pelo menos uma interface, e ficam numa só os tipos O4 e O2
(o Placar ao Vivo), O5, O6 e E3 (a Reserva de Passagem) e E4, E6 e E7
(a Planilha); nessa rodada, ficam numa interface só também as formas
O1 ignorar (o envio da Reserva de Passagem), O3 uma só (o Placar ao
Vivo) e E2 grafo definido pelo usuário (a Planilha).

Saíram com a rodada do código que cresce, em 02/12/2026 (ADR 0029), os
tipos que só ela trazia, O7, O8 e E9, as formas E1 nos dois sentidos,
E7 com remoção, O1 fila e O2 frequência, a reconexão do Placar ao Vivo
e o salvamento (O6) da Planilha. As tabelas guardam a definição deles,
sem interface, como referência para os trabalhos futuros e para uma
troca de exigência.

## Tipos de orquestração de eventos

| Tipo | O que exige | Onde (rodada) |
|---|---|---|
| O1. Pedido novo com outro em andamento | a política quando o usuário faz um pedido novo com outro em andamento: **substituição**, o novo cancela o anterior, e a resposta cancelada nunca aparece (*switch*); **ignorar**, o pedido novo não sai até a resposta do anterior (*exhaust*); **fila**, os pedidos se aplicam na ordem das ações (*concat*) | substituição: filtro dos jogos do Placar ao Vivo, termo novo (mudança comparada); era também a tentativa nova do Login, na 1ª, até 05/12/2026. Ignorar: envio da Reserva de Passagem (1ª). Fila: nenhuma desde 02/12/2026 (era o salvamento da Planilha) |
| O2. Tempo | **espera** depois da última tecla (*debounce*); **relógio** que a interface mostra; **prazo** que muda o estado sozinho; **frequência** de atualização escolhida pelo usuário | espera: filtro dos jogos do Placar ao Vivo, 300 ms (mudança comparada). Relógio: "Atualizado há" do Placar ao Vivo (1ª); era também o tempo de sessão do Login, até 05/12/2026. Prazo: nenhuma desde 05/12/2026 (era a expiração aos 10 s do Login). Frequência: nenhuma desde 02/12/2026 (era o Placar ao Vivo) |
| O3. Ciclo de vida | o que a interface abre (requisição, relógio, inscrição, ouvinte) fecha **com a tela** (limpeza ao sair da tela, ADR 0029) ou **com um estado** (o relógio vive enquanto a sessão vive; a pausa fecha a conexão), e fica **uma só** depois de sair da tela e voltar | com a tela: Placar ao Vivo e Reserva de Passagem (1ª). Com um estado: pausa do Placar ao Vivo (1ª); era também a sessão do Login, até 05/12/2026. Uma só: Placar ao Vivo, cenário 11 (1ª) |
| O4. Fonte de fora da interface | eventos que ninguém na tela pediu, combinados com os do usuário | o servidor SSE simulado que envia um lote por segundo: Placar ao Vivo (1ª). Era também o "Sair" feito noutra aba da mesma origem, pelo `BroadcastChannel`, no Login, que saiu em 04/12/2026 |
| O5. Separação dos eventos | saber de onde veio cada evento e o que ele pode mudar: a alteração que o programa faz conta ou não como a do usuário, e duas fontes não interferem uma na outra | editar não cancela o envio: Reserva de Passagem (1ª); era também editar sem cancelar a tentativa nem encerrar a sessão, no Login, até 05/12/2026. A volta que o programa empurra para depois da ida vale como valor da volta, num campo que o usuário pode ter editado: Reserva de Passagem (mudança comparada) |
| O6. Falha e recuperação | o que a falha deixa na tela e como a interface volta a funcionar | a falha mantém os dados no formulário: envio da Reserva de Passagem (1ª). A tentativa seguinte funciona: nenhuma desde 05/12/2026 (era o Login) |
| O7. Ação que espera a tela atualizar | uma ação que só funciona depois que a tela mudou, como mover o foco para um elemento que acabou de aparecer | nenhuma desde 02/12/2026; era o foco que continua no contador movido depois de "subir" ou "descer", que o programa só alcança depois que a lista se refaz na posição nova (Contador), como no exemplo de *listbox* reordenável do WAI-ARIA APG |
| O8. Sequência de eventos do ponteiro | um gesto feito de vários eventos combinados no tempo (pressionar, mover, soltar), com o estado do gesto entre eles | nenhuma desde 02/12/2026; era arrastar um contador para reordenar a lista, com os botões "subir" e "descer" como alternativa sem arrastar (WCAG 2.2, critério 2.5.7; Contador) |

O1 e O6 se sobrepõem no cancelamento, feito por uma das políticas
do O1: a substituição no filtro do Placar ao Vivo, o ignorar na
Reserva de Passagem.

## Tipos de gerenciamento de estado

| Tipo | O que exige | Onde (rodada) |
|---|---|---|
| E1. Derivado de um valor | um valor calculado de outro, que o acompanha a cada alteração; forma: **nos dois sentidos**, cada valor derivado do outro | a data inválida marcada na hora e o botão desabilitado (Reserva de Passagem, 1ª); a situação do Placar ao Vivo (1ª); o destaque do palpite, no Placar, saiu em 04/12/2026, e o Entrar habilitado, com o Login, em 05/12/2026. A volta empurrada para o dia seguinte à ida, quando a ida passa dela (Reserva de Passagem, mudança comparada). Nos dois sentidos: nenhuma desde 02/12/2026; era a duração da viagem em dias e a volta, cada uma escrevendo a outra, na Reserva de Passagem (o *Temperature Converter*, Kiss 2014, p. 21) |
| E2. Derivado de várias partes | um valor que lê várias partes da tela, ou uma restrição que vale para todas; forma: **grafo definido pelo usuário**, em que o próprio usuário escreve de que partes cada valor depende, e só as dependentes se recalculam | o Reservar, que considera as duas datas; a volta não antes da ida (Reserva de Passagem, 1ª). Grafo definido pelo usuário: as fórmulas da Planilha (1ª) |
| E3. Partes condicionais | uma parte aparece, fica habilitada ou conta conforme outro valor | a volta habilitada só em "Ida e volta" e o campo desabilitado que não conta para o Reservar (Reserva de Passagem, 1ª). Saiu com o Login, em 05/12/2026, o "Sair" e o tempo de sessão, que só apareciam na sessão (por releitura; Oney, Myers e Brandt 2012, p. 235) |
| E4. Estado de interação | o que o usuário já fez na tela, à parte dos dados | a célula selecionada (Planilha, 1ª). Saíram em 04/12/2026 a senha mostrada ou oculta (Login) e o jogo selecionado (Placar ao Vivo, leitura nossa) |
| E5. Situação de uma operação | os estados pelos quais uma operação passa, cada um com a sua tela | Placar ao Vivo: aguardando, com lotes, pausado (1ª). Envio da Reserva de Passagem: enviando, falha, confirmação (1ª). Até 05/12/2026, também o Login: desconectado, conectando, conectado, falha |
| E6. Estado compartilhado | partes da tela que leem e alteram o mesmo estado | a grade e a barra de fórmula da Planilha, com a célula selecionada e a fórmula dela (1ª). Saíram em 04/12/2026 o painel de detalhe do Placar ao Vivo e o jogo selecionado, que ele dividia com a lista dos jogos e que sobrevivia aos lotes da fonte |
| E7. Lista e identidade dos itens | a lista na tela acompanha a lista no estado, item por item; forma: **com remoção**, em que o usuário tira um item e os que ficam guardam a identidade e o valor | as oito células da Planilha (1ª). Saiu em 04/12/2026 a seleção presa à identidade do jogo, nas linhas do Placar ao Vivo, que ficam. Com remoção: nenhuma desde 02/12/2026; era a lista de contadores (Contador), o "managing mutation" do *Crud* (Kiss 2014, p. 34) |
| E8. Histórico | um valor que registra o que já aconteceu | a confirmação até a próxima reserva (Reserva de Passagem, 1ª); os gols novos desde o último lote mostrado (Placar ao Vivo, 1ª) |
| E9. Estado salvo fora da interface | salvar, ler e validar o que fica fora da interface | nenhuma desde 02/12/2026; era o nome lembrado (Login) e as células salvas num servidor simulado, na ordem das edições (Planilha) |

O reinício com a tela (mostrar começa do zero no Placar ao Vivo e,
até 05/12/2026, no Login) aparece nos dois eixos: o que se fecha é O3, e o que volta ao
valor inicial é estado. A tabela não o conta à parte.

## Mapa por interface

A segunda rodada refatora a Reserva de Passagem e o Placar ao Vivo sem
mudar o comportamento e não tem coluna própria; a última coluna traz a mudança comparada da viscosidade (ADR
0050), feita sobre o código da primeira rodada e em cada coluna nova da
refatoração. As colunas da rodada do código que cresce saíram em
02/12/2026 (ADR 0029). A linha do Login com Quarentena saiu em
05/12/2026 (ADR 0002); na versão desta nota anterior ao commit que a
tirou, ela dizia O1 substituição, O2 relógio e prazo, O3 com a tela e
com um estado, O5 e O6 (a tentativa seguinte) na orquestração, e E1,
E3 e E5 no estado.

| Interface | Orquestração (1ª) | Estado (1ª) | Mudança comparada |
|---|---|---|---|
| Reserva de Passagem | O1 ignorar, O3 com a tela, O5, O6 (envio) | E1, E2, E3, E5 (envio), E8 (confirmação) | a volta empurrada: O5, E1 |
| Placar ao Vivo | O2 relógio, O3 com a tela, com um estado e uma só, O4 (lotes) | E1 (a situação), E5, E8 | o filtro dos jogos: O1 substituição, O2 espera |
| Contador | — (a base) | — (a base) | — |
| Planilha | — | E2 grafo definido pelo usuário, E4, E6, E7 | — |

As fontes das exigências que passaram em 09/11/2026 estão no acervo,
mesmo as que saíram em 04/12/2026 (o canal, a senha e a seleção),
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

1. **Cada tipo da primeira rodada em pelo menos uma interface (até
   04/12/2026, em duas).** A mesma exigência, lida em duas interfaces,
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
   marca "uma interface".

Com as sete interfaces de 22/10/2026, ficavam numa interface só, na
primeira rodada, os tipos O4 (o Placar ao Vivo), E3 (a Reserva de
Passagem) e E6 (a Planilha; no Desenhador de Círculos, só por leitura
nossa), e as formas O1 ignorar, O2 prazo, O3 uma só e E2 grafo
definido pelo usuário.

Em 09/11/2026, o autor tirou a Busca com Sugestões e o Desenhador de
Círculos e passou os três tipos a outra interface (ADR 0002): O4 e E3
ao Login, E6 ao Placar ao Vivo, e nenhum tipo da primeira rodada
levava a marca "uma interface". As quatro formas continuam numa interface só na
primeira rodada, e a elas se junta O1 substituição, que a Busca dividia
com o Login; as formas que só a Busca e o Desenhador traziam na segunda
rodada (a do código que cresce, que saiu em 02/12/2026) passaram às que ficam (ADR 0029), menos o item ativo do
*combobox*, porque o E4 já está na Planilha e no Login na primeira. As decisões, as fontes e as opções
recusadas estão nas notas da tarefa tcc-kbtu.

Em 04/12/2026, a medida de linhas por funcionalidade mostrou que o
código listado do Login e do Placar ao Vivo se repete nas dez colunas
das duas rodadas, e o autor afrouxou este item para "pelo menos uma
interface" (ADR 0002): saíram o "Sair" de outra aba e a senha mostrada
do Login, e a seleção do jogo, a barra Anterior/Próximo, o painel de
detalhe e o destaque do palpite do Placar ao Vivo. Levam a marca "uma
interface" o O4 (o Placar ao Vivo) e o E4, o E6 e o E7 (a Planilha).

Em 05/12/2026, o Login com Quarentena saiu do conjunto (ADR 0002): a
Reserva de Passagem e o Placar ao Vivo levam todos os tipos que ele
levava. Passam a levar a marca "uma interface" também o O2 (o Placar
ao Vivo) e o O5, o O6 e o E3 (a Reserva de Passagem); saem do conjunto
as formas O2 prazo e O6 "a tentativa seguinte funciona", e a O1
substituição fica só no filtro do Placar, na mudança comparada.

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
interface que a receberia, a forma (mudança da segunda rodada, a do
código que cresce, que saiu em 02/12/2026; ramo da terceira de então,
a da biblioteca do ecossistema, que também saiu; ou limitação) e o
custo, como referência para uma troca de
exigência decidida pelo autor.

- **Fila de mensagens enquanto desconectado** (o *buffer* do
  `partysocket`, "Buffers messages when not connected"; as filas
  `ArrayQueue` e `RingQueue` do `websocket-ts`): só faz sentido com
  mensagens do cliente ao servidor. No conjunto, o lugar é o salvamento
  da Planilha a cada célula editada, na ordem (segunda rodada, O1
  fila, que saiu em 02/12/2026): com o servidor fora, os pedidos se acumulam e saem na ordem ao
  voltar; a fila supõe o servidor respondendo. Forma: uma
  funcionalidade a mais na Planilha. Custo: a interface já tem duas
  mudanças.
- **Backpressure** (mensagens mais rápidas que o processamento; MDN,
  *WebSocket*: "The WebSocket API has no way to apply backpressure"): no
  Placar ao Vivo, uma rajada depois da queda (a retomada pelo
  `Last-Event-ID` devolve os lotes perdidos de uma vez) ou a frequência
  de 1 s com a tela lenta. A frequência escolhida pelo usuário (segunda
  rodada, saiu em 02/12/2026) era a resposta do lado do usuário; no filtro dos jogos, a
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
  segunda rodada (tcc-dnk5), que saiu em 02/12/2026.
- **Cache e deduplicação de respostas** (TanStack Query, SWR): a Busca,
  que tinha "o termo repetido" na primeira rodada e saiu do conjunto em
  09/11/2026 (ADR 0002). Forma: ramo de biblioteca de busca de dados na
  Busca, a forma de ecossistema mais medida (298 milhões de downloads
  de 12/09/2026 a 11/10/2026), nos trabalhos futuros desde 31/10/2026
  (ADR 0042). Custo: um ramo a mais, cinco saídas do `git diff` e uma
  subseção.

Candidatas a irmãs dos ramos da terceira rodada de então (a biblioteca do
ecossistema e o padrão de projeto), anotadas na tarefa tcc-l7qe: o
gerenciador de estado da comunidade; a forma oficial da documentação;
a API nova da plataforma; a máquina de estados tipada no Placar (e no
Login, até ele sair em 05/12/2026); a busca de dados com cache na Busca, que saiu do conjunto em
09/11/2026 e deixou a candidata sem interface.

## Lacunas nas especificações

Levantadas em 15/10/2026 e revistas em 19/10/2026, em 24/10/2026 e em
09/11/2026.

- O Contador da primeira rodada, que só tinha a do README da pasta
  `fora-da-analise/`, ganhou a de
  `interfaces-graficas/openspec/specs/contador/` em 23/10/2026. A lista
  de contadores, sem especificação e com os tipos das decisões de
  22/10/2026, saiu com a rodada do código que cresce em 02/12/2026.
- As exigências que passaram em 09/11/2026 não tinham especificação: na
  primeira rodada, a sessão encerrada noutra aba, a senha mostrada e o
  cenário da tentativa seguinte (Login) e a seleção do jogo (Placar ao
  Vivo); na mudança comparada, o filtro dos jogos (Placar ao Vivo). A
  sessão encerrada noutra aba, a senha mostrada e a seleção saíram em
  04/12/2026 (ADR 0002). Os
  tipos que esta nota lhes dá vêm das notas da tarefa tcc-kbtu. A
  duração da viagem (Reserva de Passagem), o salvamento em fila
  (Planilha) e a reordenação (Contador), também sem especificação,
  saíram com a rodada do código que cresce em 02/12/2026.
- A volta empurrada pela ida (Reserva de Passagem), da rodada que saiu
  em 02/12/2026 e mudança comparada desde 05/12/2026, tem precedente no Buson, testado em 19/10/2026: a
  volta vai ao dia seguinte à ida quando a ida passa dela.
