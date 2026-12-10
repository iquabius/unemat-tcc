#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Copia para texto/codigo/nucleo/ o código que o texto lista inteiro: o
módulo principal de cada implementação do núcleo, no corpo, junto da
análise da interface, e o domínio do Placar ao Vivo, da Reserva de
Passagem e da Planilha (o Contador não tem), no Apêndice C (ADR 0017).

    bin/listagens-do-nucleo.py              # escreve as cópias
    bin/listagens-do-nucleo.py --conferir   # só confere; sai com 1 se
                                            # alguma difere da fonte

De interfaces-graficas/<interface>/nucleo/<tecnologia>/src/main.ts(x),
sem os testes, vai a texto/codigo/nucleo/<interface>-<tecnologia>.ts(x);
de interfaces-graficas/<interface>/dominio.ts, a
texto/codigo/nucleo/<interface>-dominio.ts. O nome é o do rótulo da
listagem sem o code: (readme.org, "Listagens de código"). Só se
copiam esses dois; o autorais/ fica de fora, como na conta de páginas
(docs/processo/estimativa-de-paginas.md, "Como se conta").

Cada cópia é o arquivo sem os import do começo, que o texto não lista,
entre as marcas #region listagem, que o :trecho do #+INCLUDE lê
(readme.org, "Listagens de código"), com o caminho no repositório num
comentário na primeira linha do trecho, e um cabeçalho fora dele que
diz de onde a cópia veio e como se confere. O código da fonte já
passa pelo Prettier de interfaces-graficas/, e a cópia não o muda.

A cópia não se edita: muda-se a fonte, e o script a refaz e apaga a que
perdeu a fonte. O --conferir lista no stderr cada cópia desatualizada,
que falta ou que sobra.
"""
import argparse
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

CABECALHO = """\
// Cópia, sem os import, para a listagem do texto, de
// {caminho}.
// Não edite: mude a fonte e rode bin/listagens-do-nucleo.py. A fonte
// se confere pelo teste de conformidade da interface
// ({conformidade}), e a cópia, por
// bin/listagens-do-nucleo.py --conferir, que a compara com a fonte.

"""


def sem_imports(codigo):
    """O código sem as declarações import do começo, de uma ou mais linhas,
    nem as linhas em branco entre elas e depois delas. A declaração
    termina na linha que acaba em ponto e vírgula."""
    linhas = codigo.splitlines(keepends=True)
    i = 0
    while i < len(linhas):
        if linhas[i].strip() == "":
            i += 1
        elif linhas[i].startswith("import ") or linhas[i] == "import\n":
            while not linhas[i].rstrip().endswith(";"):
                i += 1
            i += 1
        else:
            break
    return "".join(linhas[i:])


def copias(raiz):
    """{caminho da cópia: conteúdo} de cada fonte de raiz."""
    fontes = raiz / "interfaces-graficas"
    destino = raiz / "texto" / "codigo" / "nucleo"
    pares = []
    for f in fontes.glob("*/nucleo/*/src/main.ts*"):
        if f.suffix in (".ts", ".tsx"):
            interface, _, tecnologia, _, _ = f.relative_to(fontes).parts
            pares.append((f, interface,
                          destino / f"{interface}-{tecnologia}{f.suffix}"))
    for f in fontes.glob("*/dominio.ts"):
        interface = f.relative_to(fontes).parts[0]
        pares.append((f, interface, destino / f"{interface}-dominio.ts"))
    resultado = {}
    for fonte, interface, alvo in sorted(pares):
        caminho = fonte.relative_to(raiz).as_posix()
        conformidade = (fontes / interface / "conformidade.test.ts"
                        ).relative_to(raiz).as_posix()
        resultado[alvo] = (CABECALHO.format(caminho=caminho,
                                            conformidade=conformidade)
                           + "// #region listagem\n"
                           + f"// {caminho}\n"
                           + sem_imports(fonte.read_text())
                           + "// #endregion listagem\n")
    return resultado


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--raiz", type=Path, default=RAIZ)
    p.add_argument("--conferir", action="store_true")
    args = p.parse_args(argv)
    raiz = args.raiz.resolve()
    destino = raiz / "texto" / "codigo" / "nucleo"
    novas = copias(raiz)
    velhas = {f for f in destino.iterdir() if f.is_file()} \
        if destino.is_dir() else set()
    if args.conferir:
        erradas = sorted(
            [f for f, c in novas.items()
             if not f.is_file() or f.read_text() != c]
            + [f for f in velhas if f not in novas])
        for f in erradas:
            print(f"desatualizada, faltando ou sem fonte: "
                  f"{f.relative_to(raiz).as_posix()}", file=sys.stderr)
        if erradas:
            print("rode bin/listagens-do-nucleo.py", file=sys.stderr)
        return 1 if erradas else 0
    for f in velhas - set(novas):
        f.unlink()
    destino.mkdir(parents=True, exist_ok=True)
    for f, c in novas.items():
        if not f.is_file() or f.read_text() != c:
            f.write_text(c)
    return 0


if __name__ == "__main__":
    sys.exit(main())
