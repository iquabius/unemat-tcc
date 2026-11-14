#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Lê <data>/dados/ (coletar.py) e imprime as tabelas em Markdown.

Só biblioteca padrão. Uso:
  python3 analisar.py --data AAAA-MM-DD > AAAA-MM-DD/tabelas.md
"""
import datetime as dt
import glob
import json
import os
import re
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import coletar as c  # noqa: E402
from coletar import CANDIDATAS, JANELA_ADR, JANELA_LIMPA, slug  # noqa: E402


def ler(eixo, nome):
    caminho = os.path.join(c.DADOS, eixo, nome)
    if not os.path.exists(caminho):
        return None
    with open(caminho, encoding="utf-8") as f:
        texto = f.read()
    try:
        return json.loads(texto)
    except Exception:
        return texto


def fmt(n):
    if n is None:
        return "—"
    if isinstance(n, float):
        if n >= 1000:
            return f"{int(round(n)):,}".replace(",", ".")
        return f"{n:.1f}".replace(".", ",")
    return f"{n:,}".replace(",", ".")


def pct(a, b):
    if not b:
        return "—"
    return f"{100 * a / b:.1f}%".replace(".", ",")


# ------------------------------------------------------------ por pacote

def downloads(p, janela="nova"):
    d = ler("npm", f"range-{janela}-{slug(p)}.json")
    if not d or "downloads" not in d:
        return None, None, []
    dias = d["downloads"]
    soma = sum(x["downloads"] for x in dias)
    semanas = []
    for ini, fim in c.SEMANAS:
        semanas.append(sum(x["downloads"] for x in dias if ini <= x["day"] <= fim))
    mediana = statistics.median(semanas) if semanas else None
    zeros = [x["day"] for x in dias if x["downloads"] == 0]
    return soma, mediana, zeros


def ecos(p):
    d = ler("ecosystems", f"pacote-{slug(p)}.json")
    return d if isinstance(d, dict) and "name" in d else {}


def dependentes(p):
    d = ler("ecosystems", f"dependentes-{slug(p)}.json")
    return d if isinstance(d, list) else []


def uso_repos(p):
    d = ler("repos", f"uso-{slug(p)}.json")
    n = d.get("dependents_count") if isinstance(d, dict) else None
    repos = []
    for pag in (1, 2, 3):
        r = ler("repos", f"repos-{slug(p)}-p{pag}.json")
        if isinstance(r, list):
            repos += r
    return n, repos


def jsdelivr(p, periodo="month"):
    d = ler("cdn", f"jsdelivr-{periodo}-{slug(p)}.json")
    if isinstance(d, dict) and "hits" in d:
        return d["hits"].get("total")
    return None


def registro(p):
    d = ler("registry", f"registro-{slug(p)}.json")
    if not isinstance(d, dict) or "dist-tags" not in d:
        return {}
    latest = d["dist-tags"].get("latest")
    tempo = d.get("time", {})
    data_latest = (tempo.get(latest) or "")[:10]
    versoes = [(v, (t or "")[:10]) for v, t in tempo.items() if v not in ("created", "modified")]
    v12 = sum(1 for v, t in versoes if t >= c.UM_ANO)
    v24 = sum(1 for v, t in versoes if t >= c.DOIS_ANOS)
    vl = d.get("versions", {}).get(latest, {})
    deprec = vl.get("deprecated") or d.get("deprecated")
    repo = vl.get("repository") or d.get("repository")
    if isinstance(repo, dict):
        repo = repo.get("url")
    return {"latest": latest, "data": data_latest, "v12": v12, "v24": v24,
            "deprecated": bool(deprec), "deprecated_msg": deprec if isinstance(deprec, str) else "",
            "repo": repo or "", "criado": (tempo.get("created") or "")[:10]}


def github_meta(p):
    r = ler("github-meta", f"repo-{slug(p)}.json")
    c = ler("github-meta", f"contributors-{slug(p)}.json")
    return (r if isinstance(r, dict) and "full_name" in r else {}), (c or {})


def ficha(p):
    soma, mediana, zeros = downloads(p, "nova")
    soma_adr, _, _ = downloads(p, "adr")
    soma_limpa, _, _ = downloads(p, "limpa")
    e = ecos(p)
    rm = e.get("repo_metadata") or {}
    n_repos, repos = uso_repos(p)
    reg = registro(p)
    deps = [d for d in dependentes(p) if d.get("downloads") is not None
            and not re.search(r"@everything-registry/|/nolb-", d.get("name", ""))]
    maior = deps[0] if deps else None
    maior_dl = maior.get("downloads") if maior else None  # last-month do ecosyste.ms
    cinco_anos = sum(1 for r in repos if ((r.get("repository") or {}).get("pushed_at") or "") >= c.CINCO_ANOS)
    diretos = sum(1 for r in repos if r.get("direct"))
    gh, contrib = github_meta(p)
    return {
        "pacote": p, "downloads": soma, "mediana": mediana, "zeros": zeros, "downloads_adr": soma_adr,
        "downloads_limpa": soma_limpa,
        "dep_pacotes": e.get("dependent_packages_count"), "dep_repos": e.get("dependent_repos_count"),
        "dep_repos_usage": n_repos, "repos_amostra": len(repos), "repos_push_5anos": cinco_anos,
        "dep_repos_melhor": n_repos if n_repos is not None else e.get("dependent_repos_count"),
        "repos_diretos": diretos,
        "maior_dep": maior.get("name") if maior else None, "maior_dep_dl": maior_dl,
        "soma_dep_dl": sum((d.get("downloads") or 0) for d in deps),
        "jsdelivr_mes": jsdelivr(p, "month"), "jsdelivr_ano": jsdelivr(p, "year"),
        "latest": reg.get("latest"), "data_latest": reg.get("data"), "v12": reg.get("v12"),
        "v24": reg.get("v24"), "deprecated": reg.get("deprecated"), "criado": reg.get("criado"),
        "estrelas": rm.get("stargazers_count") if rm else gh.get("stargazers_count"),
        "issues": rm.get("open_issues_count") if rm else gh.get("open_issues_count"),
        "arquivado": rm.get("archived") if rm else gh.get("archived"),
        "push": (rm.get("pushed_at") or gh.get("pushed_at") or "")[:10],
        "contribuidores": contrib.get("contributors"),
        "repo": (rm.get("full_name") if rm else gh.get("full_name")) or reg.get("repo", ""),
    }


# ------------------------------------------------------------ regras

AVISOS_DADOS = set()  # os avisos de métrica sem dado já dados nesta execução
TOTAL_ZERO = "nenhuma: a métrica soma zero nas candidatas"

def escolha(fichas, chave, limiar=0.5):
    """Maioria simples da métrica `chave` entre as fichas; devolve (vencedor, fração, segundo).

    A ficha sem a métrica conta como 0 e sai num aviso no stderr, uma vez por
    métrica e lista: uma consulta que falhou tira a candidata do denominador,
    e quem roda tem de ver isso. Sem total, devolve (None, None, None).
    """
    faltam = [f["pacote"] for f in fichas if f.get(chave) is None]
    aviso = f"aviso: {chave} sem dado para {', '.join(faltam)}; conta como 0"
    if faltam and aviso not in AVISOS_DADOS:
        AVISOS_DADOS.add(aviso)
        print(aviso, file=sys.stderr)
    vals = [(f["pacote"], f.get(chave) or 0) for f in fichas]
    total = sum(v for _, v in vals)
    if not total:
        return None, None, None
    vals.sort(key=lambda kv: -kv[1])
    lider, v = vals[0]
    segundo = vals[1][1] if len(vals) > 1 else 0
    frac = v / total
    return (lider if frac > limiar else None), frac, (v / segundo if segundo else None)


def filtro(f, regra):
    """regra: 'nenhum' | 'deprec' (depreciada ou arquivada sai) | '24m' (também sem versão há > 24 meses)."""
    if regra == "nenhum":
        return True
    if f.get("deprecated") or f.get("arquivado"):
        return False
    if regra == "24m" and parada(f) is not False:
        return False
    return True


def parada(f):
    """Se a última versão é de antes do mesmo dia dois anos antes da medida; None sem data."""
    d = f.get("data_latest")
    return None if not d else d < c.DOIS_ANOS


def marcas(f):
    m = []
    if f.get("deprecated"):
        m.append("D")
    if f.get("arquivado"):
        m.append("A")
    if parada(f):
        m.append("24m")
    return " ".join(m)


def tabela_fichas(titulo, fichas, escala=None):
    print(f"\n### {titulo}\n")
    print(f"| Pacote | Downloads (janela nova) | Mediana semanal | Downloads (janela do ADR) | Downloads (janela limpa) | Dep. pacotes | Dep. repos (pkg) | Dep. repos (usage) | Repos com push ≥ {c.CINCO_ANOS} / amostra lida | Maior dependente (downloads no último mês, ecosyste.ms) | jsDelivr mês | jsDelivr ano | Última versão (data) | Versões 12/24 m | Estrelas | Issues | Contrib. | Filtro |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    total = sum(f["downloads"] or 0 for f in fichas)
    for f in fichas:
        maior = f"`{f['maior_dep']}` ({fmt(f['maior_dep_dl'])})" if f["maior_dep"] else "—"
        print(f"| `{f['pacote']}` | {fmt(f['downloads'])} ({pct(f['downloads'] or 0, total)}) | {fmt(f['mediana'])} | {fmt(f['downloads_adr'])} | {fmt(f['downloads_limpa'])} | {fmt(f['dep_pacotes'])} | {fmt(f['dep_repos'])} | {fmt(f['dep_repos_usage'])} | {fmt(f['repos_push_5anos'])}/{fmt(f['repos_amostra'])} | {maior} | {fmt(f['jsdelivr_mes'])} | {fmt(f['jsdelivr_ano'])} | {f['latest']} ({f['data_latest']}) | {f['v12']}/{f['v24']} | {fmt(f['estrelas'])} | {fmt(f['issues'])} | {fmt(f['contribuidores'])} | {marcas(f)} |")
    if escala:
        for p in escala:
            s, _, _ = downloads(p, "nova")
            print(f"\nEscala: `{p}` {fmt(s)} downloads na janela nova.")


def tabela_sensibilidade(titulo, fichas, framework=None):
    print(f"\n### Sensibilidade: {titulo}\n")
    fw = downloads(framework, "nova")[0] if framework else None
    linhas = []
    for nome_f, regra_f in (("sem filtro", "nenhum"), ("sai a depreciada/arquivada", "deprec"),
                            ("sai também a sem versão há 24 m", "24m")):
        fs = [f for f in fichas if filtro(f, regra_f)]
        if not fs:
            linhas.append((nome_f, "—", "nenhuma candidata passa"))
            continue
        for nome_r, chave in (("maioria dos downloads (ADR 0031), janela nova", "downloads"),
                              ("maioria da mediana semanal", "mediana"),
                              ("maioria dos downloads, janela do ADR", "downloads_adr"),
                              ("maioria dos downloads, janela limpa", "downloads_limpa"),
                              ("maioria dos dependentes publicados (pacotes)", "dep_pacotes"),
                              ("maioria dos repositórios dependentes (repos.ecosyste.ms)", "dep_repos_melhor"),
                              ("maioria dos hits do jsDelivr (mês)", "jsdelivr_mes")):
            v, frac, razao = escolha(fs, chave)
            lider = max(fs, key=lambda f: f.get(chave) or 0)["pacote"]
            linhas.append((nome_f, nome_r, TOTAL_ZERO if frac is None else
                           f"{'`' + v + '`' if v else 'API da plataforma'} (líder `{lider}`, {pct(frac, 1)}, {fmt(razao)}× a segunda)"))
        # dobro da segunda
        v, frac, razao = escolha(fs, "downloads", 0.0)
        lider = max(fs, key=lambda f: f.get("downloads") or 0)["pacote"]
        ok = frac is not None and frac > 0.5 and (razao is None or razao >= 2)
        linhas.append((nome_f, "dobro da segunda e maioria (rejeitada no ADR 0031)", TOTAL_ZERO if frac is None else
                       f"{'`' + lider + '`' if ok else 'API da plataforma'} ({fmt(razao)}×)"))
        if fw:
            for lim in (0.01, 0.05):
                ok = frac is not None and frac > 0.5 and (max(fs, key=lambda f: f.get("downloads") or 0)["downloads"] or 0) >= lim * fw
                linhas.append((nome_f, f"maioria e ≥ {int(lim*100)}% dos downloads do framework (rejeitada no ADR 0031)", TOTAL_ZERO if frac is None else
                               f"{'`' + lider + '`' if ok else 'API da plataforma'} ({pct(max(fs, key=lambda f: f.get('downloads') or 0)['downloads'] or 0, fw)} do framework)"))
        # uso direto estimado: downloads menos os do maior dependente
        fs2 = []
        for f in fs:
            g = dict(f)
            g["diretos_est"] = max(0, (f["downloads"] or 0) - (f["maior_dep_dl"] or 0))
            fs2.append(g)
        v, frac, razao = escolha(fs2, "diretos_est")
        lider = max(fs2, key=lambda f: f["diretos_est"])["pacote"]
        linhas.append((nome_f, "maioria dos downloads descontado o maior dependente", TOTAL_ZERO if frac is None else
                       f"{'`' + v + '`' if v else 'API da plataforma'} (líder `{lider}`, {pct(frac, 1)})"))
    print("| Filtro | Regra | Resultado |")
    print("|---|---|---|")
    for a, b, c in linhas:
        print(f"| {a} | {b} | {c} |")


# ------------------------------------------------------------ eixos 4 e 5

def contagens_literatura():
    print("\n## Eixo 4: trabalhos no OpenAlex por termo (o Crossref fica só nos dados: query.bibliographic casa qualquer termo, sem frase exata)\n")
    print("| Termo | OpenAlex ≥ 2021 | OpenAlex ≥ 2017 | OpenAlex sem janela | Crossref ≥ 2021 (não usável) |")
    print("|---|---|---|---|---|")
    from coletar import TERMOS_OPENALEX
    for t in TERMOS_OPENALEX:
        vals = []
        for rot in ("2021", "2017", "sem-janela"):
            txt = ler("openalex", f"buscar-{rot}-{slug(t)}.txt")
            m = re.search(r"— (\d+) resultados no OpenAlex", txt or "")
            vals.append(fmt(int(m.group(1))) if m else "—")
        d = ler("crossref", f"crossref-2021-{slug(t)}.json")
        n = d.get("message", {}).get("total-results") if isinstance(d, dict) else None
        vals.append(fmt(n))
        print(f"| {t} | " + " | ".join(vals) + " |")


def artigos_devto(tag):
    """Os artigos da tag, um por id: a paginação do dev.to devolve às vezes o mesmo artigo em duas páginas."""
    arts = {}
    for f in sorted(glob.glob(os.path.join(c.DADOS, "devto", f"artigos-{tag}-p*.json"))):
        d = ler("devto", os.path.basename(f))
        if isinstance(d, list):
            for a in d:
                arts.setdefault(a.get("id"), a)
    return list(arts.values())


def contagens_informais():
    from coletar import TAGS_SO, TAGS_DEVTO, TOPICOS_GH
    print("\n## Eixo 5: Stack Overflow (perguntas por tag)\n")
    info = ler("so", "tags-info.json") or {}
    totais = {t["name"]: t["count"] for t in info.get("items", [])}
    print(f"| Tag | Total (sem janela) | {c.CINCO_ANOS} a {c.DATA} | Último ano |")
    print("|---|---|---|---|")
    for t in TAGS_SO:
        a = ler("so", f"questoes-5anos-{slug(t)}.json") or {}
        b = ler("so", f"questoes-1ano-{slug(t)}.json") or {}
        print(f"| {t} | {fmt(totais.get(t))} | {fmt(a.get('total'))} | {fmt(b.get('total'))} |")
    print("\n## Eixo 5: dev.to (artigos por tag; a API devolve no máximo 100 por página e 40 páginas foram lidas: 4.000 é o teto; o artigo que volta em duas páginas conta uma vez)\n")
    print(f"| Tag | Artigos devolvidos | Desde {c.CINCO_ANOS} | Último ano |")
    print("|---|---|---|---|")
    for t in TAGS_DEVTO:
        arts = artigos_devto(t)
        n5 = sum(1 for a in arts if (a.get("published_at") or "") >= c.CINCO_ANOS)
        n1 = sum(1 for a in arts if (a.get("published_at") or "") >= c.UM_ANO)
        print(f"| {t} | {fmt(len(arts))} | {fmt(n5)} | {fmt(n1)} |")
    print("\n## Eixo 5: GitHub (repositórios por tópico)\n")
    print(f"| Tópico | Total | Criados desde {c.CINCO_ANOS} | Push desde {c.CINCO_ANOS} |")
    print("|---|---|---|---|")
    for t in TOPICOS_GH:
        vals = []
        for rot in ("total", "criados-5anos", "push-5anos"):
            d = ler("github", f"topico-{rot}-{slug(t)}.json")
            vals.append(fmt(d.get("total_count")) if isinstance(d, dict) and "total_count" in d else "—")
        print(f"| {t} | " + " | ".join(vals) + " |")


def plataforma():
    print("\n## Vertente 3: API da plataforma\n")
    for nome in ("ObservableConstructor", "EventTargetOnObservable"):
        d = ler("plataforma", f"usecounter-{nome}.json")
        if isinstance(d, list) and d:
            ult = d[-1]
            nz = [x for x in d if x.get("day_percentage")]
            print(f"- Contador `{nome}` (bucket {ult['bucket_id']}): {len(d)} pontos de {d[0]['date']} a {ult['date']}; "
                  f"último valor {ult['day_percentage']} ({ult['day_percentage']*100:.6f}% das cargas de página); "
                  f"primeiro dia com valor > 0: {nz[0]['date'] if nz else '—'}; máximo {max((x['day_percentage'] for x in d), default=0)}.")
    sched = ler("plataforma", "chromiumdash-schedule-m135.json")
    if isinstance(sched, dict):
        print(f"- Chrome 135: {json.dumps({k: v for k, v in sched.get('mstones', [{}])[0].items() if 'stable' in k or k == 'mstone'}) if sched.get('mstones') else sched}")
    for arq in ("issue-mozilla_standards-positions-945.json", "issue-mozilla_standards-positions-76.json",
                "issue-WebKit_standards-positions-292.json"):
        d = ler("plataforma", arq)
        if isinstance(d, dict) and "title" in d:
            labels = [l["name"] for l in d.get("labels", [])]
            print(f"- {d['html_url']}: \"{d['title']}\", {d['state']}, labels {labels}, aberta {d['created_at'][:10]}, fechada {(d.get('closed_at') or '')[:10]}.")
    act = ler("plataforma", "mozilla-activities.json")
    if isinstance(act, list):
        for a in act:
            if "bservable" in json.dumps(a):
                print(f"- Mozilla activities.json: {json.dumps({k: a.get(k) for k in ('title','position','id','url','mozPosition','mozPositionIssue','mozPositionDetail') if k in a}, ensure_ascii=False)}")
    wk = ler("plataforma", "webkit-summary.json")
    if isinstance(wk, dict):
        for k, v in wk.items():
            if "bservable" in json.dumps(v) or "bservable" in k:
                print(f"- WebKit summary.json: {k}: {json.dumps(v, ensure_ascii=False)[:400]}")


def main(argv):
    data, resto = c.ler_argumentos(argv)
    if resto:
        sys.exit(f"argumento desconhecido: {' '.join(resto)}; o único é --data AAAA-MM-DD")
    c.definir_data(data)
    print(f"# Tabelas da medida das bibliotecas de {c.DATA} (gerado em {dt.datetime.now().isoformat(timespec='minutes')})\n")
    print(f"Janela nova: {c.JANELA_NOVA[0]} a {c.JANELA_NOVA[1]}; janela do ADR 0031: {JANELA_ADR[0]} a {JANELA_ADR[1]}. "
          f"Mediana semanal sobre as quatro semanas {c.SEMANAS[0][0]} a {c.SEMANAS[-1][1]}.")
    r, _, zeros = downloads("react", "nova")
    print(f"Dias com zero downloads do `react` na janela nova: {zeros or 'nenhum'}.")
    r, _, zeros = downloads("react", "adr")
    print(f"Dias com zero downloads do `react` na janela do ADR: {zeros or 'nenhum'}.")
    r, _, zeros = downloads("react", "limpa")
    print(f"Janela limpa: {JANELA_LIMPA[0]} a {JANELA_LIMPA[1]}; dias com zero downloads do `react`: {zeros or 'nenhum'}.")
    fichas_todas = {}
    for vertente, techs in CANDIDATAS.items():
        if vertente == "escala":
            continue
        print(f"\n## {vertente}\n")
        for tech, pacotes in techs.items():
            fichas = [ficha(p) for p in pacotes]
            for f in fichas:
                fichas_todas[f["pacote"]] = f
            tabela_fichas(f"{vertente} / {tech}", fichas)
            if tech in ("react", "solid", "web-component") and vertente != "v3-plataforma":
                fw = {"react": "react", "solid": "solid-js"}.get(tech)
                tabela_sensibilidade(f"{vertente} / {tech}", fichas, fw)
    # Placar no Web Component com os forks juntos
    fs = [fichas_todas[p] for p in CANDIDATAS["v1-placar"]["web-component"] + CANDIDATAS["v1-placar"]["forks"]]
    tabela_sensibilidade("v1-placar / web-component, com os forks do reconnecting-websocket", fs)
    # Reserva no Web Component com o resíduo do form-core e do final-form
    print("\n### Resíduo do uso direto na Reserva, Web Component (janela nova)\n")
    core = fichas_todas["@tanstack/form-core"]["downloads"] or 0
    adapt = sum((fichas_todas[p]["downloads"] or 0) for p in
                ["@tanstack/react-form", "@tanstack/solid-form"] + CANDIDATAS["v1-reserva"]["adaptadores"])
    ff = fichas_todas["final-form"]["downloads"] or 0
    rff = fichas_todas["react-final-form"]["downloads"] or 0
    cd = fichas_todas["@conform-to/dom"]["downloads"] or 0
    cr = fichas_todas["@conform-to/react"]["downloads"] or 0
    print(f"- `@tanstack/form-core` {fmt(core)} − adaptadores e devtools {fmt(adapt)} = {fmt(core - adapt)}")
    print(f"- `final-form` {fmt(ff)} − `react-final-form` {fmt(rff)} = {fmt(ff - rff)}")
    print(f"- `@conform-to/dom` {fmt(cd)} − `@conform-to/react` {fmt(cr)} = {fmt(cd - cr)}")
    outros = sum((fichas_todas[p]["downloads"] or 0) for p in ["vest", "hyperform", "just-validate", "pristinejs",
                                                                 "form-associated-helpers", "@felte/element"])
    total_res = max(0, core - adapt) + max(0, ff - rff) + max(0, cd - cr) + outros
    print(f"- outras seis {fmt(outros)}; total com resíduos {fmt(total_res)}; `final-form` {pct(max(0, ff - rff), total_res)}; `vest` {pct(fichas_todas['vest']['downloads'] or 0, total_res)}")
    # o mesmo resíduo nas três janelas, com e sem o filtro de 24 meses
    velhos = {p for p in CANDIDATAS["v1-reserva"]["web-component"] if "24m" in marcas(fichas_todas[p])}
    for jan, chave in (("nova", "downloads"), ("adr", "downloads_adr"), ("limpa", "downloads_limpa")):
        g = lambda p: fichas_todas[p][chave] or 0
        core_r = max(0, g("@tanstack/form-core") - sum(g(p) for p in ["@tanstack/react-form", "@tanstack/solid-form"] + CANDIDATAS["v1-reserva"]["adaptadores"]))
        ff_r = max(0, g("final-form") - g("react-final-form"))
        cd_r = max(0, g("@conform-to/dom") - g("@conform-to/react"))
        resto = ["vest", "hyperform", "just-validate", "pristinejs", "form-associated-helpers", "@felte/element"]
        tot = core_r + ff_r + cd_r + sum(g(p) for p in resto)
        totf = core_r + ff_r + cd_r + sum(g(p) for p in resto if p not in velhos)
        print(f"- janela {jan}: resíduo do `final-form` {fmt(ff_r)} de {fmt(tot)} = {pct(ff_r, tot)}; sem as sem versão há 24 meses ({', '.join(sorted(velhos))}), {fmt(ff_r)} de {fmt(totf)} = {pct(ff_r, totf)}")
    # partysocket × agents
    print("\n### partysocket × agents (janela nova)\n")
    ps = fichas_todas["partysocket"]["downloads"] or 0
    ag = fichas_todas["agents"]["downloads"] or 0
    print(f"- `agents` {fmt(ag)} / `partysocket` {fmt(ps)} = {pct(ag, ps)} (limite superior da fatia do dependente)")
    wc = [fichas_todas[p] for p in CANDIDATAS["v1-placar"]["web-component"]]
    for jan, chave in (("nova", "downloads"), ("adr", "downloads_adr"), ("limpa", "downloads_limpa")):
        tot = sum((f[chave] or 0) for f in wc)
        psj = fichas_todas["partysocket"][chave] or 0
        agj = fichas_todas["agents"][chave] or 0
        print(f"- janela {jan}: `partysocket` {pct(psj, tot)} das seis candidatas; descontados os downloads do `agents`, "
              f"{pct(psj - agj, tot - agj)} ({fmt(psj - agj)} de {fmt(tot - agj)})")
    n24 = sum(1 for f in fichas_todas.values() if "24m" in marcas(f))
    print(f"- candidatas medidas: {len(fichas_todas)}; com 24m: {n24}; arquivadas: "
          f"{[f['pacote'] for f in fichas_todas.values() if f.get('arquivado')]}; depreciadas: "
          f"{[f['pacote'] for f in fichas_todas.values() if f.get('deprecated')]}")
    ps_adr = fichas_todas["partysocket"]["downloads_adr"] or 0
    ag_adr = fichas_todas["agents"]["downloads_adr"] or 0
    print(f"- janela do ADR: `agents` {fmt(ag_adr)} / `partysocket` {fmt(ps_adr)} = {pct(ag_adr, ps_adr)}")
    for p in ("partysocket", "agents", "@solid-primitives/websocket", "xstate", "reconnecting-websocket"):
        d = ler("npm", f"versions-last-week-{slug(p)}.json")
        if isinstance(d, dict) and "downloads" in d:
            dl = d["downloads"]
            t = sum(dl.values())
            top = sorted(dl.items(), key=lambda kv: -kv[1])[:3]
            print(f"- versões de `{p}` na última semana ({fmt(t)}): " + ", ".join(f"{v} {pct(n, t)}" for v, n in top))
    contagens_literatura()
    contagens_informais()
    plataforma()


if __name__ == "__main__":
    main(sys.argv[1:])
