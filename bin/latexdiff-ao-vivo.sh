#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
# latexdiff-ao-vivo.sh — PDF com o latexdiff de BASE contra a árvore de trabalho,
# refeito a cada mudança em texto/*.org, texto/*.setup, texto/codigo/ (com
# as subpastas, menos a que é um link para outra pasta e o arquivo cujo
# nome começa por ponto, no codigo()), texto/refs.bib ou no que a
# compilação lê de texto/latex/, não sai de um .org e tem uma das formas de
# nome da latex_sem_org(), abaixo.
# Roda no host (Emacs + TeX Live).
#
#   uso:   bin/latexdiff-ao-vivo.sh [REPO] [BASE]  (padrão: diretório atual, HEAD)
#          BASE é o commit contra o qual se compara: HEAD mostra o que
#          ainda não foi commitado (e o capítulo commitado sem o .tex
#          reexportado, abaixo), e acompanha os commits (abaixo), como
#          o nome de um ramo acompanha a ponta dele; um sha ou uma tag
#          fica parado e mostra o trabalho de um bloco, tarefa ou branch
#          inteiros.
#   parar: Ctrl-C, ou de outro terminal: pkill -f '[b]in/latexdiff-ao-vivo.sh'
#          (no meio de uma compilação, o script sai quando ela termina, e
#          até lá a instância nova sai com 1)
#   PDF:   REPO/texto/pdf/ao-vivo/latexdiff-ao-vivo.pdf, aberto no Evince
#   VIEW=none latexdiff-ao-vivo.sh  não abre o Evince (abra o PDF à mão)
#   SEGUIR=none latexdiff-ao-vivo.sh  não leva o Evince à edição
#
# A cada compilação que dá PDF depois de uma compilação sem erro, desde a
# partida ou desde a última troca da BASE, leva o Evince (SyncTeX, pelo
# D-Bus) à primeira linha acrescentada ao .tex do latexdiff que não começa
# por %, desde a última compilação sem erro, se a janela do PDF está
# aberta: o gancho pede o salto ao copiar o primeiro PDF de passada do
# LuaLaTeX (compilar()); se o gancho não o pede, o salto se pede ao fim
# da compilação (seguir()); nos dois casos, ele sai 1,5 s depois do
# pedido; sem essa linha, o Evince fica onde está.
#
# Com BASE em HEAD, o commit de uma passada leva a BASE ao HEAD novo: o laço
# confere o HEAD (ou a ponta do ramo) a cada volta, com 0,2 s de
# pausa entre elas, e, quando um commit
# muda a árvore do texto/latex/, extrai de novo base/, refaz novo/ a partir
# da árvore e recompila, sem reabrir o Evince nem levá-lo a lugar nenhum. Só
# o texto/latex/ conta (ou o latex/ de uma BASE antiga, abaixo), porque
# é o que base/ guarda: os .org entram pelos
# .tex exportados que o commit leva junto, e o refs.bib, que o latexdiff
# não compara, a compilação lê da árvore. Commit que não muda essa pasta
# deixa a BASE onde está. Uma BASE de 19ab817d (2026-10-05)
# até o pai de 909de538 (2026-11-09) tem o LaTeX em latex/, com os
# capítulos em latex/capitulos/: base/latex/ guarda a pasta de cada
# commit, e o latexdiff --flatten acha os capítulos pelos \input do
# tcc.tex dela. O commit que muda o .org de um capítulo, ou o código ou
# o .setup que ele puxa, sem o .tex dele não tira a marca do que entrou,
# porque o .tex da BASE continua velho; do .org, o script avisa.
#
# Compila em ao-vivo/build/ e copia o PDF para latexdiff-ao-vivo.pdf quando
# uma passada do LuaLaTeX termina sem erro e deixa o .synctex.gz, pelo
# gancho, e, ao fim da compilação sem erro, quando o de build/ é mais novo
# que ele ou ele não existe (compilar()): um .org que não
# exporta ou um refs.bib quebrado deixam no Evince o último PDF bom, que
# volta se a falha vem depois de uma passada; sem latexdiff-ao-vivo.pdf
# de antes, a falha tira o da passada. No repositório, só escreve
# em texto/pdf/ao-vivo/ (os .tex exportados vão para ao-vivo/novo/latex/,
# e os texto/latex/*.tex da árvore ficam intocados) e, pelo Python, o
# bytecode dos módulos que os filtros carregam (o bin/saida_do_latexdiff.py,
# o bin/marcar-quebras.py, que o bin/movida-no-latexdiff.py carrega, e o
# bin/figura-no-latexdiff.py, que o bin/listagem-no-latexdiff.py, o
# bin/par-no-latexdiff.py e o bin/tabela-no-latexdiff.py carregam) em
# bin/__pycache__/, fora do git.
# Fora dele, o
# bin/latexdiff-tcc.sh e o bin/figura-no-latexdiff.py trabalham em
# pastas temporárias, que apagam ao sair.
set -euo pipefail

REPO=$(realpath "${1:-$PWD}")
AQUI=$(dirname "$(realpath "$0")")  # o bin/ deste script, com o rc do gancho
BASE=$(git -C "$REPO" rev-parse --short "${2:-HEAD}")
# O que base_andou() acompanha: HEAD, o nome completo de um ramo, ou nada
# para um sha ou uma tag. CABECA é o último commit visto dele.
ACOMPANHA=${2:-HEAD}
if [ "$ACOMPANHA" != HEAD ]; then
  ACOMPANHA=$(git -C "$REPO" rev-parse --symbolic-full-name "$ACOMPANHA")
  case $ACOMPANHA in refs/heads/* | refs/remotes/*) ;; *) ACOMPANHA= ;; esac
fi
CABECA=$(git -C "$REPO" rev-parse "$BASE")

# A pasta do LaTeX no commit $1: texto/latex, ou latex antes de 909de538
# (2026-11-09).
pasta_tex() {
  local p
  for p in texto/latex latex; do
    git -C "$REPO" cat-file -e "$1:$p/tcc.tex" 2>/dev/null && { echo "$p"; return; }
  done
  return 1
}

p=$(pasta_tex "$BASE") || { echo "$BASE não tem texto/latex/tcc.tex nem latex/tcc.tex" >&2; exit 1; }
ARVORE_BASE=$(git -C "$REPO" rev-parse "$BASE:$p")
FALHOU_EM=  # o commit da última troca da BASE que falhou
OUT=$REPO/texto/pdf/ao-vivo
BUILD=$OUT/build
JOB=latexdiff-ao-vivo
# O motor de compilar(), que o filtro das figuras também usa para conferir
# o .tex: o fundo das mudanças é do lua-ul (bin/latexdiff-tcc.sh, "Fundo
# das mudanças").
MOTOR=lualatex
PDF=$OUT/$JOB.pdf
# O .tex do último PDF bom, sem os rótulos sorteados, para linha_nova().
ANTERIOR=$OUT/$JOB.tex.anterior
SALTOU=$OUT/saltou  # o gancho já pediu o salto nesta compilação
# O PDF de antes da compilação, com o .synctex.gz, para devolver_bom().
# A pasta existe só enquanto a volta dele está pendente: o compilar() a
# publica inteira (por mv) antes do latexmk, e ela sai no fim sem erro e
# depois da volta. O nome não é o bom/ das versões de antes do script, que
# ficava depois de toda compilação.
BOM=$OUT/bom-guardado

tirar_bom() {
  # Tira bom-guardado/ de uma vez, por mv: o kill -9 no meio do rm -rf
  # deixaria a pasta sem o PDF, e a volta leria nela que não havia PDF
  # antes da compilação e tiraria do Evince o PDF bom. Sai com 1 quando não
  # a tira (o rm do bom-guardado.velho/ ou o mv falham); o
  # bom-guardado.velho/ que não sai depois do mv, a vez seguinte tira.
  rm -rf "$BOM.velho" && mv "$BOM" "$BOM.velho" || return 1
  rm -rf "$BOM.velho" || true
}

devolver_bom() {
  # Devolve ao Evince o PDF de antes da compilação, guardado em
  # bom-guardado/ com o .synctex.gz. O par volta inteiro, também com o PDF
  # igual (o gancho pode ter trocado o .synctex.gz e falhado no PDF); sem o
  # .synctex.gz guardado, sai o da passada, que não é o do PDF de antes, e
  # sem PDF guardado (não havia PDF antes), sai o da passada. O salto
  # atrasado do gancho só sai se encontra a marca, que esta função apaga
  # antes de devolver o PDF de antes. Sai com 1 se uma cópia
  # ou uma remoção falha, e então a pasta fica, para a volta se tentar de
  # novo.
  rm -f "$SALTOU" || return 1
  if [ ! -f "$BOM/$JOB.pdf" ]; then
    rm -f "$PDF" "$OUT/$JOB.synctex.gz" || return 1
  else
    if [ -f "$BOM/$JOB.synctex.gz" ]; then
      cp -p "$BOM/$JOB.synctex.gz" "$OUT/$JOB.synctex.gz" || return 1
    else
      rm -f "$OUT/$JOB.synctex.gz" || return 1
    fi
    cmp -s "$BOM/$JOB.pdf" "$PDF" ||
      { cp -p "$BOM/$JOB.pdf" "$PDF.tmp" && mv "$PDF.tmp" "$PDF"; } || return 1
  fi
  tirar_bom
}

# O Ctrl-C ou o TERM que para uma compilação depois de uma passada deixaria
# no Evince o PDF dela, com a bibliografia de antes se o biber ainda ia
# rodar, e a próxima compilação o guardaria como o último bom. Com a volta
# pendente (bom-guardado/ existe), a saída do script (trap EXIT, abaixo),
# a partida seguinte, que cobre o kill -9 ao grupo, e o começo de cada
# compilação devolvem o PDF de antes. Com o trap de INT e TERM, o bash que recebe o
# TERM espera o latexmk terminar, e o PDF de antes volta mesmo que a
# compilação tenha dado certo: a próxima execução refaz o PDF. A pasta
# guarda em dono o PID do script que a montou e o início dele (inicio_de()),
# e outra instância não mexe nela enquanto esse processo vive. A que parte
# logo depois do pkill, com a velha ainda esperando o latexmk, devolveria
# e tiraria a volta da velha, cujo latexmk ainda publica passadas; a saída
# da velha devolveria e tiraria a volta da nova, e a nova, numa falha
# depois de uma passada, tiraria o PDF do Evince. Sai com 1 se a volta
# falha ou se o dono, outra instância, vive.
devolver_se_parou() {
  [ -d "$BOM" ] || return 0
  local dono='' pid='' inicio=''
  [ ! -f "$BOM/dono" ] || dono=$(cat "$BOM/dono")
  read -r pid inicio <<<"$dono" || true
  if [ -n "$pid" ] && [ "$pid" != "$$" ] && [ -n "$inicio" ] &&
     [ "$(inicio_de "$pid")" = "$inicio" ]; then
    echo "[$(hora)] a instância $pid ainda vive, com a volta pendente em $BOM; espere ela sair"
    return 1
  fi
  echo "[$(hora)] a compilação anterior não terminou; devolvo ao Evince o PDF de antes dela"
  devolver_bom || { echo "[$(hora)] não devolvi o PDF de antes, que fica em $BOM"; return 1; }
}

hora() { date +%T; }

# O início do processo, em tiques desde o boot (o campo 22 do
# /proc/<pid>/stat, o 20.º depois do nome entre parênteses): o par com o
# PID só se repete se o processo que reaproveita o PID começa no mesmo
# tique. Vazio se o processo não existe.
inicio_de() {
  local s
  s=$(cat "/proc/$1/stat" 2>/dev/null) || return 0
  s=${s##*) }
  set -- $s
  echo "${20}"
}

cd "$REPO"
CAPITULOS=$OUT/novo/latex
# A volta antes da limpeza: a instância que sai com 1 não apaga o novo/
# nem o .tex.anterior da velha, que ainda vive.
devolver_se_parou || exit 1
rm -rf "$OUT/novo" "$ANTERIOR" "$OUT/bom"  # o bom/ das versões de antes do script
# A instância parada no meio do lualatex (Ctrl-C ou timeout, que matam o
# grupo) pode deixar o .aux pela metade em build/, e o lualatex seguinte
# para nele até alguém o apagar. O compilar() tira a marca compilado antes
# do latexmk e a põe de novo quando ele termina, com sucesso ou não, salvo
# quando o script sai por um sinal: o .aux sem a marca vem de uma
# compilação que não terminou ou que um sinal parou, ou de um script de
# antes da marca, e build/ se refaz do zero.
if [ -e "$BUILD/$JOB.aux" ] && [ ! -e "$BUILD/compilado" ]; then
  echo "a compilação anterior parou no meio; refaço $BUILD do zero"
  rm -rf "$BUILD"
fi
mkdir -p "$OUT/novo" "$BUILD"

# Versão antiga: os fontes TeX do commit BASE, extraídos de novo quando
# base_andou() a move. O latexdiff --flatten resolve os \input pelo
# diretório de cada tcc.tex, por isso base e novo reproduzem a pasta do
# LaTeX inteira, em latex/. Extrai em base.tmp/ e só troca no sucesso, para
# a falha da extração não deixar o latexdiff ao vivo sem a versão antiga.
extrair_base() {
  local p
  p=$(pasta_tex "$1") &&
    rm -rf "$OUT/base.tmp" && mkdir -p "$OUT/base.tmp/latex" &&
    git archive "$1:$p" | tar -x -C "$OUT/base.tmp/latex" &&
    rm -rf "$OUT/base" && mv "$OUT/base.tmp" "$OUT/base"
}
extrair_base "$BASE"

# O .tex que a exportação faz do capítulo $1 (texto/<nome>.org):
# texto/latex/<nome>.tex. É a regra que liga o .org ao .tex, aqui e em
# latex_sem_org(), novo_da_arvore() e avisar_sem_tex(). O
# bin/exportar-org.sh tira o nome do realpath do .org, que dá o mesmo
# <nome> salvo no .org que é um link para um arquivo de outro nome.
tex_de() { echo "texto/latex/$(basename "${1%.org}").tex"; }

avisar_sem_tex() {
  # Avisa de cada .org de capítulo que mudou de $1 para $2 sem o .tex dele:
  # o que entrou nele continua marcado. O for parte no espaço o nome do
  # .org, e o capítulo com espaço no nome pode sair num aviso por pedaço,
  # mesmo quando o .tex dele mudou junto.
  local org
  for org in $(git diff --name-only "$1" "$2" -- ':(glob)texto/*.org'); do
    if git diff --quiet "$1" "$2" -- "$(tex_de "$org")"; then
      echo "[$(hora)] $org mudou até $(git rev-parse --short "$2") sem o .tex; o que entrou nele continua marcado"
    fi
  done
}

base_andou() {
  # Leva a BASE ao commit novo do que ela acompanha quando a pasta do LaTeX
  # dele (pasta_tex()) muda, e põe em orgs, por novo_da_arvore(), os .org
  # a exportar. O commit
  # se lê uma vez só, para o que chega no meio não separar a árvore
  # conferida da extraída. A BASE só passa ao commit novo no fim, depois da
  # extração e do novo_da_arvore(): a troca que falha esquece a árvore da
  # BASE, porque base/ pode já ser a do commit novo, e se tenta de novo na
  # volta seguinte, mesmo que o commit volte a ser o anterior, e refaz
  # base/ e novo/; a falha se anuncia quando o commit não é o da última
  # falha (FALHOU_EM). Sem o .tex anterior, linha_nova() não dá linha, e o
  # Evince não vai ao que só perdeu a marca.
  local cabeca arvore p
  [ -n "$ACOMPANHA" ] || return 1
  cabeca=$(git rev-parse -q --verify "$ACOMPANHA") || return 1
  [ "$cabeca" != "$CABECA" ] || [ -z "$ARVORE_BASE" ] || return 1
  p=$(pasta_tex "$cabeca") || return 1
  arvore=$(git rev-parse -q --verify "$cabeca:$p") || return 1
  if [ "$arvore" = "$ARVORE_BASE" ]; then
    avisar_sem_tex "$CABECA" "$cabeca"
    CABECA=$cabeca
    return 1
  fi
  if ! { extrair_base "$cabeca" && novo_da_arvore; } 2>"$OUT/troca.log"; then
    [ "$cabeca" = "$FALHOU_EM" ] ||
      echo "[$(hora)] a troca da BASE para $(git rev-parse --short "$cabeca") falhou; tento de novo a cada volta. Ver $OUT/troca.log"
    FALHOU_EM=$cabeca
    ARVORE_BASE=
    return 1
  fi
  avisar_sem_tex "$CABECA" "$cabeca"
  CABECA=$cabeca
  BASE=$(git rev-parse --short "$cabeca")
  ARVORE_BASE=$arvore
  rm -f "$ANTERIOR"
  echo "[$(hora)] BASE agora é $BASE (${ACOMPANHA#refs/*/} andou)"
}

# A exportação vai a um Emacs em modo daemon, aberto pelo
# bin/exportar-org.sh na primeira e fechado na saída deste script, para
# não carregar o init.el a cada edição; o nome leva o PID, para duas
# instâncias (a do checkout principal e a de uma worktree) não dividirem
# o mesmo Emacs; se o daemon não abre, o bin/exportar-org.sh exporta pelo
# --batch. O daemon que ainda não responde (o Ctrl-C no meio da
# partida dele) sai pelo pkill do nome. Se o script morre por um kill -9,
# o daemon fica aberto (emacsclient -s <nome> --eval '(kill-emacs)' o
# fecha).
SERVIDOR=tcc-exportar-$$
fechar_servidor() {
  emacsclient -s "$SERVIDOR" --eval '(kill-emacs)' >/dev/null 2>&1 ||
    pkill -f -- "--daemon=$SERVIDOR( |\$)" 2>/dev/null || true
}
trap 'devolver_se_parou || true; fechar_servidor' EXIT
# Antes da primeira compilação: sem este trap, o TERM mataria o bash na
# hora, e o latexmk que segue publicaria uma passada depois da volta.
trap 'pkill -P $$ 2>/dev/null; exit' INT TERM

exportar() {
  # Os .org dados vão para ao-vivo/novo/latex/, não para o texto/latex/ da
  # árvore.
  EXPORTAR_SERVIDOR=$SERVIDOR "$REPO/bin/exportar-org.sh" -o "$CAPITULOS" "$@" \
    >"$OUT/emacs.log" 2>&1
}

montar() {
  # Versão nova: o que o novo_da_arvore() pôs em novo/latex/ (os .tex da
  # árvore dos capítulos que não se reexportaram), os .tex exportados por
  # exportar() e, da árvore, o que não sai de um .org (latex_sem_org()),
  # trazido a cada PDF. O --flatten lê os apêndices do lado de NOVO, o
  # bin/glossario-no-latexdiff.py lê o glossario.tex e o siglas.tex ao lado
  # do tcc.tex de cada lado, e o bin/figura-no-latexdiff.py compila em
  # novo/latex/, com as siglas, a classe e os estilos dali. Só se copia o
  # arquivo sem cópia
  # ou cuja data difere dela, para mais ou para menos: o cp -p
  # dá à cópia a data do original, a imagem que não mudou não se copia de
  # novo, e o arquivo trocado por um mais velho (cp -p, tar) também chega.
  # O que sai da árvore fica em novo/latex/ até a próxima troca da BASE. A
  # cópia que falha para aqui, com o erro no latexdiff.log, para o latexdiff
  # não comparar com o que ficou velho em novo/latex/.
  local f d
  if ! (for f in $(latex_sem_org); do
          d=$CAPITULOS/${f#texto/latex/}
          if [ "$f" -nt "$d" ] || [ "$f" -ot "$d" ]; then
            mkdir -p "${d%/*}" && cp -p "$f" "$d" || exit 1
          fi
        done) 2>"$OUT/latexdiff.log"; then
    echo "[$(hora)] a cópia de texto/latex/ para novo/latex/ falhou; ver $OUT/latexdiff.log"
    return 1
  fi
  "$REPO/bin/latexdiff-tcc.sh" "$OUT/base/latex/tcc.tex" "$OUT/novo/latex/tcc.tex" \
    "$MOTOR" >"$OUT/$JOB.tex.tmp" 2>"$OUT/latexdiff.log" &&
    mv "$OUT/$JOB.tex.tmp" "$OUT/$JOB.tex" ||
    { echo "[$(hora)] latexdiff falhou; ver $OUT/latexdiff.log"; return 1; }
}

falhou=
compilar() {
  # Compila em texto/latex/ da árvore: a classe, os estilos, os brasões e
  # os caminhos ../ do preâmbulo resolvem pelo diretório corrente, e o
  # latexmkrc dali põe no PYTHONPATH o site-packages do .venv que acha, ou
  # o do TCC_VENV.
  # -pvc- desliga o modo contínuo do latexmkrc do autor, cujo
  # --shell-escape vale só para o pdflatex; o
  # latexminted roda pelo shell escape restrito. -auxdir junto do
  # -outdir, porque o rc põe os auxiliares noutra pasta. Depois de uma
  # falha, -g força a compilação inteira, para o latexmk não dar por feito o
  # que parou no meio. O bin/latexdiff-ao-vivo.latexmkrc copia para o
  # Evince o PDF de cada passada que termina sem erro e deixa o
  # .synctex.gz, e não só o da última: quando o .aux pede outra passada, a
  # primeira já mostra o texto novo. Ao fim da compilação sem erro, também
  # sem passada nenhuma (nada a fazer), o PDF de build/ vai ao Evince se for
  # mais novo que o dele ou se ele não existe. Se a compilação falha
  # depois de uma passada que o gancho copiou (o biber que ela pede de
  # novo, por exemplo), o PDF de antes
  # dela volta ao Evince, guardado em ao-vivo/bom-guardado/
  # (devolver_bom()): o da passada tem a bibliografia velha e ficaria até
  # a próxima compilação. A volta pendente de antes (devolver_se_parou())
  # vem primeiro, e a pasta se monta em bom-guardado.tmp/ e se publica por
  # mv, para nunca existir pela metade. A cópia que falha conta como falha
  # da compilação: sem o PDF de antes guardado, o latexmk não roda, porque
  # a falha dele tiraria o PDF que não se guardou; a cópia de build/ para
  # o Evince que falha devolve o de antes e não diz "PDF atualizado", para
  # seguir() não guardar como referência o .tex de um PDF que o Evince não
  # tem, nem liga o -g, porque build/ terminou. O rc do gancho vem da
  # pasta deste script, e não de REPO/bin/, que num REPO mais velho não o
  # tem. O exec troca o subshell pelo latexmk: o subshell teria a linha de
  # comando do script, e o pkill -f do cabeçalho o mataria com o latexmk
  # ainda vivo. O .synctex.gz vai antes do PDF: o
  # Evince o relê quando o PDF muda. A marca compilado sai de build/
  # enquanto o latexmk roda (partida, acima). Com a linha $1, o gancho leva
  # o Evince a ela no primeiro PDF de passada que copia e deixa a marca
  # $SALTOU, para seguir() não saltar de novo.
  local ok='' copia=''
  devolver_se_parou || { echo "[$(hora)] não compilo"; return 1; }
  if ! { rm -rf "$BOM.tmp" && mkdir "$BOM.tmp" &&
         echo "$$ $(inicio_de $$)" >"$BOM.tmp/dono" &&
         { [ ! -f "$PDF" ] ||
             { { [ ! -f "$OUT/$JOB.synctex.gz" ] ||
                   cp -p "$OUT/$JOB.synctex.gz" "$BOM.tmp/"; } &&
                 cp -p "$PDF" "$BOM.tmp/"; }; } &&
         mv "$BOM.tmp" "$BOM"; }; then
    rm -rf "$BOM.tmp"
    echo "[$(hora)] não guardei o PDF de antes em $BOM; não compilo"
    return 1
  fi
  rm -f "$BUILD/compilado" "$SALTOU"
  (cd "$REPO/texto/latex" && AO_VIVO_PDF=$PDF AO_VIVO_LINHA=$1 AO_VIVO_SALTOU=$SALTOU \
     AO_VIVO_SALTO=$REPO/bin/evince-na-linha.sh \
     exec latexmk "-$MOTOR" -pvc- -view=none -synctex=1 \
     ${falhou:+-g} -r "$AQUI/latexdiff-ao-vivo.latexmkrc" \
     -outdir="$BUILD" -auxdir="$BUILD" \
     -interaction=nonstopmode -halt-on-error "$OUT/$JOB.tex" \
     >"$OUT/latexmk.log" 2>&1 </dev/null) && ok=1
  : >"$BUILD/compilado"
  if [ -n "$ok" ] && [ "$BUILD/$JOB.pdf" -nt "$PDF" ] &&
     ! { cp "$BUILD/$JOB.synctex.gz" "$OUT/$JOB.synctex.gz" &&
           cp "$BUILD/$JOB.pdf" "$PDF.tmp" && mv "$PDF.tmp" "$PDF"; }; then
    ok=''
    copia=1
  fi
  if [ -n "$ok" ]; then
    falhou=
    # Com a pasta de pé, a compilação seguinte devolveria o PDF de antes
    # desta: sem o "PDF atualizado", o seguir() não guarda o .tex dela.
    if ! tirar_bom; then
      echo "[$(hora)] não tirei $BOM; a próxima compilação devolve o PDF de antes desta"
      return 1
    fi
    echo "[$(hora)] PDF atualizado"
    return
  fi
  [ -n "$copia" ] || falhou=1
  local fica='o PDF anterior fica'
  devolver_bom || fica="não devolvi o PDF de antes, que está em $BOM"
  if [ -n "$copia" ]; then
    echo "[$(hora)] a cópia do PDF de $BUILD para o Evince falhou; $fica"
  else
    echo "[$(hora)] compilação falhou; $fica. Ver $OUT/latexmk.log e $BUILD/$JOB.log"
  fi
  return 1
}

sem_rotulos() { sed -E 's/org[0-9a-f]{7}/org/g' "$1"; }

linha_nova() {
  # Diz a primeira linha acrescentada ao .tex desde a última compilação
  # sem erro, a que o Evince vai, ou nada. Não contam as linhas acrescentadas que começam
  # por %, porque o cabeçalho do latexdiff traz a hora dos arquivos, nem
  # os rótulos que o Org ainda sorteia a cada exportação
  # (org1a2b3c4, o da nota de rodapé citada mais de uma vez ou posta numa
  # tabela, no termo de um item ou noutra nota; os títulos têm rótulo fixo,
  # pelo título). Até a primeira compilação sem erro desde a partida ou
  # desde a última troca da BASE, não há com o que comparar. Sai
  # antes da compilação, que a passa ao gancho do
  # bin/latexdiff-ao-vivo.latexmkrc.
  local linha
  if [ "${SEGUIR:-sim}" != none ] && [ -f "$ANTERIOR" ]; then
    # O número, no .tex novo, da primeira linha acrescentada que não começa
    # por % (o comentário recuado conta): cada @@ diz onde o trecho começa
    # no novo, e cada linha
    # com + soma um. O --inter-hunk-context=0 tira as linhas de contexto
    # que o diff.interHunkContext da configuração do git poria entre os
    # trechos, e que a conta não pula; o --no-ext-diff impede que um
    # programa externo da configuração troque a forma da saída.
    linha=$(git diff --no-index --no-ext-diff --inter-hunk-context=0 \
        --no-color -U0 -- "$ANTERIOR" <(sem_rotulos "$OUT/$JOB.tex") |
      awk '/^@@/ { split($3, a, ","); n = substr(a[1], 2); dentro = 1; next }
           dentro && /^\+/ { if (substr($0, 2, 1) != "%") { print n; exit }; n++ }' ||
      true)
  fi
  printf '%s\n' "${linha:-}"
}

seguir() {
  # Depois da compilação sem erro, guarda o .tex para a próxima comparação
  # e leva o Evince à linha $1 sem a marca $SALTOU: o gancho pede o salto
  # no primeiro PDF de passada que copia e deixa a marca, e o salto daqui
  # fica para quando ele não o pediu, como na compilação sem passada
  # nenhuma ou na passada cujo PDF o gancho não copiou, em que o PDF vem
  # de build/ ao fim da compilação, se é mais novo que o do Evince ou se
  # este não existe. Com a janela fechada, o salto não
  # acontece.
  sem_rotulos "$OUT/$JOB.tex" >"$ANTERIOR"
  [ -n "$1" ] && [ ! -e "$SALTOU" ] || return 0
  sleep 1.5  # dá ao Evince tempo de recarregar o PDF antes do salto
  "$REPO/bin/evince-na-linha.sh" --se-aberto "$PDF" "$1" >/dev/null 2>&1 || true
}

gerar() {
  local linha
  if [ $# -gt 0 ]; then
    exportar "$@" || { echo "[$(hora)] export falhou; ver $OUT/emacs.log"; return 1; }
  fi
  montar || return 1
  linha=$(linha_nova)
  compilar "$linha" && seguir "$linha"
}

# O que a compilação lê de texto/latex/ e não sai de um .org, com o
# caminho desde a raiz do repositório, pela forma do nome, e não pela
# leitura do tcc.tex: os .tex da pasta sem um capítulo de mesmo nome em
# texto/ (tex_de()), os de apendices/, a classe e os estilos (.cls e
# .sty) e as imagens de img/ (.pdf, .png e .jpg), em qualquer pasta
# dela. Os \input e os \loadglsentries do tcc.tex deixariam de fora a
# classe, os estilos e as imagens, que entram pelo \documentclass, pelo
# \usepackage, pelo \RequirePackage e pelo \includegraphics. Fica fora o
# que não tem uma dessas formas, como o latexmkrc, que configura a
# compilação, o refs/, que nenhum arquivo carrega, e os .cdr de
# img/brasao/, que o LaTeX não lê; o arquivo novo que a compilação leia
# e não tenha uma delas pede uma forma nova aqui. A linha da partida diz
# quantos arquivos a lista tem.
#
# O que muda nos apêndices sai marcado, porque o --flatten os expande; no
# glossário e na lista de siglas, a descrição de um verbete e o título do
# que entra ou sai inteiro saem marcados, pelo
# bin/glossario-no-latexdiff.py; na lista de referências, a obra que
# sai do texto ou entra nele, pelo bin/bibliografia-no-latexdiff.py.
# O que muda no resto de um
# verbete, na classe, nos estilos e nas imagens refaz o PDF sem marca: o
# --flatten não abre o \loadglsentries, o \documentclass, o \usepackage
# nem o \RequirePackage, o latexdiff não lê as imagens, e o PDF inteiro,
# o texto apagado inclusive, sai com os verbetes, a classe, os estilos e
# as imagens da árvore; o verbete que saiu do glossário ou das siglas
# continua definido pelo lado de antes, pelo bin/glossario-no-latexdiff.py,
# para o texto apagado achar o rótulo.
latex_sem_org() {
  local f capitulos
  capitulos=$(for f in texto/*.org; do tex_de "$f"; done)
  for f in texto/latex/*.tex; do
    if [ -f "$f" ] && ! grep -qxF "$f" <<<"$capitulos"; then echo "$f"; fi
  done
  for f in texto/latex/apendices/*.tex texto/latex/*.cls texto/latex/*.sty; do
    if [ -f "$f" ]; then echo "$f"; fi
  done
  if [ -d texto/latex/img ]; then
    find texto/latex/img -type f \( -name '*.pdf' -o -name '*.png' -o -name '*.jpg' \) |
      LC_ALL=C sort
  fi
}

# Os arquivos de texto/codigo/, um por linha, também os das subpastas,
# como o texto/codigo/modulo/carrinho.ts, que o modelos.org puxa por
# "codigo/modulo/carrinho.ts", em ordem fixa, para o estado() não mudar
# com a ordem do disco. O próprio texto/codigo se percorre mesmo quando é
# um link para outra pasta (-H), e a subpasta que é um link para outra
# pasta, não: o find não desce por ela, e ela não entra; o link para um
# arquivo entra (-xtype f); o arquivo cujo nome começa por ponto fica de
# fora, em qualquer nível, como o .prettierrc.yaml e o .carrinho.ts.swp do
# editor; e o arquivo de uma subpasta com ponto entra, porque um capítulo
# pode puxá-lo. O texto/codigo/vendor/ entra junto, sem caso à parte:
# nenhum capítulo o puxa, e a mudança nele não reexporta nada.
codigo() {
  if [ -d texto/codigo ]; then
    find -H texto/codigo ! -name '.*' -xtype f | LC_ALL=C sort
  fi
}

# Os arquivos vigiados, com os globs e o codigo() refeitos a cada volta,
# para um arquivo novo entrar sem reiniciar. O código das listagens
# (codigo()) e os macros dos .setup (os enunciados das perguntas, ADR 0046)
# entram pelo capítulo que os puxa, com #+INCLUDE e #+SETUPFILE: mudar só o
# código ou o .setup reexporta esse capítulo (capitulos_de()). Sem o
# texto/latex/, as linhas dele somem do estado, e a volta seguinte tenta
# gerar e avisa da falha. O código vai ao stat um caminho por linha, com
# os espaços que tiver, e o link entra com a data, o dispositivo e o
# inode do alvo (-L), para a linha mudar quando muda o alvo e quando o
# link passa a outro arquivo, mesmo com a data igual.
estado() {
  {
    stat -c '%n %.9Y' texto/*.org texto/*.setup texto/refs.bib
    codigo | xargs -r -d '\n' stat -L -c '%n %.9Y:%d:%i'
    latex_sem_org | xargs -r stat -c '%n %.9Y'
    # O link de texto/codigo/ cujo alvo não existe, que o stat -L não lê,
    # entra pela data do próprio link, que muda quando ele se refaz para
    # outro alvo, também ausente (a troca que guarda a data, como a do
    # cp -a, não aparece), em ordem fixa, como o codigo(). O -mindepth 1
    # deixa de fora o próprio texto/codigo, que, sendo um link válido
    # para uma pasta, o -xtype l daria por pendente com o -H.
    find -H texto/codigo -mindepth 1 ! -name '.*' -xtype l \
      -printf '%p %T@:pendente\n' | LC_ALL=C sort
  } 2>/dev/null || true
}

# Os capítulos que puxam o arquivo $1: o de texto/codigo/ pelo caminho do
# #+INCLUDE, e o texto/<nome>.setup pelo #+SETUPFILE, num awk só para os
# capítulos (a palavra-chave em qualquer caixa, o nome com aspas ou sem,
# com ./ ou sem). O capítulo que tem, em qualquer linha, o caminho desde
# texto/ entre aspas ("codigo/modulo/<arquivo>") puxa o $1, mesmo que só o
# cite na prosa: o grep pela grafia exata fica, e a busca nunca acha menos
# que ele. Nos outros, o caminho do #+INCLUDE se separa do resto da linha
# como o Org o separa na forma comum, com espaço depois dos dois pontos ou
# sem: entre aspas até a aspa que vem antes de um dos espaços em que o Org
# separa o caminho (o espaço, o tab, o espaço inseparável e os outros do
# ESP do awk) ou do fim da linha; senão, até o primeiro desses espaços,
# sem as aspas que o cercam; e sem o "::" do seletor, dentro das aspas ou
# depois delas. O relativo vale desde a pasta real do capítulo, a que o
# bin/exportar-org.sh abre, e o "~/" desde o HOME, sem os ".", os "/"
# repetidos e os ".." que voltam uma pasta. O capítulo puxa o $1 quando
# esse caminho é o do $1 desde a raiz, também o do arquivo apagado, ou
# quando é o mesmo arquivo no disco (-ef), como o caminho absoluto pelo
# alvo do link texto/codigo. No #+INCLUDE, a primeira linha perde o BOM, e
# a linha termina no LF, ou no CR no .org sem nenhum LF: o Emacs lê com LF
# ou com CRLF o .org que tem um LF, e com CR o que tem CR e nenhum LF. O
# CR que fica na linha, também o do CRLF, conta como espaço, como no Org,
# e sai do começo do valor com o espaço e o tab. Cada capítulo se lê num awk
# próprio, para o .org que não abre não tirar os outros da busca, e os
# caminhos chegam ao awk pelo ambiente, que não os reinterpreta como o -v.
capitulos_de() {
  local org p fim
  case $1 in
    texto/codigo/*)
      for org in texto/*.org; do
        if grep -qF "\"${1#texto/}\"" "$org" 2>/dev/null; then
          printf '%s\n' "$org"
          continue
        fi
        fim=$'\n'
        if ! grep -q '' <(tr -cd '\n' 2>/dev/null <"$org"); then fim=$'\r'; fi
        PASTA=$(dirname -- "$(realpath -m -- "$org")") RAIZ=$PWD ALVO=$1 FIM=$fim \
          LC_ALL=C awk '
        function normalizado(p,   n, i, a, k, fora, r) {
          n = split(p, a, "/"); k = 0
          for (i = 1; i <= n; i++) {
            if (a[i] == "" || a[i] == ".") continue
            if (a[i] == "..") { if (k > 0) k--; continue }
            fora[++k] = a[i]
          }
          r = ""; for (i = 1; i <= k; i++) r = r "/" fora[i]
          return r }
        function sem_aspas(p) {
          return p ~ /^".*"$/ && length(p) > 1 ? substr(p, 2, length(p) - 2) : p }
        BEGIN {
          RS = ENVIRON["FIM"]
          # Os espaços em que o Org separa o caminho, em UTF-8: o espaço, o
          # tab, o form feed, o CR que fica na linha, o U+00A0, de U+2000 a
          # U+200B, o U+202F, o U+205F e o U+3000.
          ESP = "([ \t\f\r]|\302\240|\342\200[\200-\213]|\342\200\257|" \
                "\342\201\237|\343\200\200)"
          alvo = normalizado(ENVIRON["RAIZ"] "/" ENVIRON["ALVO"]) }
        FNR == 1 { sub(/^\357\273\277/, "") }
        tolower($0) ~ /^[ \t]*#\+include:/ {
          s = $0; sub(/^[ \t]*#\+[^:]*:[ \t\r]*/, "", s)
          f = ""
          # A aspa final vem no 3 ou depois: entre as aspas vai ao menos
          # um caractere, como no ".+?" do Org.
          if (s ~ /^"/)
            for (i = 3; i <= length(s); i++)
              if (substr(s, i, 1) == "\"" && (i == length(s) ||
                  substr(s, i + 1) ~ ("^" ESP))) {
                f = substr(s, 1, i); break }
          if (f == "") { f = s; sub(ESP ".*", "", f) }
          s = sem_aspas(f); sub(/::.*/, "", s); s = sem_aspas(s)
          if (s ~ /^~(\/|$)/) s = ENVIRON["HOME"] substr(s, 2)
          else if (s !~ /^\//) s = ENVIRON["PASTA"] "/" s
          s = normalizado(s)
          if (s == alvo) { print "mesmo"; exit }
          print s }' "$org" |
          while IFS= read -r p; do
            if [ "$p" = mesmo ] || [ "$p" -ef "$1" ]; then
              printf '%s\n' "$org"
              break
            fi
          done || true
      done ;;
    texto/*.setup)
      awk -v nome="$(basename "$1")" '
        tolower($1) == "#+setupfile:" { gsub(/"/, "", $2); sub(/^\.\//, "", $2)
          if ($2 == nome) { print FILENAME; nextfile } }' texto/*.org ;;
  esac
}

# Os caminhos que mudaram do estado $1 para o $2, um por linha: os das
# linhas novas ou mudadas de $2 e, das linhas de $1 que não estão em $2, as
# do código e do .setup, o que repete o caminho do mudado e traz o do
# apagado, que também reexporta quem o puxa, em vez de o PDF ficar, sem
# aviso, com o que ele tinha: a exportação acusa o #+INCLUDE do arquivo
# que falta, e o #+SETUPFILE que falta o Org pula, e a exportação pode parar pelo que
# ele definia, como uma macro que ficou sem definição. A linha do
# estado termina pela data, depois do último espaço (no código, a data, o
# dispositivo e o inode, ou, no link sem alvo, a data e "pendente", sem
# espaço entre eles), e o caminho é o que vem antes dela, com os espaços
# que tiver. Os grep rodam com LC_ALL=C: num locale UTF-8, o GNU grep lê
# como binária a linha com um byte que não é UTF-8, tira-a da saída e só
# avisa no stderr, e o caminho se perderia.
mudados_entre() {
  LC_ALL=C grep -Fvxf <(printf '%s\n' "$1") <<<"$2" | sed 's/ [^ ]*$//' || true
  LC_ALL=C grep -Fvxf <(printf '%s\n' "$2") <<<"$1" | sed 's/ [^ ]*$//' |
    LC_ALL=C grep -E '^texto/(codigo/|[^/]*\.setup$)' || true
}

# Os capítulos a reexportar pelos caminhos da entrada, um por linha: o .org
# que mudou e os que puxam o código ou o .setup que mudou (capitulos_de()).
# O capitulos_de() que falha num caminho, como o awk do .setup diante do
# .org que sumiu no meio da leitura, avisa no stderr e não tira os outros
# caminhos do lote.
capitulos_dos_mudados() {
  local f
  while IFS= read -r f; do
    case $f in
      texto/codigo/* | texto/*.setup) capitulos_de "$f" || true ;;
      *.org) printf '%s\n' "$f" ;;
    esac
  done
}

# Tira de orgs os repetidos: o exportar-org.sh renomeia o .tex de cada um, e
# o segundo não acharia o próprio .tex.tmp.
sem_repetir() {
  [ ${#orgs[@]} -gt 0 ] || return 0
  mapfile -t orgs < <(printf '%s\n' "${orgs[@]}" | sort -u)
}

# O arquivo $1 é mais novo que o $2: pela data do alvo, como o -nt, ou pela
# de um link no caminho dele, o próprio $1 ou uma pasta acima, como o
# texto/codigo que aponta para outra pasta. O find, sem o -H nem o -L,
# olha a data do próprio link, que muda quando ele se refaz para outro
# alvo, mesmo um mais velho que o $2; o estado() vê essa troca, no
# código, pelo dispositivo e pelo inode do alvo e, no .setup, pela data
# do próprio link. O $2 vai ao -newer pelo realpath,
# porque esse find leria também
# a data do próprio $2 que é link, e o -nt lê a do alvo dele.
mais_novo() {
  local p=$1 ref
  [ "$p" -nt "$2" ] && return 0
  ref=$(realpath -m -- "$2")
  while :; do
    if [ -L "$p" ] && [ -n "$(find "$p" -prune -newer "$ref")" ]; then return 0; fi
    case $p in */*) p=${p%/*} ;; *) return 1 ;; esac
  done
}

novo_da_arvore() {
  # Os .tex da árvore servem para os capítulos que não mudaram; põe em orgs
  # só o .org mais novo que o próprio .tex ou sem ele, ou cujo código ou
  # .setup puxado é mais novo que o .tex (mais_novo()), para não pôr no
  # latexdiff diferenças de exportação. Roda na partida e a cada BASE
  # nova, porque o commit que move a BASE pode trazer à árvore o .tex de
  # um capítulo cujo .org não mudou (o .tex reexportado), e novo/ ficaria
  # com o capítulo da partida, que sairia no latexdiff ao contrário. Os
  # estilos e as figuras o LuaLaTeX lê da árvore, em texto/latex/. O link
  # fig/ ao lado de novo/latex/ dá ao \graphicspath{{../}} do tcc.tex as
  # figuras de texto/fig/, para o bin/figura-no-latexdiff.py compilar a figura
  # alterada; desde 02c979bf (2026-11-01) o git não guarda arquivo nela,
  # e o link fica quebrado no checkout em que ela não existe.
  local arquivos
  rm -rf "$OUT/novo/latex" && cp -rp texto/latex "$OUT/novo/" &&
    ln -sfn "$REPO/texto/fig" "$OUT/novo/fig" || return 1
  orgs=()
  for f in texto/*.org; do
    if [ "$f" -nt "$(tex_de "$f")" ]; then orgs+=("$f"); fi
  done
  mapfile -t arquivos < <(codigo)
  for c in "${arquivos[@]}" texto/*.setup; do
    [ -f "$c" ] || continue
    while IFS= read -r f; do
      if mais_novo "$c" "$(tex_de "$f")"; then orgs+=("$f"); fi
    done < <(capitulos_de "$c")
  done
  sem_repetir
}

# O estado se lê antes de o novo_da_arvore() comparar as datas: o arquivo
# salvo depois da leitura, também enquanto ele as compara, muda o estado,
# e o laço o vê; lido depois, o estado o daria por visto.
ultimo=$(estado)
novo_da_arvore
gerar "${orgs[@]}" || true
visor=
if [ "${VIEW:-pdf}" != none ] && [ -f "$PDF" ]; then
  evince "$PDF" >/dev/null 2>&1 &
  visor=1
fi
echo "vigiando texto/*.org, texto/*.setup, texto/codigo/, texto/refs.bib e $(latex_sem_org | wc -l) arquivos de texto/latex/ (latex_sem_org()) contra $BASE${ACOMPANHA:+, que acompanha ${ACOMPANHA#refs/*/}}; Ctrl-C para parar"

# A volta é de 0,2 s, e, quando o estado muda, os arquivos têm de ficar
# parados por 0,5 s antes da exportação: a espera junta os arquivos que
# mudam juntos (um checkout, o refs.bib com o .org). Com a volta de 1 s e
# 2 s de espera, ver a mudança levava de 2,2 a 2,9 s, pela estimativa de
# docs/processo/tempo-da-compilacao.md; cada volta custa de 23 a 45 ms de
# processador, no estado() e, quando a BASE acompanha HEAD ou um ramo, no
# git rev-parse do base_andou() (medidas de
# 50 voltas no host em 2026-11-20, que variam com a carga dele).
while sleep 0.2; do
  agora=$(estado)
  mudou=
  if [ "$agora" != "$ultimo" ]; then
    while sleep 0.5; do n=$(estado); [ "$n" = "$agora" ] && break; agora=$n; done
    mudados=$(mudados_entre "$ultimo" "$agora")
    ultimo=$agora
    mudou=1
  fi
  # Com BASE nova, base_andou() já pôs em orgs o .org que mudou, mais novo
  # que o .tex da árvore; os mudados entram por cima, porque o código
  # apagado não tem data para o novo_da_arvore() comparar.
  if ! base_andou; then
    [ -n "$mudou" ] || continue
    orgs=()
  fi
  if [ -n "$mudou" ]; then
    mapfile -t -O "${#orgs[@]}" orgs < <(capitulos_dos_mudados <<<"$mudados")
    sem_repetir
  fi
  gerar "${orgs[@]}" || true
  if [ "${VIEW:-pdf}" != none ] && [ -z "$visor" ] && [ -f "$PDF" ]; then
    evince "$PDF" >/dev/null 2>&1 &
    visor=1
  fi
done
