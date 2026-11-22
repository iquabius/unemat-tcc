#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Auditoria de bibliografia BibTeX/biblatex para revisão bibliográfica.

Uso: auditar_bib.py refs.bib [DIRETÓRIOS_OU_ARQUIVOS_DE_TEXTO...] [--ano-ref ANO]

Relata: distribuição das referências por ano, idade mediana, fração antiga,
chaves citadas no texto sem entrada no .bib, entradas nunca citadas, entradas sem
DOI, URLs instáveis e %, # ou & sem escape fora dos campos literais (url, doi),
que o biber copia para o .bbl e quebram a compilação. Reconhece citações em LaTeX (\\cite, \\textcite, \\parencite,
\\autocite, \\citeonline, \\apud..., e o multicite \\cites[][p. 93]{a}[][p. 229]{b}) e em Org-mode com org-ref (cite:, textcite:,
[[cite:chave][p. 2]] e, do org-ref 3, cite:&a;&b e [[cites:&a p. 93;&b p. 229]],
mesmo quebrada de linha), pelo chaves_citadas.py, o mesmo que dá as fontes por
parágrafo ao metricas_texto.py.
"""
import argparse
import bisect
import datetime
import re
import sys
from collections import Counter
from pathlib import Path

from chaves_citadas import chaves


def ler_bib(caminho):
    texto = Path(caminho).read_text(encoding="utf-8")
    entradas = {}
    for m in re.finditer(r"@(\w+)\s*\{\s*([^,\s]+)\s*,", texto):
        tipo, chave = m.group(1).lower(), m.group(2)
        if tipo in ("comment", "string", "preamble"):
            continue
        # corpo até a chave de fechamento balanceada
        i, prof = m.end(), 1
        while i < len(texto) and prof:
            prof += {"{": 1, "}": -1}.get(texto[i], 0)
            i += 1
        corpo = texto[m.end():i - 1]
        # campo a campo, retomando depois de cada valor: procurar "nome =" no corpo
        # inteiro tomaria os parâmetros de uma URL (?hl=en&lr=) por campos
        campos, pos = {}, 0
        while c := re.compile(r"[\s,]*(\w+)\s*=\s*").match(corpo, pos):
            nome = c.group(1).lower()
            j = c.end()
            if j < len(corpo) and corpo[j] == "{":
                k, p = j + 1, 1
                while k < len(corpo) and p:
                    p += {"{": 1, "}": -1}.get(corpo[k], 0)
                    k += 1
                valor = corpo[j + 1:k - 1]
            elif j < len(corpo) and corpo[j] == '"':
                k = corpo.find('"', j + 1) + 1 or len(corpo)
                valor = corpo[j + 1:k - 1]
            else:
                valor = re.match(r"[^,\n]*", corpo[j:]).group(0)
                k = j + len(valor)
            campos.setdefault(nome, valor.strip())
            pos = k
        ano = None
        for campo in ("date", "year"):
            if campo in campos:
                a = re.search(r"\d{4}", campos[campo])
                if a:
                    ano = int(a.group(0))
                    break
        entradas[chave] = {"tipo": tipo, "ano": ano, **campos}
    return entradas


def citacoes(caminhos):
    usos = Counter()
    onde = {}
    arquivos = []
    for c in caminhos:
        p = Path(c)
        if p.is_dir():
            arquivos += sorted(x for x in p.rglob("*") if x.suffix in (".tex", ".org", ".md"))
        elif p.is_file():
            arquivos.append(p)
    # se houver .org e .tex com o mesmo nome (exportação), conte só o .org
    orgs = {a.with_suffix("") for a in arquivos if a.suffix == ".org"}
    arquivos = [a for a in arquivos if not (a.suffix == ".tex" and a.with_suffix("") in orgs)]
    for arq in arquivos:
        # O arquivo inteiro, e não linha a linha, para ler a citação que quebra
        # de linha; a linha comentada do LaTeX fica vazia, e a contagem, igual.
        texto = "\n".join("" if linha.lstrip().startswith("%") else linha
                          for linha in arq.read_text(encoding="utf-8").splitlines())
        quebras = [m.start() for m in re.finditer("\n", texto)]
        for pos, chave in chaves(texto):
            usos[chave] += 1
            linha = bisect.bisect(quebras, pos) + 1
            onde.setdefault(chave, f"{arq.name}:{linha}")
    return usos, onde, arquivos


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("bib")
    ap.add_argument("textos", nargs="*")
    ap.add_argument("--ano-ref", type=int, default=datetime.date.today().year)
    a = ap.parse_args()
    if not Path(a.bib).is_file():
        sys.exit(f"Arquivo não encontrado: {a.bib}")

    bib = ler_bib(a.bib)
    print(f"# Auditoria de {a.bib} (ano de referência: {a.ano_ref})\n")
    print(f"Entradas: {len(bib)}")
    tipos = Counter(e["tipo"] for e in bib.values())
    print("Tipos: " + ", ".join(f"{t} {n}" for t, n in tipos.most_common()))

    anos = sorted(e["ano"] for e in bib.values() if e["ano"])
    if anos:
        mediana = anos[len(anos) // 2]
        print(f"\n## Idade das referências\n")
        print(f"Mais antiga: {anos[0]} | mais recente: {anos[-1]} | mediana: {mediana} "
              f"(idade mediana: {a.ano_ref - mediana} anos)")
        for lim in (5, 10):
            n = sum(1 for x in anos if a.ano_ref - x <= lim)
            print(f"Publicadas nos últimos {lim} anos: {n} ({100 * n / len(anos):.0f}%)")
        print("\nPor ano:")
        for ano, n in sorted(Counter(anos).items()):
            print(f"  {ano}: {'█' * n} {n}")
    sem_ano = [k for k, e in bib.items() if not e["ano"]]
    if sem_ano:
        print(f"\nSem ano/data: {', '.join(sem_ano)}")

    sem_doi = [k for k, e in bib.items() if "doi" not in e and e["tipo"] in
               ("article", "inproceedings", "incollection", "conference")]
    print(f"\n## Metadados\n")
    print(f"Artigos/trabalhos em evento sem DOI ({len(sem_doi)}): {', '.join(sem_doi) or '—'}")
    urls_ruins = [k for k, e in bib.items() if "url" in e and
                  (re.search(r"[?&](q|dq|sig|ots|hl|lr)=", e["url"]) or "books.google" in e["url"])]
    if urls_ruins:
        print(f"URLs instáveis (busca/Google Books com parâmetros): {', '.join(urls_ruins)}")
    incompletos = []
    for k, e in bib.items():
        falta = []
        if e["tipo"] == "article" and not any(c in e for c in ("journal", "journaltitle")):
            falta.append("periódico")
        if e["tipo"] == "book" and "publisher" not in e:
            falta.append("editora")
        if e["tipo"] == "inproceedings" and "booktitle" not in e:
            falta.append("booktitle")
        if "author" not in e and "editor" not in e and e["tipo"] not in ("online", "misc"):
            falta.append("autor")
        if falta:
            incompletos.append(f"{k} ({', '.join(falta)})")
    if incompletos:
        print(f"Campos essenciais ausentes: {'; '.join(incompletos)}")

    # Fora dos campos literais do biblatex, %, # e & passam do .bib para o .bbl
    # como estão: % comenta o resto da linha e engole a chave de fechamento
    # ("File ended while scanning use of \\field"), # é parâmetro de macro
    # ("Illegal parameter number") e & é separador de tabela.
    literais = {"url", "doi", "eprint", "file", "pdf", "urlraw", "verba", "verbb", "verbc"}
    sem_escape = []
    for k, e in bib.items():
        for campo, valor in e.items():
            if campo in literais or campo in ("tipo", "ano") or not isinstance(valor, str):
                continue
            m = re.search(r"(?<!\\)[%#&]", valor)
            if m:
                ini = max(0, m.start() - 25)
                sem_escape.append(f"{k}.{campo}: “…{valor[ini:m.end() + 15]}…”")
    if sem_escape:
        print(f"%, # ou & sem escape (escreva \\%, \\#, \\&; quebram o .bbl) ({len(sem_escape)}):")
        for s in sem_escape:
            print(f"  - {s}")

    def normalizar(t):
        return re.sub(r"[^a-z0-9]", "", re.sub(r"\{|\}", "", t.lower()))
    por_titulo = {}
    for k, e in bib.items():
        if e.get("title"):
            por_titulo.setdefault(normalizar(e["title"])[:60], []).append(k)
    dup = [ks for ks in por_titulo.values() if len(ks) > 1]
    if dup:
        print("Possíveis duplicatas (mesmo título): " + "; ".join(" = ".join(ks) for ks in dup))

    if a.textos:
        usos, onde, arquivos = citacoes(a.textos)
        print(f"\n## Uso no texto ({len(arquivos)} arquivos)\n")
        citadas = set(usos)
        faltando = sorted(citadas - set(bib))
        nao_citadas = sorted(set(bib) - citadas)
        print(f"Chaves citadas: {len(citadas)} | entradas nunca citadas: {len(nao_citadas)}")
        if faltando:
            print("\nCitadas mas AUSENTES do .bib (geram erro ou '??' no PDF):")
            for k in faltando:
                print(f"  - {k} (primeira vez em {onde[k]})")
        if nao_citadas:
            print(f"\nNunca citadas: {', '.join(nao_citadas)}")
        antigas_citadas = sorted(((bib[k]["ano"], k) for k in citadas if k in bib and bib[k]["ano"]),
                                 key=lambda x: -usos[x[1]])
        print("\nMais citadas no texto (chave, ano, vezes):")
        for ano, k in antigas_citadas[:12]:
            print(f"  - {k} ({ano}): {usos[k]}")


if __name__ == "__main__":
    main()
