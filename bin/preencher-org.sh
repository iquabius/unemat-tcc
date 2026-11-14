#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
# preencher-org.sh — o formatador dos capítulos, como o prettier do código: o M-q
# do Org em cada parágrafo (bin/preencher-org.el), em emacs -Q, com as travas de lá.
#
#   uso:  bin/preencher-org.sh ARQUIVO.org...          escreve
#         bin/preencher-org.sh --check ARQUIVO.org...  só confere
#         bin/preencher-org.sh --editado ARQUIVO       escreve, se for capítulo
#         bin/preencher-org.sh --staged                confere o índice (pre-commit)
#
# Só os capítulos de bin/preencher-org-capitulos.txt, pelo caminho a partir da
# raiz do repositório: outro arquivo sai com 64, salvo no --editado, que o ignora,
# porque o hook do agente passa por ali toda edição. Sai com 0, com 1 se há arquivo
# por preencher e com 2 se uma trava recusou um arquivo, que fica como estava.
#
# O --staged lê a versão do índice, que pode ser outra que a da árvore, e não
# escreve: o commit grava o que foi revisado. Fica de fora o commit que conclui um
# merge: o trecho resolvido à mão só se confere no commit seguinte do capítulo.
# Ele diz os comandos do preenchimento e da exportação, porque o .tex muda com as
# quebras, mas não recusa o .org sem o .tex, que o latexdiff ao vivo só avisa.
#
# Sem Emacs, o --editado e o --staged avisam e saem com 0, porque o que só mantém a
# largura não pode travar o trabalho de quem não o tem.
#
# O Emacs fica no host: de dentro do container (distrobox), o script o chama pelo
# distrobox-host-exec, que não leva o ambiente; por isso o --staged lê o índice
# aqui, com o GIT_INDEX_FILE do commit, e passa ao host uma cópia.
set -euo pipefail

BIN=$(dirname "$(realpath "$0")")
EL=$BIN/preencher-org.el
mapfile -t CAPITULOS <"$BIN/preencher-org-capitulos.txt"

emacs_lote() {
  if command -v emacs >/dev/null; then
    emacs -Q --batch -l "$EL" -f preencher-org-lote "$@"
  else
    distrobox-host-exec bash -lc 'cd "$1" && shift && exec "$@"' _ "$PWD" \
      emacs -Q --batch -l "$EL" -f preencher-org-lote "$@"
  fi
}

tem_emacs() {
  command -v emacs >/dev/null ||
    { command -v distrobox-host-exec >/dev/null &&
      distrobox-host-exec bash -lc 'command -v emacs' >/dev/null 2>&1; }
}

capitulo() {
  local raiz rel
  raiz=$(git -C "$(dirname "$1")" rev-parse --show-toplevel 2>/dev/null) || return 1
  rel=$(realpath --relative-to="$raiz" "$1")
  [[ " ${CAPITULOS[*]} " == *" $rel "* ]]
}

conferir_indice() {
  git rev-parse -q --verify MERGE_HEAD >/dev/null && exit 0
  local mudados=() f saida=0 raiz copia
  raiz=$(git rev-parse --show-toplevel)
  cd "$raiz"
  while IFS= read -r f; do mudados+=("$f"); done < <(
    git diff --cached --name-only --diff-filter=ACMR -- "${CAPITULOS[@]}")
  [ ${#mudados[@]} -gt 0 ] || exit 0
  if ! tem_emacs; then
    echo "preencher-org: sem Emacs, os capítulos não foram conferidos" >&2
    exit 0
  fi
  copia=$(mktemp -d "$(git rev-parse --path-format=absolute --git-common-dir)/preencher.XXXXXX")
  trap 'rm -rf "$copia"' EXIT
  for f in "${mudados[@]}"; do git show ":$f" >"$copia/$(basename "$f")"; done
  emacs_lote --check --base "$raiz/texto" "$copia"/*.org 2>"$copia/erros" || saida=$?
  [ "$saida" -eq 0 ] && exit 0
  grep -E '^(por preencher|recusado): ' "$copia/erros" | sed "s|$copia/|texto/|" >&2 ||
    cat "$copia/erros" >&2
  case $saida in
    1) echo "Preencha e exporte o que for deste commit, e ponha nele o .org e o .tex:" >&2
       echo "  bin/preencher-org.sh ${mudados[*]}" >&2
       echo "  bin/exportar-org.sh ${mudados[*]}" >&2 ;;
    2) echo "O preenchimento mudaria o trecho recusado: reescreva a frase." >&2 ;;
  esac
  exit "$saida"
}

case ${1:-} in
  --staged) conferir_indice ;;
  --editado)
    capitulo "$2" || exit 0
    if ! tem_emacs; then
      echo "preencher-org: sem Emacs, $2 não foi preenchido" >&2
      exit 0
    fi
    emacs_lote "$(realpath "$2")"
    ;;
  *)
    opcoes=()
    if [ "${1:-}" = --check ]; then opcoes=(--check); shift; fi
    [ $# -gt 0 ] || { echo "uso: $0 [--check] ARQUIVO.org... | --editado ARQUIVO | --staged" >&2; exit 64; }
    for f; do
      capitulo "$f" || { echo "$0: não é capítulo: $f" >&2; exit 64; }
    done
    emacs_lote "${opcoes[@]}" "$@"
    ;;
esac
