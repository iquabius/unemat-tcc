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

Cada cópia é o arquivo sem as declarações import do nível de cima (as
ImportDeclaration do TypeScript), que o texto não lista e que o parser
do TypeScript de interfaces-graficas/ acha (bin/imports-do-modulo.mjs;
sem a pasta interfaces-graficas/node_modules/typescript, que o npm ci
ali instala, ou sem o node no PATH, o script sai com 2),
entre as marcas #region listagem, que o :trecho do
#+INCLUDE lê, com o caminho no repositório num comentário na primeira
linha do trecho, e um cabeçalho fora dele que diz de onde a cópia veio
e como se confere. O código da fonte já passa pelo Prettier de
interfaces-graficas/, e a cópia só muda dele as linhas inteiras
dos import, as linhas em branco do começo e as logo depois deles e a
quebra de linha que falte no fim, para a marca de fim ficar numa linha
só dela, com um "\\n"; fora dela, o fim
de linha da fonte, "\\n" ou "\\r\\n", fica como está. A fonte que não é
UTF-8 faz o script sair com 2 e o caminho, como a que o parser dá como
erro de sintaxe e a que tem outro texto, código ou comentário, na linha
de um import.

A cópia não se edita: muda-se a fonte, e o script a refaz e apaga a que
perdeu a fonte. Só conta como cópia o arquivo que abre pelo cabeçalho
do script, que não é link simbólico; o resto da pasta fica como está.
Na escrita, o arquivo que não é cópia, o link simbólico ou a pasta com
o nome de uma fazem o script sair com 2 sem apagar nem escrever nada; o
--conferir os dá como desatualizados. Com texto/, texto/codigo/ ou
texto/codigo/nucleo/ como link simbólico ou arquivo, o script sai com 2
nos dois modos, antes de ler a pasta. O --conferir lista no stderr cada
cópia desatualizada, que falta ou que sobra.

Duas fontes com o mesmo rótulo, como uma tecnologia chamada dominio ou
o main.ts e o main.tsx na mesma src/, fazem o script sair com 2 e os
caminhos, nos dois modos, antes de ler as fontes.
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile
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


# O parser do TypeScript que acha os import, o de interfaces-graficas/
# deste repositório, também quando o --raiz aponta outra árvore.
TYPESCRIPT = RAIZ / "interfaces-graficas" / "node_modules" / "typescript"
IMPORTS = Path(__file__).resolve().parent / "imports-do-modulo.mjs"


class ErroNaFonte(Exception):
    pass


def linhas_dos_imports(raiz, textos):
    """{fonte: [[primeira, última]]}, as linhas, contadas de 0 só pelo
    "\\n", de cada ImportDeclaration do nível de cima de cada texto de
    textos ({fonte: texto}), pelo bin/imports-do-modulo.mjs, que recebe
    os textos pela entrada padrão e não relê o disco. A fonte em que o
    parser acha erro de sintaxe, ou com outro texto (código ou
    comentário) na linha de um import, levanta ErroNaFonte com o caminho
    e a linha do erro de sintaxe ou do começo do import; a falta da
    pasta do typescript ou do node no PATH também, com o nome do que
    falta."""
    if not TYPESCRIPT.is_dir():
        raise ErroNaFonte(f"falta {TYPESCRIPT}: rode npm ci em "
                          "interfaces-graficas/")
    caminhos = {f: f.relative_to(raiz).as_posix() for f in textos}
    entrada = json.dumps({caminhos[f]: t for f, t in textos.items()})
    try:
        feito = subprocess.run(
            ["node", str(IMPORTS), str(TYPESCRIPT)], input=entrada,
            cwd=raiz, capture_output=True, text=True)
    except FileNotFoundError:
        raise ErroNaFonte("falta o node no PATH, que roda o "
                          "bin/imports-do-modulo.mjs") from None
    if feito.returncode != 0:
        raise ErroNaFonte(feito.stderr.rstrip())
    linhas = json.loads(feito.stdout)
    return {f: linhas[c] for f, c in caminhos.items()}


def sem_imports(codigo, intervalos):
    """O código sem as linhas dos intervalos, nem as linhas em branco
    logo depois de cada um e no começo."""
    tirar = {i for a, b in intervalos for i in range(a, b + 1)}
    saida = []
    depois_de_import = True
    for i, linha in enumerate(codigo.split("\n")):
        if i in tirar:
            depois_de_import = True
            continue
        if depois_de_import and linha.strip() == "":
            continue
        depois_de_import = False
        saida.append(linha)
    return "\n".join(saida)


def ler(fonte, raiz):
    """O texto da fonte como está em disco, sem trocar o "\\r" solto por
    "\\n", que partiria a linha na cópia, nem o "\\r\\n", que mudaria
    o fim de linha da cópia. A fonte que não é UTF-8 levanta ErroNaFonte
    com o caminho."""
    try:
        return fonte.read_bytes().decode("utf-8")
    except UnicodeDecodeError as e:
        raise ErroNaFonte(f"{fonte.relative_to(raiz).as_posix()}: não é "
                          f"UTF-8 (byte {e.start})") from None


def difere(f, conteudo):
    """Se f é link simbólico, não é arquivo ou tem bytes diferentes de
    conteudo: o arquivo que não é UTF-8 conta como diferente, e o link,
    que a escrita recusa, não passa por igual."""
    return (f.is_symlink() or not f.is_file()
            or f.read_bytes() != conteudo.encode("utf-8"))


def fora_da_arvore(raiz):
    """O primeiro de texto/, texto/codigo/ e texto/codigo/nucleo/ que é
    link simbólico ou existe sem ser pasta, ou None. Pelo link, a
    leitura, o apagamento e a escrita sairiam da pasta das cópias; com o
    arquivo, o --conferir pularia a enumeração e a escrita estouraria no
    mkdir."""
    p = raiz
    for parte in ("texto", "codigo", "nucleo"):
        p = p / parte
        if p.is_symlink() or (p.exists() and not p.is_dir()):
            return p
    return None


def trocar(f, dados):
    """Põe dados em f por um arquivo novo na mesma pasta, que o
    os.replace troca pelo velho de uma vez: o hard link para o velho não
    muda, e a escrita interrompida não deixa f pela metade. O arquivo
    novo tem as permissões que o umask daria a um arquivo criado, e sai
    se a escrita ou a troca falham."""
    mascara = os.umask(0)
    os.umask(mascara)
    novo = tempfile.NamedTemporaryFile(dir=f.parent, prefix=f".{f.name}.",
                                       delete=False)
    try:
        with novo:
            novo.write(dados)
            novo.flush()
            os.fchmod(novo.fileno(), 0o666 & ~mascara)
        os.replace(novo.name, f)
    except BaseException:
        os.unlink(novo.name)
        raise


def e_copia(f):
    with f.open(encoding="utf-8", errors="replace") as arquivo:
        return arquivo.readline() == MARCA


def copias(raiz):
    """{caminho da cópia: conteúdo} de cada fonte de raiz."""
    fontes = raiz / "interfaces-graficas"
    destino = raiz / "texto" / "codigo" / "nucleo"
    pares = []
    for src in fontes.glob("*/nucleo/*/src"):
        interface, _, tecnologia, _ = src.relative_to(fontes).parts
        for nome in ("main.ts", "main.tsx"):
            f = src / nome
            if f.is_file():
                pares.append((f, interface,
                              destino / f"{interface}-{tecnologia}{f.suffix}"))
    for f in fontes.glob("*/dominio.ts"):
        if f.is_file():
            interface = f.relative_to(fontes).parts[0]
            pares.append((f, interface, destino / f"{interface}-dominio.ts"))
    pares.sort()
    # O rótulo é o nome da cópia sem a extensão: duas fontes com o mesmo
    # rótulo sobrescreveriam uma a cópia da outra, ou dariam ao texto dois
    # arquivos para um rótulo.
    por_rotulo = {}
    for f, _, alvo in pares:
        por_rotulo.setdefault(alvo.stem, []).append(
            f.relative_to(raiz).as_posix())
    repetidos = [f"rótulo code:{r} repetido: {', '.join(fs)}"
                 for r, fs in sorted(por_rotulo.items()) if len(fs) > 1]
    if repetidos:
        raise ErroNaFonte("\n".join(repetidos))
    textos = {f: ler(f, raiz) for f, _, _ in pares}
    imports = linhas_dos_imports(raiz, textos)
    resultado = {}
    for fonte, interface, alvo in pares:
        caminho = fonte.relative_to(raiz).as_posix()
        conformidade = (fontes / interface / "conformidade.test.ts"
                        ).relative_to(raiz).as_posix()
        codigo = sem_imports(textos[fonte], imports[fonte])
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
    fora = fora_da_arvore(raiz)
    if fora:
        print(f"não é pasta, e o script não lê nem escreve através dela: "
              f"{fora.relative_to(raiz).as_posix()}", file=sys.stderr)
        return 2
    try:
        novas = copias(raiz)
    except ErroNaFonte as e:
        print(e, file=sys.stderr)
        return 2
    velhas = {f for f in destino.iterdir()
              if f.is_file() and not f.is_symlink() and e_copia(f)} \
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
    # Antes de apagar ou escrever qualquer arquivo: o link simbólico, que
    # a escrita trocaria por um arquivo, a pasta e o arquivo que não é
    # cópia no nome de uma cópia param o script.
    alheios = sorted(
        f for f in novas
        if f.is_symlink() or (f.exists() and not f.is_file())
        or (f.is_file() and not e_copia(f)))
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
            trocar(f, c.encode("utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
