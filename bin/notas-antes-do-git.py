#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Recusa uma vez o comando do git ou do bd cujo processo mora numa nota
de docs/processo/, com a nota na razão da recusa (hook antes do shell).

    uso: bin/notas-antes-do-git.py < json-do-hook

Os comandos e as notas (decisão do autor de 2026-11-10, tcc-ufan):

- git merge, git pull (que faz merge ou rebase), git cherry-pick e git
  rebase: casos-raros-do-merge.md, com os comandos do conflito no
  --no-ff, do ramo com commits além dos dele e da reescrita de um
  commit anterior, que saíram do AGENTS.md em 2026-11-04; o --abort e o
  --quit sozinhos, que só desistem, não contam;
- git tag que cria uma tag (com nome, -a, -s, -m, -F, -f, -u), e não a
  que só lista nem a que apaga (-d): versoes.md, a tag do marco; as
  opções se leem como o git as lê, menos a opção longa abreviada
  (--del), que conta como nome e recusa a mais;
- bd com dolt, sync, init ou import em qualquer palavra:
  tarefas-no-beads.md, onde o banco fica e como recuperá-lo.

O comando conta quando roda neste repositório ou numa worktree dele,
pelo cwd do hook, pelos cd do próprio comando, pelo -C do env, do git e
do bd; o diretório que não se sabe (git -C "$WT", cd -) conta como
deste repositório, porque recusar a mais custa uma releitura, e deixar
passar custa o merge sem a nota. Dentro de sh -c e bash -c também; não
dentro de um script gravado em arquivo nem atrás de um prefixo que o
parser do bin/conferir-commit.py não conhece (eval, xargs, sudo, nice,
crase). O git merge-base, o git rebase-algo e o git tag -l não contam.

Na primeira vez numa sessão, o comando é recusado, e a razão traz a
nota inteira, que o agente lê; o hook grava então uma marca em
<git-common-dir>/notas-lidas/<sessão>/<nota>, e o mesmo comando, ou
outro da mesma nota, passa dali em diante. A sessão é o session_id (o
conversation_id no Cursor), mais o agent_id do subagente, que tem o
próprio contexto. No Claude Code, a marca leva quantas compactações o
transcript tinha (as linhas compact_boundary): depois de mais uma, a
nota volta a ser exigida, porque a compactação pode tê-la tirado do
contexto. No Codex e no Cursor, cujo transcript não tem essa linha, a
marca vale a sessão inteira (decisão de 2026-11-10).

Três agentes, a mesma lógica, um arquivo de configuração para cada:

- Claude Code: PreToolUse do Bash e do terminal do app, em
  .claude/settings.json; responde com hookSpecificOutput e
  permissionDecision "deny";
- Codex: PreToolUse do Bash, em .codex/hooks.json, com a mesma entrada
  e a mesma saída; o Codex só roda o hook do projeto depois de o autor
  o aprovar (/hooks), e de novo a cada mudança do arquivo;
- Cursor: beforeShellExecution, em .cursor/hooks.json; a entrada traz
  command e cwd no primeiro nível e hook_event_name
  "beforeShellExecution", e a saída é permission "deny" com
  agent_message. O Cursor também lê os hooks do .claude/settings.json
  (configurações de terceiros, ligadas por padrão): com as duas, o hook
  roda duas vezes no mesmo comando, e a marca da primeira deixa a
  segunda passar ou recusar com a mesma nota.

Passam sem nada: a entrada que não se lê, a sessão sem id (sem marca, a
recusa se repetiria para sempre), o cwd da aba do terminal que não se
lê, a nota que não se lê, a marca que não se grava e o comando cujas
aspas não fecham. O hook não trava o shell por defeito próprio. O
transcript que não se lê conta como sem compactação.

As marcas são só deste hook e ninguém as apaga: uma pasta pequena por
sessão, que se pode remover inteira (rm -r <git-common-dir>/notas-lidas)
ao custo de cada sessão aberta ler as notas de novo.

O parser do comando vem do bin/conferir-commit.py (palavras, heredocs,
separador, pula_prefixos, muda_dir, texto_do_c, expande, caminho,
git_comum, SHELLS, FERRAMENTAS e GIT_COM_ARGUMENTO), carregado pelo
caminho; o bin/test_notas_antes_do_git.py quebra se um deles mudar.
"""

import glob
import importlib.util
import json
import os
import re
import shlex
import sys
from pathlib import Path

REPOSITORIO = Path(__file__).resolve().parent.parent
NOTAS = REPOSITORIO / "docs" / "processo"

_spec = importlib.util.spec_from_file_location(
    "conferir_commit", Path(__file__).with_name("conferir-commit.py"))
cc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cc)

MERGE = "casos-raros-do-merge.md"
VERSOES = "versoes.md"
BEADS = "tarefas-no-beads.md"
DO_GIT = {"merge": MERGE, "pull": MERGE, "cherry-pick": MERGE, "rebase": MERGE,
          "tag": VERSOES}
DO_BD = {"dolt": BEADS, "sync": BEADS, "init": BEADS, "import": BEADS}
# O que só desiste do merge, do rebase ou do cherry-pick em curso.
DESISTE = {"--abort", "--quit"}
# As opções do git tag, pelo git-tag(1): as que só listam, mostram ou
# apagam; as que criam; e as longas que levam argumento, colado com = ou
# na palavra seguinte (--color e --column só o aceitam com =).
TAG_NAO_CRIA = {"--list", "--contains", "--no-contains", "--points-at", "--merged",
                "--no-merged", "--verify", "--delete"}
TAG_CRIA = {"--annotate", "--sign", "--message", "--file", "--force", "--local-user",
            "--edit"}
TAG_LONGAS_COM_ARGUMENTO = {"--message", "--file", "--local-user", "--sort",
                            "--format", "--cleanup", "--trailer", "--contains",
                            "--no-contains", "--points-at", "--merged", "--no-merged"}
# As curtas: as que só listam ou apagam (o -n leva o número colado); as
# que criam; e as que criam e levam argumento, colado ou na palavra
# seguinte (-mtexto, -m texto).
TAG_CURTAS_NAO_CRIA = set("lndv")
TAG_CURTAS_CRIA = set("asfe")
TAG_CURTAS_COM_ARGUMENTO = set("mFu")
# As opções do bd que mudam o diretório, como o git -C (bd --help, 1.3.0).
BD_DIRETORIO = {"-C", "--directory"}
# O Cursor, quando roda os hooks do .claude/settings.json, chama o Bash de
# Shell.
FERRAMENTAS = cc.FERRAMENTAS | {"Shell"}


def subcomando(args, com_argumento=()):
    """O índice do primeiro argumento que não é opção, pulando as opções
    globais que levam argumento na palavra seguinte; None se não há."""
    k = 0
    while k < len(args):
        a = args[k]
        if a in com_argumento:
            k += 2
        elif a.startswith("-"):
            k += 1
        else:
            return k
    return None


def tag_cria(args):
    """Se o git tag args cria uma tag: lê as opções como o git, sem
    procurar opção dentro do argumento de outra (-mrelease, -m '-l',
    --sort version:refname); cria quando não há opção de listar nem de
    apagar e há opção de criar ou um nome."""
    cria = False
    k = 0
    while k < len(args):
        a = args[k]
        k += 1
        if a == "--":
            return cria or k < len(args)
        if a.startswith("--"):
            nome = a.split("=", 1)[0]
            if nome in TAG_NAO_CRIA:
                return False
            cria = cria or nome in TAG_CRIA
            if nome in TAG_LONGAS_COM_ARGUMENTO and "=" not in a:
                k += 1
        elif a.startswith("-") and len(a) > 1:
            for pos, letra in enumerate(a[1:], 1):
                if letra in TAG_CURTAS_NAO_CRIA:
                    return False
                if letra in TAG_CURTAS_CRIA:
                    cria = True
                elif letra in TAG_CURTAS_COM_ARGUMENTO:
                    cria = True
                    if pos == len(a) - 1:
                        k += 1
                    break
        else:
            cria = True
    return cria


def nota_do_git(args):
    """A nota que o git args (sem o git) pede, e os diretórios do -C."""
    k = subcomando(args, cc.GIT_COM_ARGUMENTO)
    if k is None or args[k] not in DO_GIT:
        return None, []
    dirs = [args[i + 1] for i in range(k - 1) if args[i] == "-C"]
    resto = args[k + 1:]
    if args[k] == "tag" and not tag_cria(resto):
        return None, dirs
    # só a desistência sozinha passa: no meio de outros argumentos, o
    # --abort pode ser o texto de um -m
    if args[k] != "tag" and len(resto) == 1 and resto[0] in DESISTE:
        return None, dirs
    return DO_GIT[args[k]], dirs


def nota_do_bd(args):
    """A nota que o bd args (sem o bd) pede, e os diretórios do -C. Sem
    ler as opções globais do bd, que mudam de versão em versão: qualquer
    palavra igual a um dos subcomandos pede a nota, e o raro bd create
    "sync" recusado a mais custa só uma releitura."""
    nota = next((DO_BD[a] for a in args if a in DO_BD), None)
    dirs = [args[i + 1] for i in range(len(args) - 1) if args[i] in BD_DIRETORIO]
    dirs += [a.split("=", 1)[1] for a in args if a.startswith("--directory=")]
    return nota, dirs


def pedidas(ws, dir_, vars_, raiz_do_hook):
    """As notas que os comandos nas palavras ws pedem, rodando neste
    repositório, seguindo os cd e as atribuições."""
    if ws is None:
        return
    pilha = []
    i = 0
    while i < len(ws):
        if cc.separador(ws[i]):
            for ch in ws[i]:
                if ch == "(":
                    pilha.append((dir_, dict(vars_)))
                elif ch == ")" and pilha:
                    dir_, vars_ = pilha.pop()
            i += 1
            continue
        j = cc.pula_prefixos(ws, i)
        fim = j
        while fim < len(ws) and not cc.separador(ws[fim]):
            fim += 1
        # a atribuição antes de um comando (VAR=x git ...) vale só para
        # ele, e só pelo ambiente (o "$VAR" das palavras dele se expande
        # antes, com o valor de fora); a solta e a do export ficam para os
        # comandos seguintes
        vars_do_comando = dict(vars_) if j < fim and ws[i] != "export" else vars_
        for k in range(i, j):
            if re.match(r"^\w+=", ws[k]):
                nome, _, valor = ws[k].partition("=")
                vars_do_comando[nome] = cc.expande(valor, vars_do_comando)
        nome = ws[j].rsplit("/", 1)[-1] if j < fim else ""
        args = ws[j + 1:fim]
        # o env -C (ou --chdir) muda o diretório só do comando que roda
        dir_do_comando = dir_
        for k in range(i, j):
            if ws[k] in ("-C", "--chdir") and k + 1 < j:
                dir_do_comando = cc.muda_dir(dir_do_comando, [ws[k + 1]], vars_)
            elif ws[k].startswith("--chdir="):
                dir_do_comando = cc.muda_dir(dir_do_comando, [ws[k].split("=", 1)[1]],
                                             vars_)
        if nome in ("cd", "pushd"):
            dir_ = cc.muda_dir(dir_, args, vars_)
        elif nome in cc.SHELLS:
            texto = cc.texto_do_c(args)
            if texto is not None:
                yield from pedidas(cc.palavras(cc.heredocs(texto)[0]), dir_do_comando,
                                   dict(vars_do_comando), raiz_do_hook)
        elif nome in ("git", "bd"):
            if nome == "git":
                nota, dirs = nota_do_git(args)
            else:
                nota, dirs = nota_do_bd(args)
            onde = dir_do_comando
            for d in dirs:
                onde = cc.muda_dir(onde, [d], vars_)
            # o diretório que não se sabe conta como deste repositório
            if nota and (onde is None or neste_repositorio(Path(raiz_do_hook, onde))):
                yield nota
        i = fim


def neste_repositorio(dir_):
    comum = cc.git_comum(dir_)
    return comum is not None and comum == cc.git_comum(REPOSITORIO)


def transcript(dados):
    """O transcript de quem roda o comando: o do subagente, se agent_id."""
    caminho = dados.get("transcript_path")
    if not isinstance(caminho, str) or not caminho:
        return None
    caminho = Path(caminho)
    if dados.get("agent_id"):
        subagentes = caminho.with_suffix("") / "subagents"
        nome = f"agent-{dados['agent_id']}.jsonl"
        candidato = subagentes / nome
        if not candidato.exists():
            candidato = next(subagentes.rglob(glob.escape(nome)), candidato)
        caminho = candidato
    return caminho


def compactacoes(dados):
    """Quantas linhas compact_boundary o transcript tem; 0 se não se lê."""
    caminho = transcript(dados)
    if caminho is None:
        return 0
    try:
        linhas = caminho.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError):
        return 0
    n = 0
    for linha in linhas:
        if "compact_boundary" not in linha:
            continue
        try:
            e = json.loads(linha)
        except ValueError:
            continue
        if isinstance(e, dict) and e.get("type") == "system" \
                and e.get("subtype") == "compact_boundary":
            n += 1
    return n


def sessao(dados):
    sid = dados.get("session_id") or dados.get("conversation_id")
    if not isinstance(sid, str) or not sid:
        return None
    if isinstance(dados.get("agent_id"), str) and dados["agent_id"]:
        sid += "-" + dados["agent_id"]
    return re.sub(r"[^\w.-]", "_", sid)


def marca(sid, nota):
    comum = cc.git_comum(REPOSITORIO)
    return None if comum is None else comum / "notas-lidas" / sid / nota


def entrada(dados):
    """O comando e o cwd, de qualquer dos três agentes; None se não é
    comando de shell."""
    if dados.get("hook_event_name") == "beforeShellExecution":
        cmd, cwd = dados.get("command"), dados.get("cwd")
    elif dados.get("tool_name") in FERRAMENTAS and isinstance(dados.get("tool_input"), dict):
        cmd, cwd = dados["tool_input"].get("command"), dados.get("cwd")
        if dados.get("tool_name") == "mcp__terminal__run_in_terminal":
            # a aba do terminal do app abre no cwd que receber ou no
            # diretório da sessão
            cwd = os.environ.get("CLAUDE_PROJECT_DIR") or cwd
            aba = dados["tool_input"].get("cwd")
            if isinstance(aba, str):
                p = cc.caminho(aba)
                if p is None:
                    return None
                cwd = str(Path(cwd or os.getcwd(), p))
    else:
        return None
    # o comando em lista (["bash", "-lc", "git merge x"]), se o agente o
    # mandar assim, volta ao texto que o shell rodaria
    if isinstance(cmd, list) and all(isinstance(p, str) for p in cmd):
        cmd = shlex.join(cmd)
    if not isinstance(cmd, str):
        return None
    if not isinstance(cwd, str) or not cwd:
        roots = dados.get("workspace_roots")
        cwd = roots[0] if isinstance(roots, list) and roots and isinstance(roots[0], str) \
            else os.getcwd()
    return cmd, cwd


def conferir(dados):
    """A razão da recusa, ou None se o comando passa; grava as marcas das
    notas que a razão leva."""
    e = entrada(dados)
    if e is None:
        return None
    cmd, cwd = e
    if not re.search(r"\b(?:git|bd)\b", cmd):
        return None
    sid = sessao(dados)
    if sid is None:
        return None
    ws = cc.palavras(cc.heredocs(cmd)[0])
    notas = list(dict.fromkeys(pedidas(ws, ".", {}, cwd)))
    if not notas:
        return None
    vez = str(compactacoes(dados))
    faltam = []
    for nota in notas:
        m = marca(sid, nota)
        if m is None:
            continue
        try:
            if m.read_text(encoding="utf-8").strip() == vez:
                continue
        except OSError:
            pass
        try:
            texto = (NOTAS / nota).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        faltam.append((nota, m, texto))
    if not faltam:
        return None
    gravadas = []
    for _, m, _ in faltam:
        try:
            m.parent.mkdir(parents=True, exist_ok=True)
            m.write_text(vez + "\n", encoding="utf-8")
            gravadas.append(m)
        except OSError:
            # todas ou nenhuma: a marca de uma nota que não se mostra
            # deixaria passar sem ela
            for g in gravadas:
                g.unlink(missing_ok=True)
            return None
    nomes = ", ".join(f"docs/processo/{n}" for n, _, _ in faltam)
    partes = [f"Comando recusado uma vez (bin/notas-antes-do-git.py): o processo dele "
              f"está em {nomes}, que segue. Leia a nota, confira se o caso dela se "
              f"aplica, e rode o comando de novo, que passa nesta sessão."]
    for nota, _, texto in faltam:
        partes.append(f"===== docs/processo/{nota} =====\n{texto.rstrip()}")
    return "\n\n".join(partes)


def saida(dados):
    """A resposta do hook no formato do agente, ou None se o comando passa."""
    razao = conferir(dados)
    if not razao:
        return None
    if dados.get("hook_event_name") == "beforeShellExecution":
        return {"continue": True, "permission": "deny",
                "user_message": "Comando recusado uma vez: o agente lê antes a nota "
                                "de docs/processo/ (bin/notas-antes-do-git.py).",
                "agent_message": razao}
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                   "permissionDecision": "deny",
                                   "permissionDecisionReason": razao}}


def main():
    try:
        dados = json.load(sys.stdin)
    except ValueError:
        return 0
    if isinstance(dados, dict):
        r = saida(dados)
        if r:
            json.dump(r, sys.stdout, ensure_ascii=False)
    return 0


if __name__ == "__main__":
    sys.exit(main())
