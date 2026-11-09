#!/usr/bin/env python3
"""Coleta os dados da medida das bibliotecas da terceira rodada (2026-10-25).

Cada consulta grava a resposta bruta em dados/<eixo>/<arquivo>.json e uma
linha em consultas.tsv (data-hora UTC, eixo, URL, arquivo, status HTTP).
Só biblioteca padrão. Uso: python3 coletar.py <eixo> [<eixo>...]
Eixos: npm ecosystems repos cdn openalex crossref so devto github trends
surveys registry contributors plataforma snyk
"""
import datetime as dt
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
DADOS = os.path.join(AQUI, "dados")
LOG = os.path.join(AQUI, "consultas.tsv")
UA = "unemat-tcc-medida-das-bibliotecas/1.0 (pesquisa academica; stdlib urllib)"

JANELA_NOVA = ("2026-09-25", "2026-10-24")
JANELA_ADR = ("2026-09-12", "2026-10-11")
# A janela nova tem 9 dias zerados pela API do npm (6 dos últimos 12); esta é a janela de 30 dias
# com menos dias zerados entre 2026-07-27 e 2026-10-24 (só 2026-08-14), para comparar.
JANELA_LIMPA = ("2026-07-27", "2026-08-25")
CINCO_ANOS = "2021-10-25"

# Candidatas por vertente e tecnologia. "papel" diz por que o pacote entra:
# candidata, adaptador (desconta do núcleo), fork, contexto (escala).
CANDIDATAS = {
    "v1-reserva": {
        "react": ["react-hook-form", "formik", "@tanstack/react-form", "@rc-component/form",
                  "react-final-form", "redux-form", "@conform-to/react"],
        "solid": ["@tanstack/solid-form", "@modular-forms/solid", "@formisch/solid",
                  "@solid-primitives/form", "@felte/solid"],
        "web-component": ["@tanstack/form-core", "final-form", "vest", "hyperform",
                          "@conform-to/dom", "just-validate", "pristinejs",
                          "form-associated-helpers", "@felte/element"],
        "adaptadores": ["@tanstack/vue-form", "@tanstack/svelte-form", "@tanstack/angular-form",
                        "@tanstack/lit-form", "@tanstack/form-devtools"],
    },
    "v1-placar": {
        "react": ["react-use-websocket", "react-use-websocket-lite", "react-websocket",
                  "react-ws-context", "use-websocket", "@custom-react-hooks/use-websocket",
                  "@lawcket/react-websocket", "react-websocket-kit", "react-websocket-hook"],
        "solid": ["@solid-primitives/websocket"],
        "web-component": ["partysocket", "reconnecting-websocket", "websocket-ts", "sockette",
                          "robust-websocket", "sturdy-websocket"],
        "forks": ["@opensumi/reconnecting-websocket", "reconnecting", "reconnecting-websocket-ts",
                  "ts-reconnecting-websocket", "@slite/reconnecting-websocket"],
        "dependentes": ["agents", "partyserver", "y-partykit", "partykit"],
    },
    "v2-maquina": {
        "web-component": ["xstate", "robot3", "machina", "javascript-state-machine",
                          "typescript-fsm", "jssm", "finity", "@xstate/fsm", "@zag-js/core"],
        "react": ["@xstate/react", "react-robot"],
        "solid": ["@xstate/solid", "solid-robot"],
    },
    "v3-plataforma": {
        "contexto": ["observable-polyfill", "rxjs"],
    },
    "escala": {
        "contexto": ["react", "solid-js"],
    },
}

TAGS_SO = ["react-hook-form", "formik", "redux-form", "react-final-form", "final-form",
           "xstate", "state-machine", "statechart", "fsm", "websocket", "reactjs", "solid-js",
           "web-component", "observable", "command-pattern", "memento", "undo-redo", "undo"]
TAGS_DEVTO = ["reacthookform", "formik", "tanstackform", "xstate", "statemachine",
              "websocket", "partysocket", "react", "solidjs", "webcomponents",
              "designpatterns", "commandpattern", "undo"]
TOPICOS_GH = ["react-hook-form", "formik", "tanstack-form", "final-form", "xstate", "robot3",
              "state-machine", "statecharts", "partysocket", "reconnecting-websocket",
              "websocket-client", "command-pattern", "memento-pattern", "undo-redo"]
TERMOS_OPENALEX = [
    "react-hook-form", "formik form library", "TanStack Form",
    "React JavaScript library user interface", "SolidJS", "Web Components custom elements",
    "XState statecharts", "statecharts user interface", "finite state machine user interface",
    "WebSocket reconnection", "reconnecting WebSocket client", "Server-Sent Events",
    "Observable API DOM events", "WICG Observable", "RxJS",
    "command pattern undo", "memento pattern undo", "undo redo user interface",
    "design patterns undo", "command pattern user interface", "memento pattern",
    "design patterns GUI",
]
CONTRIBUIDORES_GH = {
    "react-hook-form": "react-hook-form/react-hook-form",
    "formik": "jaredpalmer/formik",
    "@tanstack/form-core": "TanStack/form",
    "final-form": "final-form/final-form",
    "@modular-forms/solid": "fabian-hiller/modular-forms",
    "@formisch/solid": "fabian-hiller/formisch",
    "vest": "ealush/vest",
    "react-use-websocket": "robtaussig/react-use-websocket",
    "@solid-primitives/websocket": "solidjs-community/solid-primitives",
    "partysocket": "cloudflare/partykit",
    "reconnecting-websocket": "pladaria/reconnecting-websocket",
    "websocket-ts": "jjxxs/websocket-ts",
    "sockette": "lukeed/sockette",
    "xstate": "statelyai/xstate",
    "robot3": "matthewp/robot",
    "machina": "ifandelse/machina.js",
    "javascript-state-machine": "jakesgordon/javascript-state-machine",
    "typescript-fsm": "eram/typescript-fsm",
    "jssm": "StoneCypher/jssm",
    "@zag-js/core": "chakra-ui/zag",
    "observable-polyfill": "keithamus/observable-polyfill",
}


def todos_pacotes():
    vistos = []
    for v in CANDIDATAS.values():
        for lista in v.values():
            for p in lista:
                if p not in vistos:
                    vistos.append(p)
    return vistos


def slug(s):
    return re.sub(r"[^A-Za-z0-9._-]+", "_", s).strip("_")


def registrar(eixo, url, arquivo, status):
    agora = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(f"{agora}\t{eixo}\t{url}\t{arquivo}\t{status}\n")


def baixar(eixo, url, nome, headers=None, metodo="GET", corpo=None, pular_prefixo=False):
    """Baixa a URL, grava a resposta bruta e devolve (status, texto)."""
    pasta = os.path.join(DADOS, eixo)
    os.makedirs(pasta, exist_ok=True)
    arquivo = os.path.join(pasta, nome)
    h = {"User-Agent": UA, "Accept": "application/json, text/html;q=0.5, */*;q=0.1"}
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, headers=h, method=metodo, data=corpo)
    status, texto = None, ""
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            status = r.status
            texto = r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        status = e.code
        texto = e.read().decode("utf-8", "replace")
    except Exception as e:  # rede
        status = f"erro:{type(e).__name__}"
        texto = str(e)
    if pular_prefixo and texto.startswith(")]}'"):
        texto = texto[texto.find("\n") + 1:]
    with open(arquivo, "w", encoding="utf-8") as f:
        f.write(texto)
    registrar(eixo, url, os.path.relpath(arquivo, AQUI), status)
    print(f"[{eixo}] {status} {url}", file=sys.stderr)
    return status, texto


def js(texto):
    try:
        return json.loads(texto)
    except Exception:
        return None


# ---------------------------------------------------------------- eixo 1

def eixo_npm():
    for p in todos_pacotes():
        for nome, (ini, fim) in (("nova", JANELA_NOVA), ("adr", JANELA_ADR)):
            baixar("npm", f"https://api.npmjs.org/downloads/range/{ini}:{fim}/{p}",
                   f"range-{nome}-{slug(p)}.json")
            time.sleep(0.3)
    # a versão mais baixada na última semana, para a ressalva da versão antiga
    for p in ["partysocket", "agents", "@solid-primitives/websocket", "xstate", "react-hook-form",
              "@tanstack/solid-form", "reconnecting-websocket"]:
        baixar("npm", f"https://api.npmjs.org/versions/{urllib.parse.quote(p, safe='')}/last-week",
               f"versions-last-week-{slug(p)}.json")
        time.sleep(0.3)


# ---------------------------------------------------------------- eixo 2

def eixo_ecosystems():
    base = "https://packages.ecosyste.ms/api/v1/registries/npmjs.org/packages/"
    for p in todos_pacotes():
        q = urllib.parse.quote(p, safe="")
        baixar("ecosystems", base + q, f"pacote-{slug(p)}.json")
        time.sleep(0.5)
        baixar("ecosystems", base + q + "/dependent_packages?per_page=100&sort=downloads&order=desc",
               f"dependentes-{slug(p)}.json")
        time.sleep(0.5)


# ---------------------------------------------------------------- eixo 3

def eixo_repos():
    base = "https://repos.ecosyste.ms/api/v1/usage/npm/"
    for p in todos_pacotes():
        q = urllib.parse.quote(p, safe="")
        baixar("repos", base + q, f"uso-{slug(p)}.json")
        time.sleep(0.5)
        for pagina in (1, 2, 3):
            st, _ = baixar("repos", base + q + f"/dependencies?per_page=100&page={pagina}",
                           f"repos-{slug(p)}-p{pagina}.json")
            time.sleep(0.5)
            if st != 200:
                break


def eixo_cdn():
    for p in todos_pacotes():
        q = urllib.parse.quote(p, safe="@/")
        for periodo in ("month", "year"):
            baixar("cdn", f"https://data.jsdelivr.com/v1/stats/packages/npm/{q}?period={periodo}",
                   f"jsdelivr-{periodo}-{slug(p)}.json")
            time.sleep(0.3)
        nome = p.split("/")[-1]
        baixar("cdn", f"https://api.cdnjs.com/libraries/{nome}?fields=name,version,github",
               f"cdnjs-{slug(p)}.json")
        time.sleep(0.3)


# ---------------------------------------------------------------- eixo 4

def eixo_openalex():
    script = os.path.expanduser("~/.claude/skills/escrita-academica/scripts/buscar_literatura.py")
    pasta = os.path.join(DADOS, "openalex")
    os.makedirs(pasta, exist_ok=True)
    for termo in TERMOS_OPENALEX:
        for rotulo, extra in (("2021", ["--desde", "2021"]), ("2017", ["--desde", "2017"]),
                              ("sem-janela", [])):
            cmd = ["python3", script, "buscar", termo, "--n", "3", "--sem-resumo"] + extra
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
            saida = r.stdout + ("\n[stderr]\n" + r.stderr if r.stderr else "")
            arquivo = os.path.join(pasta, f"buscar-{rotulo}-{slug(termo)}.txt")
            with open(arquivo, "w", encoding="utf-8") as f:
                f.write("$ " + " ".join(cmd) + "\n\n" + saida)
            m = re.search(r"— (\d+) resultados no OpenAlex", saida)
            registrar("openalex", " ".join(cmd), os.path.relpath(arquivo, AQUI),
                      f"rc={r.returncode} n={m.group(1) if m else '?'}")
            print(f"[openalex] {termo} {rotulo}: {m.group(1) if m else '?'}", file=sys.stderr)
            time.sleep(0.5)


def eixo_crossref():
    for termo in TERMOS_OPENALEX:
        for rotulo, filtro in (("2021", "&filter=from-pub-date:2021"),
                               ("2017", "&filter=from-pub-date:2017"), ("sem-janela", "")):
            url = ("https://api.crossref.org/works?query.bibliographic="
                   + urllib.parse.quote(termo) + "&rows=0" + filtro)
            baixar("crossref", url, f"crossref-{rotulo}-{slug(termo)}.json")
            time.sleep(0.5)


# ---------------------------------------------------------------- eixo 5

def epoch(data):
    return int(dt.datetime.strptime(data, "%Y-%m-%d").replace(tzinfo=dt.timezone.utc).timestamp())


def eixo_so():
    base = "https://api.stackexchange.com/2.3/"
    nomes = ";".join(TAGS_SO)
    baixar("so", base + f"tags/{urllib.parse.quote(nomes)}/info?site=stackoverflow&pagesize=100",
           "tags-info.json")
    de, ate = epoch(CINCO_ANOS), epoch("2026-10-25")
    for t in TAGS_SO:
        baixar("so", base + f"questions?site=stackoverflow&tagged={urllib.parse.quote(t)}"
               f"&fromdate={de}&todate={ate}&filter=total", f"questoes-5anos-{slug(t)}.json")
        time.sleep(0.4)
        # último ano, para a tendência
        baixar("so", base + f"questions?site=stackoverflow&tagged={urllib.parse.quote(t)}"
               f"&fromdate={epoch('2025-10-25')}&todate={ate}&filter=total",
               f"questoes-1ano-{slug(t)}.json")
        time.sleep(0.4)


def eixo_devto():
    for t in TAGS_DEVTO:
        for pagina in range(1, 21):
            st, texto = baixar("devto", f"https://dev.to/api/articles?tag={t}&per_page=1000&page={pagina}",
                               f"artigos-{t}-p{pagina}.json")
            d = js(texto)
            time.sleep(1.0)
            if st != 200 or not d:
                break


def eixo_github():
    base = "https://api.github.com/search/repositories?per_page=1&q="
    for t in TOPICOS_GH:
        for rotulo, q in (("total", f"topic:{t}"),
                          ("criados-5anos", f"topic:{t}+created:>={CINCO_ANOS}"),
                          ("push-5anos", f"topic:{t}+pushed:>={CINCO_ANOS}")):
            baixar("github", base + q, f"topico-{rotulo}-{slug(t)}.json",
                   headers={"Accept": "application/vnd.github+json"})
            time.sleep(6.5)


# ---------------------------------------------------------------- eixo 6

def eixo_trends():
    req = json.dumps({"comparisonItem": [{"keyword": "xstate", "geo": "", "time": "today 5-y"}],
                      "category": 0, "property": ""})
    url = "https://trends.google.com/trends/api/explore?hl=en-US&tz=240&req=" + urllib.parse.quote(req)
    baixar("trends", url, "explore-xstate.txt", headers={"Accept": "*/*"})
    baixar("trends", "https://trends.google.com/trends/explore?q=xstate&date=today%205-y",
           "explore-xstate.html", headers={"Accept": "text/html"})


# ---------------------------------------------------------------- eixo 7

def eixo_surveys():
    paginas = {
        "stateofjs-2025-libraries.html": "https://2025.stateofjs.com/en-US/libraries/",
        "stateofjs-2025-other-tools.html": "https://2025.stateofjs.com/en-US/other-tools/",
        "stateofjs-2024-libraries.html": "https://2024.stateofjs.com/en-US/libraries/",
        "stateofreact-2025-libraries.html": "https://2025.stateofreact.com/en-US/libraries/",
        "stateofreact-2024-libraries.html": "https://2024.stateofreact.com/en-US/libraries/",
        "so-survey-2025-technology.html": "https://survey.stackoverflow.co/2025/technology",
        "so-survey-2024-technology.html": "https://survey.stackoverflow.co/2024/technology",
    }
    for nome, url in paginas.items():
        baixar("surveys", url, nome, headers={"Accept": "text/html"})
        time.sleep(1.0)
    consulta = {"query": "query { surveys { state_of_js { js2025 { form_libraries: "
                "other_tools { id } } } } }"}
    baixar("surveys", "https://api.devographics.com/graphql", "devographics-graphql.json",
           headers={"Content-Type": "application/json"}, metodo="POST",
           corpo=json.dumps(consulta).encode())


# ---------------------------------------------------------------- eixo 8

def eixo_registry():
    for p in todos_pacotes():
        baixar("registry", "https://registry.npmjs.org/" + urllib.parse.quote(p, safe="@/"),
               f"registro-{slug(p)}.json", headers={"Accept": "application/json"})
        time.sleep(0.3)


def eixo_contributors():
    for p, repo in CONTRIBUIDORES_GH.items():
        baixar("github-meta", f"https://api.github.com/repos/{repo}", f"repo-{slug(p)}.json",
               headers={"Accept": "application/vnd.github+json"})
        time.sleep(1.0)
        # a contagem vem do cabeçalho Link (última página) com per_page=1
        url = f"https://api.github.com/repos/{repo}/contributors?per_page=1&anon=true"
        req = urllib.request.Request(url, headers={"User-Agent": UA,
                                                   "Accept": "application/vnd.github+json"})
        pasta = os.path.join(DADOS, "github-meta")
        os.makedirs(pasta, exist_ok=True)
        arquivo = os.path.join(pasta, f"contributors-{slug(p)}.json")
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                link = r.headers.get("Link", "")
                m = re.search(r'page=(\d+)>; rel="last"', link)
                n = int(m.group(1)) if m else len(js(r.read().decode()) or [])
                status = r.status
        except urllib.error.HTTPError as e:
            n, status = None, e.code
        with open(arquivo, "w", encoding="utf-8") as f:
            json.dump({"repo": repo, "contributors": n, "status": status}, f)
        registrar("github-meta", url, os.path.relpath(arquivo, AQUI), status)
        print(f"[github-meta] {repo} contributors={n}", file=sys.stderr)
        time.sleep(1.0)


def eixo_snyk():
    for p in ["react-hook-form", "@tanstack/solid-form", "react-use-websocket",
              "@solid-primitives/websocket", "partysocket", "reconnecting-websocket",
              "xstate", "robot3"]:
        baixar("snyk", "https://snyk.io/advisor/npm-package/" + urllib.parse.quote(p, safe="@/"),
               f"advisor-{slug(p)}.html", headers={"Accept": "text/html",
                                                   "User-Agent": "Mozilla/5.0 (X11; Linux x86_64)"})
        time.sleep(1.0)


# ---------------------------------------------------------------- vertente 3

def eixo_plataforma():
    for bucket, nome in ((4672, "ObservableConstructor"), (4757, "EventTargetOnObservable")):
        baixar("plataforma", f"https://chromestatus.com/data/timeline/featurepopularity?bucket_id={bucket}",
               f"usecounter-{nome}.json", pular_prefixo=True)
    baixar("plataforma", "https://chromestatus.com/data/featurepopularity",
           "featurepopularity-todos.json", pular_prefixo=True)
    baixar("plataforma", "https://chromestatus.com/api/v0/features?q=Observable",
           "features-q-observable.json", pular_prefixo=True)
    baixar("plataforma", "https://chromiumdash.appspot.com/fetch_milestones?mstone=135",
           "chromiumdash-m135.json")
    baixar("plataforma", "https://chromiumdash.appspot.com/fetch_milestone_schedule?mstone=135",
           "chromiumdash-schedule-m135.json")
    for repo, n in (("mozilla/standards-positions", 945), ("mozilla/standards-positions", 76),
                    ("WebKit/standards-positions", 292)):
        baixar("plataforma", f"https://api.github.com/repos/{repo}/issues/{n}",
               f"issue-{slug(repo)}-{n}.json", headers={"Accept": "application/vnd.github+json"})
        time.sleep(1.0)
    baixar("plataforma", "https://raw.githubusercontent.com/mozilla/standards-positions/main/activities.json",
           "mozilla-activities.json")
    baixar("plataforma", "https://raw.githubusercontent.com/WebKit/standards-positions/main/summary.json",
           "webkit-summary.json")
    baixar("plataforma", "https://unpkg.com/@mdn/browser-compat-data@8.1.7/package.json",
           "bcd-package.json")
    baixar("plataforma", "https://unpkg.com/@mdn/browser-compat-data@8.1.7/data.json", "bcd-data.json")


def eixo_repetir(eixos=("npm",), codigos=("429",)):
    """Refaz as consultas que voltaram 429 (npm) ou 500 (repos), com pausa maior."""
    with open(LOG, encoding="utf-8") as f:
        linhas = [l.rstrip("\n").split("\t") for l in f if l.strip()]
    feitas_ok = {l[2] for l in linhas if l[4] == "200"}
    pendentes = []
    for l in linhas:
        if l[1] in eixos and l[4] in codigos and l[2] not in feitas_ok and l[2] not in pendentes:
            pendentes.append(l[2])
    for url in pendentes:
        eixo = [l[1] for l in linhas if l[2] == url][0]
        nome = os.path.basename([l[3] for l in linhas if l[2] == url][0])
        st, _ = baixar(eixo, url, nome)
        time.sleep(2.5 if st == 200 else 15)


def eixo_repetir_repos():
    eixo_repetir(("repos",), ("500",))


def eixo_devto2():
    """dev.to recusa per_page=1000 com 403; refaz com per_page=100 e UA de navegador."""
    h = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36", "Accept": "application/json"}
    for t in TAGS_DEVTO:
        for pagina in range(1, 41):
            st, texto = baixar("devto", f"https://dev.to/api/articles?tag={t}&per_page=100&page={pagina}",
                               f"artigos-{t}-p{pagina}.json", headers=h)
            d = js(texto)
            time.sleep(1.2)
            if st != 200 or not d:
                break


def eixo_npm_limpa():
    for p in todos_pacotes():
        st, _ = baixar("npm", f"https://api.npmjs.org/downloads/range/{JANELA_LIMPA[0]}:{JANELA_LIMPA[1]}/{p}",
                       f"range-limpa-{slug(p)}.json")
        time.sleep(2.0 if st == 200 else 15)


def eixo_surveys2():
    """Os sites da Devographics são Gatsby: o page-data.json de cada seção traz os resultados."""
    h = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36", "Accept": "application/json"}
    paginas = {
        "stateofreact-2025-other-tools.json": "https://2025.stateofreact.com/page-data/en-US/other-tools/page-data.json",
        "stateofreact-2025-state-management.json": "https://2025.stateofreact.com/page-data/en-US/libraries/state-management/page-data.json",
        "stateofreact-2025-data-loading.json": "https://2025.stateofreact.com/page-data/en-US/libraries/data-loading/page-data.json",
        "stateofreact-2025-about.json": "https://2025.stateofreact.com/page-data/en-US/about/page-data.json",
        "stateofreact-2024-other-tools.json": "https://2024.stateofreact.com/page-data/en-US/other-tools/page-data.json",
        "stateofreact-2024-state-management.json": "https://2024.stateofreact.com/page-data/en-US/libraries/state-management/page-data.json",
        "stateofjs-2025-other-tools.json": "https://2025.stateofjs.com/page-data/en-US/other-tools/page-data.json",
        "stateofjs-2025-front-end-frameworks.json": "https://2025.stateofjs.com/page-data/en-US/libraries/front-end-frameworks/page-data.json",
        "stateofjs-2025-features.json": "https://2025.stateofjs.com/page-data/en-US/features/page-data.json",
        "stateofjs-2025-usage.json": "https://2025.stateofjs.com/page-data/en-US/usage/page-data.json",
        "stateofjs-2025-about.json": "https://2025.stateofjs.com/page-data/en-US/about/page-data.json",
        "stateofjs-2024-other-tools.json": "https://2024.stateofjs.com/page-data/en-US/other-tools/page-data.json",
        "stateofjs-2024-features.json": "https://2024.stateofjs.com/page-data/en-US/features/page-data.json",
    }
    for nome, url in paginas.items():
        baixar("surveys", url, nome, headers=h)
        time.sleep(1.0)


EIXOS = {
    "repetir": eixo_repetir, "devto2": eixo_devto2, "surveys2": eixo_surveys2, "npm_limpa": eixo_npm_limpa, "repetir_repos": eixo_repetir_repos,
    "npm": eixo_npm, "ecosystems": eixo_ecosystems, "repos": eixo_repos, "cdn": eixo_cdn,
    "openalex": eixo_openalex, "crossref": eixo_crossref, "so": eixo_so, "devto": eixo_devto,
    "github": eixo_github, "trends": eixo_trends, "surveys": eixo_surveys,
    "registry": eixo_registry, "contributors": eixo_contributors, "plataforma": eixo_plataforma,
    "snyk": eixo_snyk,
}

if __name__ == "__main__":
    pedidos = sys.argv[1:] or list(EIXOS)
    for e in pedidos:
        EIXOS[e]()
