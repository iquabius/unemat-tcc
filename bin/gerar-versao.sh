#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
# gerar-versao.sh — PDF do texto de um commit ou tag e PDF do latexdiff
# desde a versão anterior, compilados dos fontes commitados, sem tocar a
# árvore.
#
#   uso:  bin/gerar-versao.sh [--sem-latexdiff] REF [BASE]
#         bin/gerar-versao.sh v0.9          # tcc-v0.9.pdf e latexdiff-v0.8..v0.9.pdf
#         bin/gerar-versao.sh v0.9 v0.5     # latexdiff de um intervalo maior
#         bin/gerar-versao.sh HEAD          # tcc-<hash>.pdf e latexdiff-<tag anterior>..<hash>.pdf
#   BASE  padrão: a tag anterior a REF (git describe); sem tag anterior,
#         só o PDF do texto.
#   PDFs: texto/pdf/versoes/tcc-<nome>.pdf, latexdiff-<base>..<nome>.pdf e, quando
#         alguma página mudou, o mesmo PDF só com o resumo, as páginas alteradas e as da bibliografia,
#         latexdiff-<base>..<nome>-paginas.pdf, em que
#         <nome> é a tag, se REF for exatamente uma, ou o hash curto.
#
# Cada versão é extraída com git archive em texto/pdf/build/<nome>/fonte/ e
# compilada ali, no diretório do tcc.tex dela (texto/latex/; latex/ nas
# versões de antes de 2026-11-09, e a raiz até a v0.9), com os auxiliares do
# latexmk em aux-*/. Os .tex dos capítulos
# vêm do próprio commit, como foram exportados na época: o Emacs não entra.
# O .tex marcado sai do bin/latexdiff-tcc.sh, entre os tcc.tex achatados das
# duas versões, e se compila na árvore de REF (refs.bib, figuras e classe de REF).
# SOURCE_DATE_EPOCH é a data do commit de REF, que vai para os metadados do
# PDF.
#
# O TeX Live fica no host: de dentro do container (distrobox), o script se
# chama de novo pelo distrobox-host-exec.
set -euo pipefail

if ! command -v latexmk >/dev/null && command -v distrobox-host-exec >/dev/null; then
  exec distrobox-host-exec bash -lc 'cd "$1" && shift && exec "$@"' _ \
    "$PWD" "$(realpath "$0")" "$@"
fi

latexdiff=sim
if [ "${1:-}" = --sem-latexdiff ]; then latexdiff=; shift; fi
[ $# -ge 1 ] && [ $# -le 2 ] || { echo "uso: $0 [--sem-latexdiff] REF [BASE]" >&2; exit 2; }

cd "$(git rev-parse --show-toplevel)"
RC=; [ -f texto/latex/latexmkrc ] && RC=$PWD/texto/latex/latexmkrc
SAIDA=texto/pdf/versoes
BUILD=texto/pdf/build
# Só o que a compilação lê: o código (interfaces-graficas/, antes
# implementacoes/ e casos/), docs/ e .beads/ ficam de fora. O latex/ é do
# leiaute de antes de 2026-11-09, e os quatro últimos, do leiaute até a
# v0.9, com o tcc.tex na raiz (ADR 0025).
CAMINHOS=(latex texto tcc.tex tex pos fig refs.bib)
# Commits que só consertam a compilação, aplicados às versões anteriores a
# eles: o texto não muda. e45ecd1: o estilo "rtt" do Pygments, que não
# existe, para "rrt"; sem ele, o minted para a compilação de 2020.
CONSERTOS=(e45ecd1)
# A capa e a folha de rosto mostram, no lugar do ano, o prefixo, a versão (ou
# o intervalo, no PDF do latexdiff), o nome do marco e a data dele (DD/MM/AAAA). O
# ano entra só na versão aceita pela banca: as tags v1.x e seguintes ficam com
# o \ano do tcc.tex.
PREFIXO="U Boneque"

nome() {  # a tag exata do commit, ou o hash curto
  git describe --tags --exact-match "$1" 2>/dev/null || git rev-parse --short "$1"
}

principal() {  # o tcc.tex do commit $1, no leiaute dele
  local c
  for c in texto/latex/tcc.tex latex/tcc.tex; do
    git cat-file -e "$1:$c" 2>/dev/null && { echo "$c"; return; }
  done
  echo tcc.tex
}

bib() {  # o refs.bib do commit $1
  if git cat-file -e "$1:texto/refs.bib" 2>/dev/null; then echo texto/refs.bib; else echo refs.bib; fi
}

extrair() {  # extrai o commit $1 em $BUILD/<nome>/fonte, se ainda não estiver
  local commit dir
  commit=$(git rev-parse "$1^{commit}")
  dir=$BUILD/$(nome "$1")/fonte
  mkdir -p "$BUILD"
  # Com várias versões em paralelo, a base do latexdiff de uma é a versão
  # nova de outra: a trava impede que as duas extraiam na mesma pasta ao
  # mesmo tempo.
  exec 9>"$BUILD/.$(nome "$1").lock"
  flock 9
  if [ "$(cat "$dir/.commit" 2>/dev/null)" != "$commit" ]; then
    rm -rf "$dir" && mkdir -p "$dir"
    local presentes=()
    for c in "${CAMINHOS[@]}"; do
      git cat-file -e "$commit:$c" 2>/dev/null && presentes+=("$c")
    done
    git archive "$commit" "${presentes[@]}" | tar -x -C "$dir"
    for c in "${CONSERTOS[@]}"; do
      git merge-base --is-ancestor "$c" "$commit" ||
        git show --format= "$c" | git apply --directory="$dir"
    done
    echo "$commit" >"$dir/.commit"
  fi
  flock -u 9
  echo "$dir"
}

capa() {  # capa VERSÃO: o código que põe "PREFIXO VERSÃO --- nome --- data" no lugar do ano
  local rotulo="$PREFIXO $1" marco data
  case $REF_NOME in v[1-9]*) return 0 ;; esac
  marco=$(git tag -l --format='%(contents:subject)' "$REF_NOME" 2>/dev/null |
    sed 's/[\\{}$&#^_%~]/\\&/g')
  # A data da tag, que é a do commit que ela marca (ADR 0024), ou a do commit.
  data=$(git for-each-ref --format='%(taggerdate:format:%d/%m/%Y)' "refs/tags/$REF_NOME")
  [ -n "$data" ] || data=$(git log -1 --format=%cd --date=format:%d/%m/%Y "$REF_NOME")
  # A mensagem da v0.1 diz só "v0.1": o nome que repete a tag não entra.
  [ -z "$marco" ] || [ "$marco" = "$REF_NOME" ] || rotulo+=" --- $marco"
  rotulo+=" --- $data"
  printf '\\AtBeginDocument{\\def\\ano#1{}\\expandafter\\def\\csname @ano\\endcsname{%s}}' "$rotulo"
}

compilar() {  # compilar DIR ARQUIVO.tex AUX [PRETEX] [MOTOR]: compila DIR/ARQUIVO.tex com saída em DIR/AUX
  # MOTOR: pdflatex (o padrão) ou lualatex, que o latexmk pede como -pdf e
  # -lualatex.
  local dir=$1 tex=$2 aux=$3 pre=${4:-} opcao=-pdf job
  [ "${5:-pdflatex}" = lualatex ] && opcao=-lualatex
  job=$(basename "${2%.tex}")
  # -g: o latexmk não vê mudança no -usepretex e daria a versão por feita.
  # -r: o texto/latex/latexmkrc deste checkout, que põe o .venv no
  # PYTHONPATH do latexminted, também na árvore de um commit que ainda não
  # tem o seu (na que tem, o latexmk lê os dois, e o site-packages entra duas
  # vezes). -auxdir junto do -outdir: o rc põe os auxiliares noutra pasta.
  if ! (cd "$dir" && latexmk "$opcao" -g -pvc- -view=none -shell-escape \
          ${RC:+-r "$RC"} ${pre:+"-usepretex=$pre"} \
          -interaction=nonstopmode -halt-on-error -outdir="$aux" -auxdir="$aux" "$tex" \
          >"$aux.latexmk.log" 2>&1 </dev/null); then
    echo "compilação falhou: $dir/$aux.latexmk.log e $dir/$aux/$job.log" >&2
    return 1
  fi
  local indefinidas
  indefinidas=$(grep -a -o "Citation '[^']*'" "$dir/$aux/$job.log" | sort -u | tr '\n' ' ' || true)
  [ -z "$indefinidas" ] || echo "aviso: citações indefinidas em $job: $indefinidas" >&2
}

REF_NOME=$(nome "$1")
export SOURCE_DATE_EPOCH FORCE_SOURCE_DATE=1
SOURCE_DATE_EPOCH=$(git log -1 --format=%ct "$1")
mkdir -p "$SAIDA"

novo=$(extrair "$1")
REF_MAIN=$(principal "$1")
novo_tex=$novo/$(dirname "$REF_MAIN")  # onde o tcc.tex de REF está
compilar "$novo_tex" tcc.tex aux-tcc "$(capa "$REF_NOME")"
cp "$novo_tex/aux-tcc/tcc.pdf" "$SAIDA/tcc-$REF_NOME.pdf"
echo "texto: $SAIDA/tcc-$REF_NOME.pdf"

[ -n "$latexdiff" ] || exit 0
if [ $# -eq 2 ]; then
  base_ref=$2
elif ! base_ref=$(git describe --tags --abbrev=0 "$1^" 2>/dev/null); then
  echo "sem tag anterior a $REF_NOME: só o PDF do texto" >&2
  exit 0
fi
BASE_NOME=$(nome "$base_ref")
base=$(extrair "$base_ref")

job=latexdiff-$BASE_NOME..$REF_NOME
# O .tex marcado se monta numa cópia da árvore de REF, porque as âncoras do
# anotar-latexdiff.py entram nos .tex dos capítulos.
dir=$BUILD/$REF_NOME/$job
rm -rf "$dir" && mkdir -p "$dir"
(cd "$novo" && cp -r "${CAMINHOS[@]}" "$OLDPWD/$dir/" 2>/dev/null) || true
dir_tex=$dir/$(dirname "$REF_MAIN")  # o $job.tex se compila ao lado do tcc.tex
bin/anotar-latexdiff.py ancorar . "$base_ref" "$1" "$dir" "$REF_MAIN"
# O fundo das mudanças é do lua-ul (bin/latexdiff-tcc.sh, "Fundo das
# mudanças"): no LuaLaTeX quando a classe do marco compila nele; a dos
# marcos de antes de 2026-11-12 só compila no pdflatex, com as marcas do
# estilo UNDERLINE.
# A classe ausente no marco também fica no pdflatex. O latexdiff-tcc.sh
# recebe o motor, em que o filtro das figuras confere o .tex.
motor=pdflatex
if grep -q 'ifLuaTeX' "$dir_tex/unemat-comp.cls" 2>/dev/null; then
  motor=lualatex
fi
bin/latexdiff-tcc.sh "$base/$(principal "$base_ref")" "$dir/$REF_MAIN" "$motor" \
  >"$dir_tex/$job.tex" 2>"$dir/latexdiff.log" ||
  { echo "latexdiff falhou: $dir/latexdiff.log" >&2; exit 1; }
bin/anotar-latexdiff.py montar "$dir_tex/$job.tex"
# A citação apagada continua no PDF, na marca do \DIFdel, mas a chave pode
# ter saído do refs.bib de REF: o refs.bib de BASE entra como segundo
# arquivo, e o biber fica com a primeira entrada de cada chave repetida.
cp "$base/$(bib "$base_ref")" "$dir_tex/refs-$BASE_NOME.bib"
sed -i "s|^\\\\addbibresource{[^}]*}|&\\\\addbibresource{refs-$BASE_NOME.bib}|" "$dir_tex/$job.tex"
# Duas compilações: a primeira grava no .aux a página e a seção de cada
# âncora e o número de páginas do resumo (\difresumo); com elas, o resumo
# agrupa os links por página e seção e monta a tabela por lugar. O resumo
# tem numeração romana e devolve a página 1 à capa, então os números
# impressos não mudam da primeira para a segunda; a página física muda,
# porque o resumo cresce, e os links da tabela vão pela posição depois do
# resumo (o PREAMBULO do bin/anotar-latexdiff.py).
bin/anotar-latexdiff.py resumo "$dir_tex" aux "$job" "$BASE_NOME" "$REF_NOME"
pre=$(capa "$BASE_NOME..$REF_NOME")
compilar "$dir_tex" "$job.tex" aux "$pre" "$motor"
bin/anotar-latexdiff.py resumo "$dir_tex" aux "$job" "$BASE_NOME" "$REF_NOME"
compilar "$dir_tex" "$job.tex" aux "$pre" "$motor"
cp "$dir_tex/aux/$job.pdf" "$SAIDA/$job.pdf"
echo "latexdiff: $SAIDA/$job.pdf"
# Um terceiro PDF, só com o resumo, as páginas com marca do latexdiff e as da
# bibliografia, para
# ler o que mudou sem rolar o PDF inteiro; os links do resumo continuam.
bin/anotar-latexdiff.py paginas "$dir_tex" aux "$job" "$SAIDA/$job.pdf" "$SAIDA/$job-paginas"
