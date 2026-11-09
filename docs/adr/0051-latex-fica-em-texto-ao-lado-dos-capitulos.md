# 0051. O LaTeX fica em texto ao lado dos capítulos

2026-11-09. Quem escreve o texto sai de `texto/` para ir do `.org` de
um capítulo ao `.tex` que a exportação gera dele, e do link da matriz de
fontes à entrada do glossário que o texto cita: desde 2026-10-05, o
LaTeX mora em `latex/`, na raiz (ADR 0025), com os capítulos em
`latex/capitulos/`, o PDF ali mesmo ou, pelos scripts, em `pdf/`, e
desde 2026-11-02 o `.venv` do estilo das listagens fica também na raiz.

Critérios:

- do `.org` ao `.tex` dele, às siglas e ao glossário sem sair de
  `texto/`;
- a pasta do LaTeX compila sozinha, e o `latexdiff --flatten` acha os
  capítulos (ADR 0025);
- a estrutura gerada segue a escrita: um `.tex` por `.org`, com o mesmo
  nome;
- o que o autor escreve fica separado do que o `latexmk` lê e do que ele
  gera;
- os marcos antigos continuam a compilar e a entrar no `latexdiff`.

O LaTeX fica em `texto/latex/`, ao lado dos capítulos: o `tcc.tex`, a
classe, os estilos, as siglas, o glossário, `apendices/`, `img/`,
`refs/` e os capítulos exportados direto ali (`texto/intro.org` vira
`texto/latex/intro.tex`), sem a pasta `capitulos/`, porque a NBR
14724:2024 (4.2.2) chama as divisões do texto de seções, e o nome do
`.tex` já diz de que `.org` ele sai. O PDF vai para `texto/pdf/`, com
os auxiliares em `texto/pdf/auxiliares/`, pelo
`texto/latex/latexmkrc`, que o AUCTeX e o `latexmk -cd` leem ali; o
`texto/latexmkrc` o carrega para quem chama de `texto/`. O
`requirements.txt` e o `.venv` do estilo das listagens vão para
`texto/`, porque só a compilação os usa (decisões do autor de
2026-11-09).

Em vez de: `latex/` na raiz, a decisão de 2026-10-05 (ADR 0025); cada
pasta da raiz guarda um tipo de material, e a máquina LaTeX não se
mistura com o que o autor escreve; falha o primeiro critério.
Em vez de: o `.tex` de cada capítulo solto em `texto/`, ao lado do
`.org` (`texto/intro.tex`); o Org exporta ali sem `#+EXPORT_FILE_NAME`,
mas o `tcc.tex`, a classe e os estilos teriam de vir junto para a pasta
compilar sozinha, e o que se escreve ficaria misturado ao que o
`latexmk` lê; falha o quarto.
Em vez de: `texto/latex/capitulos/`; o `\input{capitulos/...}` e o
leiaute de antes não mudam, mas a pasta nomeia por "capítulo" o que a
norma chama de seção e acrescenta um nível que o `.org` não tem; falha
o terceiro.
Em vez de: os auxiliares soltos em `texto/latex/`, como ficavam em
`latex/`; dispensa o `out_dir` no rc, mas põe uns quinze arquivos
ignorados ao lado dos que se leem; falha o quarto.
Custo: `texto/` deixa de ter só o que o autor escreve, e a regra que
tira os ramos de código de `texto/` abre a exceção do LaTeX
(`AGENTS.md`, "Código: ramo, revisão, merge"); o `latexmk` chamado da
raiz precisa do `-r texto/latex/latexmkrc`, e o AUCTeX, do
`TeX-output-dir` do `.dir-locals.el`, para achar o PDF; quem chama o
`latexmk` com `-outdir` passa também `-auxdir`, porque o rc separa os
dois; o `bin/gerar-versao.sh`, o `bin/latexdiff-ao-vivo.sh` e o
`bin/anotar-latexdiff.py` carregam um leiaute a mais enquanto houver
marco antigo a ler, e o `anotar-latexdiff.py` escolhe os capítulos
pelos `\input` do `tcc.tex`, que agora divide a pasta com eles; a busca
do `.venv` olha também o `texto/` de cada pasta acima.

Fontes: ADR 0025, que esta decisão substitui na parte do LaTeX; NBR
14724:2024, 4.2.2, citada no `texto/latex/tcc.tex`; commit "Leva o
LaTeX do TCC para texto/latex/, ao lado dos capítulos", com o PDF
conferido igual antes e depois (59 páginas, o mesmo texto no
`pdftotext`).
