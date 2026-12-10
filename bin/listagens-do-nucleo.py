#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Copia para texto/codigo/nucleo/ o código que o texto lista inteiro: o
módulo principal de cada implementação do núcleo, no corpo, junto da
análise da interface, e o domínio de cada interface, no Apêndice C (ADR
0017).

    bin/listagens-do-nucleo.py              # escreve as cópias
    bin/listagens-do-nucleo.py --conferir   # só confere; sai com 1 se
                                            # alguma difere da fonte

De interfaces-graficas/<interface>/nucleo/<tecnologia>/src/main.ts(x),
sem os testes, vai a texto/codigo/nucleo/<interface>/<tecnologia>.ts(x);
de interfaces-graficas/<interface>/dominio.ts, a
texto/codigo/nucleo/<interface>/dominio.ts. O entorno, a reserva e o
autorais ficam de fora, como na conta de páginas
(docs/processo/estimativa-de-paginas.md, "Como se conta").

Cada cópia é o arquivo sem os import do começo, que o texto não lista,
entre as marcas #region listagem, que o :trecho do #+INCLUDE lê
(readme.org, "Listagens de código"), com o caminho a partir de
interfaces-graficas/ num comentário na primeira linha do trecho, e um
cabeçalho fora dele que diz de onde a cópia veio. O código da fonte já
passa pelo Prettier de interfaces-graficas/, e a cópia não o muda.

A cópia não se edita: muda-se a fonte, e o script a refaz e apaga a que
perdeu a fonte. O --conferir lista no stderr cada cópia desatualizada,
que falta ou que sobra.
"""
import argparse
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--raiz", type=Path, default=RAIZ)
    p.add_argument("--conferir", action="store_true")
    args = p.parse_args(argv)
    fontes = args.raiz / "interfaces-graficas"
    destino = args.raiz / "texto" / "codigo" / "nucleo"
    pares = [(f, destino / f.parts[-5] / (f.parts[-3] + f.suffix))
             for f in fontes.glob("*/nucleo/*/src/main.ts*")
             if ".test." not in f.name]
    pares += [(f, destino / f.parts[-2] / "dominio.ts")
              for f in fontes.glob("*/dominio.ts")]
    for f, alvo in sorted(pares):
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_text("// #region listagem\n" + f.read_text()
                        + "// #endregion listagem\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
