#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""conferir-acervo.py — confere o nome e a procedência das cópias do acervo
(ADR 0038 e ADR 0039).

    uso: bin/conferir-acervo.py [--acervo DIR]
         padrão: o acervo/ do checkout principal, também de uma worktree

Sem o hook, lista o que falta em acervo/candidatas/, e sai com 1 se houver
algum problema:

- pasta de primeiro nível fora de AAAA-MM-DD-<assunto>;
- nome fora de <chave ou autor e ano>-<palavras>[.<variante>].<ext>, com de
  uma a três palavras, sem maiúscula nem acento;
- cópia sem linha em nenhuma tabela acervo/procedencia*.tsv.

O texto extraído (.txt, .raw.txt, .notes.md com a cópia de mesmo nome ao
lado) não se confere: segue o nome e a linha da cópia, que se confere.

A raiz e as pastas do tipo ficam de fora do modo avulso: guardam cópias
anteriores à regra, que as tarefas da Bibliografia cuidam de registrar.

O hook bin/conferir-commit.py usa as mesmas regras nas linhas que um commit
acrescenta a acervo/procedencia.tsv: o nome, em candidatas/ a pasta, e a cópia
no disco. A linha que já está no HEAD não se confere de novo.
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path, PurePosixPath

PALAVRA = r"[a-z0-9]+"
VARIANTES_E_EXTENSAO = r"(?:\.[a-z0-9][a-z0-9-]*)*\.[a-z0-9]+"
# Depois do prefixo: de uma a três palavras, as variantes e a extensão. A
# primeira palavra tem uma letra, para o número de um nome de download como
# s11920-023-1.pdf ou document2024-1.pdf não contar como palavra; a seguinte
# pode ser só número (abnt2024-iso9241-210.pdf).
RESTO = rf"-(?=\d*[a-z]){PALAVRA}(?:-{PALAVRA}){{0,2}}{VARIANTES_E_EXTENSAO}"
# O prefixo de autor e ano: o ano fecha o prefixo, para o começo de um nome
# de download como s10664-023-10312.pdf não se passar por ele, e vai de 1900 a
# 2099, para arxiv2301-07101v2.pdf também não; a obra mais antiga passa pela
# chave do refs.bib.
COM_ANO = re.compile(rf"[a-z][a-z0-9]*?(?:19|20)\d\d[a-z]?{RESTO}")
SEM_ANO = re.compile(rf"([a-z][a-z0-9]*){RESTO}")
PASTA = re.compile(r"\d{4}-\d{2}-\d{2}-[a-z0-9]+(?:-[a-z0-9]+)*")
ENTRADA = re.compile(r"^@\w+\{([^,\s]+),", re.M)
EXTRAIDO = (".raw.txt", ".notes.md", ".txt")


def nome_na_forma(nome, chaves=frozenset()):
    """Se o nome segue a forma; a chave do refs.bib sem ano (mogk) passa
    como prefixo só se estiver em chaves."""
    if COM_ANO.fullmatch(nome):
        return True
    m = SEM_ANO.fullmatch(nome)
    return m is not None and m.group(1) in chaves


def chaves_do_refs(raiz):
    """As chaves do texto/refs.bib da raiz; sem ele, nenhuma."""
    try:
        return frozenset(ENTRADA.findall(
            Path(raiz).joinpath("texto/refs.bib").read_text(encoding="utf-8")))
    except (OSError, UnicodeDecodeError):
        return frozenset()


def problema_do_caminho(arquivo, chaves):
    """O que há de errado no caminho relativo a acervo/, ou None."""
    caminho = PurePosixPath(arquivo)
    partes = caminho.parts
    if not partes or caminho.is_absolute() or ".." in partes:
        return "caminho vazio ou fora de acervo/"
    if partes[0] == "candidatas" and (len(partes) < 3 or not PASTA.fullmatch(partes[1])):
        return "pasta fora de candidatas/AAAA-MM-DD-<assunto>/"
    if not nome_na_forma(partes[-1], chaves):
        return "nome fora de <chave ou autor e ano>-<palavras>[.<variante>].<ext>"
    return None


def arquivos_da_tabela(texto):
    """A primeira coluna de cada linha da tabela, sem o cabeçalho."""
    return [ln.split("\t", 1)[0] for ln in texto.split("\n")[1:] if ln.strip()]


def problemas_das_linhas_novas(antes, depois, acervo, chaves=frozenset()):
    """O que há de errado nos arquivos que estão na tabela depois e não
    estavam antes: trocar o link de uma linha antiga não pede o nome novo,
    e mover uma cópia antiga pede, porque o caminho novo é linha nova."""
    acervo = Path(acervo)
    conhecidos = set(arquivos_da_tabela(antes))
    problemas = []
    for arquivo in arquivos_da_tabela(depois):
        if arquivo in conhecidos:
            continue
        if not acervo.joinpath(arquivo).is_file():
            problemas.append(f"{arquivo}: sem a cópia em {acervo}")
        problema = problema_do_caminho(arquivo, chaves)
        if problema:
            problemas.append(f"{arquivo}: {problema}")
    return problemas


def eh_texto_extraido(copia, acervo, com_linha):
    """Se o arquivo é o texto extraído da cópia de mesmo nome ao lado dele;
    o que veio de fora, como x.license.txt, não tem essa cópia. O x.txt que
    tem linha própria também é cópia, e x.raw.txt e x.notes.md seguem a linha
    dele."""
    nome = copia.name
    sufixo = next((s for s in EXTRAIDO if nome.endswith(s)), None)
    if sufixo is None:
        return False
    base = nome[:-len(sufixo)] + "."
    return any(v.is_file() and v != copia and v.name.startswith(base)
               and (not v.name.endswith(EXTRAIDO)
                    or (v.name == base + "txt"
                        and v.relative_to(acervo).as_posix() in com_linha))
               for v in copia.parent.iterdir())


def registrados(acervo):
    """Os arquivos de todas as tabelas de procedência: a versionada e as que
    ficam só na máquina."""
    achados = set()
    for tabela in Path(acervo).glob("procedencia*.tsv"):
        achados.update(arquivos_da_tabela(tabela.read_text(encoding="utf-8")))
    return achados


def problemas_das_candidatas(acervo):
    """O que falta em acervo/candidatas/, um problema por linha."""
    acervo = Path(acervo)
    chaves = chaves_do_refs(acervo.parent)
    com_linha = registrados(acervo)
    problemas = []
    for copia in sorted(p for p in acervo.joinpath("candidatas").rglob("*") if p.is_file()):
        if eh_texto_extraido(copia, acervo, com_linha):
            continue
        arquivo = copia.relative_to(acervo).as_posix()
        problema = problema_do_caminho(arquivo, chaves)
        if problema:
            problemas.append(f"{arquivo}: {problema}")
        if arquivo not in com_linha:
            problemas.append(f"{arquivo}: sem linha na procedência")
    return problemas


def acervo_do_checkout_principal():
    """O acervo/ do checkout principal, porque a worktree tem só a tabela."""
    r = subprocess.run(["git", "-C", str(Path(__file__).resolve().parent), "rev-parse",
                        "--path-format=absolute", "--git-common-dir"],
                       capture_output=True, text=True, check=True)
    return Path(r.stdout.strip()).parent / "acervo"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Lista o que falta em acervo/candidatas/.")
    ap.add_argument("--acervo", type=Path)
    args = ap.parse_args(argv)
    acervo = args.acervo or acervo_do_checkout_principal()
    if not acervo.joinpath("candidatas").is_dir():
        ap.error(f"{acervo} não tem candidatas/")
    problemas = problemas_das_candidatas(acervo)
    for p in problemas:
        print(p)
    return 1 if problemas else 0


if __name__ == "__main__":
    sys.exit(main())
