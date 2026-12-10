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

Cada cópia é o arquivo sem as declarações import do nível de cima, que
o texto não lista, entre as marcas #region listagem, que o :trecho do
#+INCLUDE lê, com o caminho no repositório num comentário na primeira
linha do trecho, e um cabeçalho fora dele que diz de onde a cópia veio
e como se confere. O código da fonte já passa pelo Prettier de
interfaces-graficas/, e a cópia só muda dele os import, as linhas
em branco do começo e as logo depois deles e a quebra de linha que
falte no fim, para a marca de fim ficar numa linha só dela.

A cópia não se edita: muda-se a fonte, e o script a refaz e apaga a que
perdeu a fonte. Só conta como cópia o arquivo que abre pelo cabeçalho
do script; o resto da pasta fica como está, e o arquivo que não é cópia
com o nome de uma faz o script sair com 2 sem escrever nada. O
--conferir lista no stderr cada cópia desatualizada, que falta ou que
sobra.
"""
import argparse
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

MARCA = "// Cópia, sem os import, para a listagem do texto, de\n"

CABECALHO = MARCA + """\
// {caminho}.
// Não edite: mude a fonte e rode bin/listagens-do-nucleo.py. A fonte
// se confere pelo teste de conformidade da interface
// ({conformidade}), e a cópia, por
// bin/listagens-do-nucleo.py --conferir, que a compara com a fonte.

"""


# A linha que fecha a declaração import como o Prettier a escreve: o
# módulo entre aspas e o ponto e vírgula, depois do import (o import só
# pelo efeito) ou do from.
FIM_DO_IMPORT = re.compile(
    r"""(?:^import\s*|\bfrom\s*)(["'])[^"'\n]+\1;\s*$""")


class ImportSemFim(Exception):
    pass


def sem_imports(codigo):
    """O código sem as declarações import do nível de cima, de uma ou
    mais linhas, nem as linhas em branco logo depois de cada uma e no
    começo. A declaração começa na coluna 0 e termina na linha do
    FIM_DO_IMPORT; no meio, cada linha é recuada ou abre por "}", como o
    Prettier a escreve. A que chega a outra linha, ou ao fim do arquivo,
    sem fechar levanta ImportSemFim, em vez de levar o código junto."""
    saida = []
    dentro = False
    depois_de_import = True
    for linha in codigo.splitlines(keepends=True):
        if dentro:
            if not (linha[:1] in (" ", "\t", "}")):
                raise ImportSemFim(
                    "import sem fim antes de: " + linha.rstrip())
            dentro = not FIM_DO_IMPORT.search(linha.rstrip())
            continue
        if linha.startswith("import ") or linha.startswith("import{") \
                or linha.rstrip() == "import":
            dentro = not FIM_DO_IMPORT.search(linha.rstrip())
            depois_de_import = True
            continue
        if depois_de_import and linha.strip() == "":
            continue
        depois_de_import = False
        saida.append(linha)
    if dentro:
        raise ImportSemFim("import sem fim até o fim do arquivo")
    return "".join(saida)


def difere(f, conteudo):
    """Se o arquivo f falta ou difere de conteudo, comparado em bytes,
    para o arquivo que não é UTF-8 contar como diferente."""
    return not f.is_file() or f.read_bytes() != conteudo.encode("utf-8")


def e_copia(f):
    with f.open(encoding="utf-8", errors="replace") as arquivo:
        return arquivo.readline() == MARCA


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
        try:
            codigo = sem_imports(fonte.read_text(encoding="utf-8"))
        except ImportSemFim as e:
            raise ImportSemFim(f"{caminho}: {e}") from None
        # A marca de fim fica numa linha só dela, que o :trecho exclui.
        if codigo and not codigo.endswith("\n"):
            codigo += "\n"
        resultado[alvo] = (CABECALHO.format(caminho=caminho,
                                            conformidade=conformidade)
                           + "// #region listagem\n"
                           + f"// {caminho}\n"
                           + codigo
                           + "// #endregion listagem\n")
    return resultado


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--raiz", type=Path, default=RAIZ)
    p.add_argument("--conferir", action="store_true")
    args = p.parse_args(argv)
    raiz = args.raiz.resolve()
    if not (raiz / "interfaces-graficas").is_dir():
        print(f"falta {raiz / 'interfaces-graficas'}; nada muda",
              file=sys.stderr)
        return 2
    destino = raiz / "texto" / "codigo" / "nucleo"
    try:
        novas = copias(raiz)
    except ImportSemFim as e:
        print(e, file=sys.stderr)
        return 2
    velhas = {f for f in destino.iterdir() if f.is_file() and e_copia(f)} \
        if destino.is_dir() else set()
    if args.conferir:
        erradas = sorted(
            [f for f, c in novas.items() if difere(f, c)]
            + [f for f in velhas if f not in novas])
        for f in erradas:
            print(f"desatualizada, faltando ou sem fonte: "
                  f"{f.relative_to(raiz).as_posix()}", file=sys.stderr)
        if erradas:
            print("rode bin/listagens-do-nucleo.py", file=sys.stderr)
        return 1 if erradas else 0
    alheios = sorted(f for f in novas if f.is_file() and not e_copia(f))
    for f in alheios:
        print(f"não é cópia, e o script não escreve por cima: "
              f"{f.relative_to(raiz).as_posix()}", file=sys.stderr)
    if alheios:
        return 2
    for f in velhas - set(novas):
        f.unlink()
    destino.mkdir(parents=True, exist_ok=True)
    for f, c in novas.items():
        if difere(f, c):
            f.write_bytes(c.encode("utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
