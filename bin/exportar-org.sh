#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
# exportar-org.sh — exporta capítulos .org para .tex, body only, pelo Emacs
# com o init do usuário e o org-ref, numa chamada só do Emacs.
#
#   uso:  bin/exportar-org.sh [-o DIR] ARQUIVO.org...
#         bin/exportar-org.sh texto/intro.org texto/comparacao.org
#         bin/exportar-org.sh texto/*.org
#   -o DIR  escreve DIR/<nome>.tex em vez de latex/<nome>.tex ao lado de
#           cada .org (o mesmo destino do #+EXPORT_FILE_NAME)
#
# Body only (6º argumento do org-export-to-file) porque o tcc.tex puxa cada
# capítulo com \input; o package-initialize vem antes do init.el, que sem ele
# falha ao carregar o ergoemacs-mode. Escreve <nome>.tex.tmp e renomeia só
# no sucesso, para ninguém ler um .tex pela metade.
#
# O Emacs fica no host: de dentro do container (distrobox), o script se
# chama de novo pelo distrobox-host-exec. No --batch, as mensagens do Emacs
# vão para o stderr; no daemon (abaixo), ficam no *Messages* dele, e o
# stderr recebe o erro que o emacsclient devolve.
set -euo pipefail

if ! command -v emacs >/dev/null && command -v distrobox-host-exec >/dev/null; then
  exec distrobox-host-exec bash -lc 'cd "$1" && shift && exec "$@"' _ \
    "$PWD" "$(realpath "$0")" "$@"
fi

saida=
if [ "${1:-}" = -o ]; then saida=$(realpath "$2"); shift 2; fi
[ $# -gt 0 ] || { echo "uso: $0 [-o DIR] ARQUIVO.org..." >&2; exit 2; }

lista="" destinos=()
for f; do
  org=$(realpath "$f")
  [ -f "$org" ] || { echo "não existe: $f" >&2; exit 2; }
  tex=${saida:+$saida/$(basename "${org%.org}").tex}
  [ -n "$tex" ] || tex=$(dirname "$org")/latex/$(basename "${org%.org}").tex
  lista+=" (\"$org\" . \"$tex.tmp\")"
  destinos+=("$tex")
done

# O :trecho e o :fonte das listagens (readme.org, "Listagens de código"), do
# bin/ deste script: o .dir-locals.el também os carrega, mas pula o arquivo
# que falta, e a cópia de texto/ que o bin/dividir-texto.py exporta não tem
# bin/.
listagens=$(dirname "$(realpath "$0")")/listagens-org.el

# Com EXPORTAR_SERVIDOR=<nome>, a exportação vai ao Emacs que responde
# por esse nome de servidor ou, se nenhum responde, a um Emacs em modo
# daemon aberto com esse nome e com os mesmos arquivos do --batch, fechado
# por quem o pediu (emacsclient -s <nome>
# --eval '(kill-emacs)'): abrir o Emacs e carregar o init.el leva 1,3 s
# dos 1,6 s de uma exportação (docs/processo/tempo-da-compilacao.md), e
# o daemon faz isso uma vez. O bin/latexdiff-ao-vivo.sh o usa, com um
# nome por instância.
# Cada buffer que a exportação abre se fecha depois dela, para a próxima
# reler o .org e o .dir-locals.el do disco; o que já estava aberto no
# Emacs que exporta (o do autor, com edição por gravar) exporta como
# está e fica aberto. O listagens-org.el se recarrega a cada
# chamada, e o que muda no init.el só vale depois de o daemon fechar. Se
# o daemon não abre, a exportação cai no --batch, com o aviso no stderr.
# O enable-local-variables :all vale só durante a exportação (let, e não
# setq): no Emacs do autor, ficaria valendo para todo arquivo aberto
# depois, com as variáveis locais e o eval aceitos sem perguntar.
exportar='(progn
    (require (quote org-ref) nil t)
    (let ((enable-local-variables :all))
      (dolist (par (quote ('"$lista"')))
        (let* ((aberto (find-buffer-visiting (car par)))
               (buffer (or aberto (find-file-noselect (car par)))))
          (unwind-protect
              (with-current-buffer buffer
                (org-export-to-file (quote latex) (cdr par) nil nil nil t))
            (unless aberto
              (with-current-buffer buffer (set-buffer-modified-p nil))
              (kill-buffer buffer))))))
    t)'
servidor=${EXPORTAR_SERVIDOR:-}
if [ -n "$servidor" ] && ! emacsclient -s "$servidor" --eval t >/dev/null 2>&1; then
  partida=$(mktemp)
  if ! emacs -q --daemon="$servidor" -l ~/.config/emacs/early-init.el \
       --eval '(package-initialize)' -l ~/.config/emacs/init.el \
       >"$partida" 2>&1 </dev/null; then
    echo "exportar-org.sh: o Emacs do servidor $servidor não abriu; exporto pelo --batch" >&2
    tail -5 "$partida" >&2
    servidor=
  fi
  rm -f "$partida"
fi
if [ -n "$servidor" ]; then
  emacsclient -s "$servidor" --eval "(progn (load \"$listagens\" nil t) $exportar)" >/dev/null
else
  emacs --batch -l ~/.config/emacs/early-init.el --eval '(package-initialize)' \
    -l ~/.config/emacs/init.el -l "$listagens" --eval "$exportar"
fi

for tex in "${destinos[@]}"; do
  mv "$tex.tmp" "$tex"
  echo "exportado: $tex"
done
