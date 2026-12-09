# Estimativa de páginas do TCC

Referência. O bloco "Resumo" que o agente mostra toda vez que a conversa
trata do delineamento, das rodadas da avaliação ou do tamanho do texto,
com os quatro números (decisão do autor em 24/10/2026): o total de
páginas do PDF sem o anexo de código, as páginas só do texto da
análise, as páginas do anexo com o código, se ele entrar, e o total
com o anexo; e, quando houver, uma linha com o que fica fora da conta,
que depois do corte de 02/12/2026 (ADR 0029) não tem nada. O bloco
"Resumo, detalhes" traz o que qualifica a análise e o anexo, o
delineamento e as decisões em aberto, e sai só quando a mensagem do autor
fala do delineamento, do entorno do núcleo ou das rodadas da avaliação,
ou pede os detalhes (decisão do autor em 04/11/2026). A conta se refaz
quando o delineamento ou o texto muda. Os blocos abaixo vão para o chat
pelo hook `bin/lembrete-do-chat.py`, na forma da seção "A forma do
Resumo", quando a mensagem do autor fala do assunto; quando é o agente
que traz o assunto, ele os lê aqui, pelo mesmo critério (decisão do
autor em 04/11/2026).

**Resumo (06/12/2026):**
- PDF sem anexo: ≈ 199 páginas
- Análise: ≈ 109
- Anexo de código: ≈ 14
- PDF com anexo: ≈ 213

**Resumo curto:**
- ≈ PDF s/anexo 199 | análise 109 | anexo 14 | PDF c/anexo 213

**Resumo, detalhes:**
- Análise: as 26 implementações do núcleo no corpo, inteiras, por
  interface, medidas num PDF com o Lorem no lugar da prosa
- Anexo de código: só o domínio, o Apêndice C medido; o código do
  núcleo vai ao corpo, junto da análise (ADR 0017)
- Delineamento: o núcleo, oito células, nas quatro interfaces, em
  quatro tecnologias; as 16 implementações por atribuição e as 10
  colunas novas na Reserva de Passagem e no Placar ao Vivo, numa
  leitura só, sem rodadas nem mudança comparada (ADR 0029)
- Corte, se o prazo apertar: o Solid por atribuição nas quatro
  interfaces, ≈ 13 páginas a menos na análise e nos dois PDFs (ADR 0029)

## A forma do Resumo

O hook lê a forma abaixo (decisão do autor em 25/10/2026, para o leitor
correr os olhos pelos números em vez de ler um parágrafo; a data do
Resumo no formato brasileiro, de 27/11/2026):

- a linha `**Resumo (DD/MM/AAAA):**`, com a data da conta, e embaixo um
  item por linha, sempre nesta ordem: PDF sem anexo, análise, anexo de
  código, PDF com anexo e, por fim, quando houver, uma linha "Fora da
  conta" com o que uma decisão pendente pode somar, do menor ao maior
  valor; o rótulo vem
  antes do número, e as alternativas de um mesmo número ficam na linha
  dele, separadas por "·", com o nome de cada uma entre parênteses, ou,
  quando só diferem pelo que uma linha "Em aberto" diz, como intervalo
  (`≈ 356 a ≈ 363`);
- o bloco `**Resumo curto:**`, para a sessão com a skill `i-have-adhd`
  ligada: o primeiro item com os quatro números e as alternativas,
  separadas por "·" como no Resumo, e, quando houver a linha "Fora da
  conta", um segundo com o que fica fora dela; os rótulos abreviados ao mínimo que ainda
  identifica cada número;
- o bloco `**Resumo, detalhes:**`, um só para as duas formas: o que
  qualifica a análise e o anexo, o delineamento e uma linha "Em aberto"
  por decisão pendente, com a tarefa dela e o que ela soma ou tira de
  cada um dos quatro números, com o sinal;
- o item que não cabe em 72 colunas continua na linha seguinte, com
  recuo, e o hook o junta de volta numa linha só.

Em 06/12/2026 não há decisão pendente nem linha "Em aberto": o tamanho
dos passos da segunda rodada lado a lado, que ficava sem número até a
medição da tcc-k0jn, perdeu o objeto com a leitura só, em que cada
coluna nova entra inteira (ADR 0029); o corte de uma subpergunta com a
rodada dela, que ficava fora da conta, se decidiu em 02/12/2026, e o
entorno do núcleo saiu em 10/11/2026 (ADR 0042). O corte do Solid por
atribuição não é decisão pendente, e sim a ordem fixada para o caso de
o prazo apertar, e fica numa linha dos detalhes, sem entrar no Resumo.
A regra vale para a decisão pendente que vier, sem mexer nas outras
linhas. O teste do
hook confere, na nota, que os números do Resumo e do curto são os mesmos
e que os da linha "Fora da conta" estão no "Em aberto".

## Como se conta

- **PDF de hoje:** `pdfinfo texto/pdf/tcc.pdf` (a compilação da
  árvore; `readme.org`, "Gerar PDF com LatexMk"), com as páginas por
  seção lidas no sumário (`pdftotext -layout -f 1 -l 12`). Em 24/10/2026
  (PDF compilado em 23/10/2026): 53 páginas: pré-texto 8, introdução 6,
  capítulo 2 10, capítulo 3 15 (conteúdo antigo), conclusão 1,
  referências 9, apêndices 4. A conta anterior da mesma data trocava o
  capítulo 2 pelo 3 e somava 54. Em 27/10/2026, depois do último corte
  da introdução (commits "Leva à fundamentação dois exemplos da
  problematização" e "Leva ao delineamento o detalhe do método e das
  limitações"), a introdução tem 2.222 palavras e ocupa as p. 9 a 14,
  cinco páginas e um terço, com a Figura 1 e as notas ao orientador; das
  ≈ 830 palavras a menos, duas frases foram para o capítulo 2, quase
  todo o resto para o delineamento do capítulo 3, e o PDF tem 54
  páginas. Em 04/11/2026 e em 18/11/2026, a conta por seção está nas
  seções "A conta de 04/11/2026" e "A conta de 18/11/2026". O
  sumário dá a página impressa; a página física é a
  impressa + 2, e o pré-texto se conta pela física: pela impressa, a
  introdução começa na p. 8, e as 9 páginas do pré-texto parecem 7.
- **Análise:** desde 06/12/2026, medida no sumário de um PDF compilado
  com o delineamento inteiro: o código real das implementações, sem os
  `import`, as capturas dos estados e, no lugar da prosa, 580 palavras
  de Lorem por implementação e por leitura sem código novo, a média de
  Kiss (2014, cap. 3), ≈ 1.159 palavras de prosa por caso, com duas
  implementações cada (seção "A conta de 06/12/2026: uma leitura só,
  sem rodadas"). Até 05/12/2026, a análise se estimava por frações,
  como diz o resto deste item: páginas por interface × interfaces,
  mais os pares da
  rodada estreita e a coluna de tecnologia a mais. A base é a estimativa
  do autor no ADR 0013 (18/10/2026): com seis tecnologias, cada
  interface passaria de 12 a 14 páginas; com quatro, ≈ 12, que cobrem as
  três rodadas do ADR 0029 de 23/10/2026, com a terceira em dois pares
  (a Reserva de Passagem e o Placar ao Vivo na forma do ecossistema).
  Uma coluna de tecnologia a mais ≈ 1 página por interface-rodada (a
  listagem enxuta e as células das DCs); um par interface-vertente a
  mais na terceira rodada ≈ 3 páginas (as saídas do `git diff` e as
  DCs lidas nelas). A conta por delineamento está na seção seguinte.
- **Anexo de código:** desde 06/12/2026, as páginas do Apêndice C, "O
  código do domínio", no mesmo PDF: o `dominio.ts` do Placar ao Vivo,
  da Reserva de Passagem e da Planilha, sem os `import` (o Contador não
  tem domínio). Até então, a conta abaixo, que de 02/12/2026 em
  diante contava só o domínio, a 40 linhas por página. Antes disso, a
  listagem inteira do módulo principal de cada
  implementação (`src/main.ts` ou `src/main.tsx`), sem os `import`, como
  Kiss (2014), a ≈ 40 linhas por página de listagem (medido em
  24/10/2026: uma página de listagem tem 42 ou 43 linhas não vazias em
  Kiss, p. 18 e 120-121, e de 42 a 51 no PDF deste trabalho, p. 30-39).
  O domínio (`dominio.ts` de cada interface, ADR 0010) e a página comum
  (`pagina.ts`, ADR 0043) ficam fora do número e entram como linha à
  parte, porque não são notação. Até o script da tcc-hlh7 existir, a
  conta é o script da sessão sobre
  `find interfaces-graficas/<interface>/nucleo/<tecnologia>/src -name '*.ts*'`,
  sem os testes; a busca já deixa de fora o `entorno/`, a `reserva/` e o
  `autorais/`. De 25/10/2026 a 31/10/2026, o caminho era
  `<interface>/analisadas/<tecnologia>/`; até 25/10/2026,
  `implementacoes/<interface>/<tecnologia>/`, e a conta deixava de fora
  `implementacoes/fora-da-analise/`.
- **Total projetado sem o anexo:** o PDF medido menos o Apêndice C,
  com a conclusão em ≈ 5 páginas no lugar da 1 de hoje: pré-texto 11 +
  introdução 5 + capítulo 2 30 + delineamento 14 + análise + conclusão
  ≈ 5 + referências 15 + glossário 4 + apêndices A e B 6 = 90 +
  análise, desde 06/12/2026. De 02/12/2026 a 05/12/2026, a parte fixa
  era 93: pré-texto 10 + introdução 5 + capítulo 2 29 + delineamento
  18 + conclusão ≈ 5 + referências 15 + glossário 5 + apêndices 6, com
  o PDF de 89 páginas. De 18/11/2026 a 01/12/2026, a
  parte fixa era 83: pré-texto 9 + introdução 4 + capítulo 2 28 +
  delineamento 14 + conclusão ≈ 5 + referências ≈ 13 + glossário 4 +
  apêndices 6. De 04/11/2026 a
  17/11/2026, a parte fixa era 72: pré-texto 9 + introdução 5 +
  delineamento 11 + capítulo 2 ≈ 21 (com os trabalhos relacionados e a
  demonstração da estrutura de pares) + conclusão ≈ 5 + referências ≈ 12
  + glossário 4 + apêndices 5. De 31/10/2026 a 03/11/2026, a parte
  fixa era 59: 56 mais
  as 3 da demonstração, com a introdução ≈ 5 e o delineamento ≈ 2 no
  lugar da introdução ≈ 7 da conta de 25/10/2026, e sem o glossário.
  **Com o anexo:** o total sem o anexo mais as páginas do anexo.

Desde 06/12/2026, os quatro números saem do sumário do PDF medido, e,
neles, só duas suposições são do agente: a conclusão em ≈ 5 páginas e a
prosa da análise no tamanho de Kiss, pelo Lorem. Até 05/12/2026, o
único número registrado pelo autor era o do ADR 0013 de 18/10/2026 (12
páginas por interface), que a versão de 06/11/2026 do ADR não traz; as 40 linhas por página são medidas (Kiss e o PDF de hoje);
as páginas de hoje por seção são lidas no sumário. Tudo o mais é do
agente, sem fonte: as frações "≈ 1 página por coluna" e "≈ 3 por par",
as páginas projetadas do pré-texto, da introdução, do capítulo 2, da
conclusão, das referências e dos apêndices, as ≈ 70 linhas por passo
da rodada da refatoração fora do Effect. As saídas do `git diff` da
rodada do código que cresce, que até 01/12/2026 contavam ≈ 45 linhas
cada, sem fonte, foram medidas em 02/12/2026 (seção "A conta de
02/12/2026: o PDF de 89 páginas e a segunda rodada medida"). Quem refizer
a conta troca os blocos e a data.

## A conta de 06/12/2026: uma leitura só, sem rodadas

Conclusão: com o delineamento do ADR 0029 de 06/12/2026, uma leitura
só das 26 implementações, por interface, com as colunas novas inteiras
e sem a mudança comparada (a variante E-inteiro), o PDF fica em ≈ 199
páginas sem o anexo e em ≈ 213 com ele, a análise em 109 e o anexo em
14, medidos no PDF. Contra o Resumo de 05/12/2026, são ≈ −37 sem o
anexo, −34 na análise, +2 no anexo e ≈ −35 com o anexo. A queda vem
das rodadas e da mudança comparada, que saíram; o anexo sobe porque
passa da conta a 40 linhas por página à medida do Apêndice C.

O PDF tem 209 páginas e foi compilado em 06/12/2026, sem commit, sobre
o ramo `claude/variante-e-diff-8c45e2`, local, na ponta `fb5ea7996`: a
variante E-diff com rebase sobre o ramo principal em `12ec21c2f`, o
das quatro interfaces, sem o Login com Quarentena, e com as 10 colunas
novas listadas inteiras no lugar da saída do `git diff`. O ramo e a
worktree dele já saíram, e o PDF fica em
`tmp/copias/2026-12-03-variantes/tcc-e-inteiro-quatro-interfaces.pdf`
do checkout principal, fora do git. O `tcc-e-inteiro.pdf` da mesma
pasta, de 235 páginas, é a medida de 05/12/2026, com o Login. As
páginas vêm do sumário, pela página impressa, menos o pré-texto,
contado pela física: a introdução começa na física 12, e a impressa é
a física − 2.

| Parte | No PDF | Na conta | De onde vem o número da conta |
|---|---|---|---|
| Pré-texto | 11 | 11 | medido, físicas 1 a 11 |
| Introdução | 5 | 5 | medido, p. 10 a 14 |
| Capítulo 2 | 30 | 30 | medido, p. 15 a 44 |
| Delineamento, seção 3.1 | 14 | 14 | medido, p. 45 a 58, o da variante |
| Análise | 109 | 109 | medido, p. 59 a 167 |
| Conclusão | 1 | ≈ 5 | projeção de 25/10/2026 |
| Referências | 15 | 15 | medido, p. 169 a 183 |
| Glossário | 4 | 4 | medido, p. 184 a 187 |
| Apêndices A e B | 6 | 6 | medido, p. 188 a 193 |
| **PDF sem anexo** | **195** | **≈ 199** | 90 + análise |
| Apêndice C, o domínio | 14 | 14 | medido, p. 194 a 207 |
| **PDF com anexo** | **209** | **≈ 213** | |

| Parte da análise | Páginas | Por grupo da orquestração |
|---|---|---|
| Contador | 7 | |
| Placar ao Vivo | 38 | abertura e atribuição 14, mensagem 9, acumulação 15 |
| Reserva de Passagem | 40 | atribuição 15, mensagem 10, acumulação 15 |
| Planilha | 19 | |
| Síntese | 5 | |
| **Análise** | **109** | |

O código é o real, sem os `import`; as 10 colunas novas têm 1.493
linhas inteiras (o Placar 684, a Reserva 809), contra 974 pela saída do
`git diff`. A prosa é Lorem, 580 palavras por implementação e por
leitura sem código novo (seção "Como se conta"). Na variante com as
colunas pela saída do `git diff` (E-diff), de 98 páginas de análise, a
área de cada página, medida em 06/12/2026 (`pdftotext -bbox-layout` e
`pdfimages`), dá ≈ 52 páginas de código, ≈ 39 de prosa, ≈ 2 de figuras
e ≈ 5 de títulos, legendas e vazio; as 11 páginas a mais da E-inteiro
são listagem, na acumulação do Placar (+4) e da Reserva (+6) e uma
quebra de página na Planilha, e a análise fica em ≈ 63 páginas de
código e ≈ 39 de prosa (conta do agente).

Ficam fora da conta, porque a variante não as tem, a tabela-síntese e
a da adequação, que a síntese, só de Lorem, ainda não traz. A
conclusão, que o PDF tem em 1 página, entra na conta como ≈ 5, e o
pré-texto de 11 inclui a página "Assuntos", que sai na versão
entregue. O delineamento medido é o texto da
variante, ainda fora do ramo principal.

O delineamento de 05/12/2026, medido em 06/12/2026 na mesma base, com
as colunas inteiras (a variante A-inteiro, de 247 páginas), dava ≈ 237
sem o anexo, 143 de análise e ≈ 251 com o anexo: a conta por frações
de 05/12/2026 acertara a análise (≈ 143) e errara o anexo (≈ 12 contra
14). A E-inteiro fica ≈ 38 páginas abaixo dela sem o anexo.

O corte fixado no ADR 0029, o Solid por atribuição nas quatro
interfaces, tiraria ≈ 13 páginas (conta do agente: o Contador ≈ 1,5,
o Placar ≈ 3, a Reserva ≈ 3,5 e a Planilha ≈ 4,5): a análise iria a
≈ 96, o PDF sem anexo a ≈ 186 e o com anexo a ≈ 200.

## A conta de 05/12/2026: sem o Login com Quarentena

Conclusão: sem o Login com Quarentena, que saiu do delineamento em
05/12/2026 (ADR 0002), a análise cai ≈ 15 páginas, de ≈ 158 para
≈ 143, o anexo cai ≈ 3, de ≈ 15 para ≈ 12, o PDF sem anexo fica em
≈ 236 e o com anexo em ≈ 248.

Depois da troca da seção abaixo, o Login só estava na primeira rodada:

- o código: as quatro colunas, 356 linhas (Web Component 90, Lit 102,
  React 86 e Solid 78), contadas como na medida da Reserva de Passagem
  na segunda rodada, de 05/12/2026: o `src/main.ts*` de cada pasta,
  sem linhas vazias nem `import`; ≈ 9 páginas;
- a prosa: ≈ 6, a quinta parte das ≈ 30 que a seção "A conta de
  02/12/2026: o PDF de 89 páginas e a segunda rodada medida" dá à
  prosa da primeira rodada nas cinco interfaces;
- o anexo: o `dominio.ts` do Login, 110 linhas não vazias sem
  `import`, ≈ 3.

As pastas do Login, das duas rodadas e da quarentena, saem do
repositório com ele, e as saídas do `git diff` dele, de
`interfaces-graficas/login-com-quarentena/comparacoes/`, com elas.

## A conta de 05/12/2026: a Reserva de Passagem no lugar do Login

Conclusão: com a Reserva de Passagem no lugar do Login com Quarentena
na segunda rodada, e a volta empurrada pela ida no lugar da quarentena
na mudança comparada (ADRs 0029 e 0050), a análise cai ≈ 14 páginas, de
≈ 172 para ≈ 158, o PDF sem anexo fica em ≈ 251 e o com anexo em
≈ 266. A queda vem toda da mudança comparada; os cinco passos custam o
mesmo nas duas interfaces.

As saídas do `git diff` de `interfaces-graficas/*/comparacoes/` no ramo
principal (37efa70f4), contadas como na seção abaixo, só em `src/` e
sem os cabeçalhos:

| Saídas | Login | Reserva | Placar ao Vivo |
|---|---|---|---|
| os cinco passos | 475 | 481 | 483 |
| a mudança comparada, as sete versões | 798 | 248 | 828 |

A conta de 02/12/2026, sem as saídas do Web Component que a seção
abaixo tira, dava à mudança comparada da segunda rodada, no Login e no
Placar, ≈ 12 páginas nas quatro saídas sobre o código da primeira (as
6 de ≈ 18 menos as 2 do Web Component) e ≈ 29 nas dez das colunas
novas, pela média (as 12 de ≈ 35 menos as 2 da coluna com Effect),
≈ 41; a medida
dá 1.626 linhas, ≈ 41, e confirma a média. Com a Reserva, 1.076
linhas, ≈ 27: ≈ −14. Nos passos, a Reserva tem 6 linhas a mais, sem
efeito na conta; com o código inteiro, as cinco colunas da Reserva têm
741 linhas, contra 698 do Login, ≈ +1 página, que a conta, feita na
forma da saída do `git diff`, não usa. A prosa fica como estava, ≈ 1
página por implementação. O anexo fica em ≈ 15: a parte do domínio da
volta (`somarDias`, `diaEmUTC`) é menor que a da quarentena, sem conta.

As pastas dos passos da refatoração do Login, que ainda estavam em
`interfaces-graficas/` nessa conta, ficaram fora dela e saíram do
repositório com o Login, no mesmo dia.

## A conta de 05/12/2026: sem o Web Component com Effect

Conclusão: sem a coluna do Web Component com Effect, que saiu em
05/12/2026 como o primeiro item da ordem de corte (ADR 0029), e sem a
mudança comparada sobre o Web Component da primeira rodada, que saiu
no mesmo dia por ficar sem a coluna com que se comparava, a análise
fica em ≈ 172 páginas, o PDF sem anexo em ≈ 265 e o com anexo em
≈ 280: os números da seção abaixo menos as ≈ 15 páginas que ela dá ao
item e menos as ≈ 6 das duas saídas dessa mudança, que a mesma seção
conta entre as seis saídas sobre o código da primeira rodada, 705
linhas ≈ 18: as duas tinham 230 dessas linhas, contadas como ela, só
em `src/` e sem os cabeçalhos.
O anexo fica em ≈ 15: a coluna não tinha domínio próprio.

As cópias das variantes E de 05/12/2026, com o Lorem no lugar da
prosa, mediram a queda pelo PDF: sem as duas subseções da orquestração
sequencial, a análise perde 9 páginas na variante com a saída do `git
diff` e 10 na variante com o código inteiro: 5 no Login, 4 no Placar
ao Vivo e, na segunda, 1 da Reserva de Passagem, por quebra de página.
A diferença entre a medida e os ≈ −15 não se investigou, e a conta
fica com os ≈ −15 da seção abaixo, que contam também as duas saídas
da mudança comparada na coluna nova, ≈ 6.

A ordem de corte do ADR 0029 fica com um item, o Solid na primeira
rodada, ≈ −16, mais as duas saídas da mudança comparada feitas sobre o
código dele, ≈ 6 (seção abaixo).

## A conta de 02/12/2026, depois do corte: duas rodadas

Conclusão: sem a rodada do código que cresce, o PDF fica em ≈ 286
páginas sem o anexo e em ≈ 301 com ele, e a análise, em ≈ 193; é a
linha "a 2.ª rodada e a QP1.1" da tabela dos cortes da seção abaixo,
que o autor escolheu em 02/12/2026 (ADR 0029). Na numeração nova, a
rodada da refatoração é a segunda.

| Parte do núcleo | Total |
|---|---|
| 1.ª rodada, como na seção abaixo | ≈ 85 |
| 2.ª rodada, a da refatoração: as 16 leituras ≈ 30; a mudança comparada sobre o código da primeira no Web Component, no React e no Solid, 6 saídas, 705 linhas ≈ 18; as 12 saídas da mudança nas colunas novas, pela média dessas, 1.410 linhas ≈ 35; a prosa ≈ 25 | ≈ 108 |
| Análise do núcleo | ≈ 193 |

A parte fixa fica em 93, e o PDF sem anexo, em 93 + 193; o
delineamento perde a descrição da rodada que saiu, e o quanto ela
ocupa não foi medido. O anexo, ≈ 15, é o domínio de 13/11/2026, ≈ 13,
mais a parte da quarentena e do filtro, ≈ 2 (estimativa do agente). A
ordem de corte do ADR 0029 fica com dois itens, pelas medidas da tabela
do fim da seção abaixo: o Web Component com Effect, ≈ −15 (essa tabela
conta as duas leituras dele como ≈ 9, e a da análise, como ≈ 5), e o
Solid na primeira rodada, ≈ −16, mais as duas saídas da mudança
comparada feitas sobre o código dele, 237 linhas ≈ 6, que a tabela
conta na linha do Solid da rodada que saiu; o saldo depende do passo do
React ao Solid que esse corte traz, ainda sem conta.

## A conta de 02/12/2026: o PDF de 89 páginas e a segunda rodada medida

Conclusão: o PDF vai de ≈ 323 para ≈ 440 páginas sem o anexo (+117) e
de ≈ 335 para ≈ 461 com ele (+126), e a análise, de ≈ 240 para ≈ 347
(+107). Mais de dois terços vêm da segunda rodada (+80 de +117), cujo
código ficou pronto entre
14/11/2026 e 28/11/2026: as 48 saídas do `git diff` da cadeia têm
≈ 98 linhas cada, e as 8 sobre o código da primeira, ≈ 125, e não as
≈ 45 estimadas, e a rodada vai de ≈ 88 para
≈ 168 páginas (+80). A terceira sobe ≈ 25, porque a mudança feita em
cada coluna nova é a mesma da segunda, agora medida; a parte fixa sobe
10, de 83 para 93; a primeira rodada sobe 2; e o anexo, 9, com o
domínio medido.

As páginas de hoje vêm de `texto/pdf/tcc.pdf`, de 89 páginas, compilado
em 02/12/2026 depois de `f213e8cee`, antes do commit que divide um
parágrafo do capítulo 2 e atualiza o link dele na matriz de fontes, e
lidas no sumário
(`texto/pdf/auxiliares/tcc.toc`), pela página impressa, menos o
pré-texto, contado pela física: a introdução começa na física 11, e a
impressa é a física − 2.

| Parte | Hoje | Na conta | De onde vem o número da conta |
|---|---|---|---|
| Pré-texto | 10 | 10 | medido, físicas 1 a 10; uma a mais que em 18/11/2026 |
| Introdução | 5 | 5 | medido, p. 9 a 13 |
| Capítulo 2 | 29 | 29 | medido, p. 14 a 42 |
| Delineamento, seção 3.1 | 18 | 18 | medido, p. 43 a 60 |
| Análise | 0 | ≈ 347 | a tabela abaixo |
| Conclusão | 1 | ≈ 5 | projeção de 25/10/2026 |
| Referências | 15 | 15 | medido, p. 62 a 76 |
| Glossário | 5 | 5 | medido, p. 77 a 81 |
| Apêndices | 6 | 6 | medido, p. 82 a 87 |
| **PDF sem anexo** | **89** | **≈ 440** | 93 + análise |
| Anexo de código | 0 | ≈ 21 | o domínio medido, 827 linhas |
| **PDF com anexo** | **89** | **≈ 461** | |

O código vem de `interfaces-graficas/`, contado em 02/12/2026 por um
script da sessão com o critério de 10/11/2026: no `src/main.ts*` de
`<interface>/nucleo/<tecnologia>/`, as linhas não vazias, sem `import`,
inclusive o de várias linhas, e com os comentários. As saídas da
segunda rodada são as de `<interface>/comparacoes/*.diff`, que o
`comparar-versoes.mts` gera com `--unified=3`, contadas só nos arquivos
de `src/` (o `main.ts` ou o `main.tsx`; ficam fora o `package.json` e,
em quatro saídas, o `index.html`), sem
as quatro linhas do cabeçalho de cada arquivo e com as do `@@` e as de
contexto. Das 5.708 linhas das 56 saídas, 3.137 são as linhas que
mudam, 2.265 as de contexto e 306 as do `@@`; 136 começam por
`import`, 28 das que mudam e 108 de contexto.

| Parte do núcleo | Código no corpo | Prosa | Total |
|---|---|---|---|
| 1.ª rodada, cinco interfaces em quatro tecnologias | Web Component e React, 1.144 linhas ≈ 29; Lit, 584 ≈ 15; Solid, 441 ≈ 11; soma ≈ 55, já com as três funcionalidades que em 10/11/2026 se estimavam à parte | ≈ 30, como em 10/11/2026 | ≈ 85 |
| 2.ª rodada, 12 mudanças em quatro tecnologias, 48 versões, e a última do Login e a do Placar ao Vivo também sobre o código da primeira, 8 versões | as 48 saídas, 4.712 linhas, ≈ 98 cada, ≈ 118; as 8 sobre o código da primeira, 996 linhas, ≈ 125 cada, ≈ 25; soma ≈ 143 | ≈ 25, como em 10/11/2026 | ≈ 168 |
| 3.ª rodada, oito leituras em duas interfaces, 16 no total, e a mudança em cada uma das 12 colunas novas | as 14 leituras fora do Effect ≈ 25 e as 2 do Effect ≈ 5, como em 10/11/2026, à espera da tcc-k0jn; as 12 saídas da mudança, pela média da mesma mudança na cadeia da segunda rodada, feita sobre a versão anterior a ela, como o passo (ADR 0029), nas quatro saídas de cada uma: a quarentena ≈ 103 linhas, o filtro do Placar ≈ 154, ≈ 1.539 linhas ≈ 39; soma ≈ 69 | ≈ 25, como em 10/11/2026 | ≈ 94 |
| Análise do núcleo | | | ≈ 347 |

O domínio tem 827 linhas não vazias (a Reserva 165, o Login 127, o
Placar 365, a Planilha 170), contra as 498 que a conta de 10/11/2026
deduzia da de 31/10/2026; na ponta de 13/11/2026, antes da segunda
rodada (`53230f120`), tinha 535. O anexo segue a 40 linhas por página.

Com o contexto de três linhas, a saída tem quase o dobro das linhas que
mudam; sem ele, o código da segunda rodada ficaria em ≈ 60% das ≈ 143
páginas, mas a saída sem contexto guarda só as coordenadas do `@@` e
tira as linhas vizinhas que situam cada trecho na leitura.
A conta fica com a saída que o repositório já gera (suposição do
agente, que a forma do código no PDF pode mudar).

O que cada corte de uma subpergunta com a rodada dela tira da conta
(estimativa do agente, pelas mesmas frações):

| Corte | PDF sem anexo | Análise | Anexo | PDF com anexo |
|---|---|---|---|---|
| a 2.ª rodada e a QP1.1 | ≈ −154, a ≈ 286 | ≈ −154, a ≈ 193 | ≈ −6, a ≈ 15 | ≈ −160, a ≈ 301 |
| a 3.ª rodada e a QP1.2 | ≈ −94, a ≈ 346 | ≈ −94, a ≈ 253 | 0, a ≈ 21 | ≈ −94, a ≈ 367 |
| as duas | ≈ −262, a ≈ 178 | ≈ −262, a ≈ 85 | ≈ −8, a ≈ 13 | ≈ −270, a ≈ 191 |

- Sem a segunda rodada, a terceira refatora o código da primeira, e a
  mudança comparada (a quarentena e o filtro) fica nela: a feita sobre
  o código da primeira no Web Component, no React e no Solid, as colunas
  de partida da terceira, 6 das 8 saídas, 705 linhas ≈ 18, passa à
  terceira, e as 12 saídas das colunas novas, pela média dessas,
  1.410 linhas ≈ 35. A rodada sai com −168, e a terceira soma 18 − 4.
- O anexo sem a segunda rodada fica no domínio de 13/11/2026, ≈ 13,
  mais a parte da quarentena e do filtro, ≈ 2 (estimativa do agente);
  sem as duas, ≈ 13.
- A parte fixa fica em 93 nos três cortes: o delineamento perderia a
  descrição da rodada que sai, e o quanto ela ocupa não foi medido.

O que cada item do corte do ADR 0029 tira, na ordem dele, pelas
medidas de 02/12/2026 (estimativa do agente): o Lit e o Solid saem
inteiros da segunda rodada, e o Solid da primeira supõe que ele já saiu
da segunda.

| Corte | Páginas |
|---|---|
| 1. o Lit na segunda rodada | ≈ −43: as 12 versões, 1.236 linhas, e as duas sobre o código da primeira, 291, ≈ 38; a prosa ≈ 5 |
| 2. o Solid na segunda rodada | ≈ −27: as 12 versões, 1.164 linhas, e as duas sobre o código da primeira, 237, ≈ 35; a prosa ≈ 5; menos ≈ 7 do passo do React ao Solid que volta à terceira e ≈ 6 da mudança comparada feita nessa coluna, nas duas interfaces |
| 3. o Web Component com Effect | ≈ −15: as duas leituras ≈ 9 e as duas saídas da mudança na coluna nova ≈ 6 |
| 4. o Solid na primeira rodada | ≈ −16: as 441 linhas ≈ 11 e a prosa ≈ 5 |
| 5. o bolão | ≈ −14, as quatro versões, 547 linhas; a prosa, por interface, fica |
| 6. o "lembrar meu nome" | ≈ −6, as quatro versões, 252 linhas; a prosa, por interface, fica; sem ele, as duas bases da quarentena coincidem, e o efeito nessas saídas fica sem conta |

## A conta de 18/11/2026: o capítulo 2 medido

Conclusão: com o capítulo 2 quase completo, a parte fixa sobe de 72
para 83 páginas, e o PDF, de ≈ 312 para ≈ 323 sem o anexo e de ≈ 324
para ≈ 335 com ele. O capítulo 2 ocupa 28 páginas, e não as ≈ 21 da
projeção de 04/11/2026 (+7); o delineamento cresceu de 11 para 14
(+3), as referências de 10 para 13 e os apêndices de 5 para 6, e a
introdução encolheu de 5 para 4. A análise e o anexo ficam na conta
de 10/11/2026: nenhum módulo principal nem domínio entrou na conta
nova, e a forma das listagens lado a lado segue à espera da tcc-k0jn.

As páginas de hoje vêm de `texto/pdf/tcc.pdf`, de 79 páginas, compilado
em 18/11/2026 com o texto não aprovado da árvore em `intro.org`, antes
de uma edição de poucas linhas no mesmo arquivo, e lidas no sumário,
pela página impressa, menos o pré-texto, contado pela física.

| Parte | Hoje | Na conta | De onde vem o número da conta |
|---|---|---|---|
| Pré-texto | 9 | 9 | medido |
| Introdução | 4 | 4 | medido, p. 8 a 11 |
| Capítulo 2 | 28 | 28 | medido, p. 12 a 39; as DCs e os trabalhos relacionados, ≈ 2 páginas juntos |
| Delineamento, seção 3.1 | 14 | 14 | medido, p. 40 a 53 |
| Análise | 0 | ≈ 240 | a conta de 10/11/2026 |
| Conclusão | 1 | ≈ 5 | projeção de 25/10/2026; hoje com 107 palavras |
| Referências | 13 | ≈ 13 | medido, p. 55 a 67; a projeção de 25/10/2026 (≈ 12) ficou abaixo |
| Glossário | 4 | 4 | medido, p. 68 a 71 |
| Apêndices | 6 | 6 | medido, p. 72 a 77 |
| **PDF sem anexo** | **79** | **≈ 323** | 83 + análise |
| Anexo de código | 0 | ≈ 12 | a conta de 10/11/2026 |
| **PDF com anexo** | **79** | **≈ 335** | |

O capítulo 2 fica no número medido até a próxima conta, com a seção
2.6 (as DCs) em ≈ 1 página, e a conta supõe que ela não cresce, porque
as dimensões estão no delineamento (3.1.7); as referências ficam em
13, sem as entradas que a análise ainda vai citar (suposições do
agente).

## A conta de 10/11/2026: as cinco interfaces

Conclusão: com as cinco interfaces do ADR 0002 de 09/11/2026 e as
rodadas do ADR 0029 de 10/11/2026, a análise cai de ≈ 325 para ≈ 240
páginas, o PDF sem anexo, de ≈ 397 para ≈ 312, o anexo, de ≈ 20 para
≈ 12, e o PDF com anexo, de ≈ 417 para ≈ 324. O entorno, que caíra de
+14 para +9 com o Cycle.js em duas interfaces, saiu em 10/11/2026 (ADR
0042), e com ele o primeiro item do corte. A parte
fixa (72) fica como está. As notas de 09/11/2026 da tarefa tcc-kbtu
davam ≈ 236, ≈ 308, ≈ 13 e ≈ 321, somando à conta da troca as
estimativas de cada funcionalidade nova; esta conta aplica as frações
de 08/11/2026 a cada parcela, e as mudanças novas da segunda rodada
contam ≈ 45 linhas por versão, como as outras.

A conta só aplica as frações da conta de 08/11/2026, todas do agente,
sem fonte, e não mede nada novo: não há código das exigências que
passaram em 09/11/2026 nem no RxJS e no Effect. As linhas são as
recontadas em 10/11/2026 no `src/main.ts*` de cada tecnologia, não
vazias e sem `import`, inclusive o de várias linhas, com os
comentários, como em 31/10/2026, nas cinco interfaces: Web Component
507 e React 409, soma 916; Lit 474; Solid 344. O domínio das
cinco tem 498 linhas não vazias (as 785 de 31/10/2026 menos as 145 da
Busca e as 142 do Desenhador), e o Contador não tem domínio.

| Parte do núcleo | Código no corpo | Prosa | Total |
|---|---|---|---|
| 1.ª rodada, cinco interfaces em quatro tecnologias | Web Component e React, 916 linhas ≈ 23; Lit, 474 ≈ 12; Solid, 344 ≈ 9; soma ≈ 44; as três funcionalidades que passaram (a sessão encerrada noutra aba, a senha mostrada, a seleção do jogo) ≈ 9, a estimativa das notas de tcc-kbtu (≈ 3,5, ≈ 2 e ≈ 3,5) | ≈ 4 por interface no Web Component e no React ≈ 20; ≈ 1 por interface no Lit e no Solid ≈ 10; soma ≈ 30 | ≈ 83 |
| 2.ª rodada, 12 mudanças em quatro tecnologias, 48 versões, e a última do Login e a do Placar ao Vivo também sobre o código da primeira, 8 versões | ≈ 45 linhas do `git diff` por versão: as 48 ≈ 54, as 8 ≈ 9; soma ≈ 63 | ≈ 3 por interface no Web Component e no React ≈ 15; ≈ 1 por interface no Lit e no Solid ≈ 10; soma ≈ 25 | ≈ 88 |
| 3.ª rodada, oito leituras em duas interfaces, 16 no total, e a mudança em cada uma das 12 colunas novas | as 14 fora do Effect, ≈ 70 linhas cada, ≈ 25; as 2 do Effect, ≈ 8 por três, ≈ 5; as 12 saídas da mudança, ≈ 45 linhas cada, ≈ 14; soma ≈ 44 | as 14, ≈ 1,5 cada, ≈ 21; as 2 do Effect, ≈ 2 cada, ≈ 4; soma ≈ 25 | ≈ 69 |
| Análise do núcleo | | | ≈ 240 |

A releitura da listagem final no fim da segunda rodada, 20 leituras,
não soma páginas: a listagem fica no repositório e o texto cita o
trecho pelo caminho e pela linha (ADR 0029). Levada inteira ao PDF,
seriam ≈ 2.300 a 2.600 linhas, ≈ 58 a 65 páginas a 40 linhas por
página (estimativa das notas de tcc-kbtu).

PDF sem o anexo = 72 + análise; PDF com o anexo = PDF sem o anexo +
12, as 498 linhas do domínio a 40 por página.

O que cada item do corte do ADR 0029 tira da conta inteira, um de cada
vez, pelas mesmas frações (estimativa do agente). O Login na terceira
rodada saiu do corte em 10/11/2026:

| Corte | Páginas |
|---|---|
| 1. o Lit na segunda rodada | até ≈ −21: as 12 versões ≈ 13,5, as duas saídas sobre o código da primeira ≈ 2, a prosa ≈ 5 |
| 2. o Solid na segunda rodada | ≈ −21, como o Lit, menos ≈ 7 do passo do React ao Solid que volta à terceira, nas duas interfaces |
| 3. o Web Component com Effect | ≈ −11: as duas leituras ≈ 9 e as duas saídas da mudança na coluna nova ≈ 2 |
| 4. o Solid na primeira rodada | ≈ −14: as 344 linhas ≈ 9 e a prosa ≈ 5 |
| 5. o bolão | ≈ −5, as quatro versões; a prosa, por interface, fica |
| 6. o "lembrar meu nome" | ≈ −5, as quatro versões; a prosa, por interface, fica, e as quatro saídas da quarentena sobre o código da primeira ficam, iguais às da segunda (ADR 0050) |

## A conta de 08/11/2026: as saídas da viscosidade

Conclusão: com as 30 saídas do `git diff` da viscosidade que o ADR 0050
acrescenta e o ADR 0017 põe no corpo, 12 na segunda rodada e 18 na
terceira, a análise vai de ≈ 284 a ≈ 291 para ≈ 325 páginas, o PDF sem
anexo, de ≈ 356 a ≈ 363 para ≈ 397, e o PDF com anexo, de ≈ 376 a
≈ 383 para ≈ 417. O intervalo some porque o Solid da primeira rodada
entra em listagem, lado a lado com as outras três (ADR 0017), no valor
de cima da conta de 06/11/2026. A parte fixa (72), o anexo (≈ 20) e o
entorno (+14) ficam como estão.

As saídas contam ≈ 45 linhas cada, como as da segunda rodada (decisão
do autor em 08/11/2026), e não somam prosa: a conta supõe que a
viscosidade se lê nas 14 DCs que a prosa de cada rodada já conta
(suposição do agente, sem fonte). As linhas dos módulos são as
recontadas em 04/11/2026, porque nenhum módulo principal nem domínio
mudou desde então (`git log --since=2026-11-04 -- interfaces-graficas`
só traz mudanças no OpenSpec arquivado e nas instruções dos agentes).

Os passos da terceira rodada saem com as duas listagens lado a lado
(ADR 0017, decisão do autor em 08/11/2026), e não pela saída do `git
diff`; a linha da terceira rodada ainda conta as ≈ 70 linhas por passo
da conta de 31/10/2026, sem número novo até a tarefa tcc-k0jn medir no
PDF a largura das colunas e os pares.

| Parte do núcleo | Código no corpo | Prosa | Total |
|---|---|---|---|
| 1.ª rodada, sete interfaces em quatro tecnologias | Web Component e React, 1.488 linhas ≈ 37; Lit, 790 ≈ 20; Solid, 626 ≈ 16; soma ≈ 73 | ≈ 42, como em 06/11/2026 | ≈ 115 |
| 2.ª rodada, 13 mudanças em quatro tecnologias, 52 versões, e as três últimas também sobre o código da primeira, 12 versões | ≈ 45 linhas do `git diff` por versão: as 52 ≈ 59, as 12 ≈ 14; soma ≈ 73 | ≈ 35, como em 06/11/2026 | ≈ 108 |
| 3.ª rodada, oito leituras em três interfaces, 24 no total, e a mudança em cada uma das 18 colunas novas | as 24 ≈ 45, como em 06/11/2026, à espera da tcc-k0jn; as 18 saídas da mudança, ≈ 45 linhas cada, ≈ 20; soma ≈ 65 | ≈ 37, como em 06/11/2026 | ≈ 102 |
| Análise do núcleo | | | ≈ 325 |

| Entorno | Código | Prosa | Total |
|---|---|---|---|
| Cycle.js, três interfaces | ≈ 8 | ≈ 6 | ≈ 14 |

PDF sem o anexo = 72 + análise; PDF com o anexo = PDF sem o anexo + 20.

Cada parcela se arredonda em separado, como nas contas anteriores: as
64 saídas da segunda rodada juntas dariam ≈ 72, e não ≈ 73, e a prosa
herdada da terceira arredonda 31,5 para 31; a análise fica a uma página
de ≈ 325 para cada lado.

O que cada item do corte do ADR 0029 tira da conta inteira, um de cada
vez, pelas mesmas frações (estimativa do agente). A mudança feita sobre
o código da primeira rodada sai com o Lit e com o Solid da segunda, e a
feita em cada coluna nova, com a coluna (ADR 0050):

| Corte | Páginas |
|---|---|
| 1. o Cycle.js | −14, fora da conta |
| 2. o Lit na segunda rodada | até ≈ −25, com as três saídas sobre o código da primeira |
| 3. o Solid na segunda rodada | ≈ −25, com as três saídas sobre o código da primeira, menos ≈ 10 do passo do React ao Solid que volta à terceira |
| 4. o Web Component com Effect | ≈ −17, com as três saídas da mudança na coluna nova |
| 5. o Solid na primeira rodada | ≈ −23 |
| 6. o bolão | ≈ −5, as quatro versões; a prosa, por interface, fica |
| 7. o "lembrar meu nome" | ≈ −5, as quatro versões; a prosa, por interface, fica, e as quatro saídas da quarentena sobre o código da primeira ficam, iguais às da segunda (ADR 0050) |
| 8. o Login na terceira rodada | ≈ −34, com as seis saídas da mudança nas colunas novas |

## A conta de 06/11/2026: o núcleo de nove células

Conclusão: com o núcleo dos ADRs 0013, 0029 e 0042 de 06/11/2026, a
análise vai de ≈ 163 para ≈ 284 a ≈ 291 páginas, o PDF sem anexo, de
≈ 235 para ≈ 356 a ≈ 363, e o PDF com anexo, de ≈ 255 para ≈ 376 a
≈ 383, porque o Lit e o Solid sobem ao núcleo e entram nas três rodadas.
O entorno cai de +71 a +78 para +14, só o Cycle.js. A parte fixa (72) e
o anexo (≈ 20) ficam como estão.

A conta só aplica ao desenho novo as frações da conta de 31/10/2026,
todas do agente, sem fonte, e não mede nada novo: não há código no RxJS
nem no Effect. As linhas são as recontadas em 04/11/2026, porque nenhum
módulo principal nem domínio mudou desde então (`git log --since=2026-11-04
-- interfaces-graficas` só traz uma mudança no OpenSpec arquivado).

| Parte do núcleo | Código no corpo | Prosa | Total |
|---|---|---|---|
| 1.ª rodada, sete interfaces em quatro tecnologias | Web Component e React, 1.488 linhas ≈ 37; Lit, 790 ≈ 20; Solid, 626, na saída do `git diff` contra o React ≈ 9 ou em listagem ≈ 16; soma ≈ 66 a 73 | ≈ 4 por interface no Web Component e no React ≈ 28; ≈ 1 por interface no Lit e no Solid ≈ 14; soma ≈ 42 | ≈ 108 a 115 |
| 2.ª rodada, 13 mudanças em quatro tecnologias, 52 commits | ≈ 45 linhas do `git diff` por commit ≈ 59 | ≈ 3 por interface no Web Component e no React ≈ 21; ≈ 1 por interface no Lit e no Solid ≈ 14; soma ≈ 35 | ≈ 94 |
| 3.ª rodada, oito leituras em três interfaces, 24 no total | as 21 fora do Effect, ≈ 70 linhas cada, ≈ 37; as 3 do Effect, como as do Effection em 31/10/2026, ≈ 8; soma ≈ 45 | as 21, ≈ 1,5 cada, ≈ 31; as 3 do Effect ≈ 6; soma ≈ 37 | ≈ 82 |
| Análise do núcleo | | | ≈ 284 a 291 |

A prosa dá ≈ 16 páginas por interface nas três rodadas, contra as 12 do
ADR 0013 de 18/10/2026, que eram para quatro tecnologias sem as oito
leituras. O intervalo vem só do Solid na primeira rodada, porque o ADR
0017 ainda fala da listagem inteira do Web Component e do React, sem
dizer a forma das outras duas.

| Entorno | Código | Prosa | Total |
|---|---|---|---|
| Cycle.js, três interfaces | ≈ 8 | ≈ 6 | ≈ 14 |

PDF sem o anexo = 72 + análise; PDF com o anexo = PDF sem o anexo + 20.

O que cada item do corte do ADR 0029 tira da conta inteira, um de cada
vez, pelas mesmas frações (estimativa do agente). A leitura do React com
`useReducer` contra o Solid com mensagem e o Solid com mensagem, ≈ 10
páginas cada um, saíram do corte em 07/11/2026:

| Corte | Páginas |
|---|---|
| 1. o Cycle.js | −14, fora da conta |
| 2. o Lit na segunda rodada | até ≈ −22 |
| 3. o Solid na segunda rodada | ≈ −22, menos ≈ 10 do passo do React ao Solid que volta à terceira |
| 4. o Web Component com Effect | ≈ −14 |
| 5. o Solid na primeira rodada | ≈ −16 a −23 |
| 6. o bolão | ≈ −5, os quatro commits; a prosa, por interface, fica |
| 7. o "lembrar meu nome" | ≈ −5, os quatro commits; a prosa, por interface, fica |
| 8. o Login na terceira rodada | ≈ −27 |

## A conta de 04/11/2026: o delineamento e o glossário

Conclusão: o PDF sobe de ≈ 222 para ≈ 235 páginas sem o anexo e de
≈ 242 para ≈ 255 com ele, porque o delineamento ocupa 11 páginas e não
as ≈ 2 da conta de 31/10/2026 (+9), e o glossário pós-textual (ADR
0047), que ela não tinha, ocupa 4. A análise, o anexo e o entorno ficam
como estão: as linhas recontadas em 04/11/2026 dos módulos principais,
do domínio e da página comum são as mesmas de 31/10/2026, e as
estimativas por mudança, por passo e de prosa não se refizeram.

As páginas de hoje vêm de `pdf/build/arvore/tcc.pdf`, de 56 páginas,
compilado em 04/11/2026 com o texto não aprovado da árvore, antes de
edições de poucas linhas, sem commit, em `intro.tex`, `modelos.tex` e
`glossario.tex`.

| Parte | Hoje | Na conta | De onde vem o número da conta |
|---|---|---|---|
| Pré-texto | 9 | 9 | medido |
| Introdução | 5 | 5 | medido |
| Capítulo 2 | 11 | ≈ 21 | ≈ 18 + 3 da conta de 31/10/2026; a Fase 3 ainda escreve |
| Delineamento, seção 3.1 | 11 | 11 | medido |
| Análise | 0 | ≈ 163 | a conta de 31/10/2026 |
| Conclusão | 1 | ≈ 5 | projeção de 25/10/2026; hoje com 66 palavras |
| Referências | 10 | ≈ 12 | projeção de 25/10/2026 |
| Glossário | 4 | 4 | medido |
| Apêndices | 5 | 5 | medido |
| **PDF sem anexo** | **56** | **≈ 235** | 72 + análise |
| Anexo de código | 0 | ≈ 20 | a conta de 31/10/2026 |
| **PDF com anexo** | **56** | **≈ 255** | |

As linhas conferidas com o critério da conta de 31/10/2026 (não vazias,
sem `import`, inclusive o de várias linhas): Web Component 811, React
677, Lit 790, Solid 626; o domínio tem 785 linhas não vazias e a página
comum 26. O estilo tem 365, uma a mais que as 364 dessa conta, o que
não muda as ≈ 9 páginas dele.

O delineamento e o glossário ficam nos números medidos até a próxima
conta, e a conta supõe que a prosa da análise não repete o delineamento:
a tabela de 31/10/2026 conta o código e a prosa por interface e por
rodada, sem página para ele (suposição do agente). O pré-texto de hoje
tem a página "Assuntos", que sai na versão entregue, e não tem o resumo
nem o *abstract*; a conta o mantém em 9.

## A conta de 31/10/2026: o núcleo, o código no corpo e o entorno

Conclusão: com o núcleo do Web Component e do React (ADR 0013), as três
rodadas do ADR 0029 e o código no corpo (ADR 0017), o PDF fica em ≈ 222
páginas sem o anexo e ≈ 242 com ele; o núcleo fica no tamanho da conta
de 29/10/2026 (≈ 253 com o anexo), e o entorno (ADR 0042), com as
listagens no corpo, o Effection e o Cycle.js, soma de 71 a 78 páginas,
perto da metade da análise do núcleo. A conta da manhã de 31/10/2026
dava de 91 a 107, com o Web Component com *signals*, que saiu do
entorno no mesmo dia (ADR 0042) e fica na tabela abaixo, riscado da
soma.

As linhas são as não vazias e sem `import` do módulo principal
(`src/main.ts` ou `src/main.tsx`), contadas por um script da sessão em
31/10/2026, a 40 linhas por página. As frações por página de prosa, as
linhas do `git diff` por mudança e por passo e o quanto o `git diff`
encurta o Web Component com *signals* e o Solid são do agente, sem fonte.

| Parte do núcleo | Código no corpo | Prosa | Total |
|---|---|---|---|
| 1.ª rodada, sete interfaces | 1.488 linhas (Web Component 811, React 677) ≈ 37 | ≈ 4 por interface ≈ 28 | ≈ 65 |
| 2.ª rodada, treze mudanças em duas tecnologias | ≈ 45 linhas do `git diff` por mudança ≈ 29 | ≈ 3 por interface ≈ 21 | ≈ 50 |
| 3.ª rodada, cinco passos em três interfaces | ≈ 70 linhas por passo ≈ 26 | ≈ 1,5 por passo ≈ 22 | ≈ 48 |
| Análise do núcleo | | | ≈ 163 |

A prosa dá ≈ 10 páginas por interface nas três rodadas, perto das 12
do ADR 0013 de 18/10/2026, que já contavam os trechos.

| Entorno, na ordem de corte | Código | Prosa | Total |
|---|---|---|---|
| ~~Web Component com *signals* (863 linhas), na saída do `git diff` contra o Web Component~~, fora desde 31/10/2026 | ≈ 13 a 22 | ≈ 7 | ≈ 20 a 29, fora da soma |
| Lit (790 linhas), listagem | ≈ 20 | ≈ 7 | ≈ 27 |
| Web Component com Effection, três interfaces | ≈ 8 | ≈ 6 | ≈ 14 |
| Solid (626 linhas), na saída do `git diff` contra o React | ≈ 9 a 16 | ≈ 7 | ≈ 16 a 23 |
| Cycle.js, três interfaces | ≈ 8 | ≈ 6 | ≈ 14 |
| Entorno inteiro | | | ≈ 71 a 78 |

PDF sem o anexo = 56 + 3 (a demonstração da estrutura de pares na
fundamentação) + análise = ≈ 222; o anexo é o domínio, 785 linhas não
vazias em seis arquivos, ≈ 20 páginas, e a página comum, 26 linhas; o
estilo (364 linhas não vazias, ≈ 9 páginas), o HTML e a configuração
ficam no repositório, citado pela tag. Só uma linha dos módulos do
núcleo, no React, passa de 80 colunas, mas 31% das do Web Component e
24% das do React passam de 45, e por isso a listagem fica em largura total, abaixo
da captura.

## A conta de 24/10/2026 à noite: quatro vertentes, o anexo por variante e o Lit

Conclusão: com o delineamento das decisões do autor de 24/10/2026 à
noite (tcc-l7qe: três rodadas, a terceira em quatro vertentes irmãs
sobre o código da segunda, nas três interfaces da terceira, 6 pares
interface-vertente, 7 com o opcional), o PDF fica em ≈ 152 páginas sem o
anexo e ≈ 234 com o anexo das listagens da primeira rodada sem os
`import`; o Lit soma de 25 a 44 páginas, conforme a configuração e a
variante. O anexo não muda a decisão do Lit: a diferença entre L2 e L3
está na análise (+8 páginas) tanto quanto no anexo (+11). A tabela de
totais está no fim da seção; antes, as contagens e as suposições.

### As linhas de hoje (ramo principal `967d35f5`, 24/10/2026)

Linhas de `src/` por implementação, sem os testes, com a parte dos
`import`, a da montagem da tela (o HTML num texto e o `createElement`
no Web Component e no Web Component com *signals*; o JSX no Solid e no
React) e as linhas em branco e de comentário; contagem por script da
sessão sobre o `main.ts` ou `main.tsx` de cada implementação (o único
arquivo de `src/`), com a montagem contada pelo bloco do texto HTML,
pelas linhas com `createElement` e `append` e pelo bloco do `return (`
do JSX. As abreviaturas: WC, o Web Component; WCS, o Web Component com
*signals*.

| Interface | WC | WCS | Solid | React |
|---|---|---|---|---|
| Contador | 38 | 41 | 21 | 23 |
| Reserva de Passagem | 148 | 173 | 114 | 109 |
| Busca | 129 | 156 | 116 | 116 |
| Login | 114 | 118 | 100 | 106 |
| Placar ao Vivo | 153 | 162 | 93 | 98 |
| Planilha | 170 | 148 | 107 | 143 |
| Desenhador de Círculos | 237 | 274 | 235 | 232 |
| **Total** | **989** | **1.072** | **786** | **827** |
| `import` | 76 (7,7%) | 111 (10,4%) | 105 (13,4%) | 90 (10,9%) |
| Montagem | 146 (14,8%) | 146 (13,6%) | 313 (39,8%) | 307 (37,1%) |
| Em branco | 102 | 98 | 55 | 60 |
| Comentário | 55 | 83 | 52 | 51 |

- As 28 implementações somam 3.674 linhas; os `import` são 382 (10,4%),
  a montagem 912 (24,8%), as linhas em branco 315 e os comentários 241.
  Sem os `import`: 3.292 linhas. A conta de 24/10/2026 de manhã (3.315
  linhas, 357 de `import`) era sobre 26 implementações, sem a Planilha e
  o Desenhador de Círculos no Web Component com *signals*.
- A montagem do Web Component e a do Web Component com *signals* são as
  mesmas 146 linhas, letra por letra (ADRs 0013 e 0037); é 14% do
  arquivo, e não os 30% a 40% estimados antes, porque o Desenhador de Círculos
  desenha no *canvas* e o Login e o Placar têm esqueletos curtos. No
  JSX, a montagem é de 37% a 40% do arquivo, e 89 linhas do Solid e 83
  do React dentro dela carregam uma expressão (`value={ida()}`,
  `onInput={...}`): são a ligação do estado com a tela, e não só a
  montagem; o que se repete entre o Solid e o React sem a expressão são
  ≈ 224 linhas do React.
- Fora de `src/`: o domínio tem 923 linhas em seis arquivos (a Reserva
  110, a Busca 157, o Login 85, o Placar 272, a Planilha 139, o Desenhador
  de Círculos 160; o Contador não tem) e `pagina.ts` tem 28: ≈ 24 páginas, se
  entrarem no anexo.
- O Lit, pelo código que estava congelado em
  `implementacoes/fora-da-analise/` (commit `328b2110`, do conjunto
  antigo, só como medida de tamanho):
  Busca 129, Dados ao Vivo 138, Formulário 150, Login 144, Quadro 240
  linhas, 4 ou 5 de `import` cada. Para L2, a Reserva pelo Formulário, o
  Placar pelos Dados ao Vivo e o Desenhador de Círculos pelo Quadro: ≈ 516 linhas
  sem os `import`, ≈ 13 páginas. Para L3, mais o Contador (≈ 40, como o
  Web Component), a Busca e o Login pelos congelados e a Planilha ≈ 160
  (como o Web Component): ≈ 973 linhas, ≈ 24 páginas.

### O anexo por variante da decisão 8 (tcc-ie1y)

Só a primeira rodada, a 40 linhas por página:

| Variante | O que sai | Linhas | Páginas |
|---|---|---|---|
| (a) listagens inteiras sem os `import` | 382 de `import` | 3.292 | ≈ 82 |
| (b) sem os `import` e sem a montagem repetida | mais as 146 do WCS e as 224 do JSX do React sem expressão, mostradas uma vez no WC e no Solid | 2.922 | ≈ 73 |
| (c) com a extração das partes iguais para módulos compartilhados | as 146 do WCS saem; o módulo de montagem entra uma vez por interface, com ≈ 35 linhas de cola (exportações e chamadas); no par Solid × React não há o que extrair sem partir o JSX, que mistura a montagem com a ligação | 3.181 | ≈ 80 |
| (b) + (c) | a extração no par dos Web Components e a remissão no JSX | 2.957 | ≈ 74 |

Mais ≈ 24 páginas em qualquer variante, se o domínio e a página comum
entrarem. A variante (c) muda o código e a notação (a seção "Como
encurtar as listagens" diz o custo); as outras só a listagem.

### O código das rodadas 2 e 3 no anexo

O anexo leva só a primeira rodada, a versão de cada implementação
antes de qualquer mudança da segunda rodada; as linhas das quatro
tecnologias de antes do Lit foram contadas no ramo principal de 24/10/2026
(`967d35f5`, a mesclagem do Desenhador de Círculos no Web Component com *signals*),
e as do Lit são estimadas (nenhuma mudança da segunda rodada
foi implementada: `interfaces-graficas/openspec/changes/archive/` não tem
*delta* de segunda rodada); as mudanças da segunda rodada (13, 52
commits em quatro tecnologias, 65 com o Lit; a conta abaixo é de antes
do Lit e com 11 mudanças, sem o bolão e o "lembrar meu nome") e as
refatorações da terceira (24 a 28; 30 a 35 com o Lit) aparecem no corpo
como trechos da saída do `git diff`, já contados nas páginas da
análise. As versões inteiras de cada rodada no anexo estão fora de
cogitação (decisão do autor em 25/10/2026): a segunda rodada cresceria ≈ 30 linhas por
mudança por implementação (suposição do agente pelos protótipos de
12/10/2026 e 13/10/2026, `docs/metodo-da-avaliacao.md`, seção
"*Benchmark* de notação e requisitos da segunda rodada"), 44 commits × 30
≈ +1.320 linhas, as 28 versões dela ≈ 115 páginas; as 24 a 28 versões
da terceira, cada uma do tamanho da segunda, ≈ 129 a 160; e o anexo
iria a 82 + 115 + 129 a 160 ≈ 330 a 360 páginas, o quádruplo das ≈ 82
da primeira rodada.

### As páginas da análise por delineamento

- Base: 7 interfaces × 12 = 84, que cobrem as três rodadas com a
  terceira em dois pares.
- Quatro vertentes: 6 pares − 2 da base = 4 × 3 = +12 → ≈ 96; com o 7.º
  par, o opcional (Desenhador de Círculos × máquina de estados), +15 → ≈ 99.
- O Lit, ≈ 1 página por interface-rodada com a coluna a mais: L2, 3
  interfaces na primeira e na segunda rodada e 6 pares na terceira = 12
  → ≈ 108 (13 → ≈ 112 com o opcional); L3, 7 + 7 + 6 = 20 → ≈ 116 (21
  → ≈ 120).
- Com as listagens inteiras no corpo, como Kiss (variante a): a análise
  mais o anexo, menos as listagens enxutas que elas substituem (≈ 25
  linhas por implementação, ≈ 17 páginas em 28; o número é do agente):
  L0 96 + 82 − 17 ≈ 160; L2 108 + 95 − 19 ≈ 185; L3 116 + 106 − 21 ≈
  200. Kiss (2014) confirma a ordem: as listagens são ≈ 40% das páginas
  dos capítulos de análise, e 96 páginas de prosa a 60% dão 160. A
  conta de 24/10/2026 de manhã dizia 110 a 120, somando só parte das
  listagens; está corrigida aqui.

### Totais, variante × Lit (6 pares; o 7.º soma 3 à análise e aos dois PDFs)

PDF sem o anexo = 56 + análise; PDF com o anexo = PDF sem o anexo +
anexo. Com as listagens inteiras no corpo, como Kiss, o PDF sem o anexo
em L0 é 56 + 160 ≈ 216, e não há anexo. O anexo do Lit é o mesmo nas
três variantes, porque o *template* do lit-html não repete o HTML do
Web Component letra por letra.

| Variante | Lit | PDF sem anexo | Análise | Anexo | PDF com anexo |
|---|---|---|---|---|---|
| (a) | L0 | ≈ 152 | ≈ 96 | ≈ 82 | ≈ 234 |
| (a) | L2 | ≈ 164 | ≈ 108 | ≈ 95 | ≈ 259 |
| (a) | L3 | ≈ 172 | ≈ 116 | ≈ 106 | ≈ 278 |
| (b) | L0 | ≈ 152 | ≈ 96 | ≈ 73 | ≈ 225 |
| (b) | L2 | ≈ 164 | ≈ 108 | ≈ 86 | ≈ 250 |
| (b) | L3 | ≈ 172 | ≈ 116 | ≈ 97 | ≈ 269 |
| (c) | L0 | ≈ 152 | ≈ 96 | ≈ 80 | ≈ 232 |
| (c) | L2 | ≈ 164 | ≈ 108 | ≈ 93 | ≈ 257 |
| (c) | L3 | ≈ 172 | ≈ 116 | ≈ 104 | ≈ 276 |

## O padrão de Kiss (2014) para o código no texto

Medido em 24/10/2026 em `acervo/kiss2014-oo-fp-gui.pdf` (129 páginas no PDF, 123
numeradas). As 14 listagens dos sete casos em Java/JavaFX e
Scala/ScalaFX vão no corpo do capítulo 3 (p. 11-57), uma a duas páginas
cada, com a classe inteira, inclusive o `main`, o `launch` e o
*layout* (o `HBox` com *padding*), mas sem os `import` (nenhuma linha
de `import` na tese); o texto se refere a elas por "Listing N shows the
solution". O capítulo 4 traz os trechos de Scala.Rx, ReactFX e Elm em
linha, sem número. Quatro listagens secundárias (Swing, Clojure, um
trecho de ReactFX, parte do Circle Drawer em ReactFX) vão no apêndice F
(p. 120-122), e a "List of Code Listings" (p. 123) lista as 18. O
apêndice A remete o código completo ao repositório
(github.com/eugenkiss/7guis). Pela contagem heurística (linhas com `;`,
`{`, `}`, `=>`, `val`, `def`, `new`), o capítulo 3 tem ≈ 560 linhas de
código em 19 das 48 páginas, e o capítulo 4 ≈ 310 em 14 de 43: as
listagens são ≈ 40% das páginas dos capítulos de análise, e cada caso
custa ≈ 7 páginas com duas tecnologias.

Aplicado a este trabalho: a classe principal de cada implementação sem
os `import` e sem o domínio (ADR 0010) tem de 18 a 249 linhas por
tecnologia; as 28 implementações da primeira rodada somam ≈ 3.300
linhas (a conta de 24/10/2026 à noite, acima). No corpo, como Kiss, a
40 por página: ≈ 82 páginas só de listagens, mais a prosa; por isso o
Resumo de 24/10/2026 dava dois números para a análise, um com trechos
por DC (ADR 0017: a listagem enxuta e o trecho com as linhas) e outro
com as listagens inteiras. As outras dissertações do acervo (Brilhante 2018,
Silva 2023, Xavier 2014) não trazem código em anexo e não estão no
`refs.bib`; os outros trabalhos relacionados (Mernik et al. 2009;
Zimmerle et al. 2025; Grolaux et al. 2026) são artigos.

## Como encurtar as listagens sem perder a análise

Medido em 24/10/2026, para a decisão do autor (tcc-ie1y); os números
por variante estão na seção "A conta de 24/10/2026 à noite", e esta
seção diz o que cada corte tira e custa:

- **Sem os `import`**, como Kiss (2014): os `import` são 382 das 3.674
  linhas de `src/` das 28 implementações (10,4%): Web Component 76 de
  989 (7,7%), Web Component com *signals* 111 de 1.072 (10,4%), Solid
  105 de 786 (13,4%), React 90 de 827 (10,9%). Contagem por script, sem
  `fora-da-analise/` e sem testes.
- **Sem a montagem repetida entre tecnologias vizinhas**: o esqueleto
  em HTML e o `createElement` das partes repetidas são iguais no Web
  Component e no Web Component com *signals* (ADR 0013), e o JSX é o
  mesmo no Solid e no React, salvo o dialeto (ADR 0021); mostra-se uma
  vez, e a outra listagem diz "montagem igual à do Web Component,
  l. N-M". Medido em 24/10/2026 à noite: a montagem é 14% do arquivo nos
  dois Web Components (146 linhas em cada) e de 37% a 40% no Solid e no
  React (313 e 307), das quais 89 e 83 carregam a ligação numa
  expressão; o que se esconde sem esconder a ligação são as 146 do Web
  Component com *signals* e ≈ 224 do React. A estimativa anterior, de
  30% a 40% de cada arquivo, valia só para o JSX.
- **Sem o domínio e o estilo**, que já ficam fora (ADRs 0010 e 0041).
- **Ou extraindo, em vez de esconder** (alternativa do autor em
  24/10/2026): as partes iguais entre tecnologias vizinhas saem para
  módulos compartilhados por refatoração comum, sem esconder código,
  como o domínio já saiu (ADR 0010): o esqueleto em HTML e o
  `createElement` das partes repetidas num módulo de montagem comum ao
  Web Component e ao Web Component com *signals*; no Solid e no React,
  o que é igual fora do dialeto está entrelaçado com a ligação no
  mesmo JSX, e não há módulo a extrair sem partir a notação. A listagem
  do módulo entra uma vez, e cada implementação fica com o que a
  distingue na cadeia. Custo: a montagem é parte da notação
  (`GLOSSARY.md`; ADR 0021) e sai da listagem de cada implementação,
  então a leitura por DC da montagem passa a ser feita no módulo, uma
  vez por par; e o passo Web Component com *signals* → Solid, que muda
  a montagem, passa a ser um módulo contra um JSX. É decisão do autor,
  anterior à primeira rodada da análise, e muda o código
  (interfaces-graficas/AGENTS.md, ADR 0013).

Com os cortes (a) e (b), a parte que a análise lê (a ligação do estado
com a tela e a coordenação) fica em ≈ 2.900 das 3.674 linhas, ≈ 73
páginas a 40 por página, contra ≈ 82 sem a montagem escondida e ≈ 92
com os `import`. O Resumo de 24/10/2026 trazia as três variantes na
linha do anexo e na do PDF com anexo, e o corte ficava na linha "Em
aberto" até o autor decidir; decidido, a variante escolhida ficaria
sozinha na linha.

## Histórico

Criada em 24/10/2026, na sessão de texto que projetou a quarta rodada
(tcc-l7qe), a pedido do autor, para o chat mostrar sempre os três
números. A regra de mostrar e o hook que a lembra estão na tarefa do
hook (épico Ferramentas e processo).

Refeita em 24/10/2026 à noite, numa sessão de ferramentas, com as
decisões do autor da mesma noite (três rodadas, a terceira em quatro
vertentes; tcc-l7qe) e um quarto número, o PDF com o anexo, para a
decisão do Lit (tcc-cp6c) e a do corte das listagens (tcc-ie1y): as
linhas recontadas sobre as 28 implementações, com a parte da montagem
medida; o anexo nas variantes (a), (b) e (c), com as duas leituras do
código das rodadas 2 e 3; os totais por variante e por configuração do
Lit; as páginas de hoje por seção lidas no sumário, corrigindo a
distribuição anterior; e a análise com as listagens inteiras no corpo
corrigida de 110 a 120 para ≈ 160.

Em 25/10/2026, o autor tirou de cogitação o anexo com as versões
inteiras das três rodadas; a seção do código das rodadas 2 e 3 ficou
só com a primeira rodada e o total descartado.

Em 25/10/2026, o autor decidiu a forma do Resumo: um item por número,
em linhas, com as alternativas na linha do número e uma linha por
decisão em aberto, no lugar do parágrafo corrido; o Lit sai da frase
corrida para a linha "Em aberto", como decisão pendente, e o corte das
listagens e o 7.º par ganham a sua; e o Resumo curto, de dois itens,
para a skill `i-have-adhd`. O hook passou a imprimir os dois blocos em
linhas. Os números são os da conta de 24/10/2026 à noite: as variantes
do PDF com anexo vêm da tabela de totais, o PDF sem anexo com as
listagens no corpo da fórmula 56 + análise, e as diferenças das
decisões em aberto, da mesma tabela.
- 25/10/2026, à noite: os dois blocos passaram à conta com o Lit nas
  sete interfaces (L3) e com a variante (b) das listagens, decididos pelo
  autor nesse dia: PDF sem anexo ≈ 172, análise ≈ 116, anexo ≈ 97 e PDF
  com anexo ≈ 269, da tabela de totais, linha (b) L3. Saíram as linhas
  do Lit e das listagens, decididas; entraram a do corte do Lit fora do
  trio, que a revisão depois da análise decide (tcc-7qty), com as
  diferenças da tabela (L3 → L2) e da conta de ≈ 1 página por coluna por
  interface-rodada (as quatro interfaces fora do trio, na segunda
  rodada), e a do entorno, fora da conta das 56 páginas: ≈ 1 página por
  coluna por interface-rodada, 12 colunas em cada rodada, mais 2 de
  abertura (conta do agente). O 7.º par passou de +3 a +4, com a coluna
  do Lit. A seção "O código das rodadas 2 e 3 no anexo" dizia 11
  mudanças e 44 commits, a conta sem o bolão e o "lembrar meu nome",
  contra as 13 do ADR 0029; ficou dito.
- 29/10/2026: a terceira rodada passou a só a vertente do ecossistema,
  na Reserva de Passagem e no Placar ao Vivo, 2 pares e 10
  refatorações (ADR 0029, decisão do autor; tcc-wx05). Pela seção "As
  páginas da análise por delineamento", a base de 84 páginas já cobre a
  terceira rodada em dois pares, e o Lit em L3 passa de 7 + 7 + 6 = 20
  a 7 + 7 + 2 = 16 colunas por interface-rodada: a análise vai de ≈ 116
  a ≈ 100, o PDF sem anexo a ≈ 156 e o PDF com anexo a ≈ 253; o anexo,
  só da primeira rodada, fica em ≈ 97 (conta do agente). Saiu a linha
  do 7.º par, que foi com a máquina de estados aos trabalhos futuros.
  As diferenças do Lit fora do trio não mudam: a terceira rodada conta
  igual em L2 e em L3. A tabela de totais e a seção "As páginas da
  análise por delineamento" ficam com a conta de 24/10/2026.
- 04/11/2026: os dois blocos passaram à conta de 04/11/2026, com o
  delineamento e o glossário medidos no PDF; a fórmula de "Como se
  conta" passou de 56 a 72 + análise. As seções anteriores ficam com a
  conta da data delas.
- 04/11/2026, depois da conta: o autor deixou no Resumo os quatro números
  e uma linha com o que fica fora da conta. O delineamento, as decisões
  em aberto e o que qualifica a análise e o anexo foram para o "Resumo,
  detalhes", que o hook traz só quando a mensagem fala deles, porque
  ocupavam mais da metade do bloco. Os números não mudaram.
- 06/11/2026: os blocos passaram à conta de 06/11/2026, com o núcleo de
  nove células; os números são os que o ADR 0013 de 06/11/2026 dava como
  provisórios, agora com a conta escrita. As seções anteriores ficam com
  a conta da data delas.
- 08/11/2026: os blocos passaram à conta de 08/11/2026, com as 30
  saídas da viscosidade do ADR 0050 e o Solid da primeira rodada em
  listagem (ADR 0017), decididos pelo autor nesse dia; saiu a linha "Em
  aberto" do Solid, e entrou a dos passos da terceira rodada lado a
  lado, sem número. As seções anteriores ficam com a conta da data
  delas.
- 18/11/2026: os blocos passaram à conta de 18/11/2026, com o capítulo
  2 quase completo e medido no PDF; a fórmula de "Como se conta"
  passou de 72 a 83 + análise. A análise e o anexo não mudaram, e as
  seções anteriores ficam com a conta da data delas.
- 02/12/2026: os blocos passaram à conta de 02/12/2026, com o PDF de
  89 páginas, o código da primeira e da segunda rodada e o domínio
  medidos; a fórmula de "Como se conta" passou de 83 a 93 + análise.
  Entrou a linha "Fora da conta" com o corte de uma subpergunta com a
  rodada dela, que o autor vai propor à orientação. As
  seções anteriores ficam com a conta da data delas.
- 02/12/2026, depois da tag v0.13: o autor tirou a rodada do código que
  cresce (ADR 0029), e os blocos passaram à conta sem ela; saíram a
  linha "Fora da conta" e o "Em aberto" do corte, e a rodada da
  refatoração passou a se chamar segunda. As seções anteriores ficam
  com a conta e a numeração da data delas.
- 05/12/2026: o autor tirou o Web Component com Effect (ADR 0029), e
  os blocos passaram à conta sem ele, com o ≈ −15 da conta de
  02/12/2026; o delineamento do "Resumo, detalhes" passou a oito
  células, cinco passos e sete leituras. As seções anteriores ficam com
  a conta da data delas. No mesmo dia, o autor tirou a mudança
  comparada sobre o Web Component da primeira rodada, e os blocos
  perderam as duas saídas dela, ≈ 6. Ainda em 05/12/2026, o autor pôs a
  Reserva de Passagem no lugar do Login na segunda rodada, e os blocos
  passaram à conta da seção "A conta de 05/12/2026: a Reserva de
  Passagem no lugar do Login", ≈ −14. Por fim, o autor tirou o Login
  do delineamento (ADR 0002), e os blocos passaram à conta da seção "A
  conta de 05/12/2026: sem o Login com Quarentena", ≈ −15 na análise e
  ≈ −3 no anexo; o delineamento do "Resumo, detalhes" passou a quatro
  interfaces.
- 06/12/2026: o autor escolheu a leitura só, sem rodadas nem mudança
  comparada, com as colunas novas inteiras (ADR 0029), e os blocos
  passaram à conta da seção "A conta de 06/12/2026: uma leitura só, sem
  rodadas", a primeira medida no PDF, e não por frações. Saiu o "Em
  aberto" dos passos da segunda rodada lado a lado, que perdeu o
  objeto, e entrou nos detalhes a linha do corte; a fórmula de "Como se
  conta" passou de 93 a 90 + análise, e o anexo, ao Apêndice C medido.
  As seções anteriores ficam com a conta e a numeração da data delas.
