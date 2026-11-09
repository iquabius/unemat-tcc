#!/usr/bin/env python3
"""Google Trends pelo pytrends 4.9.2 (biblioteca não oficial), eixo 6.

Roda no host, no ambiente .venv-trends:
  distrobox-host-exec .venv-trends/bin/python coletar_trends.py
O Trends compara no máximo 5 termos por consulta, e o índice (0 a 100) é
relativo dentro da consulta: 100 é o pico do termo mais buscado do grupo no
período. Números de grupos diferentes não se comparam. Cada grupo grava
dados/trends/<grupo>-<periodo>.csv (série semanal) e uma linha em consultas.tsv.
"""
import datetime as dt
import json
import os
import time

from pytrends.request import TrendReq

AQUI = os.path.dirname(os.path.abspath(__file__))
PASTA = os.path.join(AQUI, "dados", "trends")
LOG = os.path.join(AQUI, "consultas.tsv")

GRUPOS = {
    "formulario-react": ["react hook form", "formik", "tanstack form", "react final form", "redux form"],
    "formulario-solid": ["tanstack form", "modular forms", "felte", "formisch"],
    "websocket": ["partysocket", "reconnecting-websocket", "react-use-websocket", "websocket-ts", "sockette"],
    "maquina-de-estados": ["xstate", "robot3", "javascript-state-machine", "zag js", "machina js"],
    "padroes-e-plataforma": ["command pattern", "memento pattern", "rxjs", "observable api"],
    # grupos por tecnologia, com termos menos ambíguos ("modular forms" é assunto de matemática;
    # "vest" é peça de roupa)
    "websocket-sem-framework": ["partysocket", "reconnecting-websocket", "websocket-ts", "sockette", "sturdy-websocket"],
    "formulario-solid-2": ["tanstack solid form", "modular forms solid", "felte solid", "formisch", "solid-js form"],
    "formulario-sem-framework": ["final-form", "vest validation", "hyperform", "just-validate", "pristinejs"],
    "websocket-react": ["react-use-websocket", "react-websocket", "react-use-websocket-lite"],
}
import sys as _sys
if len(_sys.argv) > 1:
    GRUPOS = {k: v for k, v in GRUPOS.items() if k in _sys.argv[1:]}
PERIODOS = {"5anos": "2021-10-25 2026-10-24", "12meses": "2025-10-25 2026-10-24"}


def registrar(grupo, periodo, arquivo, status):
    agora = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(f"{agora}\ttrends\tpytrends interest_over_time {json.dumps(GRUPOS[grupo], ensure_ascii=False)} "
                f"timeframe={PERIODOS[periodo]} geo=''\t{arquivo}\t{status}\n")


def main():
    os.makedirs(PASTA, exist_ok=True)
    py = TrendReq(hl="en-US", tz=240)  # sem retries: o pytrends 4.9.2 quebra com o urllib3 2
    for grupo, termos in GRUPOS.items():
        for periodo, tf in PERIODOS.items():
            arquivo = os.path.join(PASTA, f"{grupo}-{periodo}.csv")
            rel = os.path.relpath(arquivo, AQUI)
            try:
                for tentativa in range(4):
                    try:
                        py.build_payload(termos, timeframe=tf, geo="")
                        df = py.interest_over_time()
                        break
                    except Exception as e:
                        if "429" not in str(e) or tentativa == 3:
                            raise
                        time.sleep(60 * (tentativa + 1))
                df.to_csv(arquivo)
                medias = {t: round(float(df[t].mean()), 1) for t in termos if t in df}
                registrar(grupo, periodo, rel, f"ok linhas={len(df)} medias={json.dumps(medias, ensure_ascii=False)}")
                print(grupo, periodo, len(df), medias, flush=True)
            except Exception as e:
                registrar(grupo, periodo, rel, f"erro:{type(e).__name__}:{str(e)[:120]}")
                print(grupo, periodo, "ERRO", type(e).__name__, str(e)[:200], flush=True)
            time.sleep(20)


if __name__ == "__main__":
    main()
