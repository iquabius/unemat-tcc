#!/usr/bin/env python3
"""Busca de código do GitHub: package.json que declaram cada candidata (eixo 3).

Roda no host (o `gh` autenticado está lá): distrobox-host-exec python3 coletar_gh_code.py
Grava dados/gh-code/<slug>.json com a resposta de `gh api search/code` e uma
linha por consulta em consultas.tsv. A consulta é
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

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from coletar import todos_pacotes, slug  # noqa: E402

PASTA = os.path.join(AQUI, "dados", "gh-code")
LOG = os.path.join(AQUI, "consultas.tsv")


def main():
    os.makedirs(PASTA, exist_ok=True)
    pacotes = [p for p in todos_pacotes() if p not in ("react", "solid-js", "rxjs")]
    for p in pacotes:
        q = f'"\\"{p}\\":" filename:package.json'
        arquivo = os.path.join(PASTA, f"{slug(p)}.json")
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
        total = None
        try:
            total = json.loads(r.stdout).get("total_count")
            incompleto = json.loads(r.stdout).get("incomplete_results")
        except Exception:
            incompleto = None
        agora = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(f"{agora}\tgh-code\tgh api search/code q={q}\t{os.path.relpath(arquivo, AQUI)}\t"
                    f"rc={r.returncode} n={total} incompleto={incompleto}\n")
        print(f"{p}\t{total}\t{incompleto}\trc={r.returncode}", flush=True)
        time.sleep(7)


if __name__ == "__main__":
    main()
