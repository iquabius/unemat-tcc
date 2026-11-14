#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Google Trends pelo pytrends 4.9.2 (biblioteca não oficial), eixo 6.

Roda no host, num ambiente com o pytrends 4.9.2 (.venv-trends/, fora do git):
  distrobox-host-exec .venv-trends/bin/python coletar_trends.py [--data AAAA-MM-DD] [grupo...]
O Trends compara no máximo 5 termos por consulta, e o índice (0 a 100) é
relativo dentro da consulta: 100 é o pico do termo mais buscado do grupo no
período. Números de grupos diferentes não se comparam. Cada grupo grava
<data>/dados/trends/<grupo>-<periodo>.csv (série semanal) e uma linha em
<data>/consultas.tsv.
"""
import datetime as dt
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import coletar as c  # noqa: E402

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


def periodos():
    """Os períodos de 5 anos e de 12 meses que terminam na véspera da medida."""
    vespera = c.JANELA_NOVA[1]
    return {"5anos": f"{c.CINCO_ANOS} {vespera}", "12meses": f"{c.UM_ANO} {vespera}"}


def registrar(grupo, periodo, timeframe, arquivo, status):
    agora = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with open(c.LOG, "a", encoding="utf-8") as f:
        f.write(f"{agora}\ttrends\tpytrends interest_over_time {json.dumps(GRUPOS[grupo], ensure_ascii=False)} "
                f"timeframe={timeframe} geo=''\t{arquivo}\t{status}\n")


def main(argv):
    data, pedidos = c.ler_argumentos(argv)
    desconhecidos = [g for g in pedidos if g not in GRUPOS]
    if desconhecidos:
        sys.exit(f"grupo desconhecido: {', '.join(desconhecidos)}; grupos: {' '.join(GRUPOS)}")
    from pytrends.request import TrendReq

    c.definir_data(data)
    grupos = {k: v for k, v in GRUPOS.items() if not pedidos or k in pedidos}
    pasta = os.path.join(c.DADOS, "trends")
    os.makedirs(pasta, exist_ok=True)
    py = TrendReq(hl="en-US", tz=240)  # sem retries: o pytrends 4.9.2 quebra com o urllib3 2
    for grupo, termos in grupos.items():
        for periodo, tf in periodos().items():
            arquivo = os.path.join(pasta, f"{grupo}-{periodo}.csv")
            rel = os.path.relpath(arquivo, c.PASTA)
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
                registrar(grupo, periodo, tf, rel, f"ok linhas={len(df)} medias={json.dumps(medias, ensure_ascii=False)}")
                print(grupo, periodo, len(df), medias, flush=True)
            except Exception as e:
                registrar(grupo, periodo, tf, rel, f"erro:{type(e).__name__}:{str(e)[:120]}")
                print(grupo, periodo, "ERRO", type(e).__name__, str(e)[:200], flush=True)
            time.sleep(20)


if __name__ == "__main__":
    main(sys.argv[1:])
