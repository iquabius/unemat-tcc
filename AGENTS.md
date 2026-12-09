# Instruções para agentes: TCC (`unemat-tcc`)

Trabalho de conclusão em Ciência da Computação (UNEMAT), em português: o
texto em `texto/*.org` (exportado para `texto/latex/`), a bibliografia
em `texto/refs.bib`, o código das implementações em `interfaces-graficas/`
(instruções próprias em `interfaces-graficas/AGENTS.md`). Os termos do
projeto estão em `GLOSSARY.md`; use-os. Quem recomenda um nome por estar
no glossário ou num ADR diz junto de onde ele veio (decisão do autor,
fonte ou título de uma tarefa), rastreado no git (`git log -S`) e no
`bd`: em 19/10/2026, "conversor de câmbio" estava no ADR 0002 e no
glossário, mas nascera do título que um agente deu a uma tarefa, e o
autor escolheu outro nome.

Ao começar o trabalho pela raiz, leia as instruções da pasta em que
vai trabalhar: `texto/AGENTS.md`, `docs/AGENTS.md` ou
`interfaces-graficas/AGENTS.md`.

## Onde cada coisa vive

| O quê | Onde | Regra |
|---|---|---|
| Decisão cara de reverter, com alternativa real | `docs/adr/NNNN-slug.md` | skill `adr`: o título é o nome do arquivo, o corpo vai do problema ao custo, e o ADR que sai ganha uma linha em `docs/processo/historico-dos-adrs.md` |
| Termo do projeto | `GLOSSARY.md` | skill `domain-modeling`: definição de uma ou duas frases e o que evitar |
| Tarefa aberta | Beads (`bd`), exportado em `.beads/issues.jsonl` | seção abaixo |
| Fonte, nota de referência ou achado que o texto ainda vai absorver | `docs/` e as subpastas dele, com entrada em `docs/README.md` | `docs/AGENTS.md` |
| Plano, guia de leitura e revisão do agente na avaliação pelas DCs | `docs/avaliacao/<interface>/` | skill do projeto `avaliacao-pelas-dcs`: um plano, um guia e uma revisão por interface, na leitura só das implementações dela; o guia sai antes da leitura do autor e sem conclusão, a revisão depois do ditado; cada um num commit no ramo principal; a origem das posições vai numa linha do commit do texto |
| Convenção de código, pastas ou ambiente | `interfaces-graficas/AGENTS.md` | |
| Mudança em código (`interfaces-graficas/`, `bin/`, scripts), ferramentas ou `AGENTS.md` | numa worktree, em ramo próprio, que chega ao ramo principal revisado | seção "Código: ramo, revisão, merge" abaixo |
| Skill do projeto: `escrita-academica`, `revisao-de-texto`, `avaliacao-pelas-dcs`, `forma-idiomatica` | `.agents/skills/<nome>/`, com link em `.claude/skills/<nome>` para o Claude Code | a mudança segue a seção "Código: ramo, revisão, merge"; a skill pessoal de mesmo nome vence a do projeto, e por isso nenhuma destas se liga num perfil dos dotfiles (o pacote privado da `escrita-academica` saiu em 05/11/2026) |
| Feedback de escrita e revisão bibliográfica | não vai para o repositório | skill do projeto `escrita-academica`; o que sobra vira tarefa no `bd` ou nota em `docs/` |
| Frase nova ou alterada em `texto/*.org` | direto no `.org` do checkout principal; o commit espera a revisão | `texto/AGENTS.md` e skill do projeto `revisao-de-texto` (ADR 0023) |
| Cópia de uma fonte, lida ou só baixada: PDF, página salva, e o texto extraído dela | `acervo/` do checkout principal, fora do git do TCC (ADR 0038); o que não é PDF nem o `procedencia.tsv`, também no repositório privado do acervo (ADR 0052) | toda cópia entra com o nome `<chave>-<palavras>[.<variante>].<ext>`, com a chave do `refs.bib` ou, na falta dela, autor e ano, e de uma a três palavras, em geral do título, sem acento; a obra com chave sobe à raiz no commit do primeiro arquivo da matriz que a cita, e a variante de uma obra que já está na raiz vai logo para lá; a não lida fica em `candidatas/AAAA-MM-DD-<assunto>/`, e a sem chave, lida, vai à pasta do tipo; de onde cada cópia veio, em `acervo/procedencia.tsv` (ADR 0039; a regra está na seção "Texto"), e o texto extraído aqui segue a linha da cópia; mover uma cópia troca o caminho, na matriz e na tabela, no mesmo commit |
| Cópia do código autoral, o que o autor escreveu à mão no CodeSandbox | `interfaces-graficas/autorais/<sandbox>/`, no git (ADR 0025) | uma pasta por *sandbox*, com o nome dele; os links ficam na lista de `docs/processo/implementacoes-no-codesandbox.md`, e o `README.org` de lá diz de onde e quando veio cada cópia; nada vai para o `acervo/procedencia.tsv`, que é das fontes |
| Material local de trabalho: mapas e checagens do texto, pesquisas, protótipos, dev logs, e os scripts que o agente escreve para rodar e as mensagens longas de commit e de PR | `tmp/`, numa destas pastas, nunca solto na raiz: no `tmp/` do checkout principal, `revisao/` (mapas invertidos, variantes e checagens do texto), `pesquisas/`, `prototipos/`, `devlogs/`, `orientacao/` e `copias/` (build e cópias de segurança); no `tmp/` do checkout principal ou da worktree em que a sessão trabalha, `scripts/` (instruções globais dos agentes, seção "Comandos curtos, arquivos para ler") | em `scripts/`, o conteúdo é efêmero: o nome diz o que o arquivo faz, sem data, e o arquivo sai (`rm`) depois do uso; no primeiro nível das outras pastas, nome `AAAA-MM-DD-<assunto>`, com a data do começo do trabalho e sem repetir o nome da pasta (`devlogs/2026-10-14-corte-intro.md`); dentro de uma entrada, os arquivos se nomeiam como o trabalho pedir; `bin/tmp-por-data.py` lista por dia, entre as pastas menos `scripts/`, e sai com 1 no arquivo solto na raiz, na pasta fora da lista e no nome sem data (decisões de 16/10/2026, as pastas, de 17/10/2026, a data no começo do nome, e de 26/10/2026, a `scripts/`) |
| Licença de um arquivo | no cabeçalho SPDX dele ou no `REUSE.toml` da raiz, com o texto em `LICENSES/` (ADR 0053) | o código do autor em MIT, o texto em CC BY 4.0, o terceiro pela licença de origem ou, sem ela, como citação, como marca ou como obra sem licença conhecida; o script ou a configuração nova do autor (`.py`, `.sh`, `.el`, `.sty`, `latexmkrc`) nasce com as duas linhas (`SPDX-FileCopyrightText: <ano> Josias Duarte Busiquia` e `SPDX-License-Identifier: MIT`); `interfaces-graficas/` e `texto/codigo/` ficam sem cabeçalho, pelo glob do `REUSE.toml`; o material de terceiro que entra ganha a anotação dele no `REUSE.toml` no mesmo commit |
| Trecho de fonte que sustenta uma frase do texto | `texto/fontes/<chave>.org` | um arquivo por chave do `refs.bib` (ADR 0035); um título por afirmação, com o link para o parágrafo e a página, e embaixo a frase, o trecho e a data da conferência; o trecho que o texto ainda não cita fica na nota de fontes do assunto |

No chat, o ADR se cita pelo número e pelo nome, num link para o arquivo,
que abre com um clique:
[ADR 0023: o texto não aprovado fica na árvore de trabalho até a revisão](docs/adr/0023-texto-nao-aprovado-fica-na-arvore-de-trabalho-ate-a-revisao.md),
e nunca só "ADR 0023", que não diz do que trata nem se distingue do
vizinho. O nome é o slug do arquivo em palavras, com os acentos, e o
caminho é relativo ao diretório de trabalho da sessão. Nos arquivos do
repositório (este, notas, tarefas, ADRs), a citação continua curta.

Ao tratar do delineamento, das rodadas da avaliação ou do tamanho do
texto, o agente mostra o bloco "Resumo" de
`docs/processo/estimativa-de-paginas.md`, e o "Resumo, detalhes" quando
a mensagem do autor fala do delineamento, do entorno do núcleo ou das
rodadas da avaliação, ou pede os detalhes. As duas regras deste trecho
chegam a cada mensagem do autor pelo hook `bin/lembrete-do-chat.py`, e a
forma do Resumo está na nota. O Resumo e a lista dos ADRs só vêm quando
a mensagem fala do assunto. Sem o autor o ter mencionado, o agente que
traz o delineamento, as rodadas ou o tamanho do texto lê antes o Resumo
na nota, com os detalhes quando traz o delineamento, o entorno ou as
rodadas da avaliação, e o que traz um ADR lista antes os arquivos de
`docs/adr/` e copia o nome.

Na escolha das interfaces, dos pares e das tecnologias, o código já
implementado não é critério: o autor implementa o que for preciso, e
qualquer interface sai se outro conjunto representar melhor as
exigências de coordenação (decisão de 16/10/2026). As alternativas se
comparam pela cobertura e pelo contraste das exigências
(`docs/exigencias-de-coordenacao.md`); o custo de implementar entra no
ADR como custo, e não como critério.

## Tarefas: Beads (`bd`)

As tarefas vivem no [Beads](https://github.com/gastownhall/beads) (`bd`
1.3.0, em `~/.local/bin`), num banco Dolt embutido em
`.beads/embeddeddolt/`, fora do git (ADR 0015). Detalhes técnicos em
`docs/processo/tarefas-no-beads.md`.

- Criar: `bd create "Título" -p 2 --body-file -`, com o corpo pela entrada
  padrão. Id `tcc-` mais um hash que o `bd` gera; tipo `task` (padrão),
  `bug` ou `epic`.
- Toda tarefa nova entra num épico (`bd list -t epic`). As fases andam em
  sequência: a fase N depende da N−1, e o bloqueio passa às filhas, então
  `bd ready` só mostra a fase em andamento. Os épicos fora das fases
  cuidam do que as fases consomem. Escolha pelo artefato que a tarefa
  muda:

  | A tarefa muda | Épico |
  |---|---|
  | `texto/intro.org`, `docs/metodo-da-avaliacao.md`, `docs/estado-eventos-e-complexidade.md`, `docs/bibliografia/escrita-da-introducao.md` | Fase 1: introdução (`tcc-e2e`) |
  | a pauta de uma orientação | a fase em andamento, a primeira ainda aberta |
  | `texto/comparacao.org`, a análise por DC | Fase 2: análise das implementações (`tcc-d40`) |
  | `texto/modelos.org`, `docs/bibliografia/programacao-funcional-e-reativa.md`, `docs/trabalhos-relacionados-e-lacuna.md` | Fase 3: capítulo de programação (`tcc-2o8`) |
  | `texto/conclusao.org`, o título, o texto do resumo | Fase 4: fechamento (`tcc-y8x`) |
  | `interfaces-graficas/`: código, especificação, testes de conformidade, capturas | Código das interfaces (`tcc-3jg`) |
  | `texto/refs.bib`, `acervo/`, `docs/bibliografia/protocolo-da-revisao.md` | Bibliografia (`tcc-bkm`) |
  | `texto/latex/`, pré-textuais, margens, legendas | Formatação do documento (`tcc-juu`) |
  | `bin/`, skills, Beads, PDFs, `AGENTS.md`, `readme.org` | Ferramentas e processo (`tcc-qko`) |

  A descrição de cada épico diz o que entra e o que não entra; leia-a
  quando a tabela não decidir. Tarefa que muda dois artefatos vai para o
  épico do que ela entrega: ler uma fonte para citar em `modelos.org` é da
  Fase 3, e não da Bibliografia. Se ainda houver dúvida entre dois épicos,
  pergunte ao autor na hora, com as opções e o que cada uma implica
  (ferramenta de pergunta ao usuário quando houver), antes de criar: não
  escolha em silêncio nem crie épico novo sem ele pedir.
- Crie sem `--parent` e pendure com `bd update <id> --parent <épico>`: com
  `--parent` na criação, o `bd` dá um id hierárquico (`tcc-e2e.1`), que
  engana se a tarefa mudar de épico.
- Prazo: a tarefa nova recebe o prazo do épico (`--due AAAA-MM-DD`), que é o da fase;
  o épico fora das fases tem o prazo da fase que consome o trabalho dele.
  Prazo menor só quando a tarefa vence antes, como as da semana da
  orientação. Investigação sem fase que precise dela fica `deferred`.
- Orientações: quinzenais, a data muda quando a reunião é remarcada. O
  rótulo `orientacao` marca sempre as tarefas da **próxima** reunião (no
  painel, filtre por ele). Sempre há uma pauta aberta, a da próxima
  reunião: "Pauta da orientação de DD/MM/AAAA", com prazo na data e o
  rótulo. Pontos novos entram nas notas dela, com a decisão pedida, a
  proposta e a fonte; o que fazer quando a reunião é remarcada e depois
  dela está em `docs/processo/tarefas-no-beads.md`, seção "A pauta de
  cada orientação".
- Prioridade: `1` alta, `2` normal, `3` baixa. `0` e `4` não se usam.
- Status: `open`, `in_progress`, `closed`, e `deferred` para o que fica
  para depois (o Backlog do Scotty). Tarefa que espera outra não muda de
  status: `bd dep add <id> --blocked-by <outro>`.
- O corpo diz o que decide a tarefa: `arquivo:linha`, o ADR ou o commit de
  origem, o critério de pronto. Datas absolutas; nada de "hoje" ou "atual".
  Mudar: `bd update <id> --body-file -`.
- No título, no corpo e nas notas da tarefa, e no que se diz ao autor, o
  ramo se chama "ramo principal", porque o nome envelhece no texto; o
  comando usa o nome real, `main` desde 05/11/2026. Algumas tarefas
  abertas antes disso ainda dizem `master`: leia como o ramo principal.
- Corpo e notas se leem no painel e na extensão do editor, que mostram as
  quebras de linha: parágrafos curtos separados por linha em branco, lista
  com `-` para itens paralelos (trabalhos, critérios, passos, achados),
  nunca um bloco corrido emendado por ponto e vírgula. Nas notas, cada
  entrada abre com `## DD/MM/AAAA: assunto`. Escreva o texto num arquivo e
  passe-o: `--body-file arquivo`; nas notas, `--append-notes "$(cat
  arquivo)"`, com o arquivo começando por uma linha em branco, porque
  `--notes` substitui todas as notas.
- Concluída ou cancelada: `bd close <id> --reason "..."`, dizendo o que a
  resolveu ou por que foi cancelada.
- O `bd` regrava o `.beads/issues.jsonl` do checkout principal depois de
  cada escrita, inclusive as feitas no Scotty (`export.auto` e
  `export.interval: 1ms` em `.beads/config.yaml`). Todo commit que cria,
  muda ou fecha uma tarefa leva esse arquivo, e o commit que resolve uma
  tarefa a fecha, salvo nos trabalhos conduzidos pelo Codex, em que o
  fechamento fica com o autor. A tarefa que a sessão cria, muda ou fecha a pedido do
  autor vai ao commit no mesmo turno (seção "Commits"). O arquivo é só
  um retrato, para ler no git: nunca se edita à mão nem se importa de
  volta.
- O retrato leva o banco inteiro, inclusive as tarefas que outras sessões
  mudaram e ainda não commitaram; o commit leva só as dele. Numa worktree
  e no checkout principal, o commit que leva tarefas é um comando só:

  ```sh
  bd export -o .beads/issues.jsonl &&
      bin/juntar-tarefas.py --so <id>[,<id>...] HEAD:.beads/issues.jsonl \
          .beads/issues.jsonl -o .beads/issues.jsonl &&
      git commit -- <arquivos> .beads/issues.jsonl
  ```

  O export vem primeiro também no checkout principal: o arquivo dali
  pode ter sido regravado por outra sessão com o HEAD mais as tarefas
  dela, e uma escrita do `bd` ou do Scotty entre os passos o regravaria
  com o banco inteiro. Tarefa do `--so` que não mudou para o comando
  (saída 3). O script diz no stderr cada tarefa que aplicou; confira que
  são só as do commit, e depois do commit, com `git show HEAD --
  .beads/issues.jsonl`. As outras continuam no banco, e o próximo `bd` as
  regrava no checkout principal.
- No que se diz ao autor (próximos passos, listas, opções), a tarefa se
  nomeia pelo título, e o id só entre parênteses: "Reordenar a
  introdução inteira como justificativa e escrever o porquê, a
  relevância e a originalidade (tcc-pij)", e não "tcc-pij"
  (pedido do autor de 02/10/2026). Nos commits e no corpo das tarefas, o
  id continua.
- Listar: `bd ready` (abertas e sem bloqueio); `bd list -p 1` (altas);
  `bd list --all -n 0` (todas, com as fechadas); `bd show <id>`.
- Ao começar uma sessão de trabalho no texto ou no código, leia
  `bd ready` (a fase em andamento e o que está fora das fases) antes
  de propor o que fazer.
- Worktrees usam o banco do checkout principal; nunca rode `bd init` numa
  worktree. Sessões paralelas esperam a trava do Dolt, sem erro.
- Não rode `bd dolt push`, `bd sync` nem `bd init` sem o autor pedir: o
  push grava `refs/dolt/data` no GitHub e força o ramo
  `__dolt_remote_info__`.
- Painel: `bin/tarefas` abre o Bead Me Up, Scotty v0.3.0 no
  quadro deste repositório, com o envio de uso ao PostHog desligado. O
  Scotty fica instalado e compilado fora do repositório, em
  `~/.local/share/bead-me-up-scotty` (ou em `$SCOTTY_HOME`), e não entra no
  `package-lock.json` das implementações.

## Texto

As regras de escrever e revisar o texto estão em `texto/AGENTS.md`, que
o Claude Code carrega ao ler um arquivo da pasta, e o método, na skill
`revisao-de-texto`. Leia esse arquivo antes de editar `texto/`, as
siglas e o glossário (`texto/latex/siglas.tex` e `glossario.tex`)
inclusive, ou as notas e as figuras do `texto/latex/tcc.tex`. Aqui
ficam as regras que valem também fora da pasta:

- Para achar problemas, conferir fontes e propor alternativas, o Codex chama
  pela CLI do Claude o perfil `revisor-de-texto` em Opus com esforço alto.
  Quando o Claude conduz a revisão em outro modelo ou esforço, delega essas
  passadas ao mesmo perfil. Quem conduz reconfere as páginas, apresenta as
  opções ao autor, aplica as decisões e commita o texto aprovado.
- O texto não aprovado fica na árvore de trabalho do `texto/*.org` no
  checkout principal, e o HEAD é o texto aprovado (ADR 0023). A sessão
  que edita o texto roda no checkout principal, o mesmo do Emacs, uma
  por vez; código, ferramentas e instruções de agente seguem numa
  worktree, em ramo próprio (seção "Código: ramo, revisão, merge"). O
  que houver no `git diff HEAD -- texto/` é texto não aprovado e não se
  apaga nem se reescreve sem o autor pedir, salvo pelo
  `bin/preencher-org.sh` (`texto/AGENTS.md`, os quatro capítulos em 80
  colunas).
- As fontes em PDF ficam em `acervo/` do checkout principal, e de onde
  veio cada uma, em `acervo/procedencia.tsv` (ADR 0039): o agente que
  baixa uma cópia escreve a linha, com o link e a data, no mesmo passo,
  e a commita no mesmo turno (seção "Commits").
  A que o autor baixa pode chegar com o nome que vier: quem escreve a
  linha a renomeia antes dela, no mesmo passo, e pergunta o link que
  faltar. A que não tem linha, ou tem o link vazio, como a que o autor
  pôs na pasta, só se cita depois de perguntar ao autor de onde ela veio.
  O hook `bin/conferir-commit.py` recusa a linha nova sem a cópia no
  disco, com o nome fora da forma ou em pasta de `candidatas/` sem data e
  assunto, e o `bin/conferir-acervo.py` lista o que falta em
  `acervo/candidatas/`.
- A página ou o post que entra no acervo vai, no mesmo passo, ao Save
  Page Now do Internet Archive, e o link arquivado entra na
  `observacao` da linha, depois de "Wayback: "; a página que o arquivo
  recusa diz ali o porquê, e o vídeo fica só com a transcrição (ADR
  0052). Tudo do acervo menos os
  PDFs e o `procedencia.tsv` é também o repositório privado
  `iquabius/unemat-tcc-acervo`, com o git em `acervo/.git`: o agente
  que acrescenta ou move ali uma cópia faz o commit dela nesse
  repositório no mesmo turno da linha da procedência, e o push é do
  autor.
- Com o PDF da fonte no disco, o agente lê nele o trecho, com a página,
  antes de propor qualquer opção para fechar um elo ou uma decisão; o
  relatório de um subagente ou do Codex acha o trecho, e não basta. Só
  fica como "não lido" o que não está no disco, com o aviso ao autor
  (pedido do autor de 05/11/2026).
- "o quê" e "o como" vão sempre entre aspas, no texto e nos docs:
  `"o quê" contra "o como"`, nunca `o quê contra o como`. O declarativo
  diz "o quê", o resultado e as relações entre as partes; o imperativo
  diz "o como", os passos em ordem.
- "diff" é só o comando `git diff`, o formato (a extensão `.diff`, o
  bloco ` ```diff `) e o nome do `latexdiff` e do PDF dele (decisão de
  07/11/2026), no chat e em todo arquivo: o objeto é "a saída do `git
  diff`", e as formas de comparar são a "comparação com o mesmo
  comportamento" e a "comparação com a mesma mudança"
  (`docs/duas-comparacoes.md`). Fora disso, a palavra se troca onde
  estiver.
- No PDF do `latexdiff` (`bin/latexdiff-tcc.sh` e os filtros dele), a
  figura, o código e a tabela novos tomam a mesma altura que no PDF sem
  ele: a legenda e a "Fonte:" ficam nos mesmos lugares, e a moldura e o
  rótulo flutuam por cima, sem ocupar altura; a folga flutua com eles,
  salvo a do código, que fica no lugar do fundo e da borda do `minted`
  (pedido do autor de 16/11/2026; a borda, escolha dele de 18/11/2026).
  O `MesmaAlturaComESemOLatexdiff` de `bin/test_latexdiff_tcc.py`
  confere a distância da legenda à "Fonte:" nos três, com a legenda e a
  fonte já na versão de antes; a mudança de aparência que ocupar altura
  entre elas o quebra. A exceção é o par que junta duas listagens nas
  colunas de um Código só (`bin/par-no-latexdiff.py`): a legenda
  apagada da segunda listagem volta abaixo da legenda nova e pode
  descer a "Fonte:", e, no contrário, o título apagado da coluna volta
  acima do código (decisão do autor de 19/11/2026); o `ParLadoALado`
  do mesmo arquivo confere esse lugar, e não a altura. A outra exceção é
  o par cuja coluna (b) é uma listagem que o filtro pinta, comparada,
  nova ou apagada: o vão entre as colunas, que no PDF sem o `latexdiff`
  cabe só os números da (b), alarga para caber os dois números e o
  sinal e as colunas iguais estreitam (com o `:largura`, só a (b)),
  salvo no par em que os algarismos da exportação chegam ao dobro dos
  da marca da (b) mais dois, que o `readme.org` descreve, em que o vão
  não passa do estreito; e a linha longa pode
  quebrar em outro ponto (decisão do autor de
  21/11/2026); o `MesmaAlturaNoParLadoALado` confere o deslocamento da
  coluna (b) e a quebra nos pontos do `\setminted`, e não a altura da
  listagem.
- "reativo" só para termos sustentados por fontes revisadas por pares e
  dissertações, como a PR, e nunca no nome de um modelo de programação
  nem de um modo da orquestração ou da propagação (ADR 0021). O
  programa que responde às ações do usuário é a aplicação interativa,
  e não a reativa: nas linguagens síncronas, reativo é o programa que
  mantém a interação no ritmo do ambiente (Berry 1989), e, para os
  autores da Lustre, a interface entre a pessoa e a máquina só é
  reativa quando o tempo de resposta exigido é muito curto (Halbwachs
  et al. 1991, p. 1305); a palavra se confundiria com a PR e com esse
  sentido estrito.
- A tecnologia é sujeito só do que ela faz em tempo de execução; o que
  se escreve no código vai para a passiva sintética ou para um sujeito
  que seja o código (ADR 0032).
- O programador escreve, e o programa executa. Verbo de execução
  (atribuir, atualizar, recalcular, chamar) tem de sujeito o programa, o
  ambiente de execução ou a tecnologia; "à mão" e "manual" qualificam a
  escrita, e nunca a execução (ADR 0021).

## Notas em `docs/`

O ponto de entrada, as pastas e os tipos de nota estão em
`docs/AGENTS.md`: leia-o antes de criar uma nota.
Todo texto de nota, tarefa ou ADR: conclusão primeiro, datas absolutas, uma
palavra por conceito (`GLOSSARY.md`), sem alusão à conversa que o gerou e
sem decalque do inglês (`portugues-idiomatico.md` da `escrita-academica`,
seção "Decalque").

A data se escreve no formato brasileiro, "27/11/2026", nas notas de
`docs/`, nos ADRs, no `GLOSSARY.md`, nos `AGENTS.md` e nas skills do
projeto, e também no cabeçalho das notas novas das tarefas (os já
gravados ficam em ISO) e no título da pauta (decisão do autor de
27/11/2026). Fica em ISO o que se lê ou se ordena por máquina: os nomes
`AAAA-MM-DD-<assunto>` de `tmp/` e de `acervo/candidatas/`, o `--due`
do `bd`, a coluna `data` do `acervo/procedencia.tsv`, o `urldate` do
`refs.bib`, os carimbos do git e do `bd`, os `tabelas.md` que o
`analisar.py` de `docs/plataformas/scripts-da-medida/` gera e a data
que faz parte de um caminho, de um comando ou de um exemplo de código.
A exceção é o `**Resumo (DD/MM/AAAA):**` de
`docs/processo/estimativa-de-paginas.md`, que o
`bin/lembrete-do-chat.py` lê no formato brasileiro. O resto do corpo e
das notas das tarefas, as mensagens de commit e as linhas "Conferido:"
da matriz `texto/fontes/` continuam em ISO, que o autor não mudou ali.
Nos registros das buscas de `docs/bibliografia/buscas/` (`.txt`), a
data muda só nas linhas `#` do cabeçalho, escritas pelo agente; a saída
das bases, embaixo, fica como veio.

## ADRs

A skill `adr` rege o título, a ordem do corpo e o ciclo de vida do
ADR (ADR 0044). O título vai sem crase nem itálico porque vai para o
link do chat e para a nota de rodapé da release.

## Versões

Cada marco ganha uma tag anotada `v0.N` (ADR 0024), que sai quando o
autor nomeia um marco, e não quando uma fase fecha; a mensagem, os
comandos e os PDFs estão em `docs/processo/versoes.md`. Push de tag e
release só a pedido do autor, e publicar é do autor. Até a banca aceitar
o trabalho, a capa diz "U Boneque" no lugar do ano, sempre assim, no
gênero neutro.

## Código: ramo, revisão, merge

Antes de criar uma worktree, ao começar a trabalhar numa (também na que
o app já abriu) e antes de revisar, condensar ou mesclar um ramo, leia
os passos de
[Código: ramo, revisão, merge](docs/processo/ramo-revisao-e-commits.md#código-ramo-revisão-merge).
Código, ferramentas e instruções chegam ao ramo principal por um ramo:
o de código passa pela revisão do ramo inteiro, e todo ramo, pela
checagem de fatos das mensagens. Quando o Codex conduz, ele entrega ao
autor a ponta marcada depois do veredito favorável e dos testes, e o
autor decide a mesclagem, o push e o fechamento da tarefa. O push é do
autor: o agente não faz push.

O cartucho do laço de operação (skill `laco-de-operacao`) está em
[docs/processo/laco-de-operacao.md](docs/processo/laco-de-operacao.md):
os comandos de teste, o formato dos cenários e o TDD, com o teste num
commit antes do código.

## Commits

Antes de preparar um commit, leia as [regras de commits](docs/processo/ramo-revisao-e-commits.md#commits)
e a skill `mensagem-de-commit`. Cada commit leva uma mudança lógica e
só as próprias tarefas. No ramo principal, a mensagem passa pela
conferência independente antes do commit. O texto espera o aprovo do
autor conforme `texto/AGENTS.md`. Toda sessão que trabalha no ramo
principal anota a ponta ao começar (`git rev-parse main`) e, antes de
cada commit, confere que ela continua na história.

Quem escreve commita. A sessão que muda um arquivo versionado ou uma
tarefa do `bd` faz o commit dessa mudança assim que a unidade fica
pronta, e o commit de uma decisão já tomada não espera o autor aprovar
a mensagem (decisão de 08/11/2026): a mensagem passa pela conferência
das regras de commits, e o erro se conserta depois do commit, pela
regra de lá.
O registro sai no turno em que nasce: a linha de
`acervo/procedencia.tsv`, no turno em que a cópia entra no acervo, e a
tarefa que o autor pediu, no turno em que ela é criada, mudada ou
fechada, cada uma num commit que leva só ela: a linha, por índice
temporário, e a tarefa, pelo comando da seção "Tarefas". O fechamento
segue a atribuição no início das regras de commits. A nota e o ADR saem logo
depois da decisão que os fecha. Ficam na árvore só o texto de
`texto/*.org`, que espera a revisão (ADR 0023),
e a nota cujo conteúdo o autor ainda não aprovou. Nenhum pedido proíbe o
commit do registro, e "commito ao fim da passada" não substitui o
commit. Em 07/11/2026, 55 linhas da procedência estavam fora do HEAD,
de sessões que cumpriram pedidos que diziam "nada commitado"; em
08/11/2026, três tarefas do banco ainda estavam fora dele, uma à espera
do fim de uma passada que não terminou.

O pedido de uma sessão aberta por outra diz o que ela commita e em que
momento, e não só o que ela não commita: "commite a linha da
procedência e a tarefa no mesmo turno; a nota, depois que o autor
aprovar o conteúdo; o texto fica na árvore, para a sessão do texto".
"Nada commitado" e "sem commit", sozinhos, não se escrevem num pedido. O
que a sessão não commita tem dono no pedido: a sessão, pelo título, que
o commitará.

As sessões em paralelo andam numa ordem que mantém as decisões
coerentes (decisão de 12/10/2026): antes de abri-las, cruze o que cada
tarefa muda com o que os ramos em curso mudam (`git worktree list`,
`git log main..<ramo>`) e registre a ordem no `bd` (`bd dep add
--blocked-by`). O pedido de cada uma confere no início que o
pré-requisito já está no ramo principal, e não só fechado no `bd`, e
para se não estiver. O pedido não manda criar worktree, porque o app
pode já abrir a sessão numa: manda conferir `pwd` e `git worktree list`
e seguir o passo 1 de "Código: ramo, revisão, merge"
(`docs/processo/ramo-revisao-e-commits.md`). O estado das
sessões se diz pelos ramos, pelas worktrees e pelo `bd`, porque uma
sessão nova pode estar só começando.

A sessão que coordena outras só coordena (decisão de 08/11/2026):
cada tarefa de texto, código ou nota vai a uma sessão nova
(`start_session` "fresh", com um pedido que diga o que ela commita e
quando), e não se faz ali. A coordenadora confere no git o que as
sessões relatam, commita o registro que ela mesma cria e responde ao
autor; a leitura curta para responder fica nela. A coordenação acumula
o contexto de muitas sessões, e o trabalho feito nela a deixa mais
longa e mais cara a cada chamada.

Antes de dizer ao autor que terminou, que não há nada em aberto ou que
a sessão pode ser arquivada, e em todo relatório final a outra sessão,
a sessão lista o que escreveu e ainda está fora do HEAD: cada caminho e
cada tarefa, com quem os commita e quando. A lista sai do `git status
--short` e de `bin/conferir-fechamento.py --tarefas`, que dá as tarefas
do banco que diferem do `.beads/issues.jsonl` do HEAD, e não da memória
da sessão. O `git status` sozinho não basta: o commit de outra sessão
pelo `--so` devolve o jsonl da árvore ao HEAD, e a tarefa ainda não
commitada fica só no banco. "Nada foi commitado" não diz o que ficou;
com a lista vazia, a frase é "nada desta sessão fora do HEAD". O hook
`bin/conferir-fechamento.py` (Stop, em `.claude/settings.json` e
`.codex/hooks.json`) monta a lista pela transcrição e segura a parada
quando a mensagem final deixa algum item de fora. No Codex, a
conferência usa o estado da worktree em que cada arquivo foi escrito.
O docstring do hook diz de onde sai cada item e o que ele não vê.
