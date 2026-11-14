# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Leitura e comparação das tarefas do .beads/issues.jsonl.

O bin/juntar-tarefas.py e o bin/conferir-fechamento.py importam daqui, para
lerem o jsonl do mesmo jeito e concordarem sobre o que é uma tarefa que
mudou.
"""

import json
import subprocess


class EntradaRuim(ValueError):
    pass


def linhas(texto, fonte):
    """[(id, linha)] do texto de um jsonl, na ordem dele."""
    # Só o \n separa as linhas: o splitlines() quebraria também num U+2028
    # ou num NEL de dentro de uma descrição.
    saida, vistos = [], set()
    for n, l in enumerate(texto.split("\n"), 1):
        l = l.rstrip("\r")
        if not l.strip():
            continue
        try:
            i = json.loads(l)["id"]
        except (ValueError, KeyError, TypeError):
            i = None
        if not isinstance(i, str) or not i:
            raise EntradaRuim(f"{fonte}:{n}: não é uma tarefa em JSON com id")
        if i in vistos:
            raise EntradaRuim(f"{fonte}:{n}: tarefa {i} repetida")
        vistos.add(i)
        saida.append((i, l))
    return saida


def ler(fonte, cwd=None):
    """[(id, linha)] de um arquivo ou de um objeto do git, na ordem dele.

    Fonte com ":" é um objeto do git (HEAD:caminho, :1:caminho), lido no
    repositório de `cwd`; sem, um arquivo.
    """
    if ":" in fonte:
        p = subprocess.run(["git", "cat-file", "blob", fonte], cwd=cwd,
                           capture_output=True)
        if p.returncode != 0:
            raise EntradaRuim(f"não li {fonte}: {p.stderr.decode(errors='replace').strip()}")
        bruto = p.stdout
    else:
        try:
            with open(fonte, "rb") as f:
                bruto = f.read()
        except OSError as e:
            raise EntradaRuim(f"não li {fonte}: {e.strerror}")
    try:
        texto = bruto.decode("utf-8")
    except UnicodeDecodeError as e:
        raise EntradaRuim(f"{fonte}: não é utf-8 (byte {e.start})")
    return linhas(texto, fonte)


def comparavel(linha):
    """A tarefa sem os campos que o bd regrava sem mudança de conteúdo: as
    contagens derivadas e o updated_at, que muda também quando uma escrita
    devolve o mesmo valor. O comentário fica, no campo comments."""
    return {k: v for k, v in json.loads(linha).items()
            if not k.endswith("_count") and k != "updated_at"}


def por_id(lidas):
    """{id: tarefa comparável} de uma lista de (id, linha)."""
    return {i: comparavel(l) for i, l in lidas}
