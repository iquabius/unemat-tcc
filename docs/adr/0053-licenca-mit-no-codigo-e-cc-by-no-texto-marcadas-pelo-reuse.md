# 0053. Licença MIT no código e CC BY no texto, marcadas pelo REUSE

14/11/2026. Quem copiar do repositório público um script de `bin/`, a classe do LaTeX ou um capítulo não sabe o que pode fazer com ele: até esta data, o que o autor escreveu não tinha LICENSE, cabeçalho de licença nem campo `license` no `package.json` das interfaces, e só dois trechos das skills traziam a licença MIT de origem. O material de terceiros (as listagens copiadas de artigos, a classe derivada da `inf-ufg.cls`, os brasões e os logos) também não tinha licença que o separasse do que o autor escreveu.

Critérios:

- quem copia um script sozinho leva a licença dele junto;
- o código do autor pode entrar num pacote do Emacs (GPL) e num pacote LaTeX, e o terceiro pode usá-lo sem pedir;
- o texto pode ser citado, traduzido e adaptado, com o nome do autor, e convive com a autorização não exclusiva que os repositórios institucionais costumam pedir;
- o material de terceiros fica com a licença de origem, e o que não tem licença conhecida fica dito;
- uma ferramenta confere a marcação, sem lista à mão.

A licença é MIT no código e CC BY 4.0 no texto, marcadas pelo REUSE. O código e a configuração escritos pelo autor (`bin/`, com os hooks, `.dir-locals.el`, as skills e a configuração de `.claude/`, os `.sty` e `latexmkrc` próprios, `interfaces-graficas/`) saem em MIT, e o texto, com o que se lê como texto (`texto/*.org`, o PDF, `docs/`, os ADRs, o `GLOSSARY.md`, as figuras e as capturas do autor), em CC BY 4.0. O `texto/latex/tcc.tex`, que é sobretudo o preâmbulo do documento, veio com a classe, do modelo da `inf-ufg`, e fica como ela (abaixo). A MIT é curta, é a das skills de terceiros que o repositório já traz e é compatível com a GPL do Emacs e com o uso num pacote LaTeX. A CC BY 4.0 é a mais aberta das Creative Commons que ainda exigem o crédito. As passagens de outras obras citadas dentro do texto, das notas e dos resumos dos `.bib` continuam das obras de origem.

A marcação segue a especificação REUSE 3.3 (FSFE): os textos das licenças em `LICENSES/`; um cabeçalho SPDX de duas linhas (`SPDX-FileCopyrightText` e `SPDX-License-Identifier`) nos scripts e na configuração do autor (os `.py`, `.sh`, `.el`, `.sty` e `latexmkrc` fora das duas pastas abaixo, menos o `texto/latex/src_code.sty`, que fica para a tarefa do `reuse lint`); e o `REUSE.toml` da raiz para o resto, por glob. O `REUSE.toml` cobre o texto (os `.org`, o `perguntas.setup` e os `.bib` de `texto/`, os `.tex` de `texto/latex/`, `docs/`, o `GLOSSARY.md`, o `readme.org` e o `setup.org`), os outros `.md` e `.org`, que são instruções de agente e documentação do código e saem em MIT (menos o README dos logos, em CC BY 4.0, e o do Beads, abaixo), os arquivos que não aceitam comentário (JSON, imagens, PDF, o `.beads/issues.jsonl`) e duas pastas que ficam sem cabeçalho:

- `interfaces-graficas/`, porque as duas linhas deslocariam as citações por `arquivo:linha` em `docs/` e dariam conflito nos ramos da segunda rodada;
- `texto/codigo/`, por ora: sete das treze listagens vêm de código de terceiros, copiado, adaptado ou reescrito noutra biblioteca, e levam a anotação de origem no `REUSE.toml`, e o cabeçalho das listagens do autor, que o recorte do `#region` deixa fora do PDF, fica para a tarefa do `reuse lint`.

Os terceiros ficam no `REUSE.toml` com a licença de origem ou, sem ela, como citação, como marca ou como obra sem licença conhecida:

- os trechos das skills adaptados de outras skills, pelas MIT dos `LICENSE-*` de `.claude/skills/escrita-academica/references/`;
- o `.beads/README.md`, o `.beads/config.yaml` e o `.beads/.gitignore`, que o `bd init` escreveu, pela MIT do Beads, com os ajustes do autor no `config.yaml`;
- a listagem adaptada da documentação do React (na tradução pt-br.react.dev) e a que a reescreve em Solid, pela CC BY 4.0 que o README de reactjs/react.dev dá ao conteúdo; a licença da tradução não se conferiu;
- a `unemat-comp.cls` e o `texto/latex/tcc.tex`, que vieram de uma cópia modificada do modelo e da `inf-ufg.cls` de Humberto Longo (UFG), sem licença conhecida, com as alterações do autor em MIT (o cabeçalho da classe, que não declara licença, o commit fb7f1e19, que trouxe os dois, e `docs/processo/origem-da-classe-latex.md`);
- os brasões e os logos das tecnologias, sem licença dos donos;
- as listagens copiadas ou adaptadas de artigos, a que reescreve em RxJS o exemplo de Meijer (2012), os trechos de `texto/fontes/` e os resultados das buscas bibliográficas, como citação (art. 46, III, da Lei 9.610/1998).

As bibliotecas que as listagens carregam (o Flapjax e a StreamAsync) entram no `REUSE.toml`, com o texto da licença em `LICENSES/`, no commit que as trouxer para o git. O `acervo/` fica fora do git e de qualquer licença, menos o `acervo/procedencia.tsv`, que é do autor e sai em CC BY 4.0.

Em vez de: GPL-3.0-or-later no código, a licença do próprio Emacs, que obriga quem redistribui uma versão modificada a abrir o código; pesa em quem só quer copiar um script, e o critério da GPL do Emacs a MIT já cumpre.
Em vez de: LPPL-1.3c nos `.sty` e na `.cls`, o costume do CTAN; seriam duas licenças para manter, e a classe, a parte mais LaTeX do repositório, não é toda do autor.
Em vez de: CC BY-NC-ND 4.0 no texto, que impede o uso comercial e a versão alterada; proíbe a tradução e a adaptação de um capítulo, contra o terceiro critério.
Em vez de: só o `REUSE.toml`, sem cabeçalho; tem menos ruído nos arquivos, mas o script copiado sozinho perde a licença, contra o primeiro critério.

Custo: todo script e toda configuração nova do autor (`.py`, `.sh`, `.el`, `.sty`, `latexmkrc`) nasce com as duas linhas, e só a revisão confere isso: a anotação `**` do `REUSE.toml` dá MIT a todo arquivo sem marca fora das pastas de texto (em `docs/`, ele sai em CC BY 4.0, e em `docs/bibliografia/buscas/`, também como citação), e o `reuse lint` aceita o script novo sem cabeçalho. O lint confere o resto (a licença sem texto, o texto sem uso, a anotação errada), mas em 14/11/2026 a ferramenta não estava instalada, e a marcação saiu sem essa conferência. As duas pastas sem cabeçalho dependem do glob, e quem copiar um arquivo delas perde a licença. O PDF fica fora do git e do `REUSE.toml`, e a licença dele só chega a quem o copia por um aviso no próprio documento, que fica para a tarefa tcc-ptzd. A licença da `unemat-comp.cls` depende de os autores da original e da cópia modificada declararem uma, e o termo de depósito da UNEMAT, que não se achou em 14/11/2026, pode pedir outra licença para o PDF.

Fontes: REUSE Specification 3.3, <https://reuse.software/spec-3.3/>; o cabeçalho da `texto/latex/unemat-comp.cls`, o commit "Add classe LaTeX unemat-comp, modificado de inf-ufg" e `docs/processo/origem-da-classe-latex.md`; `texto/latex/img/grade/README.org` (os logos).
