#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Busca de código do GitHub: package.json que declaram cada candidata (eixo 3).

Roda no host, onde o `gh` autenticado está:
  distrobox-host-exec python3 coletar_gh_code.py [--data AAAA-MM-DD]
Grava <data>/dados/gh-code/<slug>.json com a resposta de `gh api search/code`
e uma linha por consulta em <data>/consultas.tsv. A consulta é
  "\"<pacote>\":" filename:package.json
que casa a chave de dependência no JSON; conta arquivos (total_count), não
repositórios, e o índice de código do GitHub não aceita filtro de data.
"""
import datetime as dt
import json
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import coletar as c  # noqa: E402

FORA = ("react", "solid-js", "rxjs")


def consulta(pacote):
    return f'"\\"{pacote}\\":" filename:package.json'


def main(argv):
    data, resto = c.ler_argumentos(argv)
    if resto:
        sys.exit(f"argumento desconhecido: {' '.join(resto)}; o único é --data AAAA-MM-DD")
    c.definir_data(data)
    pasta = os.path.join(c.DADOS, "gh-code")
    os.makedirs(pasta, exist_ok=True)
    for p in [p for p in c.todos_pacotes() if p not in FORA]:
        q = consulta(p)
        arquivo = os.path.join(pasta, f"{c.slug(p)}.json")
        for tentativa in range(4):
            r = subprocess.run(["gh", "api", "-X", "GET", "search/code", "-f", f"q={q}", "-f", "per_page=1"],
                               capture_output=True, text=True)
            if r.returncode == 0:
                break
            if "rate limit" in (r.stderr + r.stdout).lower() or "403" in r.stderr:
                time.sleep(65)
                continue
            break
        with open(arquivo, "w", encoding="utf-8") as f:
            f.write(r.stdout if r.returncode == 0 else json.dumps({"erro": r.stderr.strip()}))
        total = incompleto = None
        try:
            resposta = json.loads(r.stdout)
            total, incompleto = resposta.get("total_count"), resposta.get("incomplete_results")
        except Exception:
            pass
        agora = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        with open(c.LOG, "a", encoding="utf-8") as f:
            f.write(f"{agora}\tgh-code\tgh api search/code q={q}\t{os.path.relpath(arquivo, c.PASTA)}\t"
                    f"rc={r.returncode} n={total} incompleto={incompleto}\n")
        print(f"{p}\t{total}\t{incompleto}\trc={r.returncode}", flush=True)
        time.sleep(7)


if __name__ == "__main__":
    main(sys.argv[1:])
