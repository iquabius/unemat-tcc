#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Busca de literatura no OpenAlex, no Crossref e na BDTD, para revisão bibliográfica.

Subcomandos:
  buscar "termos" [--desde ANO] [--ate ANO] [--n 20] [--ordem ...] [--sbc]
  citantes DOI [--desde ANO] [--n 20] [--filtro "termos"] [--todos] [--sbc]
                                              snowballing para frente
  referencias DOI [--n 50]                    snowballing para trás
  doi "título" [--autor SOBRENOME]            encontra o DOI de um título (OpenAlex + Crossref)
  bibtex DOI [DOI...]                         BibTeX oficial via doi.org
  bdtd "termos" [--desde ANO] [--n 20]        teses e dissertações brasileiras (BDTD/IBICT)
  pdf DOI [DOI...]                            onde há texto completo em acesso aberto

--sbc restringe ao que a SBC publica com DOI (prefixo 10.5753: SBC-OpenLib, com
os anais do SBES, SBLP, WEI etc.). Trabalhos antigos da SOL sem DOI ficam de fora.

Variáveis de ambiente opcionais:
  OPENALEX_API_KEY   chave da API do OpenAlex, se exigida
  OPENALEX_MAILTO    e-mail para o "polite pool" (só se o usuário quiser)

Usa apenas a biblioteca padrão.
"""
import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

OPENALEX = "https://api.openalex.org"
CROSSREF = "https://api.crossref.org"
BDTD = "https://bdtd.ibict.br/vufind/api/v1/search"
SBC = "doi_starts_with:10.5753"
UA = "escrita-academica-skill/1.0 (revisao bibliografica)"


def http_get(url, accept="application/json"):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": accept})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        sys.exit(f"Erro HTTP {e.code} em {url}: {e.read().decode('utf-8', 'replace')[:300]}")
    except urllib.error.URLError as e:
        sys.exit(f"Falha de rede ao acessar {url}: {e.reason}")


def openalex(path, params):
    params = dict(params)
    if os.environ.get("OPENALEX_API_KEY"):
        params["api_key"] = os.environ["OPENALEX_API_KEY"]
    if os.environ.get("OPENALEX_MAILTO"):
        params["mailto"] = os.environ["OPENALEX_MAILTO"]
    url = f"{OPENALEX}{path}?{urllib.parse.urlencode(params)}"
    return json.loads(http_get(url))


def limpar_doi(doi):
    doi = doi.strip()
    doi = re.sub(r"^(https?://(dx\.)?doi\.org/|doi:)", "", doi, flags=re.I)
    return doi


def resumo_de_indice(inv):
    """O OpenAlex entrega o resumo como índice invertido; reconstrói o texto."""
    if not inv:
        return ""
    pos = {}
    for palavra, idxs in inv.items():
        for i in idxs:
            pos[i] = palavra
    return " ".join(pos[i] for i in sorted(pos))


CAMPOS = ("id,doi,display_name,publication_year,cited_by_count,type,"
          "primary_location,authorships,abstract_inverted_index")


def imprimir_trabalhos(trabalhos, com_resumo=True):
    for i, w in enumerate(trabalhos, 1):
        autores = [a["author"]["display_name"] for a in w.get("authorships", [])]
        autor = ", ".join(autores[:3]) + (" et al." if len(autores) > 3 else "")
        loc = w.get("primary_location") or {}
        fonte = (loc.get("source") or {}).get("display_name") or "—"
        doi = limpar_doi(w["doi"]) if w.get("doi") else "sem DOI"
        print(f"{i}. {w.get('display_name')} ({w.get('publication_year')})")
        print(f"   {autor or 'autoria não informada'} — {fonte} [{w.get('type')}]")
        print(f"   DOI: {doi} | citações: {w.get('cited_by_count')} | {w['id']}")
        if com_resumo:
            resumo = resumo_de_indice(w.get("abstract_inverted_index"))
            if resumo:
                print(f"   Resumo: {resumo[:600]}{'…' if len(resumo) > 600 else ''}")
        print()


def filtro_periodo(desde, ate):
    f = []
    if desde:
        f.append(f"from_publication_date:{desde}-01-01")
    if ate:
        f.append(f"to_publication_date:{ate}-12-31")
    return f


ORDENS = {"relevancia": "relevance_score:desc", "citacoes": "cited_by_count:desc",
          "recentes": "publication_date:desc"}


def cmd_buscar(a):
    filtros = [f"title_and_abstract.search:{a.termos}"] + filtro_periodo(a.desde, a.ate)
    if a.sbc:
        filtros.append(SBC)
    params = {"filter": ",".join(filtros), "per-page": a.n, "select": CAMPOS}
    if a.ordem != "relevancia":
        params["sort"] = ORDENS[a.ordem]
    dados = openalex("/works", params)
    print(f"# Busca: {a.termos!r} — {dados['meta']['count']} resultados no OpenAlex "
          f"(mostrando {len(dados['results'])}, ordem: {a.ordem})\n")
    imprimir_trabalhos(dados["results"], not a.sem_resumo)


def id_openalex_por_doi(doi):
    w = openalex(f"/works/doi:{limpar_doi(doi)}", {"select": "id,display_name,publication_year,referenced_works"})
    return w


def cmd_citantes(a):
    alvo = id_openalex_por_doi(a.doi)
    wid = alvo["id"].rsplit("/", 1)[-1]
    filtros = [f"cites:{wid}"] + filtro_periodo(a.desde, None)
    if a.filtro:
        filtros.append(f"title_and_abstract.search:{a.filtro}")
    if a.sbc:
        filtros.append(SBC)
    ordem = ORDENS[a.ordem] if a.ordem != "relevancia" else ORDENS["citacoes"]
    if not a.todos:
        dados = openalex("/works", {"filter": ",".join(filtros), "per-page": a.n,
                                    "select": CAMPOS, "sort": ordem})
        total, trabalhos = dados["meta"]["count"], dados["results"]
    else:
        # Paginação por cursor: percorre todos os citantes, para o snowballing chegar à
        # saturação em vez de parar nos primeiros N (Wohlin 2014).
        trabalhos, cursor, total = [], "*", 0
        while cursor:
            dados = openalex("/works", {"filter": ",".join(filtros), "per-page": 200,
                                        "select": CAMPOS, "sort": ordem, "cursor": cursor})
            total = dados["meta"]["count"]
            trabalhos += dados["results"]
            cursor = dados["meta"].get("next_cursor") if dados["results"] else None
    print(f"# Trabalhos que citam: {alvo['display_name']} ({alvo['publication_year']})")
    extra = (f" | filtro: {a.filtro!r}" if a.filtro else "") + (" | só SBC" if a.sbc else "")
    print(f"# Total: {total} (mostrando {len(trabalhos)}){extra}\n")
    imprimir_trabalhos(trabalhos, not a.sem_resumo)


def cmd_referencias(a):
    alvo = id_openalex_por_doi(a.doi)
    refs = [r.rsplit("/", 1)[-1] for r in alvo.get("referenced_works", [])]
    print(f"# Referências de: {alvo['display_name']} ({alvo['publication_year']})")
    print(f"# {len(refs)} referências indexadas no OpenAlex\n")
    trabalhos = []
    for i in range(0, min(len(refs), a.n), 50):
        lote = refs[i:min(i + 50, a.n)]
        dados = openalex("/works", {"filter": "openalex_id:" + "|".join(lote),
                                    "per-page": 50, "select": CAMPOS})
        trabalhos += dados["results"]
    trabalhos.sort(key=lambda w: w.get("cited_by_count") or 0, reverse=True)
    imprimir_trabalhos(trabalhos, not a.sem_resumo)


def cmd_doi(a):
    print(f"# Candidatos para {a.titulo!r}")
    print("# Confira título, autores e ano antes de aceitar um DOI. Relatórios técnicos,")
    print("# livros antigos e páginas web muitas vezes não têm DOI.\n")
    titulo_busca = re.sub(r"[,:;|()]", " ", a.titulo)
    dados = openalex("/works", {"filter": f"title.search:{titulo_busca}", "per-page": a.n,
                                "select": CAMPOS})
    print("## OpenAlex\n")
    imprimir_trabalhos(dados["results"], com_resumo=True)

    consulta = a.titulo + (f" {a.autor}" if a.autor else "")
    params = {"query.bibliographic": consulta, "rows": a.n,
              "select": "DOI,title,author,issued,container-title,type,score"}
    url = f"{CROSSREF}/works?{urllib.parse.urlencode(params)}"
    itens = json.loads(http_get(url))["message"]["items"]
    print("## Crossref\n")
    for i, it in enumerate(itens, 1):
        titulo = (it.get("title") or ["—"])[0]
        autores = ", ".join(f"{p.get('family', '')}" for p in it.get("author", [])[:3])
        ano = (it.get("issued", {}).get("date-parts") or [[None]])[0][0]
        fonte = (it.get("container-title") or ["—"])[0]
        print(f"{i}. {titulo} ({ano}) — {autores} — {fonte} [{it.get('type')}]")
        print(f"   DOI: {it.get('DOI')} | score: {it.get('score'):.1f}\n")


def cmd_bibtex(a):
    for d in a.dois:
        d = limpar_doi(d)
        bib = http_get(f"https://doi.org/{urllib.parse.quote(d)}", accept="application/x-bibtex")
        print(bib.strip() + "\n")


def cmd_bdtd(a):
    params = [("lookfor", a.termos), ("type", "AllFields"), ("limit", a.n), ("sort", "relevance")]
    for f in ("title", "authors", "publicationDates", "formats", "institutions", "urls", "summary"):
        params.append(("field[]", f))
    if a.desde:
        params.append(("filter[]", f'publishDate:"[{a.desde} TO *]"'))
    dados = json.loads(http_get(f"{BDTD}?{urllib.parse.urlencode(params)}"))
    registros = dados.get("records", [])
    print(f"# BDTD: {a.termos!r} — {dados.get('resultCount', 0)} resultados "
          f"(mostrando {len(registros)})")
    print("# A BDTD não filtra por área aqui: descarte o que for de outro campo.\n")
    tipos = {"masterThesis": "dissertação", "doctoralThesis": "tese", "bachelorThesis": "TCC"}
    for i, r in enumerate(registros, 1):
        autores = "; ".join(list((r.get("authors") or {}).get("primary", {}))[:2])
        ano = ", ".join(r.get("publicationDates") or []) or "s.d."
        tipo = ", ".join(tipos.get(f, f) for f in r.get("formats") or [])
        inst = ", ".join(r.get("institutions") or []) or "—"
        url = ((r.get("urls") or [{}])[0]).get("url", "—")
        print(f"{i}. {r.get('title')} ({ano})")
        print(f"   {autores or 'autoria não informada'} — {inst} [{tipo}]")
        print(f"   {url}")
        resumo = " ".join(r.get("summary") or [])
        if resumo and not a.sem_resumo:
            print(f"   Resumo: {resumo[:600]}{'…' if len(resumo) > 600 else ''}")
        print()


def cmd_pdf(a):
    print("# Acesso aberto segundo o OpenAlex. \"closed\" quer dizer que o OpenAlex não")
    print("# conhece cópia aberta — pode existir no site do autor ou via biblioteca.\n")
    for d in a.dois:
        w = openalex(f"/works/doi:{limpar_doi(d)}",
                     {"select": "display_name,publication_year,open_access,locations"})
        oa = w.get("open_access") or {}
        print(f"- {w.get('display_name')} ({w.get('publication_year')}) — DOI {limpar_doi(d)}")
        print(f"  status: {oa.get('oa_status')}")
        abertos = [l for l in w.get("locations") or [] if l.get("is_oa")]
        for l in abertos:
            fonte = (l.get("source") or {}).get("display_name") or "—"
            print(f"  {l.get('version') or 'versão ?'} em {fonte}: {l.get('pdf_url') or l.get('landing_page_url')}")
        if not abertos:
            print(f"  nenhuma cópia aberta conhecida; página do editor: https://doi.org/{limpar_doi(d)}")
        print()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("buscar", help="busca por termos no título e resumo (OpenAlex)")
    s.add_argument("termos")
    s.add_argument("--desde", type=int)
    s.add_argument("--ate", type=int)
    s.add_argument("--n", type=int, default=20)
    s.add_argument("--ordem", choices=ORDENS, default="relevancia")
    s.add_argument("--sem-resumo", action="store_true")
    s.add_argument("--sbc", action="store_true", help="só publicações da SBC (DOI 10.5753)")
    s.set_defaults(f=cmd_buscar)

    s = sub.add_parser("citantes", help="quem cita o trabalho (snowballing para frente)")
    s.add_argument("doi")
    s.add_argument("--desde", type=int)
    s.add_argument("--n", type=int, default=20)
    s.add_argument("--ordem", choices=ORDENS, default="citacoes")
    s.add_argument("--sem-resumo", action="store_true")
    s.add_argument("--filtro", help="só citantes com estes termos no título/resumo")
    s.add_argument("--todos", action="store_true", help="todos os citantes, paginando (ignora --n)")
    s.add_argument("--sbc", action="store_true", help="só publicações da SBC (DOI 10.5753)")
    s.set_defaults(f=cmd_citantes)

    s = sub.add_parser("referencias", help="o que o trabalho cita (snowballing para trás)")
    s.add_argument("doi")
    s.add_argument("--n", type=int, default=50)
    s.add_argument("--sem-resumo", action="store_true")
    s.set_defaults(f=cmd_referencias)

    s = sub.add_parser("doi", help="encontra o DOI de um título (OpenAlex + Crossref)")
    s.add_argument("titulo")
    s.add_argument("--autor", help="sobrenome do primeiro autor, melhora a busca no Crossref")
    s.add_argument("--n", type=int, default=3)
    s.set_defaults(f=cmd_doi)

    s = sub.add_parser("bibtex", help="BibTeX oficial a partir de DOIs")
    s.add_argument("dois", nargs="+")
    s.set_defaults(f=cmd_bibtex)

    s = sub.add_parser("bdtd", help="teses e dissertações brasileiras (BDTD/IBICT)")
    s.add_argument("termos")
    s.add_argument("--desde", type=int)
    s.add_argument("--n", type=int, default=20)
    s.add_argument("--sem-resumo", action="store_true")
    s.set_defaults(f=cmd_bdtd)

    s = sub.add_parser("pdf", help="cópias em acesso aberto conhecidas pelo OpenAlex")
    s.add_argument("dois", nargs="+")
    s.set_defaults(f=cmd_pdf)

    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
