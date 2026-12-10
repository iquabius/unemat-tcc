# Instruções para agentes: o texto do TCC (`texto/`)

Regras de quem escreve ou revisa `texto/*.org` e `texto/refs.bib`, e de
quem mexe nas siglas (`texto/latex/siglas.tex`), nos termos do glossário
(`texto/latex/glossario.tex`) e nas notas e figuras
(`texto/latex/tcc.tex`); o método está na skill `revisao-de-texto`. O
`AGENTS.md` da raiz, seção "Texto", tem as regras que valem também fora
da pasta: o texto não aprovado, o `acervo/` e as quatro de escrita sobre
código, que aqui só ganham os exemplos.

- **Porta fechada.** O autor escreve no Emacs, ou pede edições pelo chat,
  e o agente edita direto o `.org` e mostra o `git diff` em palavras.
  Nada passa por `tmp/`. No meio-termo, o Modo 4 da `escrita-academica`,
  o agente só pergunta, uma pergunta por vez, e o autor escreve: no
  Emacs, ou ditando a frase, que o agente copia letra por letra.
- **Porta aberta.** Nenhuma frase nova ou alterada entra num commit sem a
  passada sobre o `git diff HEAD -- texto/`:
  - a versão do autor vai para o índice antes de qualquer correção, e
    o agente aplica todas as correções da passada por cima, no `git diff`:
    as mecânicas (página, ano, grafia, link, sigla, norma culta) numa
    linha cada, as de sentido com o motivo e a fonte;
  - o autor revisa no `git diff` (Magit, Cursor) ou no PDF do latexdiff
    ao vivo e desfaz o hunk que recusar; uma decisão por mensagem só quando
    ele escreve ou edita frases uma a uma; antes de aplicar, pergunta-se a
    decisão de método, a correção que derruba uma conclusão e o corte que
    tira um elo;
  - cada afirmação apoiada numa fonte é conferida no PDF, com o trecho e a
    página, e entra em `texto/fontes/<chave>.org` (ADR 0035), que
    `bin/conferir-fontes.py --desde HEAD` confere contra as citações;
  - `metricas_texto.py` e a leitura com as referências da
    `escrita-academica`;
  - o `bin/pagina-no-pdf.py`, rodado para cada alteração, imprime o
    comando que leva o Evince ao trecho dela no PDF do latexdiff ao vivo;
  - cada commit leva uma decisão do autor ou um grupo do mesmo elo e
    sai logo depois do aprovo dele (skill `revisao-de-texto`, "Fechar e
    commitar").

Para simplificar a leitura, o bloco vai antes à passada de corte da
mesma skill (ADR 0023), sem meta de palavras: `metricas_texto.py
--orcamento` só mede antes e depois. Cada parágrafo, frase e fonte recebe
um rótulo: manter, condensar, mover ou cortar. A frase que ilustra fica
quando torna concreto um elo, e sai quando só enfeita. O agente aplica de uma vez os
movimentos que deixam de pé a cadeia do bloco (na introdução, problema,
justificativa, pergunta, objetivos, método e limitações), com a costura,
e o autor os revisa no `git diff`; o "de uma vez" é da aplicação e da
releitura, e cada movimento sai num commit próprio. O movimento que
tira ou enfraquece um elo se pergunta antes.

- Decisão de método, rótulo, recorte ou critério é do autor: perguntar,
  com as alternativas, antes de escrever.
- O `.tex` sai só da exportação body only do Emacs, no host
  (`bin/exportar-org.sh`, `readme.org`); compilar e conferir zero citações
  indefinidas.
- Os quatro capítulos ficam em 80 colunas, com cada frase começando numa
  linha própria, pelo `bin/preencher-org.sh`, e não por quebra à mão: o
  hook `PostToolUse` o roda depois do Edit ou do Write do Claude e depois
  de cada `apply_patch` do Codex que altere capítulos do checkout. O
  pre-commit, ligado pela configuração local (`readme.org`, "Preencher os
  capítulos"), recusa o capítulo por preencher, com os comandos que
  resolvem, o do preenchimento e o da exportação. Sem Emacs, os dois
  avisam e deixam passar. O formatador só muda quebra de linha e espaço em
  branco, sem mudar palavra, e é a exceção à regra de não reescrever o
  texto não aprovado.
- Travessão com espaço inquebrável antes: `~---`, no `.org` e no LaTeX
  escrito à mão (`glossario.tex`, `siglas.tex`, `tcc.tex`,
  `@@latex:...@@` e `#+begin_export latex`). No `.org`, o `~` só vira
  espaço inquebrável antes de `---`, por um ajuste da exportação no init
  do Emacs; antes de qualquer outra coisa sai como til no PDF. Ali, e
  antes do travessão que outro `~` da linha faria o Org ler como código
  (`~a b~---`), o espaço inquebrável se escreve `\nbsp{}`
  (`Código\nbsp{}\ref{...}`, `\nbsp{}---`).
  O `\nbsp{}` é entidade do Org, que a exportação troca por `~`, e não
  comando LaTeX: no LaTeX escrito à mão, ele para a compilação
  (`Undefined control sequence`), e o espaço inquebrável é o `~`
  (`p.~116`).
- O arquivo de um capítulo ou de uma seção se nomeia por uma palavra
  que remete ao título e fica fácil de lembrar (`modelos.org`,
  `comparacao.org`, `conclusao.org`, `intro.org`), e nunca pelo título
  inteiro em dash-case, que vale para as notas de `docs/` (decisão do
  autor de 01/11/2026). O agente mostra a lista dos nomes antes de
  renomear.
- No `refs.bib`, escapar `%`, `#` e `&` fora de `url` e `doi`, inclusive em
  `annotation`: sem escape, quebram o `.bbl`.
- Cada entrada do `refs.bib` abre com `peso`, o quanto a fonte pesa no
  argumento: `central` (sustenta a pergunta, os objetivos ou o método),
  `apoio` (sustenta uma afirmação de passagem) ou `periferico` (contexto,
  ou leitura que não entrou no texto). A fonte citada no texto é ao menos
  `apoio`, e a não citada é `periferico`, salvo a central ainda por citar.
  O peso é decisão do autor, e mudá-lo é trocar a palavra, sem mudar a
  entrada de lugar. O biber descarta o campo, que não chega ao `.bbl`; no
  `C-c ]` do Emacs, digitar `central` filtra as centrais.
- A fonte da introdução (`texto/intro.org`, onde se justifica o
  problema, se define o método e se apresenta o delineamento da análise)
  é revisada por pares, tese, dissertação, ou livro ou capítulo de livro
  de editora acadêmica ou de instituto de pesquisa (decisões do autor de
  02/11/2026 e de 06/11/2026). Nas outras seções, a literatura cinzenta
  (blog, palestra, documentação, artigo de prática, como os da seção
  "Practice" da CACM) pode comparar, ilustrar ou enquadrar uma ideia, mas
  não sustenta sozinha uma afirmação de que a análise dependa: essa pede
  ao lado uma fonte revisada. Os critérios de inclusão de
  `docs/bibliografia/protocolo-da-revisao.md` filtram as buscas da
  revisão sistemática, e não a escolha da fonte de cada frase; o
  "reativo" (na raiz) pede fonte revisada em qualquer seção, e a
  aplicação interativa não se chama reativa, para a palavra não se
  confundir com a PR nem com o sentido das linguagens síncronas, em que
  reativo é o programa que segue o ritmo do ambiente (Berry 1989) e,
  para os autores da Lustre, a interface entre a pessoa e a máquina só
  o é com tempo de resposta muito curto (Halbwachs et al. 1991, p.
  1305; regra na raiz).
- Duas ou mais fontes na mesma citação, com a página de cada uma:
  `[[cites:&disch2025 p. 93;&oney2012 p. 229]]`. O link exporta `\cites`
  e imprime um parêntese só, com as fontes separadas por ponto e vírgula,
  na ordem alfabética do sobrenome do primeiro autor (NBR 10520:2023,
  pelo manual da biblioteca da UFSCar); dois links `[[cite:a][p. N]]`
  seguidos imprimem dois parênteses.
- Figura em TikZ: num `#+begin_figure` com um `#+begin_export latex`
  dentro, com `#+CAPTION`, `#+NAME` e `#+ATTR_LATEX: :options [htbp]`
  no bloco de fora; o `#+begin_src latex` viraria listagem minted pelo
  `.dir-locals.el`, e o `#+CAPTION` sobre o `#+begin_export` é
  ignorado. A legenda sai em cima, como a das imagens, porque o
  `special-block` está em `org-latex-caption-above` no
  `.dir-locals.el`; as bibliotecas TikZ das figuras ficam no
  `texto/latex/tcc.tex`, e a classe carrega só o `matrix` e o `arrows`. A
  linha da fonte, dentro do `#+begin_export latex` e depois do
  `tikzpicture`, é o `\fonte{...}` da `texto/latex/unemat-comp.cls`
  (`\fonte{elaborado pelo autor.}`, ou `\fonte{adaptado de ...}` na
  figura adaptada), que lhe dá o mesmo espaço da tabela e do código; o
  `\small Fonte:` escrito à mão fica mais perto da figura. O
  latexdiff não marca dentro do `tikzpicture` (`PICTUREENV` do
  `bin/latexdiff-tcc.sh`, pesquisa de 24/10/2026), e no PDF do latexdiff o
  `bin/figura-no-latexdiff.py` mostra a figura alterada duas vezes, a velha
  na moldura vermelha e a nova na verde, as duas tracejadas, com as
  palavras dos nós que saíram e entraram pintadas (as duas figuras,
  escolha de 29/10/2026; a moldura, de 16/11/2026). As cores
  e os estilos que mais de uma figura usa também ficam no
  `texto/latex/tcc.tex`, e o que uma figura só usa pode ficar nela; a figura
  segue as regras de layout de `references/figuras.md` da skill
  `revisao-de-texto`, conferidas num protótipo em `tmp/prototipos/`
  antes de ir ao `.org`; a figura adaptada de uma fonte segue o layout,
  as cores e os textos da original, sem a grade nem a paleta do
  trabalho (seção "A figura adaptada de uma fonte" da nota).
- Listagem de código: num arquivo de `texto/codigo/`, puxado por
  `#+INCLUDE` com `:trecho`, com a linha "Fonte:" no `:fonte` do
  `#+ATTR_LATEX`, e a linha se cita pelo coderef
  (`readme.org`, seção "Listagens de código"). O `[[(rótulo)]]` imprime
  "linha N do Código M" inteiro, e a frase não põe "linha" antes dele:
  "depois que a [[(linha-altera)]] altera", e não "depois que a linha
  [[(linha-altera)]]"; com descrição, `[[(rótulo)][linha]]` imprime só
  "linha N", para a frase que acabou de citar o Código. O rótulo em
  comentário pede no `#+INCLUDE` o `-r -l "// (ref:%s)"`, na sintaxe de
  comentário da linguagem: sem o `-l` que case o comentário, a
  exportação para com "está fora do -l do include", e sem o `-r`, com
  "precisa do -r" (`readme.org`, "Citar uma linha da listagem"). A cópia
  de uma fonte fica como no artigo; a adaptação e o código do autor
  passam pelo Prettier, e a adaptação diz "adaptado de" na fonte; todo
  exemplo roda antes de ir ao `.org`, com o registro no cabeçalho do
  arquivo, salvo as cópias de `texto/codigo/nucleo/`, geradas do
  código das implementações, com a exceção que o
  `references/listagens.md` dá. As regras e o porquê estão em `references/listagens.md` da skill `revisao-de-texto`.
- Siglas pelo glossaries (ADR 0027): no `.org`, `[[gls:pr]]`,
  `[[glspl:dc]]` no plural e `[[Gls:pf]]` no começo de frase, nunca a
  definição escrita à mão; cada sigla tem entrada em
  `texto/latex/siglas.tex`. O pacote define na primeira ocorrência de
  cada seção primária, na forma "/nome em português/ (sigla)", sem o
  nome em inglês, quando o texto usa o nome em português (DC; decisão
  do autor de 12/11/2026), senão "sigla (/nome em inglês/)" (API).
  Sigla corrente da área (HTTP, HTML, XML) entra na lista sem definição;
  sigla dentro de nome próprio (State of JS, IEEE Xplore) fica sem link.
  Sem link em nota `\todo`, título e legenda, onde a definição cairia
  fora do texto. Na revisão, conferir no PDF onde a definição caiu: a
  primeira sigla da seção pode estar numa frase que não foi escrita para
  definir.
- Termos do glossário (ADR 0047): no corpo dos capítulos, cada ocorrência
  de um termo de `texto/latex/glossario.tex` se escreve `[[gls:notacao]]`,
  `[[glspl:notacao]]` no plural e `[[Gls:notacao]]` no começo de frase,
  porque só o link dá a prévia no PDF e as páginas da entrada. Sem link em
  título, legenda, nota, realce e citação direta, nem na forma que a
  entrada não imprime (o termo noutro sentido, a forma derivada). No PDF
  do latexdiff, que sai no LuaLaTeX, a descrição que mudou sai inteira
  duas vezes, a velha no fundo vermelho claro, depois do título, e a nova
  no verde claro, numa linha própria e recuada da largura do título,
  com as palavras que o `difflib` não casa entre os dois lados no tom
  forte, salvo a descrição com um comando que a marca não sabe dividir,
  que sai inteira no tom forte dos dois lados
  (`bin/glossario-no-latexdiff.py`; no pdflatex, a velha em
  vermelho e a nova em azul, só na cor); a mudança
  só no `name`, no `text`, no `plural` ou no `sort` sai sem marca.
- A citação de uma definição de `texto/latex/glossario.tex` entra em
  `texto/fontes/<chave>.org`, como a de um parágrafo, com o link
  `file:../latex/glossario.tex::newglossaryentry{notacao}`.
- Notas para o orientador (todonotes) ficam no `.org`, senão somem na
  próxima exportação, num comando do `texto/latex/tcc.tex` por função:
  `\notamudou` (azul), o que mudou desde o projeto de 2017;
  `\notapergunta` (laranja), a decisão pedida; `\notaproxima`, a nota de
  uma reunião seguinte, que fica no `.org` e não sai no PDF; nunca o
  `\todo` cru, que sai no laranja padrão do todonotes, fora do
  esquema. Nota de uma
  ou duas frases vai na margem, `@@latex:\notapergunta{...}@@` junto da
  frase ou do parágrafo a que se refere; só a mais longa vai no corpo,
  com `[inline]` (`#+LATEX: ...` em linha própria também sobrevive). A
  página "Assuntos" abre o PDF, antes da capa: diz o que são as notas,
  mostra uma de cada cor e lista os assuntos, e a legenda das cores fica
  só nela, e não no texto. A primeira nota de cada assunto entra na
  lista com `[list,prepend,caption={\textbf{N. Assunto}}]`: o
  número e o título do assunto nas mensagens ao orientador. A pergunta
  sobre uma frase pode realçá-la, `@@latex:\realce{@@trecho@@latex:}@@`,
  só em trecho sem citação nem sigla, que o `\hl` do soul não aceita. O
  núcleo da nota, o que muda ou a decisão pedida, vai em negrito, e cada
  nota criada ou alterada passa pela leitura de copy e de escrita da
  skill. O PDF não diz data nem "orientação". O leitor é o orientador: prosa curta
  que diz o que mudou ou o que se pergunta, sem id de tarefa, caminho,
  commit nem nome de skill; fonte por autor e ano, sem chave de citação,
  para não entrar nas referências; aspas em `\enquote{...}`, porque o `"`
  cru é atalho do babel e cola na palavra seguinte. A versão entregue
  desliga as notas, a página "Assuntos" e o realce com
  `\usepackage[disable]{todonotes}` no `texto/latex/tcc.tex`. O mapa das formas
  de anotar está na skill `revisao-de-texto`
  (`references/anotacoes.md`).
- Nota de rodapé só para o que, no texto, quebraria a leitura, como uma
  lista de versões (NBR 10520:2023, pelos guias da UFV e da UNESP; Garcia
  2010, Preparação dos originais, 1.2.9). Termo corrente da área não ganha
  definição em nota; o termo de uma citação traduzida fica no original
  dentro dela; a citação que sustenta a frase vai na própria frase.
- Preferências do autor: "uma pessoa só", não "uma só pessoa"; nenhum autor
  citado duas vezes na mesma frase (`[[textcite:chave][p. N]]` imprime
  "Autor (ano, p. N)"); quem sugeriu uma decisão, como o orientador, fica
  no ADR e fora do texto; "seguem a mesma especificação"; "sem
  bibliotecas de formulário", não "bibliotecas auxiliares", por ser mais
  específico; na frase revisada, a citação narrativa com página
  ("Para Autor (ano, p. N), ...") é candidata a ir para o fim
  (`[[cite:chave][p. N]]`), para a frase abrir pelo tópico, salvo quando a
  atribuição marca a opinião da fonte: propor ao autor, com as duas
  versões. A metodologia fica no presente por escolha do autor, contra
  o pretérito que a `escrita-academica` recomenda, até a reunião com o
  orientador (tcc-ygda, item 4).
- "o quê" e "o como" (a regra está na raiz): Hudak (1989, p. 361)
  distingue as duas pelo estado: a linguagem imperativa tem um estado
  implícito que os comandos alteram, e por isso costuma fixar a ordem em
  que eles se executam; a declarativa não tem estado implícito, e o
  programa se escreve com expressões. Para ele, dizer "o quê" em vez de
  "o como" é questão de grau. A soma `var3 = var1 + var2` de Bainomugisha
  et al. (2013, p. 52:3) mostra a diferença: no imperativo, `var3` guarda
  a soma dos valores de quando a linha correu, até o programador escrever
  de novo a atribuição; na PR, `var3` se recalcula sempre que `var1` ou
  `var2` se alteram.
- A tecnologia como sujeito (a regra está na raiz): "o React reexecuta o
  componente", "o Solid atualiza só os trechos", "o Compose chama de novo
  as funções da tela". O que se escreve no código: "no Lit, a orquestração
  se escreve como no Web Component", "o tratador chama…", e nunca "o Lit
  escreve" nem "o Lit escreve igual a". A montagem da tela é parte da
  notação (`GLOSSARY.md`): "no React e no Solid, a tela se monta em JSX",
  e não "o React monta a tela em JSX". A diferença entre modelos de
  programação só conta no sinal escrito (ADR 0021), e o verbo de execução
  com a tecnologia de sujeito atribuiria a ela o que o programador
  escreve (ADR 0032, passiva sintética).
- O programador escreve (a regra está na raiz): ele é sujeito só do que
  se escreve no código: "o programador escreve a atribuição", "escreve a
  atualização". O "à mão" e o "manual": "o programador precisa escrever a
  atualização de tudo o que depende dele", e não "ele precisa atualizar à
  mão tudo o que depende dele" nem "o programa atualiza manualmente". As
  fontes juntam os dois e não servem de modelo para a frase: "unless the
  programmer explicitly assigns a new value to the variable var3"
  (Bainomugisha et al. 2013, p. 52:3) vira "a não ser que o programador
  escreva de novo a atribuição", e "the programmer is required to manually
  update all the others that depend on it" (p. 52:2) vira "o programador
  precisa escrever a atualização de tudo o que depende dele". Sperber e
  Schlegel (2025, p. 32) dizem do jeito certo: "implement the update logic
  manually". É o sentido da propagação manual (ADR 0021): manual é a
  escrita da atualização, e não a execução dela.
