# 0017. A análise por interface, com as 14 DCs e a tabela-síntese

09/11/2026, revisto em 20/11/2026, em 21/11/2026, em 05/12/2026, em
06/12/2026 e em 09/12/2026. O
leitor do texto desconfia da evidência que o avaliador escolheu:
escolher antes o que analisar exige prever qual interface e qual DC
mostram cada diferença,
e escolher depois, com o código pronto, parece escolha a dedo (Ledo et
al. 2018). Lendo tudo, a análise precisa de uma ordem em que se achem o
código de cada interface e a conclusão de cada DC.

Critérios:

- nenhuma escolha de evidência pelo avaliador, antes ou depois do
  resultado;
- todas as DCs que as fontes primárias pedem, em toda implementação,
  com a repetição entre implementações e DCs tirada na revisão da
  análise;
- o código de uma interface num lugar só, junto da análise que o lê, cada comparação na forma do que ela fixa
  (`docs/duas-comparacoes.md`);
- a posição de cada modelo de programação em cada DC reunida num lugar,
  e legível por exigência de coordenação;
- o perfil da atividade fica fora da leitura da posição, e só entra na
  adequação.

A análise é por interface, com as 14 DCs e a tabela-síntese. As
implementações do núcleo entram todas, as 26 (ADR 0013 e ADR 0029),
sem implementação a escolher. O capítulo da
comparação (`texto/comparacao.org`) tem uma seção por interface, como
o capítulo 3 de Kiss (2014, p. 17-55), com a especificação curta, as
cenas, a captura da tela e, logo abaixo dela, com as linhas numeradas,
o módulo principal inteiro de cada implementação, sem os `import`, uma
listagem depois da outra, em largura total, com o caminho no
repositório na primeira linha (decisões do autor de 09/12/2026), e
depois as 14 DCs,
cada uma em poucas linhas, citando as linhas da listagem em vez de
repetir o trecho, e com "sem diferença" quando os modelos de
programação não diferem nela, onde Kiss omite a dimensão (p. 12).
Na Reserva de Passagem e no Placar ao Vivo, a seção lê as nove
implementações em três grupos pela orquestração, atribuição, mensagem e
acumulação, com as duas leituras sem código novo do ADR 0029 dentro do
grupo delas. Cada coluna nova entra inteira, como as outras, sem o `+`,
o `−` nem as cores do `git diff`, e não pela saída do `git diff` contra
a coluna de origem (decisão do autor de 06/12/2026;
`docs/duas-comparacoes.md`, seção "Como cada comparação se mostra no
texto"). O Apêndice C, "O código do domínio", guarda só o
domínio de cada interface (ADR 0010), que as listagens chamam e que o
leitor consulta sem ler em sequência; o estilo, o HTML, a configuração
e os testes ficam no repositório, citado pela tag da versão (decisões
do autor em 31/10/2026, e a forma de cada comparação, em 08/11/2026).
A organização por interface é de 17/10/2026, e a leitura só, sem
rodadas, de 06/12/2026 (ADR 0029).

As DCs são as 14 canônicas, as 13 de Green e Petre (1996, p. 138-139)
mais a provisoriedade (Green e Blackwell 1998, p. 11), com a face
notacional declarada nas quatro que pesam no ambiente de edição
(`docs/metodo-da-avaliacao.md`, seção "As 14 DCs canônicas"). Em toda
implementação, também nas colunas novas, construídas por refatoração,
as 14 se percorrem sem seleção prévia por perfil de atividade: o perfil de Blackwell e Green
(2003, p. 118) não escolhe nem guia a leitura das DCs e serve só à
adequação à atividade, onde a posição se confronta com o que a
atividade pede, e a revisão da análise enxuga depois o que se repete
entre implementações e DCs (decisões do autor em 24/10/2026, tcc-ie1y, e em
20/11/2026, o perfil só na adequação). A prolixidade se apoia nas linhas
não vazias e sem comentários, sem o domínio e o estilo, contadas por um
script a versionar (tcc-hlh7).

A síntese fecha o capítulo, no papel da seção 3.10 de Kiss (p. 56): uma
tabela com uma coluna por modelo de programação, a célula dos dois
eixos (ADR 0021), oito, a de atribuição × re-renderização em duas
subcolunas, Lit e React (ADR 0013), em que a célula da tabela diz a posição
do modelo na DC e de que interface vem cada evidência, ou a marca
"dividida" quando duas interfaces apontam em sentidos opostos para o
mesmo modelo na mesma DC, e a marca não é posição; "sem diferença"
numa interface não é discordância (regra proposta pelo agente, sem
objeção do autor). O sinal de montagem da tela ou de modelo de
componente leva na célula, ao lado da posição, a marca "montagem" ou
"modelo de componente", e fica fora dos rótulos dos modelos; sem
marca, o sinal está num dos dois eixos e conta para o modelo (ADR
0021; decisão do autor em 06/11/2026). Uma segunda tabela, com uma
linha por tipo de exigência de coordenação (os tipos de
`docs/exigencias-de-coordenacao.md`, proposta do agente, sem objeção
do autor) e uma coluna por modelo, diz em
que DCs cada modelo difere naquela exigência, com a posição e, onde a
célula diz "dividida", as posições com a interface de cada uma. O tipo
que só uma interface traz leva a marca "uma interface", porque ali a
posição não se separa da interface, e, nas colunas que só a Reserva de
Passagem e o Placar ao Vivo têm, o tipo que elas não trazem leva "fora
das duas interfaces"; o
Contador, a base sem exigência, fica só na tabela
por DC (decisões
do autor em 07/11/2026). A adequação à atividade (ADR 0014) fica fora
das duas tabelas, numa subseção e numa tabela próprias, com uma linha
por exigência e uma coluna por atividade. A linha
de cada DC compara a diferença de propagação entre o React e o Solid
nos três lados do quadrado, com a mesma orquestração: atribuição,
mensagem (React com `useReducer` e Solid com mensagem) e acumulação (os
dois com RxJS), e diz se, de um lado a outro, ela fica mantida,
ampliada, reduzida, anulada, invertida ou surgida (decisão do autor em
07/11/2026; só a linha, sem a célula por passo, decisão de
06/12/2026).
Posição é onde o modelo "lies on each dimension", e a coluna, o
perfil dele (Blackwell e Green 2003, p. 108 e 118). A viscosidade
ocupa uma linha, a da repetição, e o efeito dominó fica sem leitura
(ADR 0050; decisão do autor de 06/12/2026).

Em vez de: trechos por DC no corpo, com a listagem enxuta, e as
listagens inteiras da primeira rodada no anexo (decisões de 25/10/2026);
o corpo ficava mais curto, mas o leitor ia e voltava ao anexo para ler
o código que a DC cita, e o anexo só tira páginas do corpo, sem tirar
nenhuma do PDF (falha o terceiro critério).
Em vez de: a captura e a listagem lado a lado; a tela e o código
ficariam à vista juntos, mas 31% das linhas do Web Component e 24% das
do React passam de 45 colunas e quebrariam em meia página (contagem de
31/10/2026), e a quebra só compensa quando põe lado a lado as duas
notações que a DC compara: ao lado da captura, ela não compara nada
que a captura logo acima da listagem já não mostre (falha o terceiro;
decisão do autor em 08/11/2026).
Em vez de: as listagens das duas leituras sem código novo lado a lado,
em duas colunas (tarefa tcc-k0jn); as duas notações que a DC compara
ficariam à vista juntas, mas o módulo inteiro passa de uma página, e
na coluna estreita as linhas longas quebram, quando em largura total
só a do caminho passa de 80 colunas, com até 83 caracteres (decisão do
autor de 09/12/2026; contagem de 09/12/2026).
Em vez de: cada coluna nova pela saída do `git diff` contra a de
origem (medida nas variantes de 06/12/2026, ≈ 189 páginas sem anexo
contra ≈ 199), ou pela saída quando ela é mais curta que a listagem
nova, senão pela listagem nova inteira, com as linhas que mudaram
realçadas (decisões de 31/10/2026); mostrava menos linhas, mas os sinais da saída e o realce da listagem
põem a leitura na edição que leva de uma notação à outra, e não em
cada notação (falha o terceiro).
Em vez de: a célula que compara a coluna de destino de cada passo com
a de origem e diz se a posição sobe, desce ou fica igual, e a linha que
diz o que acontece com a diferença de uma rodada a outra (07/11/2026 a
06/12/2026); mostrava o efeito de cada passo, mas a linha entre rodadas
perde o objeto sem as rodadas (ADR 0029), e o autor ficou só com a
linha do quadrado (decisão de 06/12/2026).
Em vez de: a mesma tabela lida por exigência, sem campo que a diga
(versão de 08/11/2026); uma tabela só, mas nenhuma regra dizia como
ler, e a síntese por exigência do ADR 0014 ficava sem lugar (falha o
quarto).
Em vez de: na discordância, a posição da maioria, com a contagem; a
célula teria sempre uma posição, mas nenhuma fonte dá a regra, cada
interface valeria o mesmo, por mais diferentes que sejam as
exigências, e a posição que some seria escolha do avaliador (falha o
primeiro).
Em vez de: a tabela por exigência só com as exigências de duas
interfaces ou mais; toda linha separaria a posição da interface, mas a
síntese perderia a ação que espera a tela atualizar e a sequência de
eventos do ponteiro, que o mapa por interface de
`docs/exigencias-de-coordenacao.md` dá só ao Contador (falha o quarto).
Em vez de: uma seção por DC, com a interface de cada DC fixada antes da
análise (versão de 14/10/2026, tcc-7jc) ou com todas as interfaces; o
texto ficaria curto, ou a conclusão de cada DC num lugar só, mas a seção
por DC espalha o código de uma interface por 14 seções e reparte as
colunas novas de cada interface (falha o terceiro), e a
interface fixada só acha a contradição lendo as outras do mesmo jeito
(falha o primeiro).
Em vez de: oito DCs, as seis de `cases.org` mais expressividade de papel
e operações mentais difíceis, sugeridas pelo orientador em 2017
(decisão de 09/10/2026); menos texto, e Kiss (p. 12) também escolheu,
mas "prior selection of a subset of CDs may be unhelpful" (Blackwell et
al. 2001, p. 332), Blackwell e Green (2003, p. 107-108) mandam
perguntar por todas, e Blackwell et al. (2001, p. 336) só cogitam dois
subconjuntos, um para os usuários novos e um *CDs-lite* para os
comerciais, sem escolher as dimensões (tcc-ey1a) (falha o segundo).
Em vez de: nas colunas novas, construídas por refatoração, só as DCs
do perfil de modificação, pela "tentative tabulation" de Green e Blackwell (1998)
que Blackwell e Green (2003, p. 118) citam (proposta de 24/10/2026);
pouparia texto, mas a tabela é tentativa, o tutorial não tinha entrada
no `refs.bib` em 24/10/2026, e as DCs fora do perfil ficariam sem
resposta na saída do `git diff` (falha o segundo).
Em vez de: o perfil da atividade guiando como ler cada DC (decisão de
24/10/2026); a leitura ficaria atenta ao que a atividade pede, mas a
posição sairia já lida pela atividade, e a síntese misturaria a posição
com a adequação, que fica à parte; na p. 118, o perfil da atividade se
compara com o observado depois da leitura de cada dimensão (falha o
quinto, critério que o autor acrescentou em 21/11/2026).
Em vez de: as 14 mais as candidatas propostas depois (Blackwell et al.
2001, p. 335-336; Green et al. 2006, p. 336-337); cobriria mais, mas as
próprias fontes as declaram candidatas (falha o segundo).

Custo: os módulos principais da primeira rodada de 10/11/2026, nas
cinco interfaces de então, somavam 1.734 linhas não vazias, com os comentários e sem os `import`, 916 do Web Component
e do React, 474 do Lit e 344 do Solid (contagem de 10/11/2026, em
`docs/processo/estimativa-de-paginas.md`), e o capítulo fica longo de
folhear; as duas notações de uma leitura sem código novo ficam uma
depois da outra, e o leitor vira a página para compará-las; 26 implementações,
com cenas e capturas, 109 páginas de análise no PDF medido em
06/12/2026, com a prosa das DCs provisória e sem as tabelas, e o prazo só se ajusta pela ordem de corte
do ADR 0029; a conclusão de cada DC se espalha pelas seções até a
síntese; as quatro DCs do ambiente de edição podem render pouco no
código, e muitas DCs repetem "sem diferença" até a revisão do
texto; "sem diferença", "anulada" e "surgida" dependem da leitura do
mesmo avaliador, e os seis valores da linha não vêm de fonte
(`docs/metodo-da-avaliacao.md`, seção "Vocabulário da comparação e o
histórico dele"); a segunda tabela soma cerca de uma página (estimativa
de 07/11/2026), a célula "dividida" remete o leitor à outra tabela, e
a linha "uma interface" fica sem separar a posição da interface.

Fontes: Kiss (2014, p. 12, 17-55 e 56), em `acervo/kiss2014-oo-fp-gui.pdf`; Ledo
et al. (2018, CHI, p. 9 do PDF), "cherry picking"; Blackwell e Green
(2003, p. 107-108 e 118); contagem das linhas dos módulos principais em
31/10/2026 e 04/11/2026 (`docs/processo/estimativa-de-paginas.md`);
`docs/duas-comparacoes.md`; ADR 0029 e ADR 0050; tarefas tcc-3b6,
tcc-ey1a, tcc-ie1y, tcc-hlh7, tcc-kbtu, tcc-brbp e tcc-t0k5; Green e
Petre (1996, p. 164), a mesma DC descrita pelo contexto, sem média;
Runeson e Höst (2009, p. 140), as unidades escolhidas pela variação a
comparar; `tmp/revisao/2026-11-05-elos-da-cadeia/elo-3.md`
(fora do git), decisões 2 a 4.
