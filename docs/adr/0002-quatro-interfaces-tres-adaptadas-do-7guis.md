# 0002. Quatro interfaces, três adaptadas do 7GUIs

04/12/2026, revisto em 05/12/2026 e em 06/12/2026. Quem lê a análise encontra o código listado como a maior
parte das páginas. A medida de linhas de 04/12/2026, numa análise
de ≈ 160 páginas, achou o estado de seleção do Placar ao Vivo (a
seleção do jogo, a barra Anterior/Próximo e o painel de detalhe) em
862 linhas nas 10 colunas, ≈ 21,6 páginas, e a senha mostrada do
Login com Quarentena em 191. O que fica numa interface com colunas
novas se lista uma vez por coluna, dez em 04/12/2026 e nove
desde 05/12/2026, e o que fica numa interface só por atribuição,
quatro. Desde 05/12/2026, os passos levam a Reserva de Passagem no
lugar do Login (ADR 0029), e o Login ficava só por atribuição, com 356
linhas listadas nas quatro colunas e nenhum tipo de exigência que a
Reserva e o Placar não levem.

Critérios:

- cada interface vem de uma aplicação real ou de um caso do 7GUIs, com
  as exigências de coordenação que ele costuma ter, e as posições se
  comparam com as de Kiss (2014);
- uma base registra o básico de cada tecnologia no tamanho mínimo;
- cada tipo de exigência das implementações por atribuição aparece em
  pelo menos uma interface, embora algumas formas fiquem de fora (O2
  prazo, O6 "a tentativa seguinte funciona", E1 nos dois sentidos e E7
  com remoção), e o que aparece numa só leva a marca "uma interface" na
  tabela por exigência (decisões do autor de 04/12/2026 e, as formas,
  de 06/12/2026);
- a orquestração de eventos e o gerenciamento de estado pesam no mesmo
  número de interfaces;
- o código listado cabe no texto: o que nenhum passo da refatoração
  muda não fica nas interfaces com colunas novas, onde se listaria a
  cada coluna, e cada interface além da base traz um
  tipo de exigência que as outras não trazem (decisão do autor de
  06/12/2026).

Quatro interfaces, três adaptadas do 7GUIs:

- Contador, o *Counter* (§3.3, p. 17), a base: "the essential
  scaffolding" (p. 17), em que a primeira leitura registra o básico de
  cada tecnologia, como em Kiss (p. 18);
- Reserva de Passagem, o *Flight Booker* (§3.5, p. 25) para a passagem
  de ônibus;
- Placar ao Vivo, as cotações de Meijer (2012, p. 66-67) como placares
  de jogos;
- Planilha, o *Cells* (§3.9, p. 49) em oito células, e não em 100 linhas
  por 26 colunas, porque a grade dominaria o código: Kiss achou "very
  verbose" a customização da tabela (p. 54).

A orquestração pesa no Placar ao Vivo; o gerenciamento de estado, na
Planilha; a Reserva de Passagem junta os dois, com o envio (O1
ignorar, O5 e O6) e as datas (E1, E2 e E3); o Contador é a base. Sai
o Login com Quarentena, o painel de Berry e Serrano (2020, p.
534-539), por decisão do autor em 05/12/2026: o benchmark de notações
fica com o Contador, a Planilha, a Reserva e o Placar, que levam
todos os tipos de exigência que o Login levava. Saem também a Busca com Sugestões e o
Desenhador de Círculos, o *Circle Drawer* (§3.8, p. 40), o mais longo
do conjunto: 708 linhas do módulo principal nas quatro tecnologias,
não vazias, sem `import` e sem comentários, contra 482 da Planilha, a
segunda, recontadas em 09/11/2026.

O Placar ao Vivo fica com a orquestração e o estado que ela move, e o
estado de interação fica na Planilha (decisões do autor em
04/12/2026, a "R5 enxuta" da medida de linhas):

- O4, a fonte de fora da interface, fica só nos lotes do SSE do Placar
  ao Vivo;
- E4, o estado de interação, fica só na célula selecionada da
  Planilha;
- E6, o estado compartilhado, e E7, a lista e a identidade dos itens,
  ficam só na grade e na barra de fórmula da Planilha: saem do Placar
  ao Vivo a seleção do jogo, a barra Anterior/Próximo e o painel de
  detalhe. Sem o painel, a seleção não teria função: as linhas ficam
  sempre na mesma ordem, e a seleção presa ao jogo nunca se
  distinguiria da posição;
- E1, o derivado de um valor, fica na data inválida da Reserva de
  Passagem e na situação do Placar ao Vivo: sai do Placar o destaque
  do palpite;
- O2, o tempo, fica no Placar ao Vivo, que guarda a fonte, a pausa, a
  situação, o relógio "Atualizado há" e os gols novos.

Os passos da refatoração são do ADR 0029; as mudanças que as formas
da Busca e do Desenhador pediram nas que ficam, decididas em
09/11/2026, estão nas notas da tarefa tcc-kbtu, e só o filtro dos
jogos do Placar ao Vivo ficou, como mudança comparada, até ela sair da
análise em 06/12/2026 (ADR 0029). As exigências de cada interface, por
tipo, estão em `docs/exigencias-de-coordenacao.md`.

Em vez de: as cinco interfaces, com o Login com Quarentena (09/11/2026
a 05/12/2026), em que a orquestração pesava no Login e no Placar ao
Vivo e o estado na Reserva de Passagem e na Planilha, o mesmo número
de interfaces nos dois eixos; as implementações por atribuição
guardariam as formas O1 substituição, O2 prazo e O6 "a tentativa
seguinte funciona", que só o Login tinha; mas, com a Reserva no lugar
dele nos passos da refatoração, nenhum passo partiria do Login, e a
Reserva e o Placar levam todos os tipos que ele levava, e mais o E2 e
o O1 ignorar (falha o quinto).
Em vez de: cada tipo em pelo menos duas interfaces, a decisão de
09/11/2026, com o O4 também no "Sair" de outra aba do Login, o E4 na
senha mostrada e o E6 e o E7 na seleção do jogo do Placar ao Vivo, lida
pela tabela e pelo painel de detalhe e alterada pelas linhas e pelo
"Anterior" e pelo "Próximo" (Satyanarayan et al. 2014, p. 674-675);
é a replicação literal de Runeson e Höst (2009, p. 140), em que a
posição que se repete em duas interfaces é da exigência, e não da
interface; mas o estado de seleção e a senha somam ≈ 1.050 linhas
listadas, ≈ 26 páginas, e o canal entre as abas outras ≈ 155, pela
estimativa da mesma medida, num código que se repetiria a cada coluna
nova (falha o quinto).
Em vez de: passar a seleção com o painel do Placar ao Vivo à Reserva de
Passagem, como uma lista de horários da data escolhida, e tirar a
senha mostrada (a "R3" da medida); guardaria cada tipo em duas
interfaces com ≈ −22 páginas, mas a lista de horários não tem
precedente conferido no acervo, e o E6 da Reserva mudaria só pela data
que o próprio usuário edita (falha o primeiro).
Em vez de: as sete interfaces de 22/10/2026, com a Busca e o Desenhador
de Círculos; quatro casos do 7GUIs se comparariam com Kiss, e a Busca
respondia à sugestão dele de trocar um dos casos por um caso
assíncrono (p. 77, nota 26), mas a análise ficaria em ≈ 325 páginas
(conta de 08/11/2026, estimativa do agente), com O4, E3 e E6 numa
interface só (falha o quinto).
Em vez de: o 7GUIs inteiro, com o *Temperature Converter* (§3.4, p.
21), o *Timer* (§3.6, p. 30), o *Crud* (§3.7, p. 34) e o *Circle
Drawer* no lugar do Placar ao Vivo; tudo se compararia com
Kiss, mas nenhum dos sete casos testa a assincronia, o próprio Kiss sugere trocar o *Timer* por um
caso assíncrono (p. 77, nota 26), e no protótipo de 12/10/2026 a
coordenação do *Timer* ficou abaixo da montagem da tela (falha o
quarto).

Custo: O4, E4, E6 e E7 ficam numa interface só, com a marca "uma
interface" na tabela por exigência, e a posição desses tipos não se
separa da interface; a seleção que sobrevivia aos lotes de uma fonte de fora (O4 com E6 e
E7) sai do conjunto; o *Overview+Detail* de Satyanarayan et al. deixa
de ter caso; o filtro dos jogos perde os cenários da seleção; o código
sai das 10 colunas do Placar ao Vivo e das versões com a mudança
comparada, com a especificação, o teste de conformidade, as saídas das
comparações e as capturas refeitas; com o Login, saem do repositório
as quatro colunas por atribuição, as cinco dos passos da refatoração e
as sete da quarentena e as que estavam fora da análise, com a
especificação, os testes e as capturas, que o git guarda; a
orquestração pesa sozinha só no Placar ao Vivo, e o estado,
só na Planilha, e o mesmo número nos dois eixos depende da Reserva de
Passagem, que junta os dois; as formas O2 prazo e O6 "a
tentativa seguinte funciona" saem do conjunto, e a O1 substituição,
que ficava só no filtro do Placar, sai com a mudança comparada em
06/12/2026 (ADR 0029); o E3 e o O5 ficam
só na Reserva de Passagem; as formas O1 ignorar (a Reserva), O3 uma só
(o Placar ao Vivo) e E2 grafo definido pelo usuário (a Planilha)
continuam numa interface só; a resposta da QP nos modos declarativos
da orquestração se conclui de duas interfaces, a
Reserva de Passagem e o Placar ao Vivo (ADR 0029), e a conclusão sobre
cada eixo vem de duas interfaces e da base; as células do Contador na
tabela-síntese medem sobretudo a montagem e o modelo de componente
("dominated by the toolkit(s)", p. 20).

Fontes: a medida de linhas por funcionalidade de 04/12/2026, sobre o
código de `21aedf2b4`, com as linhas de `src/main.ts*` não vazias e
sem `import`, a 40 linhas por página, refeita no Login em 05/12/2026
(356 linhas nas quatro colunas por atribuição); o mapa por
interface de `docs/exigencias-de-coordenacao.md`; Kiss (2014, p. 17-21, 25, 30,
34, 40, 49, 54 e 77), conferido em `acervo/kiss2014-oo-fp-gui.pdf`;
Berry e Serrano (2020), em `texto/fontes/berry2020.org`; Meijer (2012),
em `texto/fontes/meijer2012.org`; Runeson e Höst (2009, p. 140) e
Satyanarayan et al. (2014, p. 674-675),
lidos no PDF do acervo em 09/11/2026; o `BroadcastChannel` na MDN e no
blog do Chrome (`acervo/paginas-web/mdn2025-broadcast-channel.html` e
`bidelman2016-broadcastchannel.html`) e a senha mostrada no
`@govbr-ds/core` 3.7.0 e na GOV.UK
(`acervo/paginas-web/govbr2026-input-buttons.html` e
`govuk2026-password-input.html`), das exigências que saíram; o commit
`77dac67e`, a decisão de
22/10/2026; tarefas tcc-5y5g, tcc-j150, tcc-z6tg e tcc-kbtu.
