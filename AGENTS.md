# Instruções para agentes: TCC (`unemat-tcc`)

Trabalho de conclusão em Ciência da Computação (UNEMAT), em português: o
texto em `texto/*.org` (exportado para `texto/latex/`), a bibliografia
em `texto/refs.bib`, o código das implementações em `interfaces-graficas/`
(instruções próprias em `interfaces-graficas/AGENTS.md`). Os termos do
projeto estão em `GLOSSARY.md`; use-os. Quem recomenda um nome por estar
no glossário ou num ADR diz junto de onde ele veio (decisão do autor,
fonte ou título de uma tarefa), rastreado no git (`git log -S`) e no
`bd`: em 2026-10-19, "conversor de câmbio" estava no ADR 0002 e no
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
| Plano, guia de leitura e revisão do agente na avaliação pelas DCs | `docs/avaliacao/<rodada>-<interface>/` | skill do projeto `avaliacao-pelas-dcs`: o guia sai antes da leitura do autor e sem conclusão, a revisão depois do ditado; cada um num commit no ramo principal; a origem das posições vai numa linha do commit do texto |
| Convenção de código, pastas ou ambiente | `interfaces-graficas/AGENTS.md` | |
| Mudança em código (`interfaces-graficas/`, `bin/`, scripts), ferramentas ou `AGENTS.md` | numa worktree, em ramo próprio, que chega ao ramo principal revisado | seção "Código: ramo, revisão, merge" abaixo |
| Skill do projeto: `escrita-academica`, `revisao-de-texto`, `avaliacao-pelas-dcs`, `forma-idiomatica` | `.agents/skills/<nome>/`, com link em `.claude/skills/<nome>` para o Claude Code | a mudança segue a seção "Código: ramo, revisão, merge"; a skill pessoal de mesmo nome vence a do projeto, e por isso nenhuma destas se liga num perfil dos dotfiles (o pacote privado da `escrita-academica` saiu em 2026-11-05) |
| Feedback de escrita e revisão bibliográfica | não vai para o repositório | skill do projeto `escrita-academica`; o que sobra vira tarefa no `bd` ou nota em `docs/` |
| Frase nova ou alterada em `texto/*.org` | direto no `.org` do checkout principal; o commit espera a revisão | `texto/AGENTS.md` e skill do projeto `revisao-de-texto` (ADR 0023) |
| Cópia de uma fonte, lida ou só baixada: PDF, página salva, e o texto extraído dela | `acervo/` do checkout principal, fora do git do TCC (ADR 0038); o que não é PDF nem o `procedencia.tsv`, também no repositório privado do acervo (ADR 0052) | toda cópia entra com o nome `<chave>-<palavras>[.<variante>].<ext>`, com a chave do `refs.bib` ou, na falta dela, autor e ano, e de uma a três palavras, em geral do título, sem acento; a obra com chave sobe à raiz no commit do primeiro arquivo da matriz que a cita, e a variante de uma obra que já está na raiz vai logo para lá; a não lida fica em `candidatas/AAAA-MM-DD-<assunto>/`, e a sem chave, lida, vai à pasta do tipo; de onde cada cópia veio, em `acervo/procedencia.tsv` (ADR 0039; a regra está na seção "Texto"), e o texto extraído aqui segue a linha da cópia; mover uma cópia troca o caminho, na matriz e na tabela, no mesmo commit |
| Cópia do código autoral, o que o autor escreveu à mão no CodeSandbox | `interfaces-graficas/autorais/<sandbox>/`, no git (ADR 0025) | uma pasta por *sandbox*, com o nome dele; os links ficam na lista de `docs/processo/implementacoes-no-codesandbox.md`, e o `README.org` de lá diz de onde e quando veio cada cópia; nada vai para o `acervo/procedencia.tsv`, que é das fontes |
| Material local de trabalho: mapas e checagens do texto, pesquisas, protótipos, dev logs, e os scripts que o agente escreve para rodar e as mensagens longas de commit e de PR | `tmp/`, numa destas pastas, nunca solto na raiz: no `tmp/` do checkout principal, `revisao/` (mapas invertidos, variantes e checagens do texto), `pesquisas/`, `prototipos/`, `devlogs/`, `orientacao/` e `copias/` (build e cópias de segurança); no `tmp/` do checkout principal ou da worktree em que a sessão trabalha, `scripts/` (instruções globais dos agentes, seção "Comandos curtos, arquivos para ler") | em `scripts/`, o conteúdo é efêmero: o nome diz o que o arquivo faz, sem data, e o arquivo sai (`rm`) depois do uso; no primeiro nível das outras pastas, nome `AAAA-MM-DD-<assunto>`, com a data do começo do trabalho e sem repetir o nome da pasta (`devlogs/2026-10-14-corte-intro.md`); dentro de uma entrada, os arquivos se nomeiam como o trabalho pedir; `bin/tmp-por-data.py` lista por dia, entre as pastas menos `scripts/`, e sai com 1 no arquivo solto na raiz, na pasta fora da lista e no nome sem data (decisões de 2026-10-16, as pastas, de 2026-10-17, a data no começo do nome, e de 2026-10-26, a `scripts/`) |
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
exigências de coordenação (decisão de 2026-10-16). As alternativas se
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
  reunião: "Pauta da orientação de AAAA-MM-DD", com prazo na data e o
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
  comando usa o nome real, `main` desde 2026-11-05. Algumas tarefas
  abertas antes disso ainda dizem `master`: leia como o ramo principal.
- Corpo e notas se leem no painel e na extensão do editor, que mostram as
  quebras de linha: parágrafos curtos separados por linha em branco, lista
  com `-` para itens paralelos (trabalhos, critérios, passos, achados),
  nunca um bloco corrido emendado por ponto e vírgula. Nas notas, cada
  entrada abre com `## AAAA-MM-DD: assunto`. Escreva o texto num arquivo e
  passe-o: `--body-file arquivo`; nas notas, `--append-notes "$(cat
  arquivo)"`, com o arquivo começando por uma linha em branco, porque
  `--notes` substitui todas as notas.
- Concluída ou cancelada: `bd close <id> --reason "..."`, dizendo o que a
  resolveu ou por que foi cancelada.
- O `bd` regrava o `.beads/issues.jsonl` do checkout principal depois de
  cada escrita, inclusive as feitas no Scotty (`export.auto` e
  `export.interval: 1ms` em `.beads/config.yaml`). Todo commit que cria,
  muda ou fecha uma tarefa leva esse arquivo, e o commit que resolve uma
  tarefa a fecha, salvo nas revisões conduzidas pelo Codex, em que o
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
  (pedido do autor de 2026-10-02). Nos commits e no corpo das tarefas, o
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
  (pedido do autor de 2026-11-05).
- "o quê" e "o como" vão sempre entre aspas, no texto e nos docs:
  `"o quê" contra "o como"`, nunca `o quê contra o como`. O declarativo
  diz "o quê", o resultado e as relações entre as partes; o imperativo
  diz "o como", os passos em ordem.
- "diff" é só o comando `git diff`, o formato (a extensão `.diff`, o
  bloco ` ```diff `) e o nome do `latexdiff` e do PDF dele (decisão de
  2026-11-07), no chat e em todo arquivo: o objeto é "a saída do `git
  diff`", e as formas de comparar são a "comparação com o mesmo
  comportamento" e a "comparação com a mesma mudança"
  (`docs/duas-comparacoes.md`). Fora disso, a palavra se troca onde
  estiver.
- No PDF do `latexdiff` (`bin/latexdiff-tcc.sh` e os filtros dele), a
  figura, o código e a tabela novos tomam a mesma altura que no PDF sem
  ele: a legenda e a "Fonte:" ficam nos mesmos lugares, e a moldura e o
  rótulo flutuam por cima, sem ocupar altura; a folga flutua com eles,
  salvo a do código, que fica no lugar do fundo e da borda do `minted`
  (pedido do autor de 2026-11-16; a borda, escolha dele de 2026-11-18).
  O `MesmaAlturaComESemOLatexdiff` de `bin/test_latexdiff_tcc.py`
  confere a distância da legenda à "Fonte:" nos três, com a legenda e a
  fonte já na versão de antes; a mudança de aparência que ocupar altura
  entre elas o quebra. A exceção é o par que junta duas listagens nas
  colunas de um Código só (`bin/par-no-latexdiff.py`): a legenda
  apagada da segunda listagem volta abaixo da legenda nova e pode
  descer a "Fonte:", e, no contrário, o título apagado da coluna volta
  acima do código (decisão do autor de 2026-11-19); o `ParLadoALado`
  do mesmo arquivo confere esse lugar, e não a altura. A outra exceção é
  o par cuja coluna (b) é uma listagem que o filtro pinta, comparada,
  nova ou apagada: o vão entre as colunas, que no PDF sem o `latexdiff`
  cabe só os números da (b), alarga para caber os dois números e o
  sinal e as colunas iguais estreitam (com o `:largura`, só a (b)),
  salvo no par em que os algarismos da exportação chegam ao dobro dos
  da marca da (b) mais dois, que o `readme.org` descreve, em que o vão
  não passa do estreito; e a linha longa pode
  quebrar em outro ponto (decisão do autor de
  2026-11-21); o `MesmaAlturaNoParLadoALado` confere o deslocamento da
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

O texto fica no ramo principal (`main`) do checkout principal, com a revisão de
`texto/AGENTS.md`. Todo o resto que muda código, ferramenta ou instrução
de agente chega ao ramo principal por um ramo revisado (decisão de 2026-10-07,
revista em 2026-10-14, a mesma dos dotfiles). O que foi enviado é
registro e não se reescreve, e o que está no ramo principal só na mensagem,
antes do push e com o aprovo do autor (seção "Commits"); o ramo ainda
não mesclado é provisório, e a história dele se condensa antes do merge
(passo 5).

1. **Worktree em ramo próprio**, a partir do ramo principal, criada pela sessão
   aberta no checkout principal:
   `git worktree add -b <tarefa> .claude/worktrees/<tarefa> main`, e
   logo depois a ferramenta `EnterWorktree` com `path` nela. Daí até o
   `ExitWorktree` do passo 6, o Claude Code prende a sessão à worktree:
   recusa o Edit e o Write no checkout principal e o git apontado para
   ele (`-C`, `cd`, `GIT_DIR`). A escrita em `tmp/` do checkout
   principal, como o dev log, pede o `ExitWorktree` com `keep` e a volta
   pelo `EnterWorktree` com o mesmo `path`. A sessão que o app desktop
   abre já dentro de uma worktree tem outra guarda, sem chave do
   `settings.json` que a solte (o `worktree.bgIsolation` vale só para as
   sessões em segundo plano). Medido em 2026-11-12, numa sessão assim:
   o Write no checkout principal é recusado (o Edit não se testou), o
   `ExitWorktree` responde que não há sessão do `EnterWorktree` para
   encerrar, e o git apontado ao checkout principal pelo `-C` passa,
   com o `status` e com um `merge --ff-only`, também com a ponta lida
   por `$(git rev-parse ...)`, que não tinha o que avançar. Nessa
   sessão, cada comando que o passo 6 roda no checkout principal leva
   o `git -C <checkout principal>`, e o fast-forward é o `git -C
   <checkout principal> merge --ff-only "$(git rev-parse HEAD)"`, com a
   ponta lida na própria worktree, sem o `ExitWorktree`; o Write
   recusado deixa de fora a escrita em `tmp/` do checkout principal,
   como o dev log; e a remoção da worktree, no fim do passo 6, fica
   para depois de a sessão terminar, porque a sessão roda dentro dela,
   e o `git branch -d` vai com ela. Uma tarefa por ramo, com um nome
   que a diga. A worktree usa o banco do `bd` do checkout principal
   (seção "Tarefas").
   Nunca `git switch -c` no checkout principal: o ramo ali desvia para
   ele os commits das outras sessões e do Emacs, como o ADR que caiu num
   ramo em 2026-10-17. Antes de criar um ramo, confira `pwd` e `git
   worktree list`, sem confiar no pedido: em 2026-10-24, um pedido disse
   que a sessão rodava numa worktree, e ela estava no checkout
   principal. O `claude-revisao-guarda` recusa ao Claude Code, e ao
   Codex Desktop com os hooks da camada privada instalados e aprovados
   no cliente, as formas diretas de tirar do `main` o HEAD do checkout
   principal: `git switch` e `git checkout` para um ramo novo, outro
   ramo ou um commit, `git rebase <base> <ramo>` (também com `--root`),
   `git stash branch` e `gh pr checkout`, também pelo `-C`, pelo `cd` ou
   pelo `env -C` vindos de outro diretório; a volta ao `main`, a
   restauração de arquivos e tudo numa worktree passam, e o que ele não
   vê está no `pacotes/bin/readme.md` dos dotfiles públicos, seção "O
   checkout principal fica no ramo principal" (decisão do autor de
   2026-11-12).
   Se o autor pedir o ramo ali, avise do risco antes, e quem troca o
   checkout para ele é o autor; se aparecer no ramo um commit alheio,
   diga a ele na hora.
2. **Primeira versão commitada** assim que roda e as conferências passam
   (as capturas de `interfaces-graficas/AGENTS.md`, os testes de `bin/`).
   `GIT_REVISAO_BASE=$(git merge-base main HEAD)
   bin/testes-da-revisao.py` roda só as que o ramo pede, contando o que
   ainda não foi commitado, com a escolha do passo 5; com `--mostrar`, só
   diz quais.
3. **Revisão do ramo inteiro.** Quando o ramo muda código (os caminhos de
   `.config/revisao`: ele mesmo, `bin/`, scripts, `interfaces-graficas/` menos
   capturas, `.org` e `.md`, o `.dir-locals.el` e o `.tool-versions`), rode a skill
   `revisao-rigorosa` sobre `$(git merge-base main HEAD)...HEAD`. Ramo só de
   instrução ou documentação de ferramenta (`AGENTS.md`, `readme.org`)
   dispensa a revisão, mas não o ramo. ADR, nota de `docs/` e tarefa
   seguem o trabalho que as gera: com o texto, no ramo principal; com o código,
   no ramo. O lote de ADRs e notas, vários commits de documentação
   seguidos que não acompanham o texto (vários ADRs alinhados a uma
   decisão, por exemplo), vai num ramo numa worktree, como um ramo só de
   instrução, e cada pedaço chega ao ramo principal por fast-forward
   assim que a checagem de fatos abaixo dá pronto, para o ramo principal
   andar logo (decisão de 2026-11-08). Em todo ramo, com código ou sem, as mensagens de `git log
   $(git merge-base main HEAD)..HEAD` passam pela checagem de fatos da
   skill `checagem-de-fatos` (cartucho
   `cartuchos-de-fatos/mensagem-de-commit.md` da `mensagem-de-commit`): na
   `revisao-rigorosa`, é o eixo Fatos; no ramo só de instrução, o subagente
   do cartucho sozinho. Cada sha citado e o que ele fez, caminho e o que
   diz, regra citada do `AGENTS.md` e o verbo dela, número, data, "só
   comentário" se conferem na árvore, e o achado bloqueante se conserta
   no passo 4,
   porque no ramo o conserto é de graça, e a mensagem que chega ao
   ramo principal só se reescreve pela regra da seção "Commits" (decisão de
   2026-10-17, revista em 2026-10-26).
4. **Cada achado bloqueante vira um conserto** no ramo: `git commit
   --fixup=<commit que ele corrige>`, ou commit novo quando ele não
   corrige um commit só. Revise de novo até o veredito **Pronto para o
   merge**. O achado não bloqueante vai ao autor, que decide o destino
   dele (passo 6 da `revisao-rigorosa`).
5. **Condense o ramo e marque a ponta** (passo 7 da `revisao-rigorosa`):
   cada conserto entra no commit que ele corrige, e a série fica com uma
   mudança lógica por commit, com as mensagens escritas a partir da
   árvore (skill `mensagem-de-commit`), sem as passadas da revisão:

   ```sh
   # na worktree
   revisada=$(git rev-parse HEAD)
   GIT_SEQUENCE_EDITOR=: git rebase -i --autosquash "$(git merge-base main HEAD)"
   git diff "$revisada" HEAD   # tem de sair vazio
   ```

   A série refeita à mão (juntar, dividir, reescrever mensagens) passa
   pelo mesmo `git diff` vazio. Com a árvore igual à revisada, só os
   eixos História e Fatos da `revisao-rigorosa` rodam de novo, sobre a
   série nova (no ramo só de instrução, só o Fatos), porque a condensação
   reescreve as mensagens a partir da árvore, e a reescrita feita dentro
   do rebase não passa pelo hook que as confere no `git commit`, e o
   rebase muda os shas dos commits que elas citam; com outra árvore, a revisão do ramo inteiro. Então `git revisao pronto` na ponta
   nova, na worktree e sem código mudado fora do commit, nem especificação
   quando o ramo a confere (os `.md` de `interfaces-graficas/openspec/`,
   que o `.config/revisao` não conta como código). Ele roda antes o
   `bin/testes-da-revisao.py` (a linha `teste:` do `.config/revisao`),
   que confere as mensagens da série (`bin/conferir-commit.py --serie`:
   as regras mecânicas e os shas, caminhos, tarefas e ADRs citados) e
   escolhe, pelos arquivos que o ramo muda, a `unittest` da pasta
   mudada, o teste de conformidade e as capturas das interfaces mudadas, a
   especificação, a formatação, o lint e os termos nos comentários
   (`interfaces-graficas/AGENTS.md`, "Termos nos comentários"), e dá à
   worktree o `npm ci` que falta; se ele falha, a ponta fica sem marca.
   Achado bloqueante que o autor decide deixar de pé, ou teste que não dá para
   rodar: `git revisao excecao -m "<motivo do autor>"`, que só o autor
   decide. Nenhum commit `fixup!` chega ao ramo principal, e o que já está
   nele só se reescreve pela regra da seção "Commits".
6. **Merge**, a cargo do autor quando o Codex conduz a revisão. O Codex
   entrega o ramo com o relatório e a ponta marcada depois do veredito
   favorável e dos testes. O merge é montado na worktree e levado ao ramo principal por fast-forward,
   porque o índice do checkout principal pode guardar o texto não
   aprovado e o `git merge --no-ff` recusa índice com mudança (o fast-forward o
   preserva, testado em 2026-10-07). O fast-forward roda no checkout
   principal, depois do `ExitWorktree` com `keep`: de outra worktree, o
   git recusa avançar o ramo principal que está em uso nele (`git branch -f` e
   `git push .`, testados em 2026-10-23). Na sessão que o app abre já
   dentro da worktree, os comandos do checkout principal (o
   fast-forward, o `git revisao pendente` e os do `.beads/issues.jsonl`
   no primeiro item abaixo) vão pelo `-C`, sem o `ExitWorktree` nem a
   volta pelo `EnterWorktree`, e a remoção do fim da receita segue o
   passo 1:

   ```sh
   # na worktree
   git switch --detach main
   git merge --ff-only <tarefa> ||
       git merge --no-ff -m "Mescla o ramo <tarefa>: <o que o ramo traz>" <tarefa>
   # ExitWorktree com keep: a sessão volta ao checkout principal
   git merge --ff-only "$(git -C .claude/worktrees/<tarefa> rev-parse HEAD)"
   git revisao pendente   # tem de dizer "nada pendente"
   git worktree remove .claude/worktrees/<tarefa>
   git branch -d <tarefa>
   ```

   - O fast-forward recusa quando um arquivo que o ramo muda está
     modificado no checkout principal, mesmo com o conteúdo igual. O
     `.beads/issues.jsonl` cai sempre nisso, porque o `bd` exporta para
     lá. As tarefas do ramo já estão nos commits dele (seção "Tarefas");
     o que difere no checkout principal, fora do índice, é exportação do
     banco, que continua lá. Se o jsonl estiver no índice (`git diff
     --cached --quiet -- .beads/issues.jsonl` falha), ele pode ser de um
     commit que espera o autor: pare e pergunte. Se não, restaure-o com `git
     checkout HEAD -- .beads/issues.jsonl` e faça o fast-forward; o
     próximo `bd` o regrava.
     Qualquer outro arquivo modificado lá é do autor: pare e pergunte.
   - Conflito no `.beads/issues.jsonl` ou em código durante o `--no-ff`:
     nunca se commita o `bd export`, e o código da resolução passa pela
     `revisao-rigorosa`; os comandos estão em
     `docs/processo/casos-raros-do-merge.md`.
   - Se o ramo principal andou entre o merge na worktree e o fast-forward ("Not
     possible to fast-forward"), volte à worktree com o `EnterWorktree`
     e refaça o passo desde o `git switch --detach main`.
   - Se `git log --oneline main..<tarefa>` listar commits além dos do
     ramo, não faça o merge (`git merge --abort`, se ele já começou): a
     mesma nota traz o cherry-pick que leva só os do ramo.
   - O ramo não mexe em `texto/`, salvo `texto/AGENTS.md` e o link
     `texto/CLAUDE.md`, que são instrução de agente, e o LaTeX que
     compila o texto (`texto/latex/`, `texto/latexmkrc` e
     `texto/requirements.txt`); se mexer em outra coisa ali, pare e
     pergunte ao autor.
   - Commit marcado reescrito com a mesma árvore e as mesmas árvores dos
     pais (uma mensagem refeita) herda a marca. O que
     muda algum arquivo, nele ou no pai, como o reaplicado sobre um
     ramo principal que andou, a perde: revise de novo e marque com `git revisao
     pronto`, ou, se o autor decidir, `git revisao excecao -m` dizendo o
     que mudou.
7. **O push é do autor.** O agente não faz push.

Portões: o pre-push (`git-revisao`, hook global do pacote `git` dos
dotfiles públicos) recusa commit de código no ramo principal sem a marca que o cubra; a
marca é uma nota local em `refs/notes/revisao`, que não vai para o GitHub.
O pre-commit do mesmo pacote identifica a sessão do agente pelo
ambiente e recusa o commit de código no ramo principal; o
git não o chama em `cherry-pick`, `revert` nem `am`, e o que eles
levarem ao ramo principal só o pre-push pega. O guarda de revisão
(`claude-revisao-guarda`, dos dotfiles públicos) roda no Claude Code e,
no Codex Desktop, pelo adaptador da camada privada instalado e aprovado
no cliente. O guarda recusa as formas diretas de pular os hooks (`--no-verify`,
`core.hooksPath`, `hook.*`, a configuração global trocada pelo
ambiente), escrever as notas da revisão à mão e o merge pelo GitHub.
Para `git revisao excecao`, o Claude pede confirmação ao autor. O
Codex recusa o comando e orienta o autor a executá-lo no terminal.
Os demais hooks têm regras próprias. Siga a mensagem de cada um e nunca os pule.

O hook `bin/notas-antes-do-git.py` (Claude Code, Codex e Cursor) recusa
uma vez por sessão, e no Claude Code de novo depois de cada
compactação, o `git merge`, o `git pull`, o `git cherry-pick`, o
`git rebase`, o `git tag` que cria e o `bd dolt`, `sync`, `init` e
`import`, com a nota de `docs/processo/` do comando na razão da recusa:
leia a nota e rode o comando de novo.

No Codex Desktop, a configuração dos hooks do projeto vem do
`.codex/hooks.json` do checkout principal, inclusive nas sessões
abertas numa worktree. Cada comando confere se o registro do HEAD da
worktree contém o caminho do seu script e, nesse caso, executa a cópia
em `bin/` da própria worktree. Uma revisão anterior à adoção dos hooks
continua acessível. Se o ramo registrava apenas o lembrete das notas,
ele continua recebendo esse lembrete. A atualização do ramo traz as
demais conferências. Para testar uma configuração antes do merge, abra
um clone local descartável
com esse ramo no checkout principal. Revise e aprove no cliente os
comandos de hook novos ou alterados. A aprovação dos hooks é local a
quem usa o projeto.

## Commits

Mensagens em português, no imperativo, sem prefixo, explicando o problema
antes da solução (skill `mensagem-de-commit`). Quando o Codex conduz as
revisões, o autor fecha a tarefa depois de receber o resultado. Nos
demais casos, o commit que resolve a tarefa a fecha. Cada commit leva
só as próprias tarefas (`bin/juntar-tarefas.py --so`, seção "Tarefas").
O que altera uma implementação inclui as capturas (`interfaces-graficas/AGENTS.md`). Com
outra sessão no mesmo checkout, prepare só os próprios arquivos, por
índice temporário (`GIT_INDEX_FILE`) se o índice compartilhado tiver
mudanças alheias. No checkout principal, todo commit nomeia os arquivos
(`git commit -- <arquivos>`), porque o índice pode guardar o texto não
aprovado, salvo o commit por índice temporário montado do `HEAD`, que
não pega esse índice (`bin/dividir-texto.py`, para um grupo de trechos
do texto).

O commit por índice temporário avança o HEAD sem tocar o índice
compartilhado: a versão que este já guardava do arquivo fica, e o `git
diff --cached` a mostra como a remoção preparada das linhas que acabaram
de entrar ("MM" no `git status`). Um `git commit` sem caminhos gravaria
essa remoção. Antes de tratar uma mudança no índice como de outra
sessão, compare o blob preparado (`git rev-parse :<arquivo>`) com o
mesmo arquivo nos commits anteriores (`git rev-parse <sha>:<arquivo>`):
se bater com um HEAD antigo, provavelmente é resto do índice
temporário, e sai com `git restore --staged <arquivo>`, com o aprovo do
autor. Em 2026-11-07,
duas sessões preservaram assim no índice uma remoção do
`acervo/procedencia.tsv` que ninguém fez.

Quem escreve commita. A sessão que muda um arquivo versionado ou uma
tarefa do `bd` faz o commit dessa mudança assim que a unidade fica
pronta, e o commit de uma decisão já tomada não espera o autor aprovar
a mensagem (decisão de 2026-11-08): a mensagem passa pela conferência
abaixo, e o erro se conserta depois do commit, pela regra desta seção.
O registro sai no turno em que nasce: a linha de
`acervo/procedencia.tsv`, no turno em que a cópia entra no acervo, e a
tarefa que o autor pediu, no turno em que ela é criada, mudada ou
fechada, cada uma num commit que leva só ela: a linha, por índice
temporário, e a tarefa, pelo comando da seção "Tarefas". O fechamento
segue a atribuição no início de "Commits". A nota e o ADR saem logo
depois da decisão que os fecha. Ficam na árvore só o texto de
`texto/*.org`, que espera a revisão (ADR 0023),
e a nota cujo conteúdo o autor ainda não aprovou. Nenhum pedido proíbe o
commit do registro, e "commito ao fim da passada" não substitui o
commit. Em 2026-11-07, 55 linhas da procedência estavam fora do HEAD,
de sessões que cumpriram pedidos que diziam "nada commitado"; em
2026-11-08, três tarefas do banco ainda estavam fora dele, uma à espera
do fim de uma passada que não terminou.

O pedido de uma sessão aberta por outra diz o que ela commita e em que
momento, e não só o que ela não commita: "commite a linha da
procedência e a tarefa no mesmo turno; a nota, depois que o autor
aprovar o conteúdo; o texto fica na árvore, para a sessão do texto".
"Nada commitado" e "sem commit", sozinhos, não se escrevem num pedido. O
que a sessão não commita tem dono no pedido: a sessão, pelo título, que
o commitará.

As sessões em paralelo andam numa ordem que mantém as decisões
coerentes (decisão de 2026-10-12): antes de abri-las, cruze o que cada
tarefa muda com o que os ramos em curso mudam (`git worktree list`,
`git log main..<ramo>`) e registre a ordem no `bd` (`bd dep add
--blocked-by`). O pedido de cada uma confere no início que o
pré-requisito já está no ramo principal, e não só fechado no `bd`, e
para se não estiver. O pedido não manda criar worktree, porque o app
pode já abrir a sessão numa: manda conferir `pwd` e `git worktree list`
e seguir o passo 1 de "Código: ramo, revisão, merge". O estado das
sessões se diz pelos ramos, pelas worktrees e pelo `bd`, porque uma
sessão nova pode estar só começando.

A sessão que coordena outras só coordena (decisão de 2026-11-08):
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

O commit que nomeia os arquivos grava cada um inteiro, como está na
árvore na hora do commit, e não como estava na conferência: o que o
autor ou outra sessão escreveu no mesmo arquivo nesse meio-tempo entra
junto. Logo antes do `git commit`, o agente confere de novo `git diff
--stat HEAD -- <arquivos>` e para se vier mais do que a mudança
conferida; com o autor ou outra sessão trabalhando no mesmo checkout,
commita por índice temporário, montado do `HEAD` com o patch conferido
(`git apply --cached`), que não pega o que mudou depois. Em 2026-11-01,
um commit do agente por caminho levou do `texto/refs.bib` uma entrada
que outra sessão acrescentou depois da conferência, e saiu refeito por
amend, com o aprovo do autor.

Antes de cada commit, o agente carrega a skill `mensagem-de-commit` e
confere o commit pelos critérios do eixo História da `revisao-rigorosa`: uma
mudança lógica por commit, com mover, renomear ou reformatar num commit
próprio quando esconderia a mudança, a reformatação ampla feita por uma
ferramenta sempre sozinha, e a costura curta que segue a troca de nome
junto dela (no texto, uma mudança lógica é uma decisão do autor ou um
grupo do mesmo elo, e a carona vai num commit próprio); nada que um commit seguinte corrija (o que corrige um commit do
ramo entra nele: `--amend` no último, `--fixup` nos outros, que o passo
5 de "Código: ramo, revisão, merge" condensa); a mensagem diz o
problema, o porquê e como foi conferida, sem descrever a mudança;
nenhum banner de IA no assunto nem no corpo, só o trailer
`Co-Authored-By`.
Antes de mostrar a mensagem, confere cada fato dela pelo comando que o
prova, com a saída na mão e sem subagente (skill `checagem-de-fatos`,
cartucho `cartuchos-de-fatos/mensagem-de-commit.md` da
`mensagem-de-commit`, primeiro momento): `git show <sha>` para
o commit citado e o que ele fez, `git show HEAD:<caminho>` ou
`:<caminho>` para o que um arquivo diz e o verbo da regra citada, `bd
show` para a tarefa, o arquivo em `docs/adr/` para o ADR, a saída do
teste para o número de verificações, o `author` e o `date` da entrada
do `texto/refs.bib` e o `texto/fontes/<chave>.org` para a fonte citada
por autor e ano. O corpo da tarefa e o pedido da sessão não provam
nada: o nome de autor, a página e o sha que vêm deles se conferem na
fonte, como os outros. O assunto se relê sozinho, como sai no `git log
--oneline`, e é falso quando diz mais do que o commit fez ("Tira as
oito DCs" pelo commit que tira a frase que as excluía).

O commit feito direto no ramo principal (o texto, as tarefas) não passa pela
revisão de um ramo, e a conferência do agente que escreveu a mensagem é
cega para o erro que ele mesmo trouxe, como o nome de autor copiado de
uma tarefa (2026-10-26). Antes dele, um subagente read-only, sem o
contexto da sessão, confere a mensagem proposta contra a mudança
preparada (cartucho `cartuchos-de-fatos/mensagem-de-commit.md` da
`mensagem-de-commit`, momento 1b, com a
instrução de subagente dele) e devolve os achados, que o agente conserta
antes de mostrar a mensagem; no commit do texto, a mensagem vai ao autor
junto do `git diff`, no mesmo aprovo.

Esse é o momento em que o conserto é de graça. Depois do commit, no
ramo, o passo 4 de "Código: ramo, revisão, merge"; no ramo principal, o
commit ainda não enviado (`git log origin/main..main`) se conserta
só na mensagem e com o aprovo do autor (decisão de 2026-10-26), sem
levar o texto não aprovado do índice nem da árvore:

- a ponta: `git commit --amend --only -F <arquivo>`, que troca só a
  mensagem;
- um commit anterior: o rebase numa worktree destacada no ramo principal,
  que muda as mensagens e mantém as árvores
  (`docs/processo/casos-raros-do-merge.md`).

O conserto que só faz um artefato seguir as convenções do projeto, de
formatação ou de redação, sai direto, e o agente o conta depois numa
linha: o corpo requebrado em 72 colunas, o termo trocado pelo do
`GLOSSARY.md`, a frase refeita pela regra deste arquivo, e também a
mensagem do commit do ramo principal ainda não enviado, cujo aprovo já
está dado para esse conserto (decisão de 2026-11-07). Pedem o aprovo o
que muda um fato ou uma decisão e a frase do `texto/*.org` (ADR 0023);
o commit enviado continua sem reescrita (parágrafo abaixo). A largura
de uma linha se conta por caracteres, e não pelo `awk`, que pode contar
bytes e acusar a letra acentuada como coluna a mais.

O commit enviado não se reescreve: o erro fica como errata na próxima
mensagem que tocar o assunto. Toda sessão que trabalha no ramo principal anota
a ponta ao começar (`git rev-parse main`) e, antes de cada commit,
confere que ela continua na história
(`git merge-base --is-ancestor <ponta anotada> main`). Se não
continua, o ramo principal foi reescrito: ela relê o `git log`, troca os shas
que a mensagem cita e anota a ponta nova. O ramo que saiu da história de
antes da reescrita chega à nova pelo cherry-pick da mesma nota, que leva só os
commits dele; o merge traria de volta os commits reescritos.

Sha de um commit do mesmo ramo muda no rebase do passo 5: cite o assunto
entre aspas ao lado dele. No commit de código, ferramenta ou instrução
de agente, o agente mostra a mensagem e commita na mesma resposta, sem a
confirmação que a skill pede: a revisão do ramo e o push, que é do
autor, já são os pontos de parada, e a skill, exigida em toda sessão,
travaria a sessão autônoma a cada commit. O commit do registro e o
de uma decisão já tomada também saem sem ela ("Quem escreve
commita"). O commit do texto continua esperando o aprovo do autor
(`texto/AGENTS.md`).

O hook `bin/conferir-commit.py` roda antes do Bash do Codex
(`.codex/hooks.json`) e antes do Bash e do terminal do app do Claude
(`.claude/settings.json`). Ele recusa o `git commit` do agente e o
`git merge` que cria o commit da mesclagem quando a skill não está no
contexto da sessão e quando a mensagem quebra uma regra mecânica, e o
`git commit` cuja linha nova de `acervo/procedencia.tsv` falha (seção
"Texto"); o docstring dele é a lista das regras e do que passa sem
conferência. Três
formas passam por ele: o caminho de exemplo se escreve com `<chave>`; o
commit de outro ramo, pelo assunto; e a fonte fora do `refs.bib` cujo
primeiro autor tem outra entrada no mesmo ano, sem o parêntese
("Salvaneschi e Mezini, de 2014"). `bin/conferir-commit.py --serie
<base>..<ponta>` confere o mesmo nas mensagens já commitadas, e o
`testes-da-revisao.py` o roda em todo ramo. O resto do eixo História e
os fatos que pedem leitura (o verbo da regra, a atribuição, o número)
ficam com o agente e com a `revisao-rigorosa` do ramo. Testes: `python3
bin/testes-paralelos.py`, que reparte as classes (ou o módulo com
setUpModule ou tearDownModule) entre processos (o
`python3 -m unittest discover -s bin -p 'test_*.py'` roda os mesmos em
série, em uns 10 minutos); os scripts da skill `escrita-academica`, com
`-s .agents/skills/escrita-academica/tests`.
