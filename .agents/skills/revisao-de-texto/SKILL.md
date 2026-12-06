---
name: revisao-de-texto
description: Conduz a escrita e a revisão do TCC em texto/*.org, da escrita com porta fechada à revisão com porta aberta. Use para editar, cortar, fazer sabatina, checar fontes, revisar a saída do git diff, mostrar o PDF ou preparar o commit do texto aprovado.
---

# Passada de revisão de texto no TCC

Passo a passo da escrita e da revisão do texto do TCC (texto/*.org) — porta fechada (o autor escreve no .org, pede edições pelo chat, sem checagem, ou responde a perguntas socráticas e escreve ele mesmo) e porta aberta (passada sobre o git diff contra HEAD, com a versão do autor no índice e as correções do agente por cima, fonte lida no PDF, matriz de fontes, métricas, aprovo, latexdiff ao vivo no Evince, exportação, compilação e commit); antes, a passada de corte, que simplifica a leitura; antes de cada marco, a checagem adversarial de fatos e de lógica do capítulo inteiro. Use sempre que for escrever, reescrever, editar ou corrigir uma frase de texto/*.org, inclusive a pedido do autor pelo chat ou pelo celular, revisar o que o autor escreveu, aplicar uma proposta de texto já discutida, acrescentar entrada ao refs.bib para citar no texto, cortar ou encurtar um bloco do texto, preparar um marco que o autor nomeou, numa sabatina (grilling, /grill-with-docs) sobre o texto, ou quando o autor pedir para "revisar pelo processo", "me pergunte", "não reescreva por mim", "cortar", "checar os fatos", "mostrar no PDF" ou "abrir no Evince".

Por que existe: ADR 0023. O texto não aprovado fica na
árvore de trabalho do `texto/*.org` no checkout principal, e o HEAD é o
texto aprovado. Nenhuma frase entra no commit sem a fonte lida e o aprovo do
autor. As regras curtas estão em `texto/AGENTS.md`, e o método
de escrita, nos Modos 1, 3 e 4 da skill `escrita-academica`. Carregue a
`escrita-academica` antes de começar.

## Quem conduz a revisão

Na porta fechada, a sessão segue o pedido de escrita ou sabatina do
autor. Na revisão, o Codex conduz a conversa e chama pela CLI do Claude
o perfil `revisor-de-texto`, em Opus com esforço alto, para o mapa e o
teste do silêncio, as correções da porta aberta e os lotes da checagem
do capítulo. Só quem conduz distribui os pedidos. O revisor lê e devolve
o parecer à sessão que o chamou.

Quando o Claude conduz, usa o mesmo perfil como subagente. Se a sessão
já roda em Opus com esforço alto, ela própria pode fazer o mapa, o teste
do silêncio e a leitura da porta aberta. Na checagem do capítulo, cada
lote tem leitores independentes, como prevê o cartucho.

O Codex faz uma chamada de CLI por pedido, no checkout principal.
Passe o pedido pelo stdin com o trecho, o objetivo, os caminhos das
fontes, as páginas e o formato de devolução da etapa. Antes da
chamada, confira o login com `claude auth status` e
se `~/.claude/agents/revisor-de-texto.md` está instalado. O revisor lê a
versão do autor na árvore; se o objeto da passada
for o índice ou o HEAD, inclua no pedido o trecho exato dessa versão.
Para passagens extensas, indique as páginas do PDF em grupos legíveis.

```sh
claude -p --agent revisor-de-texto --model opus --effort high \
    --tools Read,Glob,Grep --allowedTools Read,Glob,Grep --strict-mcp-config \
    --permission-mode dontAsk --disable-slash-commands --no-session-persistence \
    --output-format json < "$pedido"
```

O Codex confere a saída da CLI e a resposta do revisor. Se o perfil, o
login, a fonte ou a resposta faltarem, identifica o que ficou pendente e
retoma a etapa depois. Quem conduz reconfere o trecho no PDF, na página
indicada, e apresenta as opções no formato de "Alternativas no chat".
A mesma sessão aplica as decisões, mostra o PDF no Evince e commita o
texto depois do aprovo do autor. Na revisão conduzida pelo Codex, o
autor fecha a tarefa.

Nos comandos abaixo, `distrobox-host-exec` leva Emacs, TeX Live e Evince
ao host quando a sessão está na distrobox. No host, rode esses comandos
diretamente.

## Antes da passada

1. `bd ready` e a tarefa da passada (`bd show`); `bd update <id> --status
   in_progress`.
2. A sessão que edita o texto roda no checkout principal, o mesmo do
   Emacs do autor, e uma por vez. Numa worktree, o texto não aprovado
   não aparece. Antes de mexer, `git status --short texto/` e
   `git diff --stat HEAD -- texto/`: o que houver ali é texto não
   aprovado, e não se apaga nem se reescreve sem o autor pedir.
3. As fontes em PDF ficam em `acervo/` do checkout principal, a
   citada como `acervo/<chave>-<palavras>.pdf`, que `ls
   acervo/<chave>-*` acha (ADR 0038). Mapas de estrutura,
   variantes e checagens ficam em `tmp/revisao/`, que o git ignora. O
   texto não passa mais por `tmp/rascunho-*.org`.
4. O latexdiff ao vivo rodando no host contra HEAD. Conferir e, se não estiver,
   iniciar (ele mesmo abre o Evince e, a cada compilação que dá PDF
   depois de uma compilação sem erro, desde a partida ou desde a última
   troca da BASE, o leva, se o PDF está aberto nele, à primeira linha
   acrescentada ao `.tex` do latexdiff que não começa por `%`, desde a
   última compilação sem erro, quando há uma: o gancho do latexmk pede o
   salto ao copiar o primeiro PDF de passada do LuaLaTeX, ou, se o gancho
   não o pede, o script o pede ao fim da compilação, e ele sai 1,5 s
   depois do pedido):

   ```bash
   distrobox-host-exec pgrep -af '[b]in/latexdiff-ao-vivo.sh'
   distrobox-host-exec bash -lc 'cd "<checkout>" && setsid bin/latexdiff-ao-vivo.sh . HEAD >texto/pdf/latexdiff-ao-vivo.out 2>&1 &'
   ```

   Contra HEAD, a BASE acompanha os commits: o commit da passada, que leva
   os `.tex` exportados, a passa ao HEAD novo e o PDF perde as marcas do
   que entrou, sem reiniciar (a saída diz "BASE agora é <sha>"); o commit
   do `.org` de um capítulo sem o `.tex` dele deixa a marca, e a saída
   avisa. Para mostrar a passada inteira depois do commit, pare-o e inicie
   de novo com o sha de antes dela (`bin/latexdiff-ao-vivo.sh . <sha>`),
   cuja BASE fica parada (o nome de um ramo acompanha a ponta dele, como
   HEAD acompanha os commits); dois ao mesmo tempo escreveriam no mesmo
   `texto/pdf/ao-vivo/`.
   Parar: `distrobox-host-exec pkill -f '[b]in/latexdiff-ao-vivo.sh'`, num
   comando sozinho. Os colchetes evitam que o padrão case com o próprio
   `pkill`, mas o container vê os processos do host e vice-versa: se a
   mesma linha de comando citar o script de outro jeito (um `cp
   bin/latexdiff-ao-vivo.sh ...`), o `pkill` mata o shell da própria sessão.
   Contra HEAD, com o texto, o código das listagens e o LaTeX da árvore
   iguais aos do HEAD, o PDF da compilação seguinte não tem marcas, salvo
   as do capítulo commitado sem o `.tex` reexportado, cujo `.tex` da BASE
   continua velho.

## Alternativas no chat

Tudo que se mostra ao autor sobre o texto vai em markdown no chat,
legível no celular: nunca widget, nem caminho de arquivo para abrir; o
Emacs do host, só a pedido. As correções da porta aberta vão todas
de uma vez no `git diff` (passo 6 da porta aberta). O formato abaixo vale para
as alternativas a escolher antes de editar: o passo 4 da passada de
corte, o passo 4 da porta aberta e os passos 5 e 6 da checagem
adversarial.

1. Legenda numa linha, no topo: ~~riscado~~ sai; **[+ texto]** entra;
   **[⇠ texto]** vem de outro lugar; *[o quê → destino]* na origem.
2. Uma decisão por mensagem: uma frase, uma repetição ou um movimento,
   nunca duas perguntas juntas. Na passada 2 da checagem adversarial
   (passo 6), as perguntas do mesmo parágrafo ou do mesmo elo podem ir
   juntas, cada uma com as opções dela neste formato.
3. Cada trecho em citação (`>`), com o lugar e a linha antes ("§ das três
   notações, l. 90"). A citação traz o parágrafo inteiro em volta da
   frase que muda, e não só a frase; quando a decisão envolve outro
   parágrafo, ele também.
4. Cada alternativa com um título que se entende sozinho ("Opção A: sai
   só 'sem biblioteca'"), o texto inteiro abaixo e uma frase do que ela
   implica. Com o texto na mesma mensagem, o autor responde pelo código.
5. Depois, as fontes, com trecho e página, as métricas de cada
   alternativa (`metricas_texto.py`) e a recomendação, dita como do
   agente quando não tem fonte.
6. Depois de aplicar, o texto como ficou, em citação, e o bloco `bash` do
   `bin/pagina-no-pdf.py` (passo 7 da porta aberta).
7. No fim, "Próxima ação:" com uma ação só.

Exemplo de 09/10/2026: a decisão de método sobre replicação e porte, na
introdução, saiu como lista resumida, sem a legenda e sem os parágrafos
inteiros.

### Sabatina pela `grilling`

A `grilling` (de `mattpocock/skills`, aberta pelo `/grill-with-docs` ou
chamada direto) pergunta a fronteira inteira numa rodada, cada pergunta
com a resposta recomendada. Sobre o texto, a rodada tira de cada
pergunta o parágrafo de que ela trata e pede ao autor várias decisões
sem o contexto de nenhuma: em 03/11/2026, os achados da introdução
saíram em cinco perguntas numa mensagem, e o autor preferiu uma por
vez. Da `grilling` ficam a árvore das decisões, a ordem pelos
pré-requisitos e o fim quando a fronteira esvazia; o formato é o desta
seção:

- A fronteira vira fila. Diga numa linha quantas decisões ela tem e em
  que ordem, e mande uma por mensagem, numerada ("Introdução, 2/5"), no
  formato acima, com a exceção do item 2. A resposta que muda a fila
  abre a mensagem seguinte com a fila nova, numa linha.
- A recomendação vai no lugar do item 5, depois das fontes, e não na
  pergunta. No Modo 4 da `escrita-academica`, nenhuma recomendação.
- O fato que a pergunta pede se busca antes de perguntar, pelo Codex
  ("A skill do assunto rege a forma da pergunta", no
  `~/.claude/CLAUDE.md`), e não por um subagente do Claude.
- Só o autor abre a `grill-with-docs` (`disable-model-invocation`). O
  agente que precisa da sabatina chama a `grilling` e a
  `domain-modeling`, que é tudo o que ela faz.

## Passada de corte, antes da passada da frase

Por que existe: ADR 0023. Revisar com fonte e página uma frase que depois
sai é trabalho perdido. Por isso o bloco é cortado antes, e só o que
sobra vai à passada por bloco. As técnicas e as fontes estão em
`references/processo-e-corte.md` da `escrita-academica`.

1. **Medida.** O corte serve para simplificar a leitura, sem meta de
   palavras (ADR 0023). Meça antes e depois com
   `metricas_texto.py --orcamento N`, que imprime palavras e fontes por
   trecho, com o § que o PDF imprime na margem, o mesmo que o autor
   cita (a lista colada ao §16 sai como "16, lista", e o trecho que o
   PDF não numera, como "rodapé" ou "sem §"); o N só ancora a tabela. Na introdução, rode também `--parte problema --parte objetivos --parte
   metodologia --parte justificativa` antes e depois: um ✓ que vira ⚠
   aponta um elo da cadeia que perdeu o marcador.
2. **Mapa invertido.** Quem conduz passa ao `revisor-de-texto` o bloco
   do autor e a contagem do passo 1. Peça uma linha por parágrafo com a
   função, as fontes e o número de palavras, seguida do resultado do teste
   de Garcia. As primeiras frases, lidas em sequência, contam o argumento?
   Quem conduz grava o mapa em `tmp/revisao/<data>-estrutura-<bloco>.md`,
   como o `tmp/revisao/2026-10-04-estrutura-introducao.md`.
3. **Teste do silêncio**, por parágrafo e por fonte. Com o bloco e o
   mapa, o revisor devolve a cadeia que o bloco sustenta, numa linha,
   e os rótulos propostos. Na introdução, a cadeia é problema → justificativa
   (porquê, relevância, originalidade) → pergunta → objetivos → método →
   limitações. Cada parágrafo recebe um rótulo:
   **manter**, **condensar**, **mover** (com destino) ou **cortar**, e uma
   frase sobre o que a cadeia perde sem ele. Se o autor pedir o teste
   em modo socrático, quem conduz pergunta pelos elos e o autor dá os
   rótulos.
   - Uma fonte fica se sustenta um elo da cadeia, e não se só mostra que
     a pesquisa foi feita.
   - Desconfie do parágrafo que o autor defenderia por gosto, e não pelo
     elo que sustenta: os queridinhos de King.
   - Duas fontes para a mesma afirmação: fica a mais forte. Ganha a
     publicada sobre a cinza, a com dado sobre a de opinião, a citada na
     lacuna sobre a de passagem. Na introdução, a cinza sai; nas outras
     seções, fica a que compara, ilustra ou enquadra (`texto/AGENTS.md`).
   - O dado citado que nenhum elo usa sai. A frase que ilustra fica
     quando torna concreto um elo, como o problema ou um mecanismo, e sai
     quando só enfeita (ADR 0023).
   - Antes de cortar uma fonte, `grep` a chave no capítulo: a mesma fonte
     pode apoiar outra afirmação.
   - Antes de mover ou cortar uma frase, procure no capítulo as frases que
     a retomam: um "desse grupo", um "das três", um número, um "por isso".
     Elas entram na linha do rótulo e na costura do passo 5.
4. **O que se pergunta antes** (ADR 0023): o movimento que tira ou
   enfraquece um elo da cadeia, como a única fonte de uma afirmação da
   justificativa, um objetivo, uma etapa do método ou uma limitação. No
   formato de "Alternativas no chat", com o elo afetado. Na dúvida se um
   movimento enfraquece um elo, pergunte.
5. **Aplicar de uma vez, com a costura.** Com a versão do autor no
   índice (passo 1 da porta aberta), aplique na árvore todos os
   movimentos que deixam os elos de pé, com as frases que costuram o que
   ficou, como uma transição nova ou a fusão de dois parágrafos. A
   costura é correção de sentido da porta aberta, com fonte conferida e
   as marcas de texto gerado por IA checadas (`references/marcas-de-ia.md`
   da `escrita-academica`). O "de uma vez" é da aplicação: o commit sai
   por movimento ("Fechar e commitar").

   Toda frase que entra ou sai de um parágrafo pede uma releitura antes
   de aplicar:
   - o parágrafo inteiro de onde ela sai ou onde entra; a frase ao redor
     que perdeu o antecedente, a conta ou a razão se reescreve na costura;
   - o parágrafo anterior e o seguinte, quando o movimento funde
     parágrafos, move um parágrafo inteiro ou mexe em mais de uma frase:
     a transição tem de seguir, e o tamanho dos parágrafos, razoável;
   - as frases do capítulo que retomam o que saiu, mesmo longe (passo 3).

   Exemplo de 06/10/2026: a escolha das DCs foi para `texto/cases.org`, e
   o parágrafo que ficou na introdução ("A avaliação usa as") trazia a
   condição de Kiss (2014, p. 15) sem resposta, uma conta de 6 + 2 + 3
   que não dava as 14 dimensões e um "como" que fazia da lista inteira
   um exemplo. Mais adiante, "A exclusão mais discutível é a do
   compromisso prematuro" tinha perdido o antecedente e pediu a costura
   "Das três que não entram".

   Na resposta:
   - o mapa dos rótulos, uma linha por parágrafo ou fonte: o rótulo, o
     que a cadeia perde e quantas palavras saem; por movimento, também o
     que foi relido (o parágrafo, os vizinhos, as frases que retomavam o
     que saiu) e o que a costura mudou, ou "sem costura";
   - as costuras, com o texto e o motivo;
   - o total de palavras antes e depois.

   O autor revisa no `git diff` e desfaz o movimento que recusar, com a costura
   dele.
6. **Conferir.** Meça de novo. Depois:
   - `auditar_bib.py`: a entrada que saiu do texto aparece como nunca
     citada; decida com o autor se sai do `refs.bib` ou se fica, com o
     `peso` que passa a ter (`texto/AGENTS.md`);
   - `bin/conferir-fontes.py --desde HEAD texto/<capítulo>.org`: a frase
     cortada deixa na matriz uma entrada sem citação, e o parágrafo
     cortado ou fundido, um link quebrado; ambos saem ou se corrigem na
     matriz no mesmo commit do corte. A frase movida de capítulo só troca
     o link das afirmações dela;
   - releia a cadeia inteira, do primeiro ao último parágrafo, antes do
     commit de toda passada. A releitura local do passo 5 não a substitui, nem o
     `--parte`, que só acha a palavra-marcador de cada elo. O mapa da
     cadeia vai para o `tmp/revisao/<data>-estrutura-<bloco>.md`, uma linha por
     parágrafo: o elo que ele sustenta, os eixos da pesquisa que ele
     carrega (os da pergunta e dos objetivos) e se segue do anterior.
     Depois, confira cada eixo: o objetivo que não tem etapa no método, a
     afirmação que perdeu a fonte ou o antecedente, o eixo que aparece no
     desenho e some da análise. O que a passada causou se corrige antes do
     commit; o que tira ou enfraquece um elo se pergunta antes (passo 4);
     o que já estava no texto vira pendência no mapa ou tarefa no `bd`.
     Exemplo de 06/10/2026: as duas primeiras passadas de corte da
     introdução foram commitadas sem essa releitura, e só depois
     apareceram a frase "é nela que a programação de interfaces se
     afasta dos outros programas" sem a fonte, que tinha ido para
     `prog.org`, e a notação imperativa fora do parágrafo do desenho.
7. **Quarentena.** O bloco commitado só volta a ser lido no PDF numa
   sessão seguinte, e não na mesma do corte. Primeiro se procura o que
   falta e o que sobra; só então a frase. No aprovo do `git diff` (passo 8 da
   porta aberta), o autor lê em voz alta os trechos de sentido.

## Porta fechada: o autor escreve

O autor escreve no Emacs, direto no `texto/*.org`. Não há métrica, fonte
conferida nem agente: é texto não aprovado, e o `git diff HEAD --
texto/` o mostra. Pode ficar dias sem commit.

Pelo chat, inclusive no celular, o autor pede edições, e o agente edita
direto o `.org`, sem `tmp/`. Na resposta vai o trecho do `git diff` em
palavras, que se lê no celular:

```bash
git diff --word-diff=plain HEAD -- texto/intro.org
```

Mostre só os hunks da edição, num bloco `diff`, com a linha do `.org`.
Nessa fase o agente faz o que o autor pediu e não "melhora" o resto do
texto não aprovado por conta própria. Se notar um problema fora do pedido, diga
numa linha e deixe para a porta aberta.

A exceção é a releitura do passo 5 da passada de corte. Quando a edição
pedida põe ou tira uma frase, o agente relê o parágrafo e, na edição
maior, os vizinhos e as frases do capítulo que retomavam o que saiu, e
reescreve junto as frases que perderam o antecedente, a conta ou a
razão. Na resposta, essas frases vêm separadas do pedido, cada uma com
o motivo numa linha. Como todo o resto da porta fechada, nada disso vai
para commit: o autor confere e edita no `.org`, e a fonte e o aprovo
ficam para a porta aberta.

Entre escrever sozinho e pedir a edição há o meio-termo: o agente
pergunta e o autor escreve, no Modo 4 da `escrita-academica`. Ele entra
quando o autor pede ("me pergunte", "socrático", "não reescreva por
mim"). Num pedido de ajuda vago, sem dizer o que mudar, o agente oferece
o modo numa linha. Pedido de edição concreto continua sendo edição. No
modo:

- uma pergunta por mensagem, de `references/perguntas-por-parte.md`,
  com a fonte e as palavras do autor a que se refere, com a linha;
- nenhuma frase proposta, nem alternativa de redação;
- o autor escreve no Emacs ou dita a frase no chat, e o agente a copia
  letra por letra no `.org` e mostra o `git diff` em palavras;
- o pedido de ajuda vira pergunta; se o autor pedir que o agente
  escreva, o modo acaba, e a frase passa pela porta aberta.

Na passada de corte, o teste do silêncio do passo 3 também se faz em
perguntas, e então o autor dá o rótulo.

## Porta aberta: a passada sobre o `git diff`

1. **Versão do autor no índice.** Com o autor de acordo, `git add texto/<capítulo>.org`,
   antes de qualquer correção do agente. Daí em diante, `git diff --cached`
   mostra a versão do autor, e `git diff` mostra só as correções do agente
   por cima. Sem esse passo, desfazer um hunk do agente pode levar junto
   palavras do autor. Para desfazer uma correção recusada: `k` no hunk
   não preparado do Magit, "Discard" no Cursor ou
   `git restore -p texto/<capítulo>.org`; `git restore` no arquivo volta
   à versão do autor.
2. **Fonte lida.** Passe ao `revisor-de-texto` os parágrafos do índice
   com as frases novas ou alteradas (`git diff --cached --word-diff`) e
   os caminhos dos PDFs. Peça as correções mecânicas e de sentido do
   passo 6, cada uma com a frase, a linha e o motivo. Para as decisões do
   passo 4, peça as alternativas com o parágrafo inteiro. Para cada
   afirmação que depende de fonte, o revisor devolve o trecho lido e a
   página. Quem conduz reconfere a fonte antes de apresentar as opções
   ao autor ou aplicar a correção:
   - `pdftotext -layout acervo/<chave>-<palavras>.pdf - | less` ou
     `pdfgrep -n "termo" acervo/<chave>-<palavras>.pdf`;
   - na conversa, o trecho e a página da publicação, não a do PDF quando
     diferem (`abnt.md` da skill);
   - sem PDF, diga ao autor e deixe `p. N` no texto;
   - a cópia lida tem a linha dela em `acervo/procedencia.tsv` (ADR
     0039): a que o agente baixa entra lá no mesmo passo, com o link de
     onde veio e a data; a que o autor baixa, quem escreve a linha
     renomeia antes dela; e a que não tem linha, ou tem o link vazio, só
     se cita depois de perguntar ao autor de onde ela veio.

   Justificativa que é do agente não se apresenta como da fonte.
3. **Matriz de fontes.** O trecho conferido entra em
   `texto/fontes/<chave>.org`, um arquivo por chave do `refs.bib` (ADR
   0035); no Emacs, o org-ref o abre pela citação e, quando a chave ainda
   não tem arquivo, começa um com a chave no título, à espera da
   referência curta. No arquivo:
   - `#+title: <chave>: <Autor> (<ano>), <título>` e `#+startup: overview`;
   - um título por afirmação, com o link de busca para o começo do
     parágrafo e a página da publicação, sem o §N:
     `* [[file:../<capítulo>.org::<começo>][<capítulo>: <começo>]], p. N`,
     e um rótulo entre parênteses quando a mesma fonte sustenta duas
     afirmações do mesmo parágrafo. O parágrafo que abre com outro link
     entre colchetes, como uma sigla, leva os colchetes escapados na
     busca, como o Org os aceita, e a descrição sem eles:
     `* [[file:../comparacao.org::As \[\[glspl:dc\]\] de][comparacao: As DCs de]], p. N`;
     a citação que abre o parágrafo fica fora da busca;
   - embaixo, uma linha `- Rótulo:` por campo: `Frase` (a frase do texto,
     ou o trecho dela que faz a afirmação), `Trecho` (curto, na língua
     original, com a página da publicação), `Lido em` (o PDF em
     `acervo/` e a página do PDF, quando difere; de onde a cópia veio
     fica na tabela de procedência), `Observação`, se
     houver, e `Conferido` (a data).

   A frase que sai do texto sai da matriz; a que muda de capítulo ou de
   parágrafo só troca o link. Para ler a passada parágrafo por parágrafo,
   `bin/conferir-fontes.py --paragrafos --desde HEAD texto/<capítulo>.org`
   junta, na ordem do texto, as afirmações de cada parágrafo alterado.
4. **O que se pergunta antes de aplicar**, no formato de "Alternativas
   no chat":
   - decisão de método, rótulo, recorte ou critério, que é do autor;
   - correção que derruba uma premissa ou uma conclusão do texto;
   - movimento de corte que tira ou enfraquece um elo da cadeia (ADR
     0023, passo 4 da passada de corte).

   Frase sem fonte ganha o marcador (`p. N`, "precisa de fonte") e o aviso,
   e não some. Decisão cara de reverter vira ADR (skill `adr`).
5. **Métricas** nos parágrafos tocados:
   `python3 .agents/skills/escrita-academica/scripts/metricas_texto.py texto/<capítulo>.org`,
   e leitura com `principios-escrita.md`, `portugues-academico.md`,
   `processo-e-corte.md` e `portugues-idiomatico.md`, este com a checagem
   de decalque: o decalque claro é correção mecânica do passo 6, a área
   cinzenta se pergunta antes, com as duas versões (passo 4), e o termo
   adotado fica. Confira as siglas contra a primeira definição no
   capítulo e as preferências do autor (`texto/AGENTS.md`). Em cada
   interface ou exigência de coordenação que o trecho descreve, confira se
   o trecho diz o que ela dá ao usuário final ("para o usuário ...", o
   **ENTÃO** do cenário; `interfaces-graficas/AGENTS.md`, "Interface ou
   implementação nova"); o que faltar entra como correção de sentido.
6. **Correções por cima, todas de uma vez.** O agente aplica no `.org`
   todas as correções da passada, sem commit, com a entrada de cada fonte
   conferida já na matriz. O autor revisa no `git diff`, e não no chat (ADR
   0023). A resposta separa as duas classes:
   - **mecânicas**, que não mudam o que a frase afirma: página, ano,
     grafia de nome, chave, DOI ou link, sigla sem link, concordância,
     crase, pontuação, preferência já registrada em `texto/AGENTS.md`. Uma linha
     cada: `arquivo:linha`, o que mudou e por quê;
   - **de sentido**, que mudam o que a frase afirma ou como afirma: verbo
     de força, ressalva, fonte trocada, frase reescrita, ordem. Para cada
     uma, `arquivo:linha`, o motivo com o princípio e a fonte (Modo 1 da
     `escrita-academica`), a fonte conferida se a frase cita uma, e o link
     do passo 7.

   Correção que acrescenta, tira ou move uma frase pede a releitura do
   passo 5 da passada de corte antes de aplicar: o parágrafo inteiro, os
   vizinhos na edição maior e as frases do capítulo que retomavam o que
   saiu. A frase ao redor que a releitura reescreve é correção de
   sentido, e a linha dela diz o que foi relido.

   Na dúvida entre as classes, a correção é de sentido. Uma decisão por
   mensagem só quando o autor escreve ou edita frases uma a uma, parágrafo
   por parágrafo, ou pede assim (Modo 3 da `escrita-academica`). Nota
   para o orientador segue a forma e o leitor de `texto/AGENTS.md`; o
   comando de cada função, o realce, a lista de assuntos e o que conferir
   no PDF estão em `references/anotacoes.md`. Cada nota criada ou alterada
   passa pela lente do texto da `revisao-de-usabilidade` e pela de escrita da
   `escrita-academica`, com o núcleo em negrito (mesma referência, "O
   texto da nota"). Confira no `pdftotext` do latexdiff ao vivo que ela saiu
   inteira, com as aspas no lugar. Antes de responder, cheque nas correções de
   sentido e nas notas `\todo` as marcas de texto gerado por IA
   (`references/marcas-de-ia.md` da `escrita-academica`); a lista vale
   para o que o agente escreve, e não para a versão do autor.
7. **Links para o trecho.** Espere o "PDF atualizado" do latexdiff ao vivo
   (`texto/pdf/latexdiff-ao-vivo.out`), que sai ao fim da compilação, uns
   31 s depois da edição quando o `.aux` pede a segunda passada do
   LuaLaTeX; o PDF da primeira chega ao Evince uns 16 s depois da
   edição (`readme.org`, medido em 19/11/2026). A linha com "falhou" ou "não
   compilo" no lugar do "PDF atualizado" deixa o PDF anterior, salvo
   quando ela ou a de cima diz "não devolvi o PDF de antes", que pode
   deixar o da passada; a de
   "compilação falhou" aponta o log. A de "não tirei" deixa o PDF novo,
   que a compilação seguinte, antes de compilar, troca pelo de antes.
   Para cada correção de sentido, rode
   `bin/pagina-no-pdf.py "poucas palavras do texto novo"` e ponha na
   resposta a página que ele dá (`# p. 9`) e um bloco `bash` com a linha
   que ele imprime:

   ```bash
   <checkout>/bin/evince-na-linha.sh <checkout>/texto/pdf/ao-vivo/latexdiff-ao-vivo.pdf 433
   ```

   O script leva o Evince à linha do `latexdiff-ao-vivo.tex` pelo SyncTeX e
   destaca o trecho; abre o PDF se a janela estiver fechada. Mais de uma
   linha impressa quer dizer que o trecho se repete: use mais palavras.
   Sem `.synctex.gz`, ele imprime o `evince -p` da página, pelo número
   impresso.
8. **Aprovo no `git diff`.** O autor lê de uma vez o `git diff` inteiro,
   no Magit ou no Cursor, ou o PDF do latexdiff ao vivo, que compara com o
   HEAD e por isso mostra a versão do autor e as correções juntas, e lê em
   voz alta os trechos de sentido. Desfaz o hunk que recusar (passo 1), e
   o agente tira da matriz a entrada da correção desfeita. Pedido de outra
   versão volta ao passo 6; correção dele que vale para o texto todo entra
   nas preferências de `texto/AGENTS.md`. Cada grupo espera o seu aprovo e
   sai no seu commit ("Fechar e commitar").

## Fechar e commitar

Todo commit de texto leva uma decisão do autor ou um grupo de
alterações do mesmo parágrafo ou elo, com a mensagem curta e a própria
linha `Fontes conferidas:`, na porta aberta, na passada de corte, na
checagem adversarial e na porta fechada (decisão do autor de
03/11/2026). A carona (termo do glossário, aspas, `urldate`, peso, ano
de entrada, página de outra afirmação) vai num commit próprio. Cada
grupo passa pelos passos abaixo e sai logo depois do aprovo dele, antes
de o grupo seguinte entrar no `.org`. O commit são dois ou mais quando
a mensagem precisa de uma lista com itens de elos diferentes, de "Na
mesma passada" ou de um assunto com dois objetos. As tarefas criadas ou
anotadas vão num commit próprio, ao fim, com só elas no
`.beads/issues.jsonl` (passo 5 da checagem). Quem pede texto a outra
sessão diz essa unidade, e não "um commit por subseção" nem "o que está
na árvore".

Na passada de corte, os movimentos se aplicam de uma vez (passo 5), e a
cadeia inteira se relê antes do primeiro commit (passo 6), feita e
mostrada ao autor, com o que ela achou corrigido ou decidido. Depois
sai um commit por movimento, com a costura dele. Cada commit se monta
do HEAD com os hunks do movimento, por índice temporário, com o `.tex`
exportado daquele ponto, pelo `bin/dividir-texto.py`, que não toca a
árvore do autor. O `listar` dá um id por trecho de `texto/` (o
parágrafo, a entrada de `texto/fontes/` ou do `refs.bib`), que em geral
vale até o último grupo, e o `montar` recusa o id que sumiu; cada grupo
sai num comando só, logo depois do aprovo dele:

```bash
bin/dividir-texto.py listar
idx=$(bin/dividir-texto.py montar <id>,<id>) &&
    GIT_INDEX_FILE=$idx git commit -F tmp/scripts/<mensagem>.txt &&
    bin/dividir-texto.py sincronizar
```

O `montar` faz a exportação do passo 3 a partir do `.org` do grupo; a
compilação do passo 4 é a da árvore inteira, e os passos 1, 2 e 5 valem
para cada grupo. O commit por índice temporário não nomeia os arquivos
(`-- <arquivos>`, passo 5), que levaria os da árvore inteiros: o índice
já tem só o grupo. A conferência de logo antes do commit
(`docs/processo/ramo-revisao-e-commits.md`, "Commits") é o stderr do `montar`, que diz os ids aplicados em cada
arquivo: o conteúdo sai do HEAD e dos trechos, e não da árvore, e o que
mudou nela depois não entra. O `sincronizar` confere que o commit partiu
do HEAD do `montar`, leva ao índice do checkout o que o commit gravou e
avisa do arquivo cujo índice guarda a versão do autor. Quando ele sai
com 1 porque o commit não partiu da base, outro commit entrou no meio
(de outra sessão ou do autor), que o commit do grupo, montado da base,
pode desfazer, ou o `sincronizar` rodou depois de um commit seguinte; a
árvore e o índice do checkout continuam como estavam. Pare sem `git
reset`, que descartaria a versão do autor no índice, e sem outro commit:
mostre ao autor os commits desde a base, `git log --oneline
<base>..HEAD`, com a base da mensagem de erro, e, quando o do grupo é o
último, o que entrou entre a base e o pai dele, `git diff --stat <base>
HEAD^`, que o commit do grupo desfaz; decida o conserto com ele.
A compilação da
árvore inteira não vê o commit de cada grupo: a entrada nova do
`refs.bib` e a de `texto/fontes/` vão no grupo da primeira frase que
as cita, para nenhum commit citar uma chave que ainda não existe. As
tarefas não vão nos commits dos grupos: seguem no commit próprio do
fim, com o comando da seção "Tarefas" do `AGENTS.md`.

1. `refs.bib`, se ganhou entrada: o `peso` na primeira linha, proposto ao
   autor (`texto/AGENTS.md`); `%`, `#` e `&` escapados fora de
   `url` e `doi`, inclusive em `annotation`; confira com
   `python3 .agents/skills/escrita-academica/scripts/auditar_bib.py texto/refs.bib texto/`.
2. Matriz de fontes: `bin/conferir-fontes.py --desde HEAD` sai com zero.
   Ele aponta a citação de um parágrafo alterado sem afirmação com o link
   para ele no arquivo da chave, a afirmação cujo parágrafo não cita mais
   a chave e o link de busca que não casa com o começo de um parágrafo.
   Sem `--desde`, a citação sem entrada se aponta nos parágrafos que já
   têm afirmação; com `--todas`, também nos de antes da matriz.
3. Exportar pelo Emacs, body only, cada capítulo que a passada mudou,
   nunca por conversor próprio (`readme.org`, "Exportar pelo terminal"; o
   script passa sozinho pelo `distrobox-host-exec`):

   ```bash
   bin/exportar-org.sh texto/<capítulo>.org [texto/<outro>.org ...]
   ```

4. Compilar no host e conferir zero erros e zero citações indefinidas (o
   log é latin-1; `readme.org`, "Gerar PDF com LatexMk"):

   ```bash
   distrobox-host-exec bash -lc 'cd "<checkout>" && latexmk -cd -r texto/latex/latexmkrc -pvc- -view=none -interaction=nonstopmode texto/latex/tcc.tex'
   ```

5. A mensagem vai ao autor junto do `git diff`, no mesmo pedido de aprovo: o
   "pode commitar" aprova as duas. Antes, a mensagem proposta, escrita com a
   skill `mensagem-de-commit`, passa pela conferência de cada fato
   (`docs/processo/ramo-revisao-e-commits.md`, seção "Commits"): a fonte citada por autor e ano contra o `author` e
   o `date` do `refs.bib` e contra o `texto/fontes/<chave>.org`, nunca
   contra o corpo da tarefa ou o pedido da sessão, e o assunto relido
   sozinho, como no `git log --oneline`.
   Depois, pelo subagente read-only sem o contexto da sessão, que a
   mesma seção pede para todo commit direto no ramo principal.
   O commit, depois do aprovo, leva
   `texto/*.org`, `texto/latex/*.tex` dos capítulos, `texto/fontes/*.org`,
   `texto/refs.bib` e, se
   a passada muda tarefa, o `.beads/issues.jsonl` com só as
   tarefas da passada: ele é o banco inteiro, e leva as tarefas que outras
   sessões mudaram e não commitaram, então o commit é o comando único da
   seção "Tarefas" do AGENTS.md: `bd export`, `bin/juntar-tarefas.py --so
   <ids>` e o `git commit`, ligados por `&&`. Nomeie os arquivos no
   próprio commit (`git commit -- <arquivos>`), para não levar o que
   outra sessão deixou no índice. A mensagem termina com uma linha
   `Fontes conferidas:` com chave e página de cada fonte lida na passada,
   chave que o hook confere no `refs.bib`. Antes de commitar, confira
   que a ponta do ramo principal anotada no começo da passada (`git rev-parse
   main`) continua na história (`AGENTS.md`, "Commits"). Mensagem
   que mudou depois do aprovo volta ao autor. Nada de push.
6. Pendências que sobraram viram tarefa no `bd`; achado de implementação,
   nota em `docs/achados-das-implementacoes.md`.

## Checagem adversarial, antes de cada marco

Por que existe: a porta aberta confere a fonte só das frases do `git diff`
(ADR 0023). Afirmação antiga sem fonte, número errado, contradição entre
seções e salto causal passam enquanto ninguém mexer na frase. Antes do
marco que o autor nomeia (ADR 0024; `docs/processo/versoes.md`), cada
capítulo que mudou desde o marco anterior é lido inteiro por um crítico
hostil de fatos e de lógica. O
método, os vereditos, a escada de fontes, o pedido aos subagentes e o
formato do relatório estão em `cartuchos-de-fatos/capitulo-academico.md`
da skill `escrita-academica`, o cartucho do capítulo, que a
`checagem-de-fatos` carrega; leia-o antes.

1. **Texto aprovado.** A checagem lê o HEAD. O texto não aprovado
   em `git diff HEAD -- texto/` passa antes pela porta aberta e pelo commit.
   Roda no checkout principal, porque as correções são no texto. Anote o
   commit lido.
2. **Extração e mapa**, pelo agente principal, em
   `tmp/revisao/<data>-checagem-<capítulo>/passada-1.md`. Onde a verdade deve
   estar: a chave e a página citadas, o PDF em `acervo/`, a
   afirmação em `texto/fontes/<chave>.org` (`bin/conferir-fontes.py
   --paragrafos texto/<capítulo>.org` junta as afirmações na ordem do
   capítulo); para o próprio trabalho (interfaces, tecnologias,
   implementações), `interfaces-graficas/` e `GLOSSARY.md`. A cadeia do
   mapa é a da passada de corte, passo 3. As contradições se procuram
   também nos outros capítulos e contra os termos do `GLOSSARY.md`.
3. **Passada 1.** Distribua os lotes em paralelo. Cada lote vai ao
   `revisor-de-texto` e ao segundo leitor independente do cartucho. Ao
   conduzir, o Codex abre uma chamada do perfil pela CLI e dá o mesmo
   lote a um subagente nativo. Cada leitor recebe as afirmações do lote,
   o pedido do cartucho e os caminhos absolutos dos PDFs em `acervo/`
   do checkout principal. No JSON do cartucho, devolve por afirmação o
   veredito, o trecho da fonte com a página e a correção mínima que
   couber. Se faltar acesso ao PDF, indica qual faltou. Depois do JSON
   lista o que leu. Enquanto os leitores trabalham, quem conduz faz a
   auditoria lógica. Depois reconfere os achados no PDF, leva ao autor a
   divergência que a fonte não decide e grava o relatório no arquivo do
   passo 2. O resumo vai para a conversa.
4. **Perguntas socráticas antes das correções.** Salto causal, premissa
   não dita e elo sem apoio não viram frase do agente: cada um vira uma
   pergunta do Modo 4 da `escrita-academica`, uma por mensagem, com o
   princípio, a fonte dele e as palavras do texto com a linha, sem frase
   proposta (seção 7 da referência). O autor escreve o elo no Emacs ou
   dita a frase, que o agente copia letra por letra. O que ele escreve
   vai para o índice (passo 1 da porta aberta) antes das correções.
5. **Correções como na porta aberta, em grupos.** As correções andam em
   grupos: as do mesmo parágrafo, do mesmo elo da cadeia ou do grupo de
   perguntas em que o autor as decidiu (passo 6). Com a versão do autor
   no índice, o `git diff` mostra só as correções do agente. Aplique de
   uma vez as de um grupo, nas duas classes do passo 6 da porta aberta,
   com os links do passo 7.
   - Correção que só o subagente leu é conferida pelo agente no PDF, com
     trecho e página, e entra na matriz antes de ir para o texto.
   - Frase sem fonte ganha o marcador e o aviso e não some.
   - Afirmação que sustenta uma conclusão e caiu, correção que derruba
     uma premissa e correção que tira um elo se perguntam antes, no
     formato de "Alternativas no chat", sem frase nova (passo 4 da porta
     aberta).

   O autor revisa no `git diff` e desfaz o que recusar. A passada não sai num
   commit só, cuja mensagem listaria todas as correções: sai em vários
   commits semânticos, um por grupo, cada um pelos passos de "Fechar e
   commitar".
   - O commit do grupo leva o `.org`, o `.tex` exportado daquele ponto,
     as entradas da matriz em `texto/fontes/` e o que mais o grupo tocar
     (`GLOSSARY.md`, `texto/refs.bib`, `acervo/procedencia.tsv`).
   - Como o `git commit -- <arquivos>` leva o arquivo inteiro da árvore,
     o grupo seguinte só entra no `.org` depois do commit do anterior; o
     texto que o autor escreveu no passo 4 vai no commit do grupo do
     parágrafo dele.
   - Cada mensagem é curta: as correções aprovadas daquele grupo e a
     própria linha `Fontes conferidas:`, com as fontes lidas para ele.
   - As tarefas criadas ou anotadas na passada vão num commit próprio,
     ao fim, com só elas no `.beads/issues.jsonl` (`AGENTS.md`, seção
     "Tarefas").
6. **Passada 2**, só depois dos commits da primeira, de preferência numa
   sessão nova, que lê o texto e a referência e não o relatório da
   primeira. Quem conduz refaz a extração no HEAD corrigido e envia os
   novos lotes a leitores novos, pelo passo 3, sem o relatório anterior.
   Registra os vereditos e a auditoria em
   `tmp/revisao/<data>-checagem-<capítulo>/passada-2.md`. As
   mensagens dos commits da passada 1 servem só para conferir que cada
   correção aprovada está no HEAD. Antes de as correções entrarem no
   `.org`, além das socráticas do passo 4, vêm as perguntas de informação
   e de decisão, uma por uma ou em grupos relacionados (o mesmo parágrafo
   ou o mesmo elo), e não numa mensagem só com todas numeradas. Cada opção
   vai com o texto inteiro e a troca marcada num bloco `diff`, no formato
   de "Alternativas no chat", e os mesmos grupos viram os commits do passo
   5:
   - de informação, para a afirmação sem fonte: de onde ela veio, antes
     do marcador;
   - de decisão, com as alternativas e sempre "manter como está", para o
     enganoso, a contradição e o achado que desfaz ou refaz uma correção
     aprovada na passada 1, que nunca entra direto no `.org`.

   O resto, mecânico ou fato novo, segue o passo 5.
7. **Marco.** Sai depois dos commits da segunda passada. O que ficou com
   marcador ou sem PDF vira tarefa no `bd`, no épico que a tabela do
   `AGENTS.md` der.
