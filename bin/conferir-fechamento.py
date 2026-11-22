#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Lista, ao fim de cada resposta do agente, o que a sessão escreveu e ainda
está fora do HEAD (hook Stop, em .claude/settings.json e .codex/hooks.json).

Entra na lista o arquivo que a sessão escreveu e que continua mudado, ou
novo e não ignorado pelo git, e a tarefa do bd que ela criou, mudou,
fechou ou apagou e que no banco difere do .beads/issues.jsonl do HEAD. Com
a lista cheia, o hook segura a parada e manda commitar ou dizer na
mensagem final, por caminho e por tarefa, quem commita e quando (AGENTS.md,
seção "Commits"). Não segura a resposta cuja mensagem final já nomeia cada
item, nem a que o próprio hook já segurou (stop_hook_active).

A tarefa precisa do banco porque o git status não a mostra: o commit de outra
sessão pelo `bin/juntar-tarefas.py --so` devolve o jsonl da árvore ao HEAD com
as tarefas dela, e a que esta sessão criou fica só no banco. Pela mesma razão,
o próprio .beads/issues.jsonl não entra como arquivo.

De onde sai o que a sessão escreveu, na transcrição:

- o file_path do Edit, do Write e do MultiEdit, e o notebook_path do
  NotebookEdit;
- no Codex Desktop, os arquivos da edição concluída e o comando, seu cwd e
  sua saída nos itens FileChange e CommandExecution do rollout. Um comando
  que falhou pode ter escrito arquivos antes do erro. O git confere quais
  destinos ainda estão fora do HEAD. Os ids que o comando do bd nomeia
  contam mesmo quando ele falhou, e o do bd create só no comando concluído
  com sucesso, porque sai da saída, que no erro pode citar a tarefa de
  outra sessão; todos se comparam com o HEAD da worktree do repositório
  onde ele rodou, e o de um comando que rodou fora delas não se compara;
- o destino de escrita de um comando do Bash ou do terminal do app: o alvo
  de >, >> e tee, os arquivos de sed -i e perl -i, de mv, rm, touch e
  truncate, o último argumento posicional de cp e install, o -o do curl e o
  -O do wget, e os caminhos de git mv, rm, checkout e restore; o caminho
  relativo se resolve pelo cwd da entrada e pelos cd do próprio comando;
- a tarefa que um `bd update`, `close`, `reopen`, `delete`, `dep add`,
  `label add` ou `comments add`, também depois de `bd depois`, nomeia antes
  da primeira opção, e a que um `bd create` devolve na saída.

O que o hook não vê: a escrita por um script ou programa (python3, git
apply, bin/preencher-org.sh), a de um subagente, que vai para outra
transcrição, e o arquivo fora do checkout em que a sessão roda (no Codex
Desktop, fora das worktrees do repositório).
Se um destino já estava mudado antes de um comando falhar, o estado final
do git, sozinho, não identifica quem escreveu nele. Da mesma forma, o id
que um comando nomeia conta sem saber se o bd chegou a rodar (`false &&
bd update <id>`): a tarefa que outra sessão mudou sem commitar entra então
na lista desta.

Fora do hook, `bin/conferir-fechamento.py --tarefas [id...]` lista as
tarefas em que o banco difere do HEAD, inclusive a que só está num dos
dois, todas ou só as dadas, e sai com 1 se houver alguma e com 2 se o bd
ou o git falharem.

A comparação ignora as contagens derivadas (`*_count`) e o `updated_at`: a
escrita que devolve o mesmo conteúdo, como notas acrescentadas e depois
zeradas, muda só o carimbo, que o bd não deixa voltar, e não deixa nada a
commitar.

O hook falha aberto: transcrição que não se lê ou git que falha ao listar
os arquivos não seguram a parada. O bd export ou a leitura do jsonl do HEAD
que falham entram na lista como um item, que manda rodar o --tarefas. O
hook sai com 0 nas falhas que prevê (de arquivo, de valor, de execução e
do subprocesso), e a ordem de seguir vai em JSON no stdout.
"""
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import unquote, urlsplit

from tarefas_jsonl import ler, linhas as linhas_do_jsonl, por_id

EDICAO = {"Edit", "Write", "MultiEdit", "NotebookEdit"}
COMANDO = {"Bash", "mcp__terminal__run_in_terminal"}
SEPARADOR = {"|", "||", "&&", ";", "&", "(", ")", "|&"}
REDIRECAO = {">", ">>", ">|", "&>", "&>>"}
HEREDOC = re.compile(r"<<-?\s*(['\"]?)(\w+)\1[^\n]*\n.*?^\s*\2\s*$", re.S | re.M)
ID = re.compile(r"\b[a-z][a-z0-9]*-[a-z0-9]+(?:\.[0-9]+)*\b")
BD_MUDA = {"update", "close", "reopen", "delete"}
BD_SUB = {"dep": "add", "label": "add", "comments": "add", "comment": "add"}
JSONL = ".beads/issues.jsonl"
VERIFICAR = "bin/conferir-fechamento.py --tarefas"


def git(raiz, *args):
    r = subprocess.run(["git", "-C", str(raiz), *args], capture_output=True)
    if r.returncode:
        raise RuntimeError(r.stderr.decode(errors="replace").strip())
    return r.stdout


def mudados(raiz):
    """{caminho: estado} do git status, com os novos fora do git."""
    saida = git(raiz, "status", "--porcelain=v1", "-z", "--untracked-files=all")
    campos = saida.decode(errors="replace").split("\0")
    estado = {}
    i = 0
    while i < len(campos):
        item = campos[i]
        i += 1
        if len(item) < 4:
            continue
        xy, caminho = item[:2], item[3:]
        estado[caminho] = "novo, fora do git" if xy == "??" else "mudado"
        if "R" in xy or "C" in xy:
            i += 1  # o caminho de origem vem no campo seguinte
    return estado


def segmentos(comando):
    """Os comandos simples, em ordem, cada um como lista de palavras."""
    for linha in HEREDOC.sub("", comando).splitlines():
        try:
            lex = shlex.shlex(linha, posix=True, punctuation_chars=True)
            lex.whitespace_split = True
            palavras = list(lex)
        except ValueError:
            palavras = linha.split()
        atual = []
        for p in palavras:
            if p in SEPARADOR:
                if atual:
                    yield atual
                atual = []
            else:
                atual.append(p)
        if atual:
            yield atual


def alvos(palavras):
    """Os destinos de escrita de um comando simples."""
    saida, resto, i = [], [], 0
    while i < len(palavras):
        if palavras[i] in REDIRECAO and i + 1 < len(palavras):
            saida.append(palavras[i + 1])
            i += 2
            continue
        resto.append(palavras[i])
        i += 1
    while resto and ("=" in resto[0] and not resto[0].startswith("-")):
        resto = resto[1:]  # VAR=valor antes do comando
    if not resto:
        return saida
    nome, args = os.path.basename(resto[0]), resto[1:]
    posicionais = [a for a in args if not a.startswith("-")]
    if nome == "tee":
        saida += posicionais
    elif nome in {"sed", "perl"} and any(
            a.startswith("-i") or a == "--in-place" or
            (nome == "perl" and re.match(r"-[nplaw0-9]*i", a)) for a in args):
        script_a_parte = any(a in {"-e", "-f"} or a.startswith("--expression")
                             for a in args)
        saida += posicionais if script_a_parte else posicionais[1:]
    elif nome in {"mv", "rm", "touch", "truncate"}:
        saida += posicionais
    elif nome in {"cp", "install"} and posicionais:
        saida.append(posicionais[-1])
    elif nome in {"curl", "wget"}:
        opcao = {"curl": {"-o", "--output"}, "wget": {"-O", "--output-document"}}[nome]
        saida += [b for a, b in zip(args, args[1:]) if a in opcao]
    elif nome == "git":
        sub = next((a for a in args if not a.startswith("-")), None)
        if sub in {"mv", "rm", "checkout", "restore"}:
            saida += [a for a in posicionais[1:] if a != "--"]
    return saida


def segmentos_com_diretorio(comando, cwd):
    """Cada comando simples com o diretório de trabalho após os cd."""
    base = Path(cwd)
    for palavras in segmentos(comando):
        if palavras[0] == "cd":
            alvo = palavras[1] if len(palavras) > 1 else "~"
            # O cd lógico do shell resolve .. antes de atravessar um link.
            base = Path(os.path.normpath(base / os.path.expanduser(alvo)))
        else:
            yield base, palavras


def destinos(comando, cwd):
    """Os caminhos absolutos em que o comando escreve."""
    saida = set()
    for base, palavras in segmentos_com_diretorio(comando, cwd):
        for alvo in alvos(palavras):
            if "$" in alvo or any(c in alvo for c in "*?[`"):
                continue
            saida.add(str(base / os.path.expanduser(alvo)))
    return saida


def tarefas_do_bd(comando, resultado, cwd=None):
    """O diretório e o id de cada operação. Sem cwd, vale o checkout da sessão."""
    ids = set()
    for base, palavras in segmentos_com_diretorio(comando, cwd or "."):
        if os.path.basename(palavras[0]) != "bd" or len(palavras) < 2:
            continue
        resto = palavras[1:]
        if resto[0] == "depois":
            resto = resto[1:]
        if not resto:
            continue
        sub, args = resto[0], resto[1:]
        if sub == "create":
            achado = ID.search(resultado)
            if achado:
                ids.add((base if cwd else None, achado.group()))
            continue
        if sub in BD_SUB:
            if not args or args[0] != BD_SUB[sub]:
                continue
            args = args[1:]
        elif sub not in BD_MUDA:
            continue
        for a in args:
            if a.startswith("-"):
                break
            if ID.fullmatch(a):
                ids.add((base if cwd else None, a))
    return ids


def texto_do_resultado(conteudo):
    if isinstance(conteudo, str):
        return conteudo
    if isinstance(conteudo, list):
        return "\n".join(c["text"] for c in conteudo
                         if isinstance(c, dict) and isinstance(c.get("text"), str))
    return ""


def objeto(valor):
    return valor if isinstance(valor, dict) else {}


def caminho_local(nome):
    """O caminho absoluto, inclusive nas URIs file: do executor local."""
    if not isinstance(nome, str):
        return None
    if nome.startswith("file:"):
        uri = urlsplit(nome)
        if uri.netloc not in ("", "localhost"):
            return None
        nome = unquote(uri.path)
    return nome if os.path.isabs(nome) else None


def ler_item_codex(item, escritos, ids):
    """Acumula destinos de escrita e tarefas. Devolve o texto da resposta final."""
    tipo = item.get("type")
    if tipo == "AgentMessage" and item.get("phase") == "final_answer":
        return texto_do_resultado(item.get("content"))
    status = item.get("status")
    if tipo == "FileChange" and status == "completed":
        for nome, mudanca in objeto(item.get("changes")).items():
            if not isinstance(mudanca, dict):
                continue
            destinos_ = (nome, mudanca.get("move_path"))
            escritos.update(p for d in destinos_ if (p := caminho_local(d)))
    elif tipo == "CommandExecution" and status in {"completed", "failed"}:
        cwd = caminho_local(item.get("cwd"))
        argv = item.get("command")
        if cwd and isinstance(argv, list) and all(isinstance(a, str) for a in argv):
            shell = (len(argv) == 3 and os.path.basename(argv[0]) in
                     {"bash", "sh", "zsh", "dash"} and argv[1] in {"-lc", "-c"})
            comando = argv[2] if shell else shlex.join(argv)
            escritos.update(destinos(comando, cwd))
            # O id que o comando nomeia vale mesmo se um passo seguinte falhou;
            # o do bd create sai da saída, que só se lê no comando bem-sucedido.
            sucesso = status == "completed" and item.get("exit_code") == 0
            resultado = texto_do_resultado(item.get("aggregated_output")) if sucesso else ""
            ids.update(tarefas_do_bd(comando, resultado, cwd))
    return None


def ler_transcricao(caminho):
    """(caminhos escritos, ids de tarefa mudados, texto da última resposta)."""
    escritos, ids, ultima = set(), set(), ""
    pendentes = {}
    with open(caminho, encoding="utf-8", errors="replace") as f:
        for linha in f:
            try:
                d = json.loads(linha)
            except ValueError:
                continue
            if not isinstance(d, dict):
                continue
            if d.get("type") == "event_msg":
                evento = objeto(d.get("payload"))
                if evento.get("type") == "item_completed":
                    resposta = ler_item_codex(objeto(evento.get("item")), escritos, ids)
                    if resposta is not None:
                        ultima = resposta
                elif evento.get("type") == "task_started":
                    ultima = ""
                continue
            conteudo = objeto(d.get("message")).get("content")
            if not isinstance(conteudo, list):
                continue
            textos = []
            for c in conteudo:
                if not isinstance(c, dict):
                    continue
                if c.get("type") == "text" and d.get("type") == "assistant":
                    textos.append(texto_do_resultado(c.get("text")))
                elif c.get("type") == "tool_use":
                    entrada = objeto(c.get("input"))
                    caminho = entrada.get("file_path") or entrada.get("notebook_path")
                    if c.get("name") in EDICAO and isinstance(caminho, str):
                        escritos.add(caminho)
                    elif c.get("name") in COMANDO and isinstance(entrada.get("command"), str):
                        comando = entrada["command"]
                        escritos |= destinos(comando, d.get("cwd") or os.getcwd())
                        if re.search(r"\bbd\b", comando):
                            pendentes[c.get("id")] = comando
                            ids |= tarefas_do_bd(comando, "")
                elif c.get("type") == "tool_result" and c.get("tool_use_id") in pendentes:
                    ids |= tarefas_do_bd(pendentes.pop(c["tool_use_id"]),
                                         texto_do_resultado(c.get("content")))
            if textos:
                ultima = "\n".join(textos)
    return escritos, ids, ultima


def relativo(raiz, caminho):
    try:
        rel = Path(caminho).resolve().relative_to(raiz)
    except (ValueError, OSError, RuntimeError):
        return None
    return None if rel.parts[:2] == (".claude", "worktrees") else rel.as_posix()


def arquivos_fora(raiz, escritos):
    estado = mudados(raiz)
    nossos = {relativo(raiz, e) for e in escritos} - {None, JSONL}
    return {c: estado[c] for c in nossos if c in estado}


def worktrees(raiz):
    saida = git(raiz, "worktree", "list", "--porcelain", "-z").decode(errors="replace")
    return sorted((Path(p.removeprefix("worktree ")) for p in saida.split("\0")
                   if p.startswith("worktree ")), key=lambda p: len(p.parts), reverse=True)


def checkout_do_caminho(caminho, raizes):
    try:
        caminho = Path(caminho).resolve()
    except (ValueError, OSError, RuntimeError):
        return None
    return next((r for r in raizes if caminho.is_relative_to(r)), None)


def arquivos_das_worktrees(raiz, escritos, raizes):
    """No Desktop a mesma sessão pode escrever em mais de um checkout."""
    por_raiz = {}
    for nome in escritos:
        checkout = checkout_do_caminho(nome, raizes)
        if checkout:
            por_raiz.setdefault(checkout, set()).add(nome)
    fora = {}
    for checkout, nomes in por_raiz.items():
        if checkout.is_dir():
            for nome, estado in arquivos_fora(checkout, nomes).items():
                chave = nome if checkout == raiz else str(checkout / nome)
                fora[chave] = estado
    return fora


def banco_e_head(raiz):
    """As tarefas do banco (bd export) e as do jsonl do HEAD, comparáveis."""
    with tempfile.TemporaryDirectory() as pasta:
        destino = Path(pasta) / "banco.jsonl"
        subprocess.run(["bd", "export", "-o", str(destino)], cwd=raiz,
                       capture_output=True, timeout=30, check=True)
        # Pelo texto, e não pelo ler(), que trataria um caminho com ":"
        # (um TMPDIR, por exemplo) como objeto do git.
        banco = por_id(linhas_do_jsonl(destino.read_text(encoding="utf-8"), "bd export"))
    head = por_id(ler(f"HEAD:{JSONL}", cwd=raiz))
    return banco, head


def diferenca(banco, head, ids):
    fora = {}
    for i in sorted(ids):
        if i not in head:
            fora[i] = "no banco e fora do HEAD"
        elif i not in banco:
            fora[i] = "no HEAD e fora do banco"
        elif banco[i] != head[i]:
            fora[i] = "difere do HEAD"
    return fora


def tarefas_fora(raiz, ids):
    if not ids:
        return {}
    banco, head = banco_e_head(raiz)
    return diferenca(banco, head, ids & (set(banco) | set(head)))


def conferir_tarefas(raiz, raizes, operacoes):
    """Compara os ids com o HEAD de cada checkout onde o bd rodou."""
    por_checkout = {}
    for diretorio, id_ in operacoes:
        checkout = checkout_do_caminho(diretorio, raizes) if diretorio else raiz
        if checkout:
            por_checkout.setdefault(checkout, set()).add(id_)
    estados, sem_conferencia = {}, False
    for checkout, ids in sorted(por_checkout.items()):
        try:
            for id_, estado in tarefas_fora(checkout, ids).items():
                if checkout != raiz:
                    estado += f" ({checkout})"
                estados.setdefault(id_, []).append(estado)
        except (OSError, ValueError, RuntimeError, subprocess.SubprocessError):
            sem_conferencia = True
    return {i: ", ".join(e) for i, e in estados.items()}, sem_conferencia


def mensagem(arquivos, tarefas_, sem_conferencia=False):
    linhas = ["Ficou fora do HEAD o que esta sessão escreveu:"]
    linhas += [f"- `{c}`: {e}" for c, e in sorted(arquivos.items())]
    linhas += [f"- tarefa {i}: {e}" for i, e in tarefas_.items()]
    if sem_conferencia:
        linhas.append("- as tarefas desta sessão não se conferiram, porque o bd "
                      f"export ou o jsonl do HEAD falharam: rode `{VERIFICAR}`.")
    linhas.append(
        "Commite o que é desta sessão (AGENTS.md, seção \"Commits\": quem "
        "escreve commita) ou diga na mensagem final, por caminho e por "
        "tarefa, quem commita e quando. O hook lê os destinos de escrita da "
        "transcrição: o item que não for desta sessão se diz como tal.")
    return "\n".join(linhas)


def hook(dados):
    """A razão para seguir, ou None."""
    if dados.get("stop_hook_active"):
        return None
    transcricao = dados.get("transcript_path")
    if not isinstance(transcricao, str):
        return None
    cwd = dados.get("cwd") if isinstance(dados.get("cwd"), str) else os.getcwd()
    raiz = Path(git(cwd, "rev-parse", "--show-toplevel").decode().strip()).resolve()
    escritos, ids, ultima = ler_transcricao(transcricao)
    if isinstance(dados.get("last_assistant_message"), str):
        ultima = dados["last_assistant_message"]
    raizes = worktrees(raiz) if dados.get("turn_id") else []
    arquivos = (arquivos_das_worktrees(raiz, escritos, raizes) if raizes
                else arquivos_fora(raiz, escritos))
    tarefas_, sem_conferencia = conferir_tarefas(raiz, raizes, ids)
    marcas = list(arquivos) + list(tarefas_) + ([VERIFICAR] if sem_conferencia else [])
    if all(m in ultima for m in marcas):
        return None
    return mensagem(arquivos, tarefas_, sem_conferencia)


def listar(ids):
    try:
        raiz = Path(git(os.getcwd(), "rev-parse", "--show-toplevel").decode().strip())
        banco, head = banco_e_head(raiz)
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as e:
        print(f"conferir-fechamento: as tarefas não se conferiram: {e}", file=sys.stderr)
        return 2
    existentes = set(banco) | set(head)
    fora = diferenca(banco, head, ids & existentes if ids else existentes)
    for i, e in fora.items():
        titulo = (banco.get(i) or head.get(i) or {}).get("title", "")
        print(f"{i}\t{e}\t{titulo}")
    return 1 if fora else 0


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["--tarefas"]:
        return listar(set(argv[1:]))
    try:
        razao = hook(json.load(sys.stdin))
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError):
        return 0
    if razao:
        print(json.dumps({"decision": "block", "reason": razao}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
