# 0002. Cinco interfaces, três adaptadas do 7GUIs

09/11/2026. Quem lê a tabela-síntese não separa a posição de um modelo
de programação da interface em que ela apareceu quando a exigência
aparece numa interface só: a mesma exigência, lida em duas interfaces,
pode dar ao mesmo modelo posições opostas, e numa só a discordância
nunca aparece. No conjunto de sete interfaces de 22/10/2026, três tipos
de exigência da primeira rodada ficavam numa interface só (O4, E3 e
E6), e a análise tinha ≈ 325 páginas (conta de 08/11/2026,
estimativa do agente).

Critérios:

- cada interface vem de uma aplicação real ou de um caso do 7GUIs, com
  as exigências de coordenação que ele costuma ter, e as posições se
  comparam com as de Kiss (2014);
- a orquestração de eventos e o gerenciamento de estado pesam no mesmo
  número de interfaces;
- uma base registra o básico de cada tecnologia no tamanho mínimo;
- cada tipo de exigência da primeira rodada aparece em pelo menos duas
  interfaces, a replicação literal de Runeson e Höst (2009, p. 140): o
  caso se escolhe para prever resultado parecido, e a posição que se
  repete é da exigência; vem da regra de que o avaliador não escolhe a
  evidência (ADR 0017, primeiro critério).

Cinco interfaces, três adaptadas do 7GUIs:

- Contador, o *Counter* (§3.3, p. 17), a base: "the essential
  scaffolding" (p. 17), em que a primeira leitura registra o básico de
  cada tecnologia, como em Kiss (p. 18);
- Reserva de Passagem, o *Flight Booker* (§3.5, p. 25) para a passagem
  de ônibus;
- Login com Quarentena, o painel de Berry e Serrano (2020, p. 534-539);
- Placar ao Vivo, as cotações de Meijer (2012, p. 66-67) como placares
  de jogos;
- Planilha, o *Cells* (§3.9, p. 49) em oito células, e não em 100 linhas
  por 26 colunas, porque a grade dominaria o código: Kiss achou "very
  verbose" a customização da tabela (p. 54).

A orquestração pesa no Login e no Placar ao Vivo; o gerenciamento de
estado, na Reserva de Passagem e na Planilha; o Contador é a base
(decisão do autor em 09/11/2026). Saem a Busca com Sugestões e o
Desenhador de Círculos, o *Circle Drawer* (§3.8, p. 40), o mais longo
do conjunto: 708 linhas do módulo principal nas quatro tecnologias,
não vazias, sem `import` e sem comentários, contra 482 da Planilha, a
segunda, recontadas em 09/11/2026.

As exigências que só elas traziam passam às que ficam, e cada tipo da
primeira rodada fica em duas interfaces (decisões do autor em
09/11/2026):

- O4, a fonte de fora da interface: no Login, o "Sair" feito numa aba
  encerra a sessão das outras abas da mesma origem, pelo
  `BroadcastChannel`, uma API do navegador, ao lado dos lotes do SSE do
  Placar ao Vivo;
- E4, o estado de interação: no Login, o botão que mostra e esconde a
  senha, que começa oculta, ao lado da célula selecionada da Planilha;
- E6, o estado compartilhado: no Placar ao Vivo, a seleção do jogo, lida
  pela tabela e pelo painel de detalhe e alterada pelas linhas da tabela
  e pelo "Anterior" e pelo "Próximo" de uma barra logo depois dela, ao
  lado da grade e da barra de fórmula da Planilha, com a mesma
  estrutura, uma seleção e duas vistas (Satyanarayan et al. 2014,
  p. 674-675, o *Brushing & Linking* e o *Overview+Detail*);
- E3, as partes condicionais, fica no Login por releitura: o "Sair" e o
  tempo de sessão só aparecem na sessão, como no modelo de Oney, Myers e
  Brandt (2012, p. 235), com a saudação quando conectado;
- O6, a falha e a recuperação, ganha no Login o cenário "a tentativa
  seguinte funciona", ao lado do envio da Reserva de Passagem; O2, o
  tempo, continua no Login e no Placar ao Vivo.

As mudanças da segunda rodada são do ADR 0029; as que as formas da
Busca e do Desenhador pedem nas que ficam, decididas em 09/11/2026 (a
duração da viagem na Reserva de Passagem, nos dois sentidos com a
volta, o salvamento em fila na Planilha, a reordenação da lista de
contadores e o filtro dos jogos no Placar ao Vivo), estão nas notas da
tarefa tcc-kbtu. As exigências de cada interface, por
tipo e rodada, estão em `docs/exigencias-de-coordenacao.md`.

Em vez de: as sete interfaces de 22/10/2026, com a Busca e o Desenhador
de Círculos; quatro casos do 7GUIs se comparariam com Kiss, e a Busca
respondia à sugestão dele de trocar um dos casos por um caso
assíncrono (p. 77, nota 26), mas O4, E3 e E6 ficavam numa interface só
(falha o quarto critério).
Em vez de: tirar o Login e manter a Busca, ficando também cinco (a
primeira resposta do autor em 09/11/2026); guardaria a espera de 300 ms
e o *combobox* pelo teclado, mas O2 ficaria numa interface só, e O4, E3,
E4 e E6 iriam quase todos ao Placar ao Vivo, com o O4 na Reserva de
Passagem por um precedente fraco (falha o quarto).
Em vez de: manter os tipos que ficam numa interface só, com a marca
"uma interface" na tabela por exigência; não pediria funcionalidade
nova, mas a posição desses tipos não se separaria da interface (falha
o quarto).
Em vez de: o 7GUIs inteiro, com o *Temperature Converter* (§3.4, p.
21), o *Timer* (§3.6, p. 30), o *Crud* (§3.7, p. 34) e o *Circle
Drawer* no lugar do Login e do Placar ao Vivo; tudo se compararia com
Kiss, mas nenhum dos sete casos testa a assincronia, o próprio Kiss sugere trocar o *Timer* por um
caso assíncrono (p. 77, nota 26), e no protótipo de 12/10/2026 a
coordenação do *Timer* ficou abaixo da montagem da tela (falha o
segundo).

Custo: o Login ganha na primeira rodada duas funcionalidades sem
especificação (a sessão encerrada noutra aba e a senha mostrada) e um
cenário (a tentativa seguinte), e o Placar ao Vivo, uma funcionalidade
(a seleção do jogo), com o código a refazer nas quatro tecnologias; o
domínio fixa o nome do canal, e o teste de conformidade abre duas
páginas no mesmo contexto do navegador; a espera de 300 ms só volta na
segunda rodada, no filtro do Placar ao Vivo, e o *combobox* sai; na
primeira rodada, as formas O1 substituição e O2 prazo (o Login), O1
ignorar (a Reserva de Passagem), O3 uma só (o Placar ao Vivo) e E2
grafo definido pelo usuário (a Planilha) ficam numa interface só, e O7
e O8 só aparecem na segunda rodada; a QP1.2 se conclui de duas
interfaces, o Login e o Placar ao Vivo, e a conclusão sobre cada eixo
vem de duas interfaces e da base; as células do Contador na
tabela-síntese medem sobretudo a montagem e o modelo de componente
("dominated by the toolkit(s)", p. 20).

Fontes: Kiss (2014, p. 17-21, 25, 30, 34, 40, 49, 54 e 77), conferido em
`acervo/kiss2014-oo-fp-gui.pdf`; Berry e Serrano (2020), em
`texto/fontes/berry2020.org`; Meijer (2012), em
`texto/fontes/meijer2012.org`; Runeson e Höst (2009, p. 140); Oney,
Myers e Brandt (2012, p. 235) e Satyanarayan et al. (2014, p. 674-675), lidos
no PDF do acervo em 09/11/2026; o `BroadcastChannel` na MDN e no blog do
Chrome (`acervo/paginas-web/mdn2025-broadcast-channel.html` e
`bidelman2016-broadcastchannel.html`); a senha mostrada no
`@govbr-ds/core` 3.7.0 e na GOV.UK
(`acervo/paginas-web/govbr2026-input-buttons.html` e
`govuk2026-password-input.html`); o commit `77dac67e`, a decisão de
22/10/2026; tarefas tcc-5y5g, tcc-j150, tcc-z6tg e tcc-kbtu.
