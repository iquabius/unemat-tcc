#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Monta o commit de um grupo de trechos do texto sem tocar a árvore do autor.

Na passada de corte e nas correções por cima, os grupos que o autor aprova
em separado já estão juntos na árvore de trabalho, e o `git commit --
<arquivos>` grava o arquivo inteiro. Este script monta, num índice
temporário, o HEAD mais só os trechos do grupo, com o `.tex` exportado
daquele `.org` intermediário; a árvore de trabalho e o índice do checkout
não mudam até o `sincronizar`:

    bin/dividir-texto.py listar [-v]
    idx=$(bin/dividir-texto.py montar ID[,ID...]) &&
        GIT_INDEX_FILE=$idx git commit -F tmp/scripts/<mensagem>.txt &&
        bin/dividir-texto.py sincronizar

`listar` mostra os trechos do `git diff` de `texto/` contra o HEAD, um por
linha: o id, o caminho e a linha na árvore, as linhas que saem e entram e
o começo do trecho; `-v` mostra o trecho inteiro. Os trechos são os do
`git diff -U0`, mais o arquivo novo ainda fora do git como um trecho só. A
inserção que traz mais de um título de primeiro nível do Org (as entradas
de `texto/fontes/<chave>.org`, `* `) ou mais de uma entrada do `.bib` se
divide em um trecho por título ou entrada. O `texto/latex/` não se lista:
o `.tex` dos capítulos sai da exportação, e o resto é o LaTeX do documento.

O id é um hash do caminho e das linhas que saem e entram, e não a posição
no HEAD: depois do commit de um grupo, os trechos dos outros costumam
guardar o id, e o `listar` não precisa rodar de novo. Se o `git diff`
contra o HEAD novo alinhar um trecho de outro jeito, o id dele some e o
`montar` o recusa. Trechos iguais no mesmo arquivo levam `@` e a linha
na árvore, que os commits não mudam, porque a árvore não muda; o
`montar` aceita o id com `@` também depois que o commit do outro deixa
o trecho único.

`montar` lê o HEAD num índice em `<git-dir>/dividir-texto/indice`, troca
cada arquivo do grupo pelo HEAD com os trechos escolhidos e exporta cada
capítulo (`texto/*.org`) que mudou ou que puxa um arquivo de `texto/codigo/`
do grupo (o `"codigo/<nome>"` entre aspas), pelo
`bin/exportar-org.sh -o`, a partir de uma cópia de `.dir-locals.el` e
`texto/` desse índice, no mesmo diretório, onde o Emacs do host a
enxerga; o `.tex` vai para `texto/latex/` do índice, e o capítulo apagado
leva junto o `.tex`.
`--exportar` troca o exportador, para o teste rodar sem o Emacs. Imprime
o caminho do índice, e no stderr os ids que aplicou em cada arquivo e
quantos trechos ficam na árvore. Grava o blob no índice
(`git update-index --cacheinfo`) em vez de aplicar um patch com `git apply
--cached --unidiff-zero`, que aplica sem linha de contexto: o conteúdo
se monta aqui, e as linhas que saem se conferem contra o HEAD antes de o
blob ir ao índice. O commit se faz logo depois, no mesmo comando: o
índice parte do HEAD da hora em que foi montado (gravado em `base`, ao
lado dele), e um commit de outra sessão no meio seria desfeito por ele.

`sincronizar`, depois do commit, confere que o pai dele é a `base`; se
não é, sai com 1 sem mexer em nada, porque o commit desfez o que entrou
no meio. Depois leva ao índice do checkout cada arquivo que o commit
mudou, quando o índice ainda tinha a versão do pai; sem ele, o índice
guardaria o texto de antes, e o próximo commit pelo índice (o Magit)
desfaria o grupo. O arquivo cujo índice guarda outra versão, como a do
autor na porta aberta, fica como está, com um aviso.

Saída: 0 se fez; 1 se a exportação falhou, se o HEAD andou durante o
`montar` ou se o commit não partiu da `base`; 2 se os argumentos estão
errados, um id não existe, um trecho não casa com o HEAD ou um arquivo
não é UTF-8.
"""

import argparse
import hashlib
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

EXPORTAR = Path(__file__).with_name("exportar-org.sh")
TITULO = {".org": re.compile(r"\* "), ".bib": re.compile(r"@")}
CABECALHO = re.compile(r"@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")
LINHA = re.compile(r"[^\n]*\n|[^\n]+")


class Erro(Exception):
    pass


def git(*args, entrada=None, indice=None, ok=(0,)):
    """Roda o git com o índice dado, ou com o do checkout, e devolve bytes."""
    env = {k: v for k, v in os.environ.items() if k != "GIT_INDEX_FILE"}
    if indice:
        env["GIT_INDEX_FILE"] = str(indice)
    p = subprocess.run(["git", "-c", "core.quotePath=false", *args], input=entrada,
                       capture_output=True, env=env)
    if p.returncode not in ok:
        raise Erro(f"git {' '.join(args)}: {p.stderr.decode(errors='replace').strip()}")
    return p.stdout


def utf8(dados, caminho):
    try:
        return dados.decode("utf-8")
    except UnicodeDecodeError:
        raise Erro(f"{caminho}: não é UTF-8") from None


def partir(texto):
    """As linhas com o \\n, partidas só nele: o splitlines também parte em \\f e U+2028."""
    return LINHA.findall(texto)


def linhas(dados, caminho):
    return partir(utf8(dados, caminho))


def no_head(caminho, ref="HEAD"):
    """(modo, sha) do caminho na ref, ou None."""
    saida = git("ls-tree", ref, "--", caminho).decode()
    if not saida:
        return None
    modo, _, sha = saida.split("\t")[0].split()
    return modo, sha


def no_indice(caminho, indice=None):
    saida = git("ls-files", "-s", "--", caminho, indice=indice).decode()
    if not saida:
        return None
    modo, sha = saida.split()[:2]
    return modo, sha


class Trecho:
    def __init__(self, caminho, inicio, saem, entram, linha):
        self.caminho = caminho
        self.inicio = inicio      # índice da primeira linha do HEAD que ele troca
        self.saem = saem
        self.entram = entram
        self.linha = linha        # linha na árvore de trabalho, para o listar
        self.id = None

    def hash(self):
        h = hashlib.sha1("\0".join([self.caminho, "".join(self.saem),
                                    "".join(self.entram)]).encode())
        return h.hexdigest()[:6]

    def resumo(self):
        texto = (self.entram or self.saem or [""])[0].strip()
        sinal = "" if self.entram else "−"
        return f"{sinal}{texto[:60]}{'…' if len(texto) > 60 else ''}"


def ler_diff(caminho, diff):
    """Os trechos do `git diff -U0` de um arquivo."""
    trechos, atual, ultimo = [], None, None
    for bruta in partir(diff):
        if bruta.startswith("@@"):
            m = CABECALHO.match(bruta)
            a, b, c = int(m[1]), int(m[2] or 1), int(m[3])
            atual = Trecho(caminho, a - 1 if b else a, [], [], c)
            trechos.append(atual)
        elif atual is None:
            continue
        elif bruta.startswith("\\"):
            # "\ No newline at end of file" fala da linha anterior, do lado dela
            ultimo[-1] = ultimo[-1].rstrip("\n")
        elif bruta[:1] in "-+":
            ultimo = atual.saem if bruta[0] == "-" else atual.entram
            ultimo.append(bruta[1:] if bruta.endswith("\n") else bruta[1:] + "\n")
    return trechos


def dividir(trecho):
    """A inserção com mais de um título ou entrada, um trecho por título."""
    regra = TITULO.get(Path(trecho.caminho).suffix)
    if regra is None or trecho.saem:
        return [trecho]
    partes = [[]]
    for linha in trecho.entram:
        if regra.match(linha) and any(regra.match(l) for l in partes[-1]):
            partes.append([])
        partes[-1].append(linha)
    if len(partes) == 1:
        return [trecho]
    saida, linha = [], trecho.linha
    for parte in partes:
        saida.append(Trecho(trecho.caminho, trecho.inicio, [], parte, linha))
        linha += len(parte)
    return saida


def coletar(ref="HEAD"):
    """Os trechos de texto/ contra a ref, fora o texto/latex/, com o id de cada um."""
    mudados = git("diff", "--name-only", "-z", "--no-renames", ref, "--",
                  "texto/", ":(exclude)texto/latex/").decode().split("\0")
    novos = git("ls-files", "-z", "--others", "--exclude-standard", "--",
                "texto/", ":(exclude)texto/latex/").decode().split("\0")
    trechos = []
    for caminho in sorted(filter(None, mudados)):
        diff = git("diff", "-U0", "--inter-hunk-context=0", "--no-renames",
                   "--no-color", "--no-ext-diff", ref, "--", caminho)
        for t in ler_diff(caminho, utf8(diff, caminho)):
            trechos += dividir(t)
    for caminho in sorted(filter(None, novos)):
        conteudo = linhas(Path(caminho).read_bytes(), caminho)
        trechos += dividir(Trecho(caminho, 0, [], conteudo, 1))
    vistos = {}
    for t in trechos:
        vistos.setdefault(t.hash(), []).append(t)
    for h, iguais in vistos.items():
        for t in iguais:
            t.id = h if len(iguais) == 1 else f"{h}@{t.linha}"
    return trechos


def aplicar(cabeca, escolhidos):
    """O conteúdo do HEAD com os trechos escolhidos, que vêm em ordem."""
    saida, pos = [], 0
    for t in escolhidos:
        if cabeca[t.inicio:t.inicio + len(t.saem)] != t.saem:
            raise Erro(f"{t.caminho}: o trecho {t.id} não casa com o HEAD")
        saida += cabeca[pos:t.inicio]
        saida += t.entram
        pos = t.inicio + len(t.saem)
    return "".join(saida + cabeca[pos:])


def gravar(caminho, conteudo, indice):
    sha = git("hash-object", "-w", "--stdin", entrada=conteudo).decode().strip()
    antes = no_head(caminho)
    modo = antes[0] if antes else ("100755" if os.access(caminho, os.X_OK) else "100644")
    git("update-index", "--add", "--cacheinfo", f"{modo},{sha},{caminho}", indice=indice)


def pasta_de_trabalho():
    """<git-dir>/dividir-texto/, onde o montar grava a base que o sincronizar lê."""
    return Path(git("rev-parse", "--absolute-git-dir").decode().strip(), "dividir-texto")


def tex_do_capitulo(caminho):
    """O .tex de texto/latex/ do capítulo, ou None se o caminho não é um."""
    if re.fullmatch(r"texto/[^/]+\.org", caminho):
        return f"texto/latex/{Path(caminho).stem}.tex"
    return None


def capitulos_que_puxam(codigos, indice):
    """Os capítulos do índice que citam, entre aspas, um dos arquivos de código.

    A listagem puxa o arquivo de `texto/codigo/` por `#+INCLUDE: "codigo/<nome>"`
    (readme.org, "Listagens de código"), e o `.tex` do capítulo carrega o código:
    o trecho só do código tem de reexportar quem o puxa, como o latexdiff ao vivo.
    """
    nomes = [f'"{Path(c).relative_to("texto")}"' for c in codigos]
    if not nomes:
        return []
    caps = git("ls-files", "-z", "--", "texto", indice=indice).decode().split("\0")
    return [c for c in caps if tex_do_capitulo(c) and any(
        n in utf8(git("show", f":{c}", indice=indice), c) for n in nomes)]


def exportar(capitulos, indice, pasta, comando):
    """Exporta os capítulos do índice; devolve {caminho do .tex: bytes}."""
    arvore, saida = pasta / "arvore", pasta / "tex"
    for d in (arvore, saida):
        shutil.rmtree(d, ignore_errors=True)
    saida.mkdir(parents=True)
    lista = git("ls-files", "-z", "--", ".dir-locals.el", "texto", indice=indice)
    git("checkout-index", "--stdin", "-z", f"--prefix={arvore}/", entrada=lista,
        indice=indice)
    p = subprocess.run([str(comando), "-o", str(saida),
                        *(str(arvore / c) for c in capitulos)], stdout=sys.stderr)
    faltam = [c for c in capitulos if not (saida / f"{Path(c).stem}.tex").exists()]
    if p.returncode != 0 or faltam:
        if faltam:
            print(f"a exportação não escreveu o .tex de {', '.join(faltam)}", file=sys.stderr)
        raise SystemExit(1)
    return {tex_do_capitulo(c): (saida / f"{Path(c).stem}.tex").read_bytes()
            for c in capitulos}


def listar(args):
    for t in coletar():
        print(f"{t.id:9} {t.caminho}:{t.linha}  -{len(t.saem)} +{len(t.entram)}  "
              f"{t.resumo()}")
        if args.v:
            for l in t.saem:
                print("  -" + l, end="" if l.endswith("\n") else "\n")
            for l in t.entram:
                print("  +" + l, end="" if l.endswith("\n") else "\n")


def montar(args):
    ids = [i for parte in args.ids for i in parte.split(",") if i]
    # a base vem antes da coleta: as posições dos trechos são as dela
    base = git("rev-parse", "HEAD").decode().strip()
    trechos = coletar(base)
    por_id = {f"{t.hash()}@{t.linha}": t for t in trechos}
    por_id.update({t.id: t for t in trechos})
    faltam = [i for i in ids if i not in por_id]
    if faltam:
        raise Erro(f"id que não está no git diff: {', '.join(faltam)} (rode o listar de novo)")
    marcados = {id(por_id[i]) for i in ids}
    escolhidos = [t for t in trechos if id(t) in marcados]
    pasta = pasta_de_trabalho()
    pasta.mkdir(exist_ok=True)
    indice = pasta / "indice"
    indice.unlink(missing_ok=True)
    (pasta / "base").write_text(base + "\n")
    git("read-tree", base, indice=indice)

    capitulos = []
    for caminho in dict.fromkeys(t.caminho for t in escolhidos):
        doarquivo = [t for t in escolhidos if t.caminho == caminho]
        cabeca = (linhas(git("show", f"{base}:{caminho}"), caminho)
                  if no_head(caminho, base) else [])
        conteudo = aplicar(cabeca, doarquivo).encode("utf-8")
        tex = tex_do_capitulo(caminho)
        if not conteudo and not Path(caminho).exists():
            git("update-index", "--force-remove", "--", caminho, indice=indice)
            if tex:
                git("update-index", "--force-remove", "--", tex, indice=indice)
        else:
            gravar(caminho, conteudo, indice)
            if tex:
                capitulos.append(caminho)
        resto = sum(1 for t in trechos if t.caminho == caminho and id(t) not in marcados)
        print(f"{caminho}: {', '.join(t.id for t in doarquivo)}; "
              f"ficam na árvore {resto}", file=sys.stderr)
        if no_indice(caminho) != no_head(caminho):
            print(f"{caminho}: o índice do checkout guarda outra versão, que o "
                  "sincronizar deixa como está", file=sys.stderr)

    codigos = [c for c in dict.fromkeys(t.caminho for t in escolhidos)
               if c.startswith("texto/codigo/")]
    for c in capitulos_que_puxam(codigos, indice):
        if c not in capitulos:
            capitulos.append(c)
    if capitulos:
        for tex, dados in exportar(capitulos, indice, pasta, args.exportar).items():
            gravar(tex, dados, indice)
            print(f"{tex}: exportado", file=sys.stderr)
    if git("rev-parse", "HEAD").decode().strip() != base:
        print(f"o HEAD andou durante o montar (era {base[:8]}); monte de novo",
              file=sys.stderr)
        raise SystemExit(1)
    print(indice)


def sincronizar(args):
    pasta = pasta_de_trabalho()
    try:
        base = (pasta / "base").read_text().strip()
    except FileNotFoundError:
        raise Erro("sem base: o montar não rodou") from None
    pai = git("rev-parse", "-q", "--verify", "HEAD^", ok=(0, 1)).decode().strip()
    if pai != base:
        print(f"o commit {git('rev-parse', '--short', 'HEAD').decode().strip()} não "
              f"partiu da base {base[:8]} do montar e pode desfazer o que entrou "
              "entre os dois; confira-o antes de seguir", file=sys.stderr)
        raise SystemExit(1)
    mudados = git("diff-tree", "--no-commit-id", "--name-only", "-r", "-z",
                  "--no-renames", "HEAD").decode().split("\0")
    for caminho in filter(None, mudados):
        antes = no_head(caminho, "HEAD^")
        agora, indice = no_head(caminho), no_indice(caminho)
        if indice == agora:
            continue
        if indice != antes:
            print(f"{caminho}: o índice guarda outra versão, como a do autor na "
                  "porta aberta; ficou como está", file=sys.stderr)
            continue
        if agora is None:
            git("update-index", "--force-remove", "--", caminho)
        else:
            git("update-index", "--add", "--cacheinfo", f"{agora[0]},{agora[1]},{caminho}")
        print(f"{caminho}: índice no HEAD", file=sys.stderr)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="acao", required=True)
    p = sub.add_parser("listar")
    p.add_argument("-v", action="store_true", help="mostra o trecho inteiro")
    p.set_defaults(func=listar)
    p = sub.add_parser("montar")
    p.add_argument("ids", nargs="+", help="ids do listar, separados por vírgula")
    p.add_argument("--exportar", default=EXPORTAR, help=argparse.SUPPRESS)
    p.set_defaults(func=montar)
    p = sub.add_parser("sincronizar")
    p.set_defaults(func=sincronizar)
    args = ap.parse_args()
    raiz = git("rev-parse", "--show-toplevel").decode().strip()
    os.chdir(raiz)
    try:
        args.func(args)
    except Erro as e:
        print(f"dividir-texto: {e}", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
