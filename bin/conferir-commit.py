#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Confere o git commit do agente antes de ele rodar (hook PreToolUse).

O Codex Desktop e o Claude Code chamam este script antes do Bash;
o Claude também o chama no terminal do app (mcp__terminal__run_in_terminal).
Os dois passam o JSON do hook na entrada padrão. O git
commit do agente neste repositório, ou numa worktree dele, e o git merge
com a mensagem no comando (-m, -F), que cria o commit da mesclagem, são
recusados quando:

- a skill mensagem-de-commit não está no contexto da sessão (ou do
  subagente que commita): não foi carregada, ou foi antes da última
  compactação e a compactação não a reanexou;
- a mensagem, quando se lê do comando (-m, -F arquivo, -F - ou
  /dev/stdin com heredoc, < arquivo ou <<< texto, -m "$(cat <<'EOF' ...
  EOF)"), quebra uma regra que se confere sem ler o `git diff`:
  - a assinatura de ferramenta de IA no assunto ou no corpo (o emoji de
    robô; generated, created, made, written ou built com with, using ou
    by; gerado com com, pelo, por ou usando; criado com com ou usando;
    sempre antes do nome da ferramenta), e a linha de trailer cujo valor
    começa pelo nome dela com chave diferente de Co-Authored-By, no
    bloco de trailers ou colada ao corpo; a prosa que fala de IA não
    conta;
  - assunto com prefixo (tipo: ou [área]), começado por verbo em inglês,
    em minúscula, com ponto final (fora de abreviação, como et al.) ou
    com mais de 72 colunas (a mesclagem de ramo, "Mescla o ramo ..." ou o
    antigo "Junta o ramo ...", fica livre da largura);
  - falta da linha em branco depois do assunto;
  - falta de corpo, salvo na mesclagem de ramo; os trailers (chave com
    hífen, como Co-Authored-By, ou Refs, Fixes, Closes, Link e Cc) não
    contam como corpo;
  - linha do corpo com mais de 72 colunas, fora as sem espaço e as com
    URL;
  - sha, caminho com extensão, tarefa tcc-xxxx ou ADR NNNN citado que não
    existe: o sha na história do HEAD ou do ramo principal (o ramo da tarefa
    cita um commit feito no ramo principal depois de sair dali), ou, no
    parágrafo que nomeia o .dotfiles-private, na história do HEAD dele, se ele está
    nesta máquina (o commit de outro ramo se cita pelo assunto;
    o sha só de dígitos ou só de letras não se confere, para um número
    como 2026101 não contar); o caminho no índice, no HEAD ou no disco,
    só a partir de uma pasta da raiz (o <chave> de um exemplo e o
    caminho de outro repositório não contam); a tarefa no
    .beads/issues.jsonl do checkout principal, no das árvores em que se
    lê o caminho (aqui, o índice é o do GIT_INDEX_FILE do comando, o do
    ambiente do hook sem ele e nenhum quando ele não se lê) ou, se falta
    nos dois, no bd --readonly list (sem o jsonl do checkout principal,
    não se confere; o bd que falta, sai com erro, não responde a lista
    em JSON ou passa do prazo não responde por ela: 5 s desde a entrada
    em conferir(), para todos os commits do comando, e 5 s por commit na
    série); o ADR em docs/adr/. No
    git merge com o ramo no comando, o caminho e o sha valem no ramo
    mesclado, no HEAD e, o sha, no ramo principal, em vez do índice: a
    mensagem cita o que veio pelo ramo e o que o HEAD já tinha, seja ele
    o ramo principal (o merge montado na worktree) ou um ramo de tarefa
    que recebe o principal. O git commit que conclui a mesclagem com
    conflito não nomeia o ramo, que se lê no MERGE_HEAD: o sha vale
    também na história dele, e o caminho, no índice, no HEAD ou no
    disco, como nos outros;
  - fonte citada por autor e ano cujo primeiro sobrenome é o do primeiro
    autor de uma entrada do texto/refs.bib do mesmo ano e cujos outros
    sobrenomes não são os dela, na ordem ("Britton e Jarvis (2001" pela
    entrada de Britton e Kutar; o et al. vale com três autores ou mais),
    e chave da linha "Fontes conferidas:" que não está no refs.bib. O
    refs.bib se lê onde se lê o caminho. A fonte fora do refs.bib cujo
    primeiro autor não tem entrada naquele ano e o ano errado passam:
    ficam com o agente, como a citação entre aspas, que transcreve outro
    texto (a frase que sai, o erro da errata), e a chave sem ano, que não
    se lê.
  Estas duas são a parte mecânica da checagem de fatos da skill
  checagem-de-fatos; o verbo da regra citada, a atribuição e o número
  ficam com o agente e com o eixo Fatos da revisao-rigorosa;
- a mensagem vem do comando (-m, -F) e não se lê dele ao certo, como
  diz o parágrafo depois de "Passam sem conferência";
- o commit é --fixup ou --squash no main ou no master, ou com o HEAD
  destacado na ponta de um deles (a worktree em que o merge se monta),
  lidos como estão antes do comando, sem contar um git checkout no mesmo
  comando;
- o commit leva a acervo/procedencia.tsv, pelo caminho, com -a ou no
  índice, o temporário (GIT_INDEX_FILE) incluído, e uma linha nova dela
  tem o nome fora da forma, em candidatas/ a pasta fora da forma, ou
  nenhuma cópia no acervo/ do checkout principal (as regras estão no
  bin/conferir-acervo.py). O hook roda antes do comando: o git add do
  mesmo comando, antes do commit, conta como preparar a tabela da árvore;
  o mv da cópia no mesmo comando ainda não aconteceu, e a recusa diz "sem
  a cópia". Não se conferem o git merge, o que outro comando da mesma
  chamada põe no índice (git apply --cached), o commit com a tabela que
  não se lê no HEAD e o commit cujo caminho ou índice, ou o caminho de
  um git add anterior, não se lê: variável sem valor conhecido, curinga,
  pathspec com dois-pontos, --pathspec-from-file. O índice padrão dado pelo
  caminho (GIT_INDEX_FILE=.git/index), e o mesmo índice por caminho absoluto
  num comando e relativo no outro, contam como outro índice; o git add -A
  de outro checkout (git -C) conta como deste.

O git merge, com mensagem ou sem, e o git cherry-pick são recusados
também quando levam um commit fixup!, squash! ou amend!: esses commits
só existem para o rebase --autosquash que condensa o ramo antes do
merge.

O resto do eixo História da revisao-rigorosa (uma mudança lógica por commit,
nada que um commit seguinte corrija, a mensagem que explica o porquê)
não se confere aqui: a recusa por falta da skill o lembra, e
docs/processo/ramo-revisao-e-commits.md, seção "Commits", o pede em cada
commit.

Passam sem conferência:

- o commit de outro repositório (um de teste em /tmp, os dotfiles) e o
  de diretório que não se sabe (cd "$(mktemp -d)", GIT_DIR, --git-dir);
- o git revert e o git commit-tree, que reaproveitam mensagens de
  commits que já existem e não fazem parte do processo de commit do
  agente; e o git cherry-pick cujas revisões vêm da entrada padrão
  (--stdin), de uma substituição ($(git rev-list ...)) ou de um --not,
  que o hook não lê;
- o git atrás de um prefixo que o parser não conhece (eval, xargs, sudo,
  nice, distrobox-host-exec, crase) ou dentro de um script gravado em
  arquivo;
- sem a conferência da mensagem, mas não sem a skill, o git commit sem
  -m nem -F e o que reaproveita a mensagem de outro commit (-C, -c,
  --no-edit).

O git commit e o git merge cuja mensagem vem do comando (-m, -F) e não
se lê dele ao certo se recusam (o merge --no-commit também, porque o git
commit seguinte usa a mensagem dele), para as regras da mensagem não
ficarem sem conferência: a variável sem valor no comando nem no ambiente
do hook (também a do <<< e a do heredoc sem aspas no delimitador), o
$( ) e a crase no -m e no heredoc sem aspas, o -F vazio, o arquivo do
-F que não existe ou não é UTF-8, o -F - sem heredoc, < nem <<<, como o
printf x | git commit -F -, e o arquivo que um comando anterior grava,
como diz o parágrafo seguinte. O $ e a crase entre aspas simples no -m
ou no <<< contam como no shell sem aspas, porque o parser não guarda as
aspas: sem valor, o commit se recusa; com valor, como o $HOME, o hook
confere o texto expandido, que não é o que o git grava. A mensagem com
$ ou crase literal vai num arquivo ou num heredoc com o delimitador
entre aspas (<<'EOF').

O arquivo do -F que um comando anterior do mesmo Bash grava não se lê,
salvo quando o grava um cat sem operando (ou só com o -) ou um tee de
heredoc, sem >>, -a nem --append e sem um < ou um <<< depois do
heredoc. Os comandos anteriores vão em ordem, e conta como
escrita toda palavra depois do comando que contém o nome do arquivo sem
ser o próprio arquivo citado por um leitor nem o alvo de um
redirecionamento de saída, com o caminho relativo ou absoluto: o cp
outro msg, o sed -i, o -omsg do sort, o of=msg do dd, o 'w msg' do sed,
o print > "msg" do awk, e também o echo 'veja msg'. Leitores são os
comandos de SO_LEEM (cat, head, grep, cut...), o git add, show, diff,
log e status logo depois do git sem o --output, e o awk, o gawk, o sed,
o sort e o uniq só com as opções curtas de LEEM_COM, o uniq com no
máximo um operando e o awk sem >, |, FILENAME, ARGV, system nem getline
nos operandos; as opções contam já expandidas, e a palavra que é uma
variável sem valor tira o comando dos leitores. O awk ou o sed que lê o
programa de um arquivo (-f, --file; no awk também o -E e o -i de outra
biblioteca que não o inplace) deixa sem ler o -F de qualquer arquivo,
até que um cat ou um tee de heredoc o grave. O comando que grava o
arquivo sem nomeá-lo, como um script, escapa: o hook confere a mensagem
que está no disco antes dele.

Conta também como escrita a palavra de um comando que não é leitor com
um padrão (d/*.txt, d/{m,n}.txt) ou uma variável sem valor que pode
nomear o arquivo. O heredoc que grava o arquivo por um caminho e o -F
que o lê pelo outro, um relativo e outro absoluto, deixam a mensagem
sem leitura: o parser não sabe o diretório do shell, e o /tmp/msg
também termina em msg.

Para recusar, escreve a decisão na saída padrão; sem nada a dizer, sai
calado com 0. Entrada que não se lê também sai com 0: o hook não trava o
Bash por defeito próprio.

Fora do hook, bin/conferir-commit.py --serie <base>..<ponta> confere as
mesmas regras nas mensagens já commitadas, contra a árvore de cada
commit (o caminho no commit, no pai ou no disco; o sha na história do
commit ou do ramo principal, porque o commit que um rebase reescreveu
continua como objeto no repositório e ainda resolve), pulando o fixup!,
squash! e amend!, que o rebase dobra, e sai com 1 listando o que falha,
ou com 2 se o intervalo não se lê. É o que o testes-da-revisao.py roda no
git revisao pronto, em todo ramo, porque a mensagem reescrita no rebase
que condensa o ramo não passa por este hook, que só lê a do comando git
commit.

O bin/notas-antes-do-git.py carrega este arquivo e usa o parser do
comando (o docstring dele lista o que usa): quem o muda roda os testes
dele.
"""

import fnmatch
import glob
import importlib.util
import json
import os
import re
import shlex
import subprocess
import sys
import time
from pathlib import Path

LARGURA = 72
# O repositório cujos commits se conferem: o deste script.
REPOSITORIO = Path(__file__).resolve().parent.parent

# Corpo de heredoc (<<FIM, <<'FIM-CORPO', <<-FIM), trocado por um marcador
# antes de quebrar o comando em palavras; o resto da linha do << fica.
HEREDOC = re.compile(r"<<(-?)[ \t]*(['\"]?)([^\s'\"<>;&|()]+)\2([^\n]*)\n([\s\S]*?)"
                     r"^[ \t]*\3[ \t]*$", re.M)
# O descritor (0<<EOF, 3<<EOF) fica colado ao marcador.
MARCADOR = re.compile(r"\d*<<H(\d+)$")
# A mensagem em -m "$(cat <<'EOF' ... EOF)", depois da troca do heredoc.
CAT_HEREDOC = re.compile(r"\$\(\s*cat\s+<<H(\d+)\s*\)$")

PONTUACAO = ";&|()\n"
# O que roda o comando seguinte, e os shells cujo -c se confere também.
PREFIXOS = {"command", "builtin", "exec", "nohup",
            "if", "then", "else", "elif", "do", "while", "until", "!", "{"}
# As ferramentas do Claude Code que rodam um comando do shell: o Bash e o
# terminal do app, que abre a aba no cwd que receber.
FERRAMENTAS = {"Bash", "mcp__terminal__run_in_terminal"}
SHELLS = {"sh", "bash", "dash", "zsh"}
# Opções globais do git que levam argumento na palavra seguinte.
GIT_COM_ARGUMENTO = {"-C", "-c", "--git-dir", "--work-tree", "--namespace",
                     "--config-env"}
# Opções curtas do git commit que levam argumento (na palavra seguinte ou
# colado); -u e -S só o aceitam colado.
COMMIT_COM_ARGUMENTO = set("mFCct")
# As opções longas do git commit e do git merge (git <sub> --git-completion-helper,
# git 2.56), para resolver as abreviações que o git aceita (--mes, --no-comm).
GIT_LONGAS = {
    "commit": """quiet verbose file author date message reedit-message reuse-message
        fixup squash reset-author trailer signoff template edit cleanup status
        gpg-sign all include interactive patch unified inter-hunk-context only
        no-verify dry-run short branch ahead-behind porcelain long null amend
        no-post-rewrite untracked-files pathspec-from-file pathspec-file-nul
        verify post-rewrite""".split(),
    "merge": """stat summary compact-summary log squash commit edit cleanup ff
        ff-only rerere-autoupdate verify-signatures strategy strategy-option
        message file into-name verbose quiet abort quit continue
        allow-unrelated-histories progress gpg-sign autostash overwrite-ignore
        signoff no-verify verify""".split(),
}


def longa_inteira(nome, sub):
    """A opção longa inteira que nome abrevia no git sub, com o --no- das
    negações; nome mesmo quando é inteira, ambígua ou desconhecida."""
    todas = {f"--{o}" for o in GIT_LONGAS[sub]}
    todas |= {f"--no-{o}" for o in GIT_LONGAS[sub] if not o.startswith("no-")}
    if nome in todas:
        return nome
    candidatas = [o for o in todas if o.startswith(nome)]
    return candidatas[0] if len(candidatas) == 1 else nome


COMMIT_LONGAS_COM_ARGUMENTO = {"--message", "--file", "--reuse-message",
                               "--reedit-message", "--fixup", "--squash",
                               "--template", "--author", "--date", "--cleanup",
                               "--trailer", "--pathspec-from-file"}

PREFIXO = re.compile(r"^(?:\[[^\]]+\]\s*|[a-z]+(?:\([^)]*\))?!?:\s)")
INGLES = {"add", "adds", "added", "fix", "fixes", "fixed", "update", "updates",
          "updated", "refactor", "implement", "rename", "change", "bump", "wip"}
# A assinatura que as ferramentas põem na mensagem ("Generated with
# [Claude Code]"); a prosa que fala de IA ("texto gerado por IA") não conta.
# O Cursor fica de fora: é o editor em que o autor revisa, e "o realce
# gerado pelo Cursor" é prosa.
FERRAMENTA_DE_IA = r"(?:claude|codex|copilot|chatgpt|gemini)\b"
# "Criado pelo Claude Code" é prosa sobre o que a ferramenta grava, e o
# criado só conta com com ou usando.
BANNER = re.compile(r"🤖|(?i:(?:\b(?:generated|created|made|written|built)\s+(?:with|using|by)"
                    r"|\bgerad[oa]\s+(?:com|pel[oa]|por|usando)|\bcriad[oa]\s+(?:com|usando))"
                    r"\s+\[?(?:o\s+)?" + FERRAMENTA_DE_IA + ")")
# Linha de trailer: chave com hífen (Co-Authored-By, Signed-off-by) ou uma
# das de uma palavra que o git usa; "Motivo: ..." é corpo.
CHAVE_DE_TRAILER = r"(?:[A-Za-z]+(?:-[A-Za-z]+)+|Refs?|Fixes|Closes|Link|Cc)"
TRAILER = re.compile(r"^" + CHAVE_DE_TRAILER + r": \S")
# Trailer cujo valor começa pelo nome de uma ferramenta de IA, com chave
# diferente de Co-Authored-By (Generated-By: Claude Code), no bloco de
# trailers ou colado ao corpo; "Refs: .claude/settings.json" não conta.
TRAILER_DE_IA = re.compile(r"(?i)^(?!co-authored-by:)" + CHAVE_DE_TRAILER
                           + r":\s*\[?" + FERRAMENTA_DE_IA)
# Caminhos do -F que leem a entrada padrão, como o -F -.
ENTRADA_PADRAO = {"-", "/dev/stdin", "/dev/fd/0", "/proc/self/fd/0"}
# Abreviação que pode fechar um assunto sem ser ponto final.
ABREVIACAO = re.compile(r"\b(?:al|etc|p|pp|v|cf)\.$")


def heredocs(cmd):
    """O comando com cada heredoc trocado por <<H<n>, e a lista dos corpos."""
    corpos = []

    def troca(m):
        corpo = m[5]
        if m[1]:
            corpo = re.sub(r"(?m)^\t+", "", corpo)
        if not m[2]:
            # sem aspas no delimitador, o shell expande o corpo: a variável
            # do ambiente se troca, e o $( ), a crase e a variável sem valor
            # deixam o corpo sem leitura (None)
            corpo = None if "`" in corpo or "$(" in corpo else expande(corpo, {})
        corpos.append(corpo)
        return f"<<H{len(corpos) - 1}{m[4]}"

    return HEREDOC.sub(troca, cmd), corpos


def separador(palavra):
    # a palavra vazia é um argumento ("" em git -C ""), e não separador
    return palavra != "" and all(ch in PONTUACAO for ch in palavra)


def palavras(cmd):
    """As palavras do comando, com cada separador (; && | ( ) e a quebra
    de linha, sozinhos ou juntos, como "&&\\n") numa palavra própria; None
    se as aspas não fecham."""
    lex = shlex.shlex(cmd.replace("\\\n", " "), posix=True, punctuation_chars=PONTUACAO)
    lex.whitespace = " \t\r"
    lex.whitespace_split = True
    try:
        return list(lex)
    except ValueError:
        return None


def commits(cmd):
    """Cada git commit do comando, como dict: 'mensagens' (os -m), 'arquivo'
    (o -F), 'heredoc' (o corpo que o -F - lê), 'dir' (o diretório do
    commit relativo ao cwd do hook, pelos cd e pelo -C do git; None se não
    se sabe), 'reusa' (-C, -c, --no-edit...), 'fixup' (--fixup, --squash).
    O 'arquivo' sai com as variáveis atribuídas no comando já expandidas,
    ou com o $ quando cita uma que não se conhece."""
    cmd, corpos = heredocs(cmd)
    yield from commits_nas_palavras(palavras(cmd), corpos, ".", {}, {})


def expande(texto, vars_):
    """O texto com $VAR e ${VAR} trocados pelo valor atribuído no comando
    ou pelo do ambiente; None se sobra um $ que não se resolve."""
    def troca(m):
        nome = m[1] or m[2]
        valor = vars_[nome] if nome in vars_ else os.environ.get(nome)
        return m[0] if valor is None else valor

    texto = re.sub(r"\$(?:\{(\w+)\}|(\w+))", troca, texto)
    return None if "$" in texto else texto


def corpo_do_heredoc(corpos, m):
    n = int(m[1])
    return corpos[n] if n < len(corpos) else None


def commits_nas_palavras(ws, corpos, dir_, vars_, escritos):
    """Os commits nas palavras ws, seguindo os cd e as atribuições; o que
    muda dentro de ( ) ou $( ) deixa de valer depois do ). Em escritos
    ficam os arquivos que os comandos anteriores gravam ou citam (ver
    registra_escritas), que valem também depois do )."""
    if ws is None:
        return
    pilha = []
    i = 0
    while i < len(ws):
        if separador(ws[i]):
            for ch in ws[i]:
                if ch == "(":
                    pilha.append((dir_, dict(vars_)))
                elif ch == ")" and pilha:
                    dir_, vars_ = pilha.pop()
            i += 1
            continue
        j = pula_prefixos(ws, i)
        fim = j
        while fim < len(ws) and not separador(ws[fim]):
            fim += 1
        # a atribuição antes de um comando (VAR=x git ...) vale só para
        # ele; a solta e a do export ficam para os comandos seguintes
        vars_do_comando = dict(vars_) if j < fim and ws[i] != "export" else vars_
        for k in range(i, j):
            if re.match(r"^\w+=", ws[k]):
                nome, _, valor = ws[k].partition("=")
                vars_do_comando[nome] = expande(valor, vars_do_comando)
        nome = ws[j].rsplit("/", 1)[-1] if j < fim else ""
        # o env -C (ou --chdir) muda o diretório só do comando que roda
        dir_do_comando = dir_
        for k in range(i, j):
            if ws[k] in ("-C", "--chdir") and k + 1 < j:
                dir_do_comando = muda_dir(dir_do_comando, [ws[k + 1]], vars_do_comando)
            elif ws[k].startswith("--chdir="):
                dir_do_comando = muda_dir(dir_do_comando, [ws[k].split("=", 1)[1]],
                                          vars_do_comando)
        if nome != "git" or not {"commit", "merge", "cherry-pick"} & set(ws[j + 1:fim]):
            registra_escritas(ws[j:fim], corpos, dir_, vars_do_comando, escritos)
        if nome in ("cd", "pushd"):
            dir_ = muda_dir(dir_, ws[j + 1:fim], vars_do_comando)
        elif nome in SHELLS:
            texto = texto_do_c(ws[j + 1:fim])
            if texto is not None:
                yield from commits_nas_palavras(palavras(texto), corpos, dir_do_comando,
                                                dict(vars_do_comando), escritos)
        elif nome == "git":
            yield from commit_do_git(ws[j + 1:fim], corpos, dir_do_comando, vars_do_comando,
                                     escritos, dir_)
        i = fim


REDIRECIONAMENTO = re.compile(r"^\d*(>>?)\|?(.*)$")
# Comandos que só leem os arquivos que citam: mostrar a mensagem antes do
# commit (cat $M && git commit -F $M) não muda o que o commit lê.
SO_LEEM = {"cat", "head", "tail", "wc", "grep", "less", "diff", "file", "stat", "ls",
           "cut"}
GIT_SO_LE = {"add", "show", "diff", "log", "status"}
# As opções curtas com que o awk, o sed, o sort e o uniq só leem: as que
# não levam argumento e as que levam (colado, como -F:, ou na palavra
# seguinte). Qualquer outra, as longas inclusive, conta como possível
# escrita, porque o hook não as conhece todas: o -i e o --in-place do sed,
# o -i inplace e o --profile=arquivo do gawk, o -o do sort e as abreviações
# das longas (sed --in, sort --out=) gravam arquivos. O -f do awk e do sed
# está aqui só para o argumento dele não contar como operando: o programa
# num arquivo tira o comando dos leitores (programa_grava).
LEEM_COM = {"awk": ("", "Ffv"), "gawk": ("", "Ffv"), "sed": ("nErsuz", "efl"),
            "sort": ("bdfgiMhmnRrsuVcCz", "ktST"), "uniq": ("cdDiuz", "fsw")}
# O programa do awk que pode gravar um arquivo sem escrever o nome dele
# (print > FILENAME, ARGV[1], o | para um comando, system), e o getline,
# por cautela; o > da comparação (length > 72) não se distingue dele, e
# conta também.
GRAVA_NO_AWK = re.compile(r"[>|]|\b(?:FILENAME|ARGV|system|getline)\b")

# Em escritos, a lista dos comandos anteriores ao commit, em ordem (ver
# registra_escritas e conteudo_do_arquivo).
COMANDOS = object()


def operandos(ws, sem_argumento, com_argumento):
    """Os operandos de ws (o comando sem o nome), com os redirecionamentos
    e as opções conhecidas tirados; None se há opção que não se conhece."""
    achados, k, opcoes = [], 0, True
    while k < len(ws):
        p = ws[k]
        k += 1
        r = REDIRECIONAMENTO.match(p) or REDIRECIONA_A_ENTRADA.match(p)
        if MARCADOR.match(p):
            continue
        if r:
            if not r.groups()[-1]:
                k += 1  # o alvo, na palavra seguinte
            continue
        if not opcoes or p == "-" or not p.startswith("-"):
            achados.append(p)
        elif p == "--":
            opcoes = False
        elif p.startswith("--"):
            return None
        else:
            for j, letra in enumerate(p[1:], 1):
                if letra in com_argumento:
                    if j == len(p) - 1:
                        k += 1
                    break
                if letra not in sem_argumento:
                    return None
    return achados


def so_le(ws):
    """Se o comando ws só lê os arquivos que cita: os de SO_LEEM, o git
    add, show, diff, log e status logo depois do git sem o --output, e o
    awk, o gawk, o sed, o sort e o uniq com só as opções de LEEM_COM, o
    uniq com no máximo um operando, porque o segundo é a saída, e o awk e
    o gawk sem GRAVA_NO_AWK em nenhum operando. O programa do sed que
    grava um arquivo (o comando w) o nomeia numa palavra que não é só o
    nome do arquivo, e conteudo_do_arquivo o pega; o programa num arquivo
    (-f, --file) não se lê, e o comando conta como escrita de arquivo que
    não se sabe (programa_grava)."""
    nome = ws[0].rsplit("/", 1)[-1] if ws else ""
    if nome in SO_LEEM:
        return True
    if nome == "git" and len(ws) > 1 and ws[1] in GIT_SO_LE:
        # o --output do diff, do log e do show grava o arquivo
        return not any(len(p.split("=", 1)[0]) > 4 and "--output".startswith(p.split("=", 1)[0])
                       for p in ws[2:])
    if nome not in LEEM_COM:
        return False
    if any(p.startswith("$") for p in ws[1:]):
        return False  # a variável sem valor pode ser uma opção que grava
    resto = operandos(ws[1:], *LEEM_COM[nome])
    if resto is None or programa_grava(ws):
        return False
    if nome in ("awk", "gawk") and any(GRAVA_NO_AWK.search(p) for p in resto):
        return False
    return nome != "uniq" or len(resto) <= 1


# As longas com que o awk (o gawk) e o sed leem o programa de um arquivo;
# a abreviação também conta.
PROGRAMA_EM_ARQUIVO = {"awk": ("--file", "--exec", "--include"), "sed": ("--file",)}


def programa_grava(ws):
    """Se o awk ou o sed de ws lê o programa de um arquivo, que o hook não
    lê e que pode gravar qualquer arquivo: o -f e o --file, e no awk o -E
    (--exec) e o -i (--include) de outra biblioteca que não o inplace."""
    nome = ws[0].rsplit("/", 1)[-1] if ws else ""
    if nome not in ("awk", "gawk", "sed"):
        return False
    tipo = "sed" if nome == "sed" else "awk"
    for j, p in enumerate(ws[1:], 1):
        if p == "--":
            break
        longa, igual, arg = p.partition("=")
        opcoes = [o for o in PROGRAMA_EM_ARQUIVO[tipo] if len(longa) > 2 and o.startswith(longa)]
        if not opcoes:
            continue
        if not igual:
            arg = ws[j + 1] if j + 1 < len(ws) else ""
        # só o --include do awk tem a biblioteca inplace, que grava os
        # operandos que nomeia
        if opcoes != ["--include"] or arg != "inplace":
            return True
    curtas = argumentos_das_opcoes(ws[1:], LEEM_COM[nome][1] + ("Ei" if tipo == "awk" else ""))
    return "f" in curtas or "E" in curtas or any(a != "inplace" for a in curtas.get("i", []))


def argumentos_das_opcoes(args, com_argumento):
    """Os argumentos de cada opção curta de com_argumento em args, por
    letra, como {"e": ["s/a/b/", "3p"]}, até o --."""
    achados, k = {}, 0
    while k < len(args):
        p = args[k]
        k += 1
        if p == "--":
            break
        if p == "-" or not p.startswith("-") or p.startswith("--"):
            continue
        for j, letra in enumerate(p[1:], 1):
            if letra in com_argumento:
                arg = p[j + 1:]
                if not arg and k < len(args):
                    arg = args[k]
                    k += 1
                achados.setdefault(letra, []).append(arg)
                break
    return achados


def chave_do_arquivo(palavra, dir_, vars_):
    """O caminho normalizado de palavra, relativo ao cwd do hook ou
    absoluto, para comparar arquivos; None se não se resolve."""
    p = caminho(expande(palavra, vars_))
    if p is None:
        return None
    if p.is_absolute():
        return os.path.normpath(p)
    return None if dir_ is None else os.path.normpath(os.path.join(dir_, p))


def registra_escritas(ws, corpos, dir_, vars_, escritos):
    """Acrescenta a escritos[COMANDOS] o comando ws, que roda antes do
    commit: as palavras dele depois do nome, com as variáveis
    expandidas; os arquivos que ele grava por redirecionamento ou tee,
    com o texto quando é cat ou tee de um heredoc (cat > $M <<'EOF') e
    None quando não; se ele só lê (so_le) e se lê o programa de um
    arquivo (programa_grava). conteudo_do_arquivo decide, no commit, o
    que o -F lê."""
    heredoc = None
    alvos = []
    k = 0
    while k < len(ws):
        m = MARCADOR.match(ws[k])
        r = REDIRECIONAMENTO.match(ws[k])
        if m:
            if ws[k].startswith(("<<", "0<<")):
                heredoc = corpo_do_heredoc(corpos, m)
        elif r:
            alvo = r[2]
            if not alvo and k + 1 < len(ws):
                k += 1
                alvo = ws[k]
            if alvo:
                alvos.append((alvo, r[1] == ">>"))
        elif REDIRECIONA_A_ENTRADA.match(ws[k]):
            e = REDIRECIONA_A_ENTRADA.match(ws[k])
            if e[1] in ("", "0"):
                # o < ou o <<< depois do heredoc toma o lugar dele, e o
                # cat copia o que não se sabe (cat <<'EOF' < outro > msg)
                heredoc = None
            if not e[3]:
                k += 1
        k += 1
    nome = ws[0].rsplit("/", 1)[-1] if ws else ""
    if nome == "tee":
        # o -a, também junto de outras letras (-ia), e o --append abreviado
        anexa = any(a.startswith("--app") and "--append".startswith(a)
                    or re.match(r"^-[^-]*a", a) for a in ws[1:])
        alvos += [(a, anexa) for a in ws[1:] if not a.startswith("-")
                  and not MARCADOR.match(a) and not REDIRECIONAMENTO.match(a)]
    # o cat que cita um arquivo, ou com opção, não copia só o heredoc
    copia_o_heredoc = nome == "tee" or nome == "cat" and operandos(ws[1:], "", "") in ([], ["-"])
    gravados = {}
    for alvo, acrescenta in alvos:
        chave = chave_do_arquivo(alvo, dir_, vars_)
        if chave is not None:
            conhecido = copia_o_heredoc and heredoc is not None and not acrescenta
            gravados[chave] = heredoc if conhecido else None
    palavras = [expande(p, vars_) or p for p in ws[1:] if not MARCADOR.match(p)]
    # as opções se classificam já expandidas: o OPT=-o de sort "$OPT" msg
    expandidas = ws[:1] + [expande(p, vars_) or p for p in ws[1:]]
    escritos.setdefault(COMANDOS, []).append({
        "palavras": palavras, "dir": dir_, "vars": dict(vars_), "le": so_le(expandidas),
        "gravados": gravados, "desconhecido": programa_grava(expandidas)})


# O que conteudo_do_arquivo devolve quando nenhum comando anterior mexe no
# arquivo: vale o que está no disco.
NO_DISCO = object()


def mesmo_arquivo(a, b):
    """Se as chaves a e b podem nomear o mesmo arquivo: iguais, ou uma
    absoluta que termina na outra, relativa ao cwd do hook, que o parser
    não sabe (cat msg; git commit -F "$PWD/msg"). Pode ser outro arquivo
    (/tmp/msg e msg): vale para o leitor, e não para o que grava."""
    if a is None or b is None or os.path.isabs(a) == os.path.isabs(b):
        return a == b
    absoluta, relativa = (a, b) if os.path.isabs(a) else (b, a)
    return not relativa.startswith("..") and absoluta.endswith("/" + relativa)


# O glob e as chaves do shell: o parser não guarda as aspas, e conta
# também o que estava entre elas.
GLOB = re.compile(r"[*?[]|\{[^{}]*,[^{}]*\}")


def alternativas(palavra):
    """As palavras em que as chaves de palavra se expandem: d/{m,n}.txt dá
    d/m.txt e d/n.txt."""
    m = re.search(r"\{([^{}]*,[^{}]*)\}", palavra)
    if not m:
        return [palavra]
    return [a for parte in m[1].split(",")
            for a in alternativas(palavra[:m.start()] + parte + palavra[m.end():])]


def casa_o_padrao(palavra, chave, reg):
    """Se o padrão de palavra, no diretório do comando reg, pode nomear o
    arquivo chave: pelo caminho inteiro quando os dois são relativos ou os
    dois absolutos, e só pelo nome quando não."""
    for alternativa in alternativas(palavra):
        k = chave_do_arquivo(alternativa, reg["dir"], reg["vars"])
        if k is None:
            return True  # um $ que não se resolve pode ser qualquer coisa
        if os.path.isabs(k) == os.path.isabs(chave):
            if fnmatch.fnmatchcase(chave, k):
                return True
        elif fnmatch.fnmatchcase(os.path.basename(chave), os.path.basename(k)):
            return True
    return False


def conteudo_do_arquivo(chave, escritos):
    """O que o commit lê do arquivo chave depois dos comandos
    anteriores, na ordem deles: o texto do último cat ou tee de um
    heredoc para ele, pelo mesmo caminho; None quando um comando o grava
    de outro jeito ou por outro caminho que só termina no dele, lê um
    programa de arquivo (programa_grava), tem uma palavra com o nome
    dele que não é o próprio arquivo citado por um leitor (so_le) nem o
    alvo de um redirecionamento de saída, como o -omsg do sort, o of=msg
    do dd, o 'w msg' do sed e o print > "msg" do awk, ou, sem ser leitor,
    um padrão ou uma variável sem valor que pode nomeá-lo; NO_DISCO
    quando nenhum mexe nele."""
    nome = os.path.basename(chave)
    estado = NO_DISCO
    for reg in escritos.get(COMANDOS, []):
        if reg["desconhecido"]:
            estado = None
            continue
        for gravado, texto in reg["gravados"].items():
            if gravado == chave:
                estado = texto
            elif mesmo_arquivo(gravado, chave):
                # só o fim do caminho casa: pode ser outro arquivo (/tmp/msg)
                estado = None
        for p in reg["palavras"]:
            if nome not in p and not GLOB.search(p) and "$" not in p:
                continue
            r = REDIRECIONAMENTO.match(p)
            if nome not in p:
                # o padrão (d/*.txt, d/{m,n}.txt) ou a variável sem valor
                # (d/$f.txt) que pode nomear o arquivo
                if not reg["le"] and casa_o_padrao(r[2] if r else p, chave, reg):
                    estado = None
                continue
            k = chave_do_arquivo(r[2] if r else p, reg["dir"], reg["vars"])
            if mesmo_arquivo(k, chave) and (reg["le"] or any(
                    mesmo_arquivo(k, g) for g in reg["gravados"])):
                continue
            estado = None
    return estado


def pula_prefixos(ws, j):
    """O índice do comando, depois das atribuições (VAR=x), de command,
    exec, time, if, !, {..., do env com as opções e atribuições dele e do
    timeout com as opções e a duração."""
    while j < len(ws):
        if re.match(r"^\w+=", ws[j]) or ws[j] in PREFIXOS or ws[j] == "export":
            j += 1
        elif ws[j] == "env":
            j += 1
            while j < len(ws) and (ws[j].startswith("-") or re.match(r"^\w+=", ws[j])):
                j += 2 if ws[j] in ("-u", "-C", "-S", "--chdir", "--unset") else 1
        elif ws[j] == "time":
            j += 1
            while j < len(ws) and ws[j].startswith("-"):
                j += 1
        elif ws[j] == "timeout":
            j += 1
            while j < len(ws) and ws[j].startswith("-"):
                j += 2 if ws[j] in ("-s", "-k") else 1
            j += 1  # a duração
        else:
            return j
    # o timeout ou o env no fim do comando, sem o que eles rodariam
    return min(j, len(ws))


def muda_dir(dir_, args, vars_):
    """O diretório depois de cd args; None se não se sabe (cd -, cd sozinho,
    variável desconhecida, ou um diretório já desconhecido)."""
    args = [a for a in args if not a.startswith("-") or a == "-"]
    if dir_ is None or not args or args[0] == "-":
        return None
    destino = caminho(expande(args[0], vars_))
    return None if destino is None else str(Path(dir_, destino))


def caminho(texto):
    """O Path de texto com o ~ expandido; None se texto é None ou se o ~
    não se resolve (~usuario que não existe)."""
    if texto is None:
        return None
    try:
        return Path(texto).expanduser()
    except RuntimeError:
        return None


def texto_do_c(args):
    """O texto do -c de um shell (bash -lc 'texto'), ou None."""
    for k, a in enumerate(args):
        if re.match(r"^-\w*c\w*$", a):
            return args[k + 1] if k + 1 < len(args) else None
        if not a.startswith("-"):
            return None
    return None


# Em escritos, a chave do que os git add anteriores preparam (ver adicionados).
ADICIONADOS = object()
ADD_TUDO = {"-A", "--all", "-u", "--update"}


def opcoes_do_add(args):
    """As opções de args, com as curtas juntas (-nv) uma a uma."""
    opcoes = set()
    for a in args:
        if a.startswith("--"):
            opcoes.add(a)
        elif a.startswith("-"):
            opcoes.update(f"-{letra}" for letra in a[1:])
    return opcoes


def adicionados(args, dir_, vars_):
    """O que o git add args prepara, em caminhos relativos ao cwd do hook ou
    absolutos, para o commit do mesmo comando, que o hook lê antes de o add
    rodar; None no que não se resolve, a raiz no add sem caminho que pega
    tudo, e nada no que não muda o conteúdo do índice (a simulação e o
    --refresh)."""
    opcoes = opcoes_do_add(args)
    if {"-n", "--dry-run", "--refresh"} & opcoes:
        return []
    caminhos = [expande(p, vars_) for p in alvos(args)]
    if not caminhos and ADD_TUDO & opcoes:
        return ["/"]
    return [p and os.path.join(dir_, p) for p in caminhos]


def indice_para_comparar(vars_, dir_):
    """O GIT_INDEX_FILE de vars_ em caminho normalizado, para o add e o commit
    que o escrevem de jeitos diferentes; vazio no índice padrão."""
    indice = vars_.get("GIT_INDEX_FILE", "")
    return os.path.normpath(os.path.join(dir_, indice)) if indice and dir_ else indice


def commit_do_git(args, corpos, dir_, vars_, escritos, dir_do_shell=None):
    """O commit de git args, se o subcomando é commit, merge ou
    cherry-pick; só o commit e o merge com a mensagem no comando (-m, -F)
    criam o commit ('cria_commit'), e o merge e o cherry-pick levam os
    ramos e as revisões em 'mesclados', para o fixup!; o git add só
    fica anotado em escritos para o commit seguinte. O --git-dir, o
    --work-tree e o GIT_DIR apontam o commit para um repositório que o
    diretório não diz, e o deixam com 'dir' desconhecido. O arquivo do <,
    que o shell abre antes do git -C e do env -C, se resolve em
    dir_do_shell (o próprio dir_, se não vem)."""
    dir_do_shell = dir_ if dir_do_shell is None else dir_do_shell
    if "GIT_DIR" in vars_ or "GIT_WORK_TREE" in vars_:
        dir_ = None
    k = 0
    while k < len(args) and args[k].startswith("-"):
        if args[k].split("=", 1)[0] in ("--git-dir", "--work-tree"):
            dir_ = None
        if args[k] in GIT_COM_ARGUMENTO and k + 1 < len(args):
            if args[k] == "-C":
                dir_ = muda_dir(dir_, [args[k + 1]], vars_)
            k += 2
        else:
            k += 1
    if k < len(args) and args[k] == "cherry-pick":
        # o cherry-pick <base>..<tarefa> do passo 6 leva os commits sem
        # merge; não cria mensagem nova, e só se confere o fixup!
        revisoes = [r for r in (expande(r, vars_) for r in alvos(args[k + 1:]))
                    if r is not None]
        if any(".." in r or r.startswith("^") for r in revisoes):
            levados = [("os commits de " + " ".join(revisoes), revisoes)]
        else:
            levados = [(f"o commit {r}", ["-1", r]) for r in revisoes]
        yield {"mensagens": [], "arquivo": None, "heredoc": None, "reusa": True,
               "fixup": False, "dir": dir_, "cria_commit": False, "mesclados": levados,
               "ramos": []}
        return
    if k < len(args) and args[k] == "add":
        if dir_ is not None:
            indice = indice_para_comparar(vars_, dir_)
            escritos.setdefault(ADICIONADOS, []).extend(
                (indice, p) for p in adicionados(args[k + 1:], dir_, vars_))
        return
    if k < len(args) and args[k] in ("commit", "merge"):
        c = opcoes_do_commit(args[k + 1:], corpos, vars_, args[k])
        c["mesclados"], c["ramos"], c["cria_commit"] = [], [], True
        c["indice"] = vars_.get("GIT_INDEX_FILE", "")
        indice = indice_para_comparar(vars_, dir_)
        c["adicionados"] = [p for i, p in escritos.get(ADICIONADOS, []) if i == indice]
        c["confere_tabela"] = args[k] == "commit" and c["indice"] is not None
        c["caminhos"] = [p and expande(p, vars_) for p in c["caminhos"]]
        if args[k] == "merge":
            c["ramos"] = [r for r in (expande(r, vars_) for r in alvos(args[k + 1:], "merge"))
                          if r is not None]
            c["mesclados"] = [(f"o ramo {r}", [f"HEAD..{r}"]) for r in c["ramos"]]
            c["cria_commit"] = bool(c["mensagens"]) or c["arquivo"] is not None
            c["fixup"] = False  # o --squash do merge não prepara rebase
        c["dir"] = c["dir_do_arquivo"] = dir_
        if c["entrada"] is not None:
            # o -F - < msg lê o msg que o shell abre, no diretório dele
            c["arquivo"], c["dir_do_arquivo"] = c["entrada"], dir_do_shell
        if c["arquivo"] and c["arquivo"] not in ENTRADA_PADRAO:
            # o -F e o < saem expandidos de opcoes_do_commit; sem valor
            # conhecido, o $ fica, e a mensagem não se lê
            chave = chave_do_arquivo(c["arquivo"], c["dir_do_arquivo"], vars_)
            conteudo = NO_DISCO if chave is None else conteudo_do_arquivo(chave, escritos)
            if conteudo is not NO_DISCO:
                c["arquivo"], c["heredoc"] = "-", conteudo
        yield c


# Opções do git merge e do git cherry-pick que levam argumento na palavra
# seguinte.
ALVO_COM_ARGUMENTO = {"-m", "-F", "-s", "-X", "--message", "--file", "--strategy",
                      "--strategy-option", "--into-name", "--cleanup", "--mainline"}


def alvos(args, sub=None):
    """O que um git merge ou um git cherry-pick leva: as palavras que não
    são opção, argumento de opção nem redirecionamento (os ramos do merge,
    as revisões do cherry-pick, com o ^ das exclusões). Com sub, as
    longas abreviadas se resolvem (longa_inteira): --mes x ramo; sem ele,
    o -s é o --signoff do cherry-pick, que não leva argumento."""
    achados, j = [], 0
    while j < len(args):
        p = args[j]
        j += 1
        if p == "-s" and sub is None:
            continue  # no cherry-pick, o -s é o --signoff, sem argumento
        if p in ALVO_COM_ARGUMENTO or (sub and p.startswith("--")
                                       and longa_inteira(p, sub) in ALVO_COM_ARGUMENTO):
            j += 1
        elif MARCADOR.match(p):
            continue
        elif REDIRECIONA_A_ENTRADA.match(p) or REDIRECIONAMENTO.match(p):
            if not (REDIRECIONA_A_ENTRADA.match(p) or REDIRECIONAMENTO.match(p)).groups()[-1]:
                j += 1  # o alvo do <, do <<< ou do >, na palavra seguinte
        elif not p.startswith("-"):
            achados.append(p)
    return achados


# As opções do git commit que mudam o que entra nele, além dos caminhos.
SELECAO_DO_COMMIT = {"a": "todos", "--all": "todos", "i": "inclui", "--include": "inclui",
                     "o": "so", "--only": "so"}


# A entrada padrão redirecionada: < arquivo, <<< texto, com o descritor 0
# opcional (0< msg); o alvo pode vir colado ou na palavra seguinte.
REDIRECIONA_A_ENTRADA = re.compile(r"^(\d*)(<<<|<)(.*)$")


def opcoes_do_commit(args, corpos, vars_, sub="commit"):
    """As opções que decidem a mensagem e o que entra no commit, lidas das
    palavras depois de commit (ou de merge, em sub), com as longas
    abreviadas resolvidas (longa_inteira). O -m que cita variável sai
    expandido, ou None se ela não se resolve; o corpo do heredoc em
    "$(cat <<'EOF' ...)" é literal. O -F - (ou /dev/stdin) lê a última
    entrada padrão do comando, como o bash: o heredoc (o marcador conta
    também depois do --), o texto do <<< ou o arquivo do <, que fica em
    'entrada' para commit_do_git o resolver no diretório do shell."""
    c = {"mensagens": [], "arquivo": None, "heredoc": None,
         "reusa": False, "fixup": False, "caminhos": [], "todos": False,
         "inclui": False, "so": False, "entrada": None}

    def opcao(nome, arg):
        if nome in ("m", "--message"):
            m = CAT_HEREDOC.match(arg)
            # a crase no -m roda um comando, como o $( )
            c["mensagens"].append(corpo_do_heredoc(corpos, m) if m
                                  else None if "`" in arg else expande(arg, vars_))
        elif nome in ("F", "--file"):
            # expandido já aqui: o M=- de git commit -F "$M" < msg é o -F -
            c["arquivo"] = expande(arg, vars_) or arg
        elif nome in ("C", "c", "--reuse-message", "--reedit-message"):
            c["reusa"] = True
        elif nome in ("--fixup", "--squash"):
            c["fixup"] = True
        elif nome == "--pathspec-from-file":
            c["caminhos"].append(None)  # a lista fica num arquivo, que não se lê aqui

    caminhos = False
    entrada = None
    j = 0
    while j < len(args):
        p = args[j]
        j += 1
        m = MARCADOR.match(p)
        r = REDIRECIONAMENTO.match(p)
        e = REDIRECIONA_A_ENTRADA.match(p)
        if m:
            if p.startswith(("<<", "0<<")):  # o 3<<EOF não é a entrada padrão
                entrada = ("heredoc", corpo_do_heredoc(corpos, m))
        elif r or e:
            # o alvo do redirecionamento, na palavra seguinte, não é caminho;
            # o da entrada padrão (< msg, <<< texto) é o que o -F - lê
            alvo = (r or e).groups()[-1]
            if not alvo:
                alvo = args[j] if j < len(args) else ""
                j += 1
            if e and e[1] in ("", "0"):
                entrada = ("texto" if e[2] == "<<<" else "arquivo", alvo)
        elif caminhos:
            c["caminhos"].append(p)
        elif p == "--":
            caminhos = True
        elif p.startswith("--"):
            nome, igual, arg = p.partition("=")
            nome = longa_inteira(nome, sub)
            if nome == "--no-edit":
                c["reusa"] = True
            if nome in SELECAO_DO_COMMIT:
                c[SELECAO_DO_COMMIT[nome]] = True
            if nome in COMMIT_LONGAS_COM_ARGUMENTO:
                if not igual and j < len(args):
                    arg = args[j]
                    j += 1
                opcao(nome, arg)
        elif p.startswith("-") and len(p) > 1:
            for k, letra in enumerate(p[1:], 1):
                if letra in COMMIT_COM_ARGUMENTO:
                    arg = p[k + 1:]
                    if not arg and j < len(args):
                        arg = args[j]
                        j += 1
                    opcao(letra, arg)
                    break
                if letra in "uS" or sub == "merge" and letra in "sX":
                    # o -sort do merge é o -s ort, e não o -t de outra coisa
                    if sub == "merge" and letra in "sX" and not p[k + 1:]:
                        j += 1
                    break
                if letra in SELECAO_DO_COMMIT:
                    c[SELECAO_DO_COMMIT[letra]] = True
        else:
            c["caminhos"].append(p)
    if c["arquivo"] in ENTRADA_PADRAO and entrada:
        tipo, alvo = entrada
        if tipo == "heredoc":
            c["heredoc"] = alvo
        elif tipo == "texto":
            texto = expande(alvo, vars_)
            c["heredoc"] = None if texto is None else texto + "\n"
        elif alvo:
            c["entrada"] = expande(alvo, vars_) or alvo
    return c


def mensagem(c, cwd):
    """O texto da mensagem do commit, ou None se ele não se lê do comando."""
    if c["reusa"] and not c["mensagens"] and not c["arquivo"]:
        return None
    if c["mensagens"]:
        if None in c["mensagens"]:
            return None
        return "\n\n".join(m.strip("\n") for m in c["mensagens"])
    if c["arquivo"] in ENTRADA_PADRAO:
        return c["heredoc"]
    if c["arquivo"]:
        if "$" in c["arquivo"]:
            return None
        arquivo = caminho(c["arquivo"])
        if arquivo is None:
            return None
        if not arquivo.is_absolute():
            dir_ = c.get("dir_do_arquivo", c["dir"])
            if dir_ is None:
                return None
            arquivo = Path(cwd, dir_, arquivo)
        try:
            return arquivo.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            return None
    return None


def problemas_da_mensagem(texto):
    """As regras mecânicas que a mensagem quebra, uma frase por regra."""
    linhas = [l.rstrip() for l in texto.strip("\n").split("\n")]
    if not linhas or not linhas[0].strip():
        return ["a mensagem está vazia"]
    assunto = linhas[0]
    mesclagem = assunto.startswith(("Mescla o ramo ", "Junta o ramo "))
    # o bloco de trailers é o último parágrafo, se todas as linhas dele o são
    paragrafos, atual = [], []
    for l in linhas[2:]:
        if l.strip():
            atual.append(l)
        elif atual:
            paragrafos.append(atual)
            atual = []
    if atual:
        paragrafos.append(atual)
    trailers = paragrafos.pop() if paragrafos and all(TRAILER.match(l) for l in paragrafos[-1]) else []
    corpo = [l for p in paragrafos for l in p]

    problemas = []
    for l in [assunto] + corpo:
        if BANNER.search(l):
            problemas.append(f"banner de IA fora dos trailers: {l.strip()!r}; a "
                             "atribuição vai só no trailer Co-Authored-By")
    for l in corpo + trailers:
        if TRAILER_DE_IA.search(l):
            problemas.append(f"trailer de IA {l.split(':')[0]}: a atribuição vai só "
                             "no Co-Authored-By")
    if "co-authored-by" in assunto.lower():
        problemas.append("trailer no assunto")
    if PREFIXO.match(assunto):
        problemas.append(f"assunto com prefixo ({assunto.split(':')[0]}:); o "
                         "repositório não usa prefixo")
    primeira = assunto.split()[0].lower() if assunto.split() else ""
    if primeira in INGLES:
        problemas.append(f"assunto em inglês ({assunto.split()[0]}); a mensagem é em "
                         "português, no imperativo do repositório (Corrige, Mescla...)")
    if assunto[:1].islower():
        problemas.append("assunto começa em minúscula")
    if assunto.endswith(".") and not ABREVIACAO.search(assunto):
        problemas.append("assunto termina em ponto")
    if not mesclagem and len(assunto) > LARGURA:
        problemas.append(f"assunto com {len(assunto)} colunas; o limite é {LARGURA}")
    if len(linhas) > 1 and linhas[1].strip():
        problemas.append("falta a linha em branco entre o assunto e o corpo")
    if not mesclagem and not corpo:
        problemas.append("sem corpo: todo commit do repositório diz o problema, o "
                         "porquê desta solução e como foi conferida")
    for l in corpo:
        if len(l) > LARGURA and " " in l.strip() and "://" not in l:
            problemas.append(f"linha do corpo com {len(l)} colunas (quebre em "
                             f"{LARGURA}): {l.strip()[:40]!r}...")
    return problemas


def eh_a_skill(nome):
    return nome == "mensagem-de-commit" or str(nome).endswith(":mensagem-de-commit")


LEITURA_NO_CODEX = "cat ~/.agents/skills/mensagem-de-commit/SKILL.md"


def leu_skill_codex(item):
    """O executor do Desktop registrou a leitura bem-sucedida do SKILL.md."""
    if item.get("type") != "CommandExecution" or item.get("exit_code") != 0:
        return False
    for parte in item.get("parsed_cmd") or []:
        if isinstance(parte, dict) and parte.get("type") == "read":
            caminho = parte.get("path")
            if isinstance(caminho, str) and Path(caminho).parts[-2:] == (
                    "mensagem-de-commit", "SKILL.md"):
                return True
    # O Desktop também classifica como unknown o cat com ~ do próprio lembrete.
    argv = item.get("command")
    return (item.get("status") == "completed" and isinstance(argv, list) and len(argv) == 3
            and argv[0] in ("bash", "/bin/bash", "/usr/bin/bash") and argv[1] in ("-c", "-lc")
            and argv[2] == LEITURA_NO_CODEX)


def skill_carregada(dados):
    """True se a skill mensagem-de-commit está no contexto: carregada desde a
    última compactação, ou reanexada por ela (o anexo invoked_skills que o
    Claude Code grava depois do compact_boundary). O transcript do
    subagente fica em <sessão>/subagents/, ou abaixo dali quando o
    subagente é de um workflow. None se o transcript não se lê, inclusive
    o do subagente que ainda não o tem."""
    caminho = dados.get("transcript_path")
    if not isinstance(caminho, str) or not caminho:
        return None
    caminho = Path(caminho)
    if dados.get("agent_id") and not dados.get("turn_id"):
        subagentes = caminho.with_suffix("") / "subagents"
        nome = f"agent-{dados['agent_id']}.jsonl"
        caminho = subagentes / nome
        if not caminho.exists():
            caminho = next(subagentes.rglob(glob.escape(nome)), caminho)
    try:
        linhas = caminho.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError):
        return None
    carregada = False
    for linha in linhas:
        try:
            e = json.loads(linha)
        except ValueError:
            continue
        if not isinstance(e, dict):
            continue
        if e.get("type") == "compacted":
            carregada = False
            continue
        if e.get("type") == "event_msg":
            evento = e.get("payload")
            if isinstance(evento, dict) and evento.get("type") == "item_completed":
                item = evento.get("item")
                if isinstance(item, dict) and leu_skill_codex(item):
                    carregada = True
            continue
        if e.get("type") == "system" and e.get("subtype") == "compact_boundary":
            carregada = False
            continue
        anexo = e.get("attachment")
        if (e.get("type") == "attachment" and isinstance(anexo, dict)
                and anexo.get("type") == "invoked_skills"):
            if any(isinstance(s, dict) and eh_a_skill(s.get("name"))
                   for s in anexo.get("skills") or []):
                carregada = True
            continue
        registro = e.get("message")
        conteudo = registro.get("content") if isinstance(registro, dict) else None
        if e.get("type") == "user":
            textos = [conteudo] if isinstance(conteudo, str) else [
                b.get("text") for b in conteudo if isinstance(b, dict)
                and b.get("type") == "text" and isinstance(b.get("text"), str)
            ] if isinstance(conteudo, list) else []
            if any("<command-name>/mensagem-de-commit</command-name>" in t for t in textos):
                carregada = True
        elif e.get("type") == "assistant" and isinstance(conteudo, list):
            for b in conteudo:
                entrada = b.get("input") if isinstance(b, dict) else None
                if (isinstance(entrada, dict) and b.get("type") == "tool_use"
                        and b.get("name") == "Skill" and eh_a_skill(entrada.get("skill"))):
                    carregada = True
    return carregada


LEMBRETE = f"""\
Carregue a skill mensagem-de-commit (Skill no Claude; no Codex, leia-a
com {LEITURA_NO_CODEX}) e reveja o commit
pelos critérios do eixo História da revisao-rigorosa antes de commitar:
- uma mudança lógica por commit; mover, renomear ou reformatar vai num
  commit próprio quando esconderia a mudança, e a costura curta que
  segue a troca de nome vai junto dela; a reformatação feita por
  ferramenta vai sozinha quando muda tantos arquivos que a saída do
  git diff não deixa ver a outra mudança, e a que muda poucos pode ir
  no commit da mudança que a pede; só o commit que só reformata entra
  no .git-blame-ignore-revs, e o que cria a configuração do formatador
  junto da saída que ela gera;
- nada que um commit seguinte corrija: o que corrige um commit do ramo
  entra nele, com --amend no último e --fixup=<sha> nos outros, que o
  ramo condensa antes do merge; commit novo só quando o conserto não
  corrige um commit só. Exceções: o commit do teste vermelho de
  propósito do TDD, que o seguinte deixa verde, e o commit consertado
  pelo par novo do conserto sob o TDD que pede teste novo, no fim do
  ramo (docs/processo/ramo-revisao-e-commits.md, "Código: ramo,
  revisão, merge", passo 4, e seção "Commits");
- a mensagem diz o problema, o porquê desta solução e a alternativa
  recusada, e como foi conferida; não descreve a mudança;
- sem banner de IA no assunto nem no corpo; a atribuição vai só no
  trailer Co-Authored-By.
Quando mostrar a mensagem e quando esperar o aprovo:
docs/processo/ramo-revisao-e-commits.md, seção "Commits"."""


def git_saida(dir_, *args, env=None):
    """A saída de git -C dir_ args, ou None se ele falha."""
    try:
        r = subprocess.run(["git", "-C", str(dir_), *args], capture_output=True,
                           text=True, errors="replace", timeout=5, env=env)
    except (OSError, subprocess.SubprocessError):
        return None
    return r.stdout.strip() if r.returncode == 0 else None


def git_comum(dir_):
    """O diretório git comum de dir_ (o mesmo para o checkout principal e
    as worktrees), ou None se dir_ não está num repositório."""
    comum = git_saida(dir_, "rev-parse", "--path-format=absolute", "--git-common-dir")
    return None if comum is None else Path(comum).resolve()


# Na ordem em que se procura o ramo principal, a mesma do git-revisao e do
# claude-datas-guarda; o master vale enquanto o ramo não troca de nome.
RAMOS_PRINCIPAIS = ("main", "master")


def no_ramo_principal(dir_):
    """Se dir_ está no main ou no master, ou com o HEAD destacado na ponta
    de um deles (a worktree do passo 6 do merge). Lê o estado de antes do
    comando: um git checkout no mesmo comando não conta."""
    nome = git_saida(dir_, "symbolic-ref", "--quiet", "--short", "HEAD")
    if nome is not None:
        return nome in RAMOS_PRINCIPAIS
    cabeca = git_saida(dir_, "rev-parse", "--verify", "--quiet", "HEAD")
    return cabeca is not None and any(
        cabeca == git_saida(dir_, "rev-parse", "--verify", "--quiet", f"refs/heads/{r}")
        for r in RAMOS_PRINCIPAIS)


def tem_fixup(dir_, revisoes):
    """Se os commits de revisoes (argumentos do git log) trazem um fixup!,
    squash! ou amend! que a condensação não dobrou."""
    assuntos = git_saida(dir_, "log", "--format=%s", *revisoes, "--")
    return assuntos is not None and any(
        re.match(r"(?:fixup|squash|amend)! ", a) for a in assuntos.splitlines())


# O que a mensagem cita e tem de existir. O sha tem letra e dígito, para
# um número como 2026101 não contar; o caminho vai de uma pasta até uma
# extensão, para a pasta sozinha (docs/adr/), o <chave> de um exemplo e o
# que vem depois de uma barra (a URL) não contarem, e só conta a partir de
# uma pasta da raiz (ver problemas_dos_fatos), para checagem-de-fatos/SKILL.md,
# de outro repositório, não contar; a primeira pasta tem letra ou dígito,
# para ./x/y.md e ../x.md não contarem como pasta "." ou "..".
SHA_CITADO = re.compile(r"(?<![\w/.-])(?=[0-9a-f]*[a-f])(?=[0-9a-f]*\d)[0-9a-f]{7,40}(?![\w/-]|\.\w)")
CAMINHO_CITADO = re.compile(r"(?<![\w/.<@-])(?=[.-]*\w)[\w.-]+(?:/[\w.-]+)+\.[A-Za-z]{1,10}(?![\w/-])")
TAREFA_CITADA = re.compile(r"\btcc-[a-z0-9]{3,4}\b")
ADR_CITADO = re.compile(r"\bADR (\d{4})\b")
# O parágrafo que nomeia outro repositório cita commits de lá (as mensagens
# citam os do .dotfiles-private pelo sha, com o nome do repositório): o sha
# que não é daqui se confere na história do HEAD daquele repositório, se
# ele está na máquina. "dotfiles" sozinho casaria o ~/.dotfiles público.
OUTROS_REPOSITORIOS = [(re.compile(r"dotfiles-private|dotfiles privados"),
                        Path.home() / ".dotfiles-private")]


def paragrafos(texto):
    return [p for p in re.split(r"\n[ \t]*\n", texto) if p.strip()]


def na_historia(dir_, sha, *pontas):
    """Se o commit sha é ancestral de alguma das pontas (o HEAD, o ramo
    mesclado ou o ramo principal: o ramo da tarefa cita um commit feito no
    ramo principal depois de sair dali).
    O commit reescrito por um rebase fica fora delas, embora o objeto
    ainda resolva."""
    return any(git_saida(dir_, "merge-base", "--is-ancestor", sha, p) is not None
               for p in pontas if p)


def existe(raiz, dir_, p, revs):
    """Se o caminho p, relativo à raiz, está no disco ou na árvore de uma
    das revs ("" é o índice)."""
    if Path(raiz, p).exists():
        return True
    return any(git_saida(dir_, "cat-file", "-e", f"{rev}:{p}") is not None for rev in revs)


TAREFAS = ".beads/issues.jsonl"
BD = "bd"
# O hook tem 10 s (.claude/settings.json); o bd --readonly show e o list
# leram o banco do TCC em 0,45 a 2 s (2026-11-21), e leem em mais quando
# outra sessão segura a trava do Dolt. O hook conta o prazo uma vez, desde
# a entrada em conferir(), para todos
# os commits do comando, e deixa o resto dos 10 s para o git e a resposta; a
# série, que não tem teto, dá o prazo a cada commit.
PRAZO_DO_BD = 5


def ids_do_jsonl(texto):
    ids = set()
    for linha in texto.splitlines():
        try:
            ids.add(json.loads(linha)["id"])
        except (ValueError, KeyError, TypeError):
            continue
    return ids


def tarefas_do_banco(dir_):
    """Os ids do .beads/issues.jsonl do checkout principal, que o bd regrava
    a cada escrita; None sem o arquivo."""
    comum = git_comum(dir_)
    if comum is None:
        return None
    try:
        return ids_do_jsonl((comum.parent / TAREFAS).read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError):
        return None


def tarefas_que_faltam(dir_, citadas, banco, revs, indice="", fim_do_bd=None):
    """Das tarefas citadas, as que não existem. O jsonl do checkout
    principal (banco) fica para trás do banco do bd quando o passo 6 do
    merge o restaura ao HEAD, até o bd o regravar; por isso a tarefa que
    falta nele se procura no jsonl das árvores de revs, que o commit que
    a registra prova, e depois no próprio bd. A rev "" é o índice: o de
    GIT_INDEX_FILE quando o comando o dá em indice, nenhum quando indice
    é None (o comando não o deixa ler). O bd tem até fim_do_bd
    (time.monotonic()), ou PRAZO_DO_BD sem ele; as que ele confirma
    entram em banco, que a série reaproveita nos commits seguintes. O bd
    que falta, sai com erro, não responde a lista em JSON ou passa do
    prazo deixa a tarefa como falta."""
    faltam = [t for t in citadas if t not in banco]
    for rev in revs:
        if not faltam:
            return []
        env = None
        if rev == "":
            if indice is None:
                continue
            if indice:
                # como o comando o dá: o git -C dir_ resolve o caminho
                # relativo a partir da raiz da árvore, como o commit
                env = dict(os.environ, GIT_INDEX_FILE=indice)
        texto = git_saida(dir_, "show", f"{rev}:{TAREFAS}", env=env)
        if texto is not None:
            ids = ids_do_jsonl(texto)
            faltam = [t for t in faltam if t not in ids]
    if not faltam:
        return []
    agora = time.monotonic()
    resta = PRAZO_DO_BD if fim_do_bd is None else fim_do_bd - agora
    if resta <= 0:
        return faltam
    try:
        # o list, e não o show, que grava o id em .beads/last-touched mesmo
        # com --readonly, e mudaria o alvo do bd close sem id
        r = subprocess.run([BD, "--readonly", "list", "--all", "--brief", "--json", "-n", "0",
                            "--id", ",".join(faltam)], cwd=dir_,
                           capture_output=True, text=True, errors="replace",
                           timeout=resta, check=True)
        ids = {i["id"] for i in json.loads(r.stdout)}
    except (OSError, subprocess.SubprocessError, ValueError, TypeError, KeyError):
        return faltam
    banco.update(t for t in faltam if t in ids)
    return [t for t in faltam if t not in ids]


def adrs(raiz, dir_, revs):
    """Os números dos ADRs em docs/adr/, no disco e nas revs; None se não há
    a pasta em lugar nenhum."""
    nomes = []
    pasta = Path(raiz, "docs", "adr")
    if pasta.is_dir():
        nomes += [p.name for p in pasta.iterdir()]
    for rev in revs:
        if not rev:
            continue  # o índice não se lista por rev; o disco já o cobre
        lista = git_saida(dir_, "ls-tree", "--name-only", rev, "docs/adr/")
        if lista:
            nomes += [l.rsplit("/", 1)[-1] for l in lista.splitlines()]
    if not nomes and not pasta.is_dir():
        return None
    return {n[:4] for n in nomes if re.match(r"\d{4}-", n)}


REFS = "texto/refs.bib"
# A fonte citada por autor e ano, como no texto: "Kiss (2014", "Blackwell
# e Green (2003", "Green, Petre e Bellamy (1991", "Salvaneschi et al.
# (2017"; a letra que o biblatex acrescenta ao ano (2026a) não conta. Do
# sobrenome composto (Van Roy), a busca acha a última palavra. A inicial
# é qualquer maiúscula latina, Ł e Č inclusive: sem ela, a busca
# recomeçaria no coautor ("Salvaneschi (2013" em "Łopuszański e
# Salvaneschi (2013").
MAIUSCULA = "".join(re.escape(c) for c in map(chr, range(0x250)) if c.isupper())
SOBRENOME = rf"[{MAIUSCULA}][\w'’-]*"
CITACAO = re.compile(rf"\b({SOBRENOME})((?:,\s+{SOBRENOME})*)(?:\s+e\s+({SOBRENOME})|(\s+et\s+al\.))?"
                     r"\s+\((\d{4})[a-z]?\b")
# A linha "Fontes conferidas:" da skill revisao-de-texto, até a linha em
# branco, e as chaves do refs.bib nela (kiss2014, google2026d,
# w3techs2026), fora de caminho (acervo/google2026d.html); a chave sem
# ano (mogk) não se distingue de uma palavra e fica sem conferir.
FONTES_CONFERIDAS = re.compile(r"^Fontes conferidas:(.*?)(?=\n[ \t]*\n|\Z)", re.M | re.S)
CHAVE_CITADA = re.compile(r"(?<![\w/.-])[A-Za-z][A-Za-z0-9-]*?\d{4}[a-z]?(?![\w/-]|\.\w)")
ENTRADA = re.compile(r"^@\w+\{([^,\s]+),", re.M)
# O trecho entre aspas, num parágrafo: a citação transcrita de outro
# texto (a frase que sai, o erro que a errata corrige) não é afirmação da
# mensagem.
ASPAS = re.compile(r'"[^"]*"|“[^”]*”')


def campo(corpo, nome):
    """O valor entre chaves do campo nome da entrada, sem as chaves de
    fora; None sem o campo."""
    m = re.search(rf"^\s*{nome}\s*=\s*\{{", corpo, re.M | re.I)
    if m is None:
        return None
    nivel, i = 1, m.end()
    while i < len(corpo) and nivel:
        nivel += {"{": 1, "}": -1}.get(corpo[i], 0)
        i += 1
    return corpo[m.end():i - 1]


def sobrenomes(pessoas):
    """Os sobrenomes de um campo author ou editor: o que vem antes da
    vírgula, a última palavra sem vírgula, a entidade inteira entre chaves
    ({Google}); o "and" dentro de chaves não separa."""
    nomes, nivel, atual = [], 0, ""
    for parte in re.split(r"(\{|\}|\s+and\s+)", pessoas):
        if parte == "{":
            nivel += 1
        elif parte == "}":
            nivel -= 1
        elif nivel == 0 and re.fullmatch(r"\s+and\s+", parte or ""):
            nomes.append(atual)
            atual = ""
            continue
        atual += parte
    nomes.append(atual)
    saida = []
    for nome in (n.strip() for n in nomes):
        if nome.startswith("{") and nome.endswith("}"):
            sobrenome = nome[1:-1]
        elif "," in nome:
            sobrenome = nome.split(",", 1)[0]
        else:
            sobrenome = nome.rsplit(None, 1)[-1] if nome else ""
        sobrenome = re.sub(r"[{}\\]", "", sobrenome).strip()
        if sobrenome:
            saida.append(sobrenome)
    return saida


def fontes(raiz, dir_, revs):
    """As entradas do refs.bib, no disco e nas revs ("" é o índice), como
    (chave, ano, [sobrenomes]), com o editor quando falta o autor; None se
    o arquivo não está em lugar nenhum. A união cobre a mensagem que cita
    a entrada que o próprio commit tira."""
    textos = []
    try:
        textos.append(Path(raiz, REFS).read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError):
        pass
    for rev in revs:
        if rev is not None:
            texto = git_saida(dir_, "show", f"{rev}:{REFS}")
            if texto is not None:
                textos.append(texto)
    if not textos:
        return None
    entradas = set()
    for texto in textos:
        cabecas = list(ENTRADA.finditer(texto))
        for m, seguinte in zip(cabecas, cabecas[1:] + [None]):
            corpo = texto[m.end():seguinte.start() if seguinte else len(texto)]
            data = campo(corpo, "date") or campo(corpo, "year") or ""
            pessoas = campo(corpo, "author") or campo(corpo, "editor") or ""
            entradas.add((m[1], data[:4], tuple(sobrenomes(pessoas))))
    return entradas


def bate(citado, sobrenome):
    """Se o sobrenome escrito na mensagem é o da entrada, inteiro ou a
    última palavra dele (Roy de Van Roy, Meuter de de Meuter)."""
    c = citado.casefold()
    return c == sobrenome.casefold() or c == sobrenome.split()[-1].casefold()


def problemas_das_fontes(texto, entradas):
    """As citações por autor e ano que não casam com uma entrada do
    refs.bib, e as chaves de "Fontes conferidas:" que não existem, uma
    frase cada. A citação só se confere quando o refs.bib tem, no mesmo
    ano, uma entrada cujo primeiro autor é o primeiro sobrenome dela, e
    então um dos outros autores ficou errado ou faltou ("Britton e Jarvis
    (2001" por Britton e Kutar, "Prodanov (2013" por Prodanov e Freitas).
    A fonte fora do refs.bib cujo primeiro autor tem outra entrada no
    mesmo ano ("Salvaneschi e Mezini (2014") também se recusa, porque não
    se distingue de um coautor errado: escreve-se sem o parêntese
    ("Salvaneschi e Mezini, de 2014").
    O et al. vale com três autores ou mais, como as mensagens o escrevem,
    embora o PDF liste os três (maxcitenames=3 no texto/latex/unemat-comp.cls):
    a abreviação não troca nenhum nome. Sem essa entrada, é uma fonte fora do
    refs.bib, que uma nota de docs/ pode citar, ou um ano errado, que
    fica com o agente; o sobrenome de um coautor (Clarke, em "Stylos,
    Clarke e Myers (2006") não basta. A citação entre aspas fica de
    fora."""
    problemas = []
    aspas, inicio = [], 0
    for paragrafo in re.split(r"(\n[ \t]*\n)", texto):
        aspas += [(inicio + a.start(), inicio + a.end()) for a in ASPAS.finditer(paragrafo)]
        inicio += len(paragrafo)
    for m in CITACAO.finditer(texto):
        if any(a <= m.start() < b for a, b in aspas):
            continue
        primeiro, meio, ultimo, et_al, ano = m.groups()
        citados = [primeiro] + re.findall(SOBRENOME, meio) + ([ultimo] if ultimo else [])
        perto = [(chave, autores) for chave, a, autores in entradas
                 if a == ano and autores and bate(primeiro, autores[0])]
        if not perto:
            continue
        if et_al:
            casa = any(len(autores) >= 3 for _, autores in perto)
        else:
            casa = any(len(autores) == len(citados)
                       and all(bate(c, s) for c, s in zip(citados, autores))
                       for _, autores in perto)
        if not casa:
            lista = "; ".join(sorted(f"{chave}: {', '.join(autores)}"
                                     for chave, autores in perto))
            problemas.append(f"citação que não casa os autores com o {REFS}: "
                             f"\"{' '.join(m[0].split())}\" (lá: {lista}; todos os sobrenomes, na ordem, "
                             "ou o primeiro e et al. com três autores ou mais; a "
                             "fonte fora do refs.bib se escreve sem o parêntese, "
                             "\"Autor e Autor, de AAAA\")")
    chaves = {chave for chave, _, _ in entradas}
    for linha in FONTES_CONFERIDAS.findall(texto):
        for chave in dict.fromkeys(CHAVE_CITADA.findall(linha)):
            if chave not in chaves:
                problemas.append(f"chave de \"Fontes conferidas:\" que não está no {REFS}: "
                                 f"{chave} (a fonte fora do {REFS} se escreve por autor e ano)")
    return problemas


LER_BANCO = object()


def problemas_dos_fatos(texto, dir_, revs, onde, tarefas=LER_BANCO, pontas=None,
                        indice="", fim_do_bd=None):
    """Os shas, caminhos, tarefas e ADRs citados na mensagem que não existem,
    uma frase cada. Além do disco, o caminho e o ADR valem nas árvores de
    revs, que `onde` nomeia na frase: o índice ("") e o HEAD antes do
    commit; o ramo mesclado e o HEAD no git merge; o commit e o pai dele
    na série. O sha tem de estar na
    história de uma das pontas ou do ramo principal, porque o objeto de
    um commit reescrito ainda resolve; sem pontas, a ponta é a primeira
    rev com commit (na série, o próprio commit). Os ids das tarefas se
    leem do jsonl do checkout principal, salvo quando a série os passa,
    lidos uma vez; a que falta nele se procura no jsonl das revs, com o
    índice e o prazo do bd dados em indice e fim_do_bd, e no bd
    (tarefas_que_faltam)."""
    raiz = git_saida(dir_, "rev-parse", "--show-toplevel")
    if raiz is None:
        return []
    pontas = pontas or [next((r for r in revs if r), "HEAD")]
    principal = next((r for r in RAMOS_PRINCIPAIS
                      if git_saida(dir_, "rev-parse", "--verify", "-q", f"refs/heads/{r}")), None)
    nomes = [f"de {p}" for p in pontas]
    if principal and principal not in pontas:
        nomes.append(f"do {principal}")
    historias = (", ".join(nomes[:-1]) + " nem " if len(nomes) > 1 else "") + nomes[-1]
    problemas = []
    for paragrafo in paragrafos(texto):
        # o parágrafo que nomeia outro repositório pode citar commits dele e
        # deste; sem o outro na máquina, o sha que não é daqui fica sem conferir
        outro = next((d for nome, d in OUTROS_REPOSITORIOS if nome.search(paragrafo)), None)
        for sha in dict.fromkeys(SHA_CITADO.findall(paragrafo)):
            if na_historia(dir_, sha, *pontas, principal):
                continue
            if outro is None:
                problemas.append(f"sha citado que não está na história {historias}: {sha} (o "
                                 "commit de outro ramo se cita pelo assunto; o de outro "
                                 "repositório, num parágrafo que o nomeie)")
            elif outro.is_dir() and not na_historia(outro, sha, "HEAD"):
                problemas.append(f"sha citado que não está na história {historias}, nem do "
                                 f"HEAD de {outro}: {sha}")
    for p in dict.fromkeys(CAMINHO_CITADO.findall(texto)):
        if existe(raiz, dir_, p.split("/", 1)[0], revs) and not existe(raiz, dir_, p, revs):
            problemas.append(f"caminho citado que não existe {onde}: {p} (o caminho de "
                             "exemplo se escreve com <chave>)")
    if tarefas is LER_BANCO:
        tarefas = tarefas_do_banco(dir_)
    if tarefas is not None:
        for t in tarefas_que_faltam(dir_, list(dict.fromkeys(TAREFA_CITADA.findall(texto))),
                                    tarefas, revs, indice, fim_do_bd):
            problemas.append(f"tarefa citada que não existe no bd: {t}")
    numeros = adrs(raiz, dir_, revs)
    if numeros is not None:
        for n in dict.fromkeys(ADR_CITADO.findall(texto)):
            if n not in numeros:
                problemas.append(f"ADR citado que não existe em docs/adr/: ADR {n}")
    entradas = fontes(raiz, dir_, revs)
    if entradas is not None:
        problemas += problemas_das_fontes(texto, entradas)
    return problemas


def problemas_da_serie(dir_, intervalo):
    """[(sha curto, assunto, [problemas])] das mensagens de base..ponta, na
    ordem dos commits, só os commits com problema; None se o intervalo
    não se lê. O fixup!, squash! ou amend! fica de fora, porque é
    provisório: o rebase o dobra, e o hook já recusa levá-lo ao ramo principal."""
    saida = git_saida(dir_, "log", "--reverse", "--format=%H%x00%B%x01", intervalo)
    if saida is None:
        return None
    tarefas = tarefas_do_banco(dir_)
    achados = []
    for bloco in saida.split("\x01"):
        if "\x00" not in bloco:
            continue
        sha, texto = bloco.strip("\n").split("\x00", 1)
        if re.match(r"(?:fixup|squash|amend)! ", texto):
            continue
        problemas = problemas_da_mensagem(texto) + problemas_dos_fatos(
            texto, dir_, [sha, f"{sha}^"], "no commit, no pai nem no disco", tarefas)
        if problemas:
            achados.append((sha[:7], texto.split("\n", 1)[0], problemas))
    return achados


def serie(args, dir_=None):
    """O --serie, no repositório de dir_ (o diretório atual): sai com 1 e
    lista no stderr o que falha, 2 se o intervalo não se lê, ou 0 calado."""
    if len(args) != 1 or ".." not in args[0]:
        print("uso: conferir-commit.py --serie <base>..<ponta>", file=sys.stderr)
        return 2
    achados = problemas_da_serie(Path(dir_ or os.getcwd()), args[0])
    if achados is None:
        print(f"conferir-commit: o intervalo {args[0]} não se lê", file=sys.stderr)
        return 2
    for sha, assunto, problemas in achados:
        print(f"conferir-commit: {sha} {assunto}", file=sys.stderr)
        for p in problemas:
            print(f"  - {p}", file=sys.stderr)
    return 1 if achados else 0


# A tabela de procedência, relativa à raiz do repositório.
TABELA = "acervo/procedencia.tsv"


def tabela_do_commit(c, cwd, raiz):
    """O texto da tabela que o commit c grava, ou None se ele não a leva ou
    os caminhos não se leem: a da árvore, se ele a nomeia, tem -a ou um git
    add anterior do mesmo comando a prepara; a do índice, sem caminhos ou
    com --include, que é a do HEAD quando nada dela foi preparado; e nenhuma
    com --only sem caminhos, que grava a do HEAD, e com caminhos que não a
    incluem."""
    if any(p is None or p.startswith(":") or set("*?[") & set(p)
           for p in c["caminhos"] + c["adicionados"]):
        return None
    arquivo = raiz / TABELA
    dir_ = Path(cwd, c["dir"])

    def leva(base, caminhos):
        return any(a == arquivo or a in arquivo.parents
                   for a in (Path(base, p).resolve() for p in caminhos))

    pelo_indice = not c["so"] and (not c["caminhos"] or c["inclui"])
    if c["todos"] or leva(dir_, c["caminhos"]) or (pelo_indice and leva(cwd, c["adicionados"])):
        try:
            return arquivo.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            return None
    if not pelo_indice:
        return None
    env = None
    if c["indice"]:
        env = dict(os.environ, GIT_INDEX_FILE=str(Path(dir_, c["indice"]).resolve()))
    return git_saida(dir_, "show", f":{TABELA}", env=env)


def problemas_da_tabela(c, cwd):
    """O que há de errado nas linhas novas da tabela que o commit c grava;
    as cópias se leem no acervo/ do checkout principal, porque a worktree
    tem só a tabela, e as chaves, no refs.bib do checkout do commit, que
    pode trazer a entrada da cópia nova. A do HEAD que não se lê não vira
    tabela vazia, que faria todas as linhas contarem como novas."""
    dir_ = Path(cwd, c["dir"])
    raiz = git_saida(dir_, "rev-parse", "--show-toplevel")
    comum = git_comum(dir_)
    if raiz is None or comum is None:
        return []
    depois = tabela_do_commit(c, cwd, Path(raiz).resolve())
    antes = git_saida(dir_, "show", f"HEAD:{TABELA}")
    if depois is None or antes is None:
        return []
    acervo = Path(__file__).with_name("conferir-acervo.py")
    spec = importlib.util.spec_from_file_location("conferir_acervo", acervo)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo.problemas_das_linhas_novas(antes, depois, comum.parent / "acervo",
                                             modulo.chaves_do_refs(raiz))


def neste_repositorio(c, cwd):
    """Se o commit c roda neste repositório; não, se o diretório dele não
    se sabe."""
    if c["dir"] is None:
        return False
    comum = git_comum(Path(cwd, c["dir"]))
    return comum is not None and comum == git_comum(REPOSITORIO)


ILEGIVEL = ("a mensagem não se lê do comando (variável, $( ) ou crase que o "
            "hook não resolve, também num heredoc sem aspas no delimitador, -F "
            "vazio, -F - sem heredoc, < nem <<<, arquivo do -F que não existe, "
            "que não é UTF-8 ou que um comando anterior grava ou cita sem só o "
            "ler, awk ou sed anterior que lê o programa de um arquivo, com -f "
            "ou --file, ou, no awk, -E ou -i), e as regras dela ficariam sem "
            "conferência: grave a mensagem num arquivo UTF-8 e rode o git "
            "commit -F <arquivo> num comando próprio, ou passe-a por heredoc "
            "com o delimitador entre aspas (-F - <<'EOF')")


def conferir(dados):
    """A razão da recusa, ou None se o comando passa."""
    # o bd tem PRAZO_DO_BD desde aqui, para todos os commits do comando
    fim_do_bd = time.monotonic() + PRAZO_DO_BD
    entrada = dados.get("tool_input")
    if dados.get("tool_name") not in FERRAMENTAS or not isinstance(entrada, dict):
        return None
    cmd = entrada.get("command")
    if not isinstance(cmd, str) or not any(p in cmd for p in ("commit", "merge", "cherry-pick")):
        return None
    cwd = dados.get("cwd") if isinstance(dados.get("cwd"), str) else os.getcwd()
    if dados.get("tool_name") != "Bash":
        # a aba do terminal abre no cwd que receber (absoluto, com ~ ou
        # relativo) ou no diretório da sessão, o CLAUDE_PROJECT_DIR; o cwd
        # do hook é o do Bash, que segue os cd das chamadas anteriores
        cwd = os.environ.get("CLAUDE_PROJECT_DIR") or cwd
        if isinstance(entrada.get("cwd"), str):
            aba = caminho(entrada["cwd"])
            if aba is None:
                return None
            cwd = str(Path(cwd, aba))
    cs = [c for c in commits(cmd) if neste_repositorio(c, cwd)]
    if not cs:
        return None
    problemas, tabela = [], []
    for c in cs:
        for nome, revisoes in c["mesclados"]:
            if tem_fixup(Path(cwd, c["dir"]), revisoes):
                problemas.append(f"{nome} traz commit fixup!, squash! ou amend!: condense o "
                                 "ramo antes de levá-lo ao ramo principal "
                                 "(docs/processo/ramo-revisao-e-commits.md, passo 5 "
                                 "de \"Código: ramo, revisão, merge\")")
        if not c["cria_commit"]:
            continue
        if c["fixup"] and no_ramo_principal(Path(cwd, c["dir"])):
            problemas.append("git commit --fixup/--squash no ramo principal: o "
                             "fixup! só existe para o rebase --autosquash que "
                             "condensa um ramo antes do merge; faça o conserto "
                             "num ramo próprio")
        texto = mensagem(c, cwd)
        if texto is None and (c["mensagens"] or c["arquivo"] is not None):
            problemas.append(ILEGIVEL)
        if texto is not None:
            problemas += problemas_da_mensagem(texto)
            # na mesclagem, a mensagem cita o que veio pelo ramo mesclado e o
            # que o HEAD já tinha; o commit que conclui a mesclagem com
            # conflito não nomeia o ramo, que se lê no MERGE_HEAD
            dir_ = Path(cwd, c["dir"])
            if c["ramos"]:
                revs, onde = c["ramos"] + ["HEAD"], "no ramo mesclado, no HEAD nem no disco"
                pontas = revs
            else:
                revs, onde = ["", "HEAD"], "no índice, no HEAD nem no disco"
                mesclando = git_saida(dir_, "rev-parse", "-q", "--verify", "MERGE_HEAD")
                pontas = ["HEAD"] + (["MERGE_HEAD"] if mesclando is not None else [])
            # c["indice"] é None quando o comando não deixa ler o índice
            problemas += problemas_dos_fatos(texto, dir_, revs, onde, pontas=pontas,
                                             indice=c["indice"], fim_do_bd=fim_do_bd)
        if c["confere_tabela"]:
            tabela += problemas_da_tabela(c, cwd)
    problemas = list(dict.fromkeys(problemas))
    sem_skill = (any(c["cria_commit"] for c in cs)
                 and skill_carregada(dados) is False)
    if not problemas and not tabela and not sem_skill:
        return None
    partes = ["Commit recusado pela conferência do repositório (bin/conferir-commit.py)."]
    if problemas:
        partes.append("Mensagem:\n" + "\n".join(f"- {p}" for p in problemas))
    if tabela:
        partes.append(f"Linhas novas de {TABELA}: renomeie a cópia antes de escrever "
                      "a linha (AGENTS.md, seção \"Texto\"; ADR 0038):\n"
                      + "\n".join(f"- {p}" for p in dict.fromkeys(tabela)))
    if sem_skill:
        partes.append("A skill mensagem-de-commit não foi carregada nesta sessão "
                      "(ou desde a última compactação).\n" + LEMBRETE)
    return "\n\n".join(partes)


def main():
    if sys.argv[1:2] == ["--serie"]:
        return serie(sys.argv[2:])
    try:
        dados = json.load(sys.stdin)
    except ValueError:
        return 0
    if not isinstance(dados, dict):
        return 0
    razao = conferir(dados)
    if razao:
        json.dump({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": razao}}, sys.stdout, ensure_ascii=False)
    return 0


if __name__ == "__main__":
    sys.exit(main())
