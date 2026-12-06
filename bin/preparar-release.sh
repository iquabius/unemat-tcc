#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
# preparar-release.sh — cria como rascunho, ou atualiza, a release de cada tag
# (ADR 0024), com o que o bin/gerar-versao.sh deixou em texto/pdf/versoes/.
#
#   uso:  bin/preparar-release.sh v0.9 [v0.10 ...]
#
# Título: "v0.N: <nome do marco>", a primeira linha da mensagem da tag.
# Corpo: o resto da mensagem, um parágrafo por linha (a página da
#   release mostraria as quebras de linha da tag), o primeiro no alto,
#   como abertura, e os outros em itens (até a v0.10, todos em itens),
#   com cada ADR citado numa nota de rodapé que traz o título e leva ao
#   arquivo na tag; os links dos PDFs; e o total das páginas que mudaram,
#   com as medidas, cujo detalhe por capítulo e seção abre o PDF do latexdiff
#   (bin/anotar-latexdiff.py corpo).
# Arquivos: o PDF do texto, o do latexdiff desde a tag anterior e, quando
#   alguma página mudou, o mesmo só com o resumo, as páginas alteradas e
#   as da bibliografia, que o bin/anotar-latexdiff.py paginas não gera
#   sem página alterada. Numa release que já existe, os
#   arquivos são trocados, e os que não são mais gerados (os PNGs de uma
#   versão anterior deste script) saem. A release que ainda tem PDFs de
#   nome antigo (diff-*) fica como está, porque os links para eles já
#   circulam, e se edita à mão no GitHub: o script a recusa e para, sem
#   tocar as tags seguintes.
#
# Não publica o rascunho: o autor o confere e publica no GitHub. Numa
# release já publicada, que continua publicada, o título, o corpo e os
# arquivos trocados valem na hora. A tag precisa
# estar no GitHub antes. O gh com login fica no host: de dentro do container
# (distrobox), o script se chama de novo pelo distrobox-host-exec.
set -euo pipefail

if ! command -v gh >/dev/null && command -v distrobox-host-exec >/dev/null; then
  exec distrobox-host-exec bash -lc 'cd "$1" && shift && exec "$@"' _ \
    "$PWD" "$(realpath "$0")" "$@"
fi
[ $# -ge 1 ] || { echo "uso: $0 TAG..." >&2; exit 2; }

cd "$(git rev-parse --show-toplevel)"
REPO=$(gh repo view --json nameWithOwner -q .nameWithOwner)

for tag; do
  git rev-parse -q --verify "refs/tags/$tag" >/dev/null || { echo "$tag: tag não existe" >&2; exit 1; }
  # Pela API do gh, que já tem login: o git ls-remote dependeria da chave SSH.
  gh api "repos/$REPO/git/ref/tags/$tag" >/dev/null 2>&1 ||
    { echo "$tag: a tag não está no GitHub (git push origin $tag)" >&2; exit 1; }
  base=$(git describe --tags --abbrev=0 "$tag^")
  nome=$(git tag -l --format='%(contents:subject)' "$tag")
  job=latexdiff-$base..$tag
  texto=texto/pdf/versoes/tcc-$tag.pdf
  latexdiff=texto/pdf/versoes/$job.pdf
  paginas=texto/pdf/versoes/$job-paginas
  [ -f "$texto" ] && [ -f "$latexdiff" ] ||
    { echo "$tag: faltam os PDFs; rode bin/gerar-versao.sh $tag" >&2; exit 1; }
  # A release de antes de 2026-11-07 tem os PDFs com o nome antigo
  # (diff-<base>.<tag>.pdf), e os links para eles já circulam: trocá-los
  # pelos de nome novo os apagaria. Ela se edita à mão no GitHub.
  if gh release view "$tag" --json assets -q '.assets[].name' 2>/dev/null |
      grep -q '^diff-'; then
    echo "$tag: a release tem os PDFs de nome antigo (diff-*); não os troco" >&2
    exit 1
  fi

  notas=$(mktemp)
  bin/anotar-latexdiff.py corpo "$paginas" "$tag" "$base" "$REPO" >"$notas"
  # O edit não muda o isDraft: a release fica no estado que a consulta leu.
  if estado=$(gh release view "$tag" --json isDraft \
      -q 'if .isDraft then "rascunho" else "publicada" end' 2>/dev/null); then
    gh release edit "$tag" --title "$tag: $nome" --notes-file "$notas" >/dev/null
  else
    estado=rascunho
    gh release create "$tag" --draft --verify-tag --title "$tag: $nome" --notes-file "$notas" >/dev/null
  fi
  rm -f "$notas"

  # O GitHub tira o ".." dos nomes (latexdiff-v0.8.v0.9.pdf); o rótulo diz o intervalo.
  arquivos=("$texto#Texto ($tag)" "$latexdiff#latexdiff desde $base")
  [ ! -f "$paginas.pdf" ] || arquivos+=("$paginas.pdf#latexdiff desde $base, só as páginas alteradas")
  gh release upload "$tag" --clobber "${arquivos[@]}"

  # Fica só o que acabou de subir, com o nome que o GitHub deu a cada um.
  manter=$(for a in "${arquivos[@]}"; do basename "${a%%#*}" | sed 's/\.\././g'; done)
  gh release view "$tag" --json assets -q '.assets[].name' | grep -vxF -f <(printf '%s\n' "$manter") |
    while read -r velho; do
      gh release delete-asset "$tag" "$velho" --yes
    done || true
  echo "$tag: $estado com ${#arquivos[@]} arquivos"
done
