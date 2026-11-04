#!/usr/bin/env bash
# preencher-org.sh — o formatador dos capítulos, como o prettier do código: o M-q
# do Org em cada parágrafo (bin/preencher-org.el), em emacs -Q, com as travas de lá.
#
#   uso:  bin/preencher-org.sh ARQUIVO.org...          escreve
#         bin/preencher-org.sh --check ARQUIVO.org...  só confere
#
# Só os capítulos de bin/preencher-org-capitulos.txt, pelo caminho a partir da
# raiz do repositório: outro arquivo sai com 64. Sai com 0, com 1 se há arquivo
# por preencher e com 2 se uma trava recusou um arquivo, que fica como estava.
#
# O Emacs fica no host: de dentro do container (distrobox), o script o chama pelo
# distrobox-host-exec.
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

capitulo() {
  local raiz rel
  raiz=$(git -C "$(dirname "$1")" rev-parse --show-toplevel 2>/dev/null) || return 1
  rel=$(realpath --relative-to="$raiz" "$1")
  [[ " ${CAPITULOS[*]} " == *" $rel "* ]]
}

opcoes=()
if [ "${1:-}" = --check ]; then opcoes=(--check); shift; fi
[ $# -gt 0 ] || { echo "uso: $0 [--check] ARQUIVO.org..." >&2; exit 64; }
for f; do
  capitulo "$f" || { echo "$0: não é capítulo: $f" >&2; exit 64; }
done
emacs_lote "${opcoes[@]}" "$@"
