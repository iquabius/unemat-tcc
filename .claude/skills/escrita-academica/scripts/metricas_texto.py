#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Métricas heurísticas de escrita acadêmica em português, para Org-mode, LaTeX e Markdown.

Uso: metricas_texto.py ARQUIVO [ARQUIVO...] [--max-palavras 35] [--max-frases-paragrafo 8]
                         [--orcamento N] [--glossario siglas.tex]
                         [--parte resumo|problema|objetivos|metodologia|justificativa] [--linhas INI-FIM]

Remove a marcação, divide o texto em parágrafos e frases e relata, com arquivo:linha:
frases longas, parágrafos longos, voz passiva analítica, nominalizações, expressões
prolixas, valorativas ou vagas, "o mesmo" anafórico, todo "onde" do texto corrido
(para conferir se indica lugar) e palavras repetidas no mesmo parágrafo. Com --orcamento [N], abre com uma tabela por parágrafo
(palavras e fontes distintas) e o total contra N palavras, para a passada de corte, e
marca o parágrafo curto ao lado de um longo e as fontes citadas em mais de um
parágrafo, para o rebalanceamento que a fecha. As fontes se leem pelo
chaves_citadas.py, como no auditar_bib.py, inclusive as do org-ref 3.
Com --parte, troca o relatório geral pelas regras da parte, cada uma com a fonte:
norma da NBR 6028 no resumo e heurísticas por palavra nas outras.
As siglas do glossaries ([[gls:x]] no Org, \\gls{x} no LaTeX) contam como o PDF as
imprime: a forma longa na primeira ocorrência do arquivo, a curta nas seguintes.
São sinais para leitura, não veredictos: confirme cada ocorrência no texto antes de
comentá-la com o autor.
"""
import argparse
import os
import re
import sys
from collections import Counter, namedtuple
from pathlib import Path

from chaves_citadas import chaves, citacoes

# ---------------------------------------------------------------- remoção de marcação

# Citação narrativa (textcite do biblatex, citet e citealt do natbib,
# citeonline do abntex2cite) imprime o nome do autor, que é parte da frase e
# muitas vezes o sujeito dela: vira a palavra "Autor", com maiúscula, para a
# frase que começa com ela não ser colada à anterior. O comando inteiro, sem o
# asterisco, e não o começo dele: citetitle não é narrativo.
AUTOR = "Autor"
NARRATIVA = re.compile(r"textcites?|citeauthor(?:online)?|citet|citealt|citeonline"
                       r"|textapud|apudonline|tvolcites?", re.I)


def sem_citacoes(fonte):
    """A fonte com cada citação trocada por AUTOR, se narrativa, ou por um espaço.
    No arquivo inteiro, antes da divisão em linhas, para a citação que quebrou de
    linha (o link do Org, e o multicite e os comandos de dois grupos do LaTeX,
    como o \\textapud) sair inteira; as quebras de dentro dela ficam, e as linhas
    seguintes não mudam de número."""
    partes, pos = [], 0
    for ini, fim, comando in citacoes(fonte):
        partes += [fonte[pos:ini], AUTOR if NARRATIVA.fullmatch(comando) else " ", "\n" * fonte.count("\n", ini, fim)]
        pos = fim
    partes.append(fonte[pos:])
    return "".join(partes)


def limpar_linha_org(linha):
    s = re.sub(r"@@latex:(.*?)@@", lambda m: limpar_linha_tex(m.group(1)), linha)
    s = re.sub(r"@@\w+:.*?@@", " ", s)   # trecho só de outro formato de exportação
    s = s.replace("%", " ")   # no Org, 41,6% é texto, e não comentário do LaTeX
    s = re.sub(r"\b(?:ref|eqref|label):[\w:,-]+", " ", s)
    s = re.sub(r"\[\[[^\]]*\]\[([^\]]*)\]\]", r"\1", s)   # [[link][descrição]] -> descrição
    s = re.sub(r"\[\[[^\]]*\]\]", " ", s)
    s = re.sub(r"\[fn:[^\]]*\]", " ", s)
    s = re.sub(r"<<[^>]*>>", " ", s)
    s = re.sub(r"(?<!\w)[/*=~+_]([^\s/*=~+_][^/*=~+_]*?)[/*=~+_](?!\w)", r"\1", s)  # ênfases
    return limpar_linha_tex(s)


def limpar_linha_tex(linha):
    s = re.sub(r"(?<!\\)%.*$", "", linha)
    s = sem_todo(s)
    s = re.sub(r"\\(?:ref|eqref|label|autoref|cref)\{[^}]*\}", " ", s)
    s = re.sub(r"\\textelp\{\}", "[...]", s)
    s = re.sub(r"\\(?:emph|textit|textbf|texttt|underline|enquote)\{([^}]*)\}", r"\1", s)
    s = re.sub(r"\\[a-zA-Z]+\*?(\[[^\]]*\])?(\{[^}]*\})?", " ", s)
    s = s.replace("~", " ").replace("{", "").replace("}", "")
    return s


def grupo(s, i):
    """Conteúdo do grupo {...} que abre em s[i], com as chaves de dentro, e a posição
    depois dele. Grupo sem fim na string vai até o fim dela."""
    prof, j = 0, i
    while j < len(s):
        if s[j] == "\\":
            j += 2
            continue
        prof += {"{": 1, "}": -1}.get(s[j], 0)
        if not prof:
            return s[i + 1:j], j + 1
        j += 1
    return s[i + 1:], len(s)


def sem_todo(s):
    """Tira cada \\todo[...]{...}, mesmo com \\enquote{} ou outro grupo dentro."""
    partes, i = [], 0
    for m in re.finditer(r"\\todo(?:\[[^\]]*\])?\{", s):
        if m.start() < i:
            continue
        partes.append(s[i:m.start()] + " ")
        i = grupo(s, m.end() - 1)[1]
    return "".join(partes) + s[i:]


def separar_notas_tex(fonte):
    """Tira o conteúdo de cada \\footnote{...} do texto corrido, preservando as quebras
    de linha (para os números de linha não mudarem), e devolve as notas à parte.
    Sem isso a nota vira parte da frase em que está e infla as métricas."""
    corpo, notas, i = [], [], 0
    for m in re.finditer(r"\\footnote(?:\[[^\]]*\])?\{", fonte):
        if m.start() < i:
            continue   # nota dentro de nota
        j, prof = m.end(), 1
        while j < len(fonte) and prof:
            prof += {"{": 1, "}": -1}.get(fonte[j], 0) if fonte[j - 1] != "\\" else 0
            j += 1
        conteudo = fonte[m.end():j - 1]
        linha = fonte.count("\n", 0, m.end()) + 1
        notas.append((linha, conteudo.splitlines()))
        corpo.append(fonte[i:m.start()])
        corpo.append("\n" * fonte.count("\n", m.start(), j))
        i = j
    corpo.append(fonte[i:])
    return "".join(corpo), notas


# ---------------------------------------------------------------- siglas do glossaries

# Links do org-ref ([[gls:pr]], gls:pr) e comandos do glossaries (\gls{pr}) que
# imprimem uma sigla. O LaTeX imprime o campo first (firstplural nas formas pl)
# na primeira ocorrência e o text (plural) nas seguintes; Gls e Glspl põem a
# primeira letra em maiúscula, GLS e GLSpl a forma toda.
CMD_GLS = r"(gls|glspl|Gls|Glspl|GLS|GLSpl)"
GLS_ORG = re.compile(rf"\[\[{CMD_GLS}:([^\]\[]+)\]\]|(?<![\w\[\\]){CMD_GLS}:([\w-]+)")
GLS_TEX = re.compile(rf"\\{CMD_GLS}(?:\[[^\]]*\])?\{{([^}}]*)\}}(?:\[[^\]]*\])?")
CARREGA_GLS = re.compile(r"\\loadglsentries\s*(?:\[[^\]]*\])?\s*\{([^}]+)\}")
GLOSSARIO_OPCAO = []   # arquivos dados por --glossario
_glossarios = {}


def campos_chave_valor(s):
    """{chave=valor, ...} do \\newglossaryentry; o valor entre chaves perde as de fora."""
    partes, prof, ini = [], 0, 0
    for j, c in enumerate(s):
        if c in "{}" and (j == 0 or s[j - 1] != "\\"):
            prof += 1 if c == "{" else -1
        elif c == "," and not prof:
            partes.append(s[ini:j])
            ini = j + 1
    partes.append(s[ini:])
    campos = {}
    for p in partes:
        if "=" in p:
            k, v = (x.strip() for x in p.split("=", 1))
            if v.startswith("{") and grupo(v, 0)[1] == len(v):
                v = v[1:-1]
            campos[k] = v
    return campos


def ler_glossario(caminho):
    """Formas impressas de cada rótulo: {rotulo: {first, firstplural, text, plural}},
    sem a marcação LaTeX (\\emph{} etc.), com os padrões do glossaries para os campos
    que faltam. O \\newacronym segue o estilo padrão, "longa (curta)"."""
    fonte = "\n".join(re.sub(r"(?<!\\)%.*$", "", l) for l in Path(caminho).read_text(encoding="utf-8").splitlines())
    limpo = lambda v: re.sub(r"\s+", " ", limpar_linha_tex(sem_citacoes(v))).strip()
    entradas = {}
    for m in re.finditer(r"\\newglossaryentry\s*\{([^}]*)\}\s*\{", fonte):
        c = campos_chave_valor(grupo(fonte, m.end() - 1)[0])
        text = c.get("text", c.get("name", m.group(1)))
        plural = c.get("plural", text + "s")
        first = c.get("first", text)
        firstplural = c.get("firstplural", first + "s" if "first" in c else plural)
        entradas[m.group(1).strip()] = {"text": limpo(text), "plural": limpo(plural),
                                        "first": limpo(first), "firstplural": limpo(firstplural)}
    for m in re.finditer(r"\\newacronym\s*(?:\[[^\]]*\])?\s*\{([^}]*)\}\s*\{", fonte):
        curta, j = grupo(fonte, m.end() - 1)
        j += len(fonte[j:]) - len(fonte[j:].lstrip())
        longa = grupo(fonte, j)[0] if fonte[j:j + 1] == "{" else ""
        curta, longa = limpo(curta), limpo(longa)
        entradas[m.group(1).strip()] = {"text": curta, "plural": curta + "s",
                                        "first": f"{longa} ({curta})", "firstplural": f"{longa}s ({curta}s)"}
    return entradas


def carregados(mestre):
    """Arquivos de entradas que existem e que o mestre carrega com \\loadglsentries,
    relativos à pasta dele, na ordem das linhas, sem o que vem depois de um % sem
    barra invertida antes; nenhum, se o mestre não se abre em UTF-8."""
    try:
        texto = mestre.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return []
    if "\\loadglsentries" not in texto:
        return []
    alvos = []
    for l in texto.splitlines():
        for m in CARREGA_GLS.finditer(re.sub(r"(?<!\\)%.*$", "", l)):
            alvo = mestre.parent / m.group(1).strip()
            alvos.append(alvo if alvo.suffix else alvo.with_suffix(".tex"))
    return [alvo for alvo in alvos if alvo.is_file()]


def distancia(a, b):
    """Pastas que se sobem de a e se descem até chegar a b."""
    comum = len(Path(os.path.commonpath([a, b])).parts)
    return len(a.parts) + len(b.parts) - 2 * comum


def achar_glossarios(arquivo):
    """Arquivos de entradas: os de --glossario ou, sem eles, os que os mestres carregam
    com \\loadglsentries, relativos à pasta do mestre.

    A busca desce da raiz do projeto (a primeira pasta com .git, da do arquivo para
    cima, ou a do arquivo, se nenhuma tiver), sem as pastas que começam com ponto,
    node_modules, build e tmp, e lê cada .tex e .org que se abre em UTF-8, sem o que
    vem depois de um % sem barra invertida antes. Mestre é o arquivo que ali carrega um arquivo de entradas
    que existe. Valem só os mestres das pastas mais perto do arquivo, contando as
    pastas que se sobem e se descem de uma à outra, e os empatados juntos: a cópia dos
    fontes que uma ferramenta deixa numa pasta mais longe do arquivo que o original
    fica de fora. Pelo mesmo corte, o documento que divide os \\loadglsentries por
    mestres a distâncias diferentes do arquivo perde os dos mais longe, e os
    glossários dele vão por --glossario."""
    if GLOSSARIO_OPCAO:
        return GLOSSARIO_OPCAO
    pasta = Path(arquivo).resolve().parent
    raiz = next((p for p in [pasta, *pasta.parents] if (p / ".git").exists()), pasta)
    mestres = []   # (distância, glossários que os mestres da pasta carregam)
    for d, subs, nomes in os.walk(raiz):
        subs[:] = sorted(s for s in subs if not s.startswith(".") and s not in ("node_modules", "build", "tmp"))
        carrega = [g for nome in sorted(nomes) if nome.endswith((".tex", ".org"))
                   for g in carregados(Path(d) / nome)]
        if carrega:
            mestres.append((distancia(pasta, Path(d)), carrega))
    perto = min((dist for dist, _ in mestres), default=None)
    return list(dict.fromkeys(g for dist, carrega in mestres if dist == perto for g in carrega))


def _glossario_e_conflitos(arquivo):
    """Entradas dos glossários do arquivo, juntas na ordem da busca, e os rótulos que
    os glossários definem com formas diferentes, como (rótulo, glossários que o
    definem, na ordem da leitura): o último lido vence, e o glossaries recusa o rótulo
    repetido no preâmbulo, onde o \\loadglsentries o define."""
    caminhos = tuple(achar_glossarios(arquivo))
    if caminhos in _glossarios:
        return _glossarios[caminhos]
    entradas, definem, em_conflito = {}, {}, set()
    for c in caminhos:
        for rotulo, formas in ler_glossario(c).items():
            if entradas.get(rotulo, formas) != formas:
                em_conflito.add(rotulo)
            entradas[rotulo] = formas
            definem.setdefault(rotulo, []).append(c)
    _glossarios[caminhos] = entradas, [(r, definem[r]) for r in definem if r in em_conflito]
    return _glossarios[caminhos]


def glossario(arquivo):
    return _glossario_e_conflitos(arquivo)[0]


def expandir_siglas(fonte, org, entradas, apagar=False):
    """Troca cada link ou comando de sigla pelo que o PDF imprime, na ordem do arquivo:
    cada arquivo é uma seção primária, e a classe zera as siglas a cada \\chapter. Com
    apagar, troca por espaço (para achar a sigla escrita sem link). Comentários e blocos
    de código ficam como estão; títulos, legendas e notas \\todo também consomem a
    primeira ocorrência, como no LaTeX. Devolve a fonte e os (linha, rótulo) sem entrada."""
    usadas, sem_entrada, saida = set(), [], []
    fim_bloco = tipo_bloco = None

    def forma(n, cmd, rotulo):
        rotulo = rotulo.strip()
        e = entradas.get(rotulo)
        if e is None:
            sem_entrada.append((n, rotulo))
        if apagar:
            return " "
        if e is None:
            return rotulo
        pl = cmd.endswith("pl")
        s = e["plural" if pl else "text"] if rotulo in usadas else e["firstplural" if pl else "first"]
        usadas.add(rotulo)
        if cmd.startswith("GLS"):
            return s.upper()
        return s[:1].upper() + s[1:] if cmd[0] == "G" else s

    for n, l in enumerate(fonte.splitlines(), 1):
        if fim_bloco:
            if re.match(fim_bloco, l.strip(), re.I):
                fim_bloco = None
            elif tipo_bloco != "export":
                saida.append(l)
                continue
        if org:
            m = re.match(r"\s*#\+begin_(src|example|comment|export)\b", l, re.I)
            if m:
                tipo_bloco, fim_bloco = m.group(1).lower(), rf"#\+end_{m.group(1)}\b"
            if m or re.match(r"\s*#(\s|$)", l):
                saida.append(l)
                continue
            l = GLS_ORG.sub(lambda m: forma(n, m.group(1) or m.group(3), m.group(2) or m.group(4)), l)
            l = GLS_TEX.sub(lambda m: forma(n, m.group(1), m.group(2)), l)
        else:
            corpo = re.match(r"(?:\\.|[^%\\])*", l).group(0)
            l = GLS_TEX.sub(lambda m: forma(n, m.group(1), m.group(2)), corpo) + l[len(corpo):]
        saida.append(l)
    return "\n".join(saida), sem_entrada


def linhas_de_texto(caminho, siglas_apagadas=False):
    """Gera (numero_linha, texto_limpo) ou (numero_linha, None) para quebras de parágrafo."""
    ext = Path(caminho).suffix.lower()
    org = ext == ".org"
    tex = ext == ".tex"
    fonte = Path(caminho).read_text(encoding="utf-8")
    fonte = expandir_siglas(fonte, org, glossario(caminho), siglas_apagadas)[0]
    notas = []
    if tex:
        fonte, notas = separar_notas_tex(fonte)
    # a linha que só tinha citação não fica em branco para quem separa os parágrafos;
    # o corte não muda o número das linhas, que o expandir_siglas já juntou com "\n"
    brancas = {n for n, l in enumerate(fonte.splitlines(), 1) if not l.strip()}
    yield from _linhas(sem_citacoes(fonte), org, tex, brancas)
    for linha, conteudo in notas:   # cada nota de rodapé é um parágrafo à parte
        yield linha, None
        for k, l in enumerate(sem_citacoes("\n".join(conteudo)).split("\n")):
            t = re.sub(r"\s+", " ", limpar_linha_tex(l.strip())).strip()
            if t:
                yield linha + k, t
        yield linha, None


def _linhas(fonte, org, tex, brancas):
    em_bloco = False
    fim_bloco = None
    for n, bruta in enumerate(fonte.splitlines(), 1):
        l = bruta.strip()
        if em_bloco:
            if re.match(fim_bloco, l, re.I):
                em_bloco = False
            yield n, None
            continue
        if org:
            m = re.match(r"#\+begin_(\w+)", l, re.I)
            if m and m.group(1).lower() not in ("verse", "center"):   # quote é citação: fica fora
                em_bloco, fim_bloco = True, rf"#\+end_{m.group(1)}"
                yield n, None
                continue
            if re.match(r"#\+(begin|end)_", l, re.I) or l.startswith("#+") or l.startswith("# ") or l == "#":
                yield n, None
                continue
            if re.match(r"^\*+\s", l) or re.match(r"^:\w+:", l) or l.startswith("|"):
                yield n, None   # títulos, drawers e tabelas não são prosa
                continue
            if re.match(r"^\[fn:[^\]]+\]", l):
                yield n, None   # definição de nota de rodapé: tratada como parágrafo à parte
                l = re.sub(r"^\[fn:[^\]]+\]\s*", "", l)
                if l:
                    yield n, limpar_linha_org(l)
                continue
            texto = limpar_linha_org(l)
        elif tex:
            # código, matemática, flutuantes e citações longas (texto de outro autor) ficam fora
            m = re.match(r"\\begin\{(minted|lstlisting|listing|verbatim|equation\*?|align\*?|figure\*?|"
                         r"table\*?|tabular|tikzpicture|algorithm|citacao|quote|quotation)\}", l)
            if m:
                em_bloco, fim_bloco = True, re.escape(rf"\end{{{m.group(1)}}}")
                yield n, None
                continue
            if re.match(r"\\(chapter|section|subsection|subsubsection|paragraph)\*?\{", l) or l.startswith("%"):
                yield n, None
                continue
            texto = limpar_linha_tex(l)
        else:
            if l.startswith("```"):
                em_bloco, fim_bloco = True, r"```"
                yield n, None
                continue
            if l.startswith("#"):
                yield n, None
                continue
            texto = l
        texto = re.sub(r"^\s*(?:[-+]|\d+[.)])\s+", "", texto)   # marcadores de lista
        texto = re.sub(r"\s+", " ", texto).strip()
        if texto:
            yield n, texto
        elif n in brancas:
            yield n, None   # só a linha em branco separa parágrafos, não a que a limpeza esvazia


def paragrafos(caminho, siglas_apagadas=False):
    """Lista de parágrafos: cada um é lista de (linha, texto)."""
    atual, todos = [], []
    for n, t in linhas_de_texto(caminho, siglas_apagadas):
        if t is None:
            if atual:
                todos.append(atual)
            atual = []
        else:
            atual.append((n, t))
    if atual:
        todos.append(atual)
    return todos

# ---------------------------------------------------------------- divisão em frases

ABREV = ["p. ex.", "p.ex.", "et al.", "i.e.", "e.g.", "etc.", "fig.", "Fig.", "cap.", "sec.", "Sr.",
         "Dr.", "Dra.", "Prof.", "vol.", "v.", "n.", "p.", "pp.", "ed.", "cf.", "aprox.", "séc.",
         "tab.", "eq.", "op. cit.", "ibid.", "vs."]


def frases(par):
    """Divide um parágrafo em frases, devolvendo (linha_inicial, frase)."""
    texto, mapa = "", []
    for n, t in par:
        if texto:
            texto += " "
            mapa.append(n)
        for _ in t:
            mapa.append(n)
        texto += t
    protegido = texto
    for ab in ABREV:
        protegido = re.sub(r"(?<![\wÀ-ÿ])" + re.escape(ab), ab.replace(".", "\x00"), protegido)
    resultado, inicio = [], 0
    for m in re.finditer(r"[.!?…](?:[”\"’)\]]*)\s+(?=[A-ZÁÉÍÓÚÂÊÔÃÕÀÇ“\"(])", protegido):
        fim = m.end()
        resultado.append((mapa[inicio] if inicio < len(mapa) else par[-1][0], texto[inicio:fim].strip()))
        inicio = fim
    if texto[inicio:].strip():
        resultado.append((mapa[inicio] if inicio < len(mapa) else par[-1][0], texto[inicio:].strip()))
    return resultado


def palavras(s):
    return re.findall(r"[A-Za-zÀ-ÿ]+(?:-[A-Za-zÀ-ÿ]+)*", s)

# ---------------------------------------------------------------- padrões

PASSIVA = re.compile(
    r"\b(é|são|foi|foram|era|eram|será|serão|seria|seriam|seja|sejam|fosse|fossem|"
    r"sido|ser|sendo|está|estão|esteve|estavam)\s+(?:\w+mente\s+)?"
    r"(\w+(?:ado|ada|ados|adas|ido|ida|idos|idas|ito|ita|itos|itas|osto|osta|ostos|ostas))\b", re.I)

NAO_PARTICIPIO = {"cuidado", "cuidada", "lado", "estado", "resultado", "resultados", "mercado", "dado",
                  "dados", "conteúdo", "sentido", "partido", "vida", "saída", "medida", "medidas",
                  "comida", "nada", "cada", "década", "entrada", "estrada", "morada", "jornada",
                  "significado", "chamada", "camada", "camadas", "ida", "dúvida", "rápida", "rápido",
                  "válido", "válida", "sólido", "sólida", "tímido", "ávido", "limpido", "muito",
                  "bonito", "bonita", "infinito", "infinita", "explícito", "explícita", "implícito",
                  "implícita", "requisito", "requisitos", "gratuito", "gratuita", "intuito", "conflito",
                  "circuito", "exposto", "disposto", "composto", "proposto", "oposto", "posto",
                  "suposto", "imposto", "adequado", "adequada", "apropriado", "apropriada",
                  "complicado", "complicada", "ocupado", "ocupada", "errado", "errada", "certo"}
# Nota: particípios como "proposto", "composto", "adequado" podem ser adjetivos predicativos;
# por isso são ignorados e deixados para a leitura humana.

NOMINAL = re.compile(r"\b\w{4,}(?:ção|ções|mento|mentos|ência|ências|ância|âncias)\b", re.I)

PROLIXAS = {
    r"é importante (ressaltar|destacar|salientar|notar|mencionar)": "palavras mortas (Sainani)",
    r"(vale|cabe|convém) (ressaltar|destacar|salientar|notar|mencionar|lembrar)": "palavras mortas (Sainani)",
    r"o fato de (que)?": "palavras mortas (Sainani)",
    r"no sentido de": "palavras mortas (Sainani)",
    r"a nível de|em nível de": "palavras mortas (Sainani)",
    r"em termos de": "palavras mortas (Sainani)",
    r"de forma a|de modo a": "palavras mortas (Sainani)",
    r"com o (intuito|objetivo|propósito) de": "considere 'para' (Sainani)",
    r"através d[eoa]s?": "meio/instrumento: 'por meio de', 'com', 'por' (considerar)",
    r"sendo que": "conectivo genérico: explicitar a relação lógica",
    r"\bvai estar \w+ndo\b|\bestar \w+ndo\b": "gerundismo",
    r"\b(realiz|efetu)(a|am|ar|ou|aram|ado|ada|ados|adas|ando)\b": "verbo vazio: a ação pode estar num substantivo (Williams)",
    r"\bpossu(i|em|ir|ía)\b": "verbo genérico: considere 'tem' ou verbo mais preciso",
}

VALORATIVAS = r"\b(muito|muita|muitos|muitas|extremamente|bastante|claramente|obviamente|evidentemente|" \
              r"certamente|sem dúvida|surpreendentemente|incrivelmente|totalmente|completamente|" \
              r"simplesmente|trivialmente|perfeitamente|enorme|enormes|excelente|excelentes|" \
              r"fundamental|fundamentais|essencial|essenciais|imprescindível|crucial|cruciais)\b"

VAGAS = r"\b(diversos|diversas|vários|várias|questões|aspectos|coisa|coisas|etc\.?|entre outros|" \
        r"entre outras|recentemente|atualmente|hoje em dia|nos dias de hoje|recente|recentes|moderno|modernos|moderna|modernas)\b"

MESMO = re.compile(r"(?<!é )(?<!são )(?<!era )(?<!foi )(?<!seja )\b(o mesmo|a mesma|os mesmos|as mesmas)\b(?!\s+(tempo|modo|jeito|forma|sentido|"
                   r"conceito|valor|resultado|problema|código|programa|ano|nome|tipo|objetivo|evento|estado|"
                   r"que|\w+(?:ção|mento|dade)))", re.I)

ONDE = re.compile(r"\bonde\b", re.I)

# Marcas de texto gerado por IA que se contam sem ler (references/marcas-de-ia.md).
# "X, e não Y" fica de fora: com as duas metades informando, é contraste legítimo
# e comum no texto acadêmico.
NAO_MAS = re.compile(r"\bnão (?:apenas|só|somente|meramente|simplesmente)\b[^.;:?!]{0,120}?"
                     r"(?:\bmas\b|\be sim\b|\bsenão\b)"
                     r"|\bnão se trata de\b[^.;:?!]{0,120}?(?:\bmas\b|\be sim\b)"
                     r"|\bnão (?:é|são|está|estão)\b[^.;:?!]{1,80}?,\s*(?:mas|e sim)\b", re.I)
TRAVESSAO = re.compile(r"—|(?<!-)---(?!-)|\s--\s|\s–\s")
# "A, B e C" com itens de uma palavra; nomes próprios (React, Solid e Angular) ficam de fora.
TRINCA = re.compile(r"\b([a-zà-ÿ]{3,}), ([a-zà-ÿ]{3,}),? e ([a-zà-ÿ]{3,})\b")
NUMERAIS = set("dois duas três quatro cinco seis sete oito nove dez onze doze".split())

STOP = set("""a o e é de do da dos das em no na nos nas um uma uns umas que se para por com como ao aos à às
pelo pela pelos pelas ou mas mais menos seu sua seus suas ele ela eles elas isso esse essa esses essas este
esta estes estas não sim já também são foi ser ter há entre sobre sem sob quando onde qual quais cada
muito pode podem deve devem este tal tais outro outra outros outras mesmo mesma p ex""".split())

SIGLA = re.compile(r"(?<![\w-])(\(?)([A-Z][A-Z0-9]+)(?:s)?(\)?)(?![\w-])")
ROMANO = re.compile(r"^[IVX]+$")   # II, IV, XX; não DC nem CD, que são siglas


def siglas(arquivo):
    """Avisos de siglas de um arquivo, como (título, itens, rodapé). Com glossário, a
    definição é do pacote: link sem entrada, sigla escrita sem link quando há entrada
    e sigla sem entrada. Sem glossário, a definição se escreve entre parênteses no texto."""
    entradas = glossario(arquivo)
    if entradas:
        return siglas_do_glossario(arquivo, entradas)
    antes, sem = siglas_entre_parenteses(arquivo)
    return [("Siglas usadas antes da definição entre parênteses",
             [f"{a}: {s}, definida só na linha {n}" for a, s, n in antes], ""),
            ("Siglas sem definição entre parênteses no arquivo",
             [", ".join(f"{s} ({a}:{n})" for a, s, n in sem)] if sem else [],
             "Conferir se cada uma é conhecida do leitor ou foi definida em outro capítulo.")]


def siglas_do_glossario(arquivo, entradas):
    nome = Path(arquivo).name
    fonte = Path(arquivo).read_text(encoding="utf-8")
    sem_entrada = {}
    for n, rotulo in expandir_siglas(fonte, Path(arquivo).suffix.lower() == ".org", entradas, apagar=True)[1]:
        sem_entrada.setdefault(rotulo, []).append(n)
    curtas = {}
    for rotulo, e in entradas.items():
        curtas.setdefault(e["text"], rotulo)
        curtas.setdefault(e["plural"], rotulo)
    sem_link, fora = {}, {}
    for par in paragrafos(arquivo, siglas_apagadas=True):
        for n, t in par:
            for m in SIGLA.finditer(t):
                palavra = m.group(0).strip("()")
                if palavra in curtas:
                    sem_link.setdefault(palavra, []).append(n)
                elif not ROMANO.match(m.group(2)):
                    fora.setdefault(m.group(2), n)
    linhas = lambda ns: ", ".join(map(str, sorted(set(ns))))
    return [("Links de sigla sem entrada no glossário",
             [f"{nome}:{linhas(ns)}: {r}" for r, ns in sem_entrada.items()], ""),
            ("Siglas escritas sem link, mas com entrada no glossário",
             [f"{nome}:{linhas(ns)}: {s} (rótulo {curtas[s]})" for s, ns in sem_link.items()],
             "Fora de título, legenda e nota \\todo, a sigla com entrada se escreve com o link."),
            ("Siglas sem entrada no glossário",
             [", ".join(f"{s} ({nome}:{n})" for s, n in fora.items())] if fora else [],
             "Conferir se cada uma é conhecida do leitor, faz parte de um nome próprio ou pede entrada.")]


def siglas_entre_parenteses(arquivo):
    """Por arquivo (capítulo): siglas usadas antes da definição entre parênteses,
    e siglas sem definição nenhuma. Devolve (antes, sem_definicao)."""
    primeiro_uso, definicao = {}, {}
    for par in paragrafos(arquivo):
        for n, t in par:
            for m in SIGLA.finditer(t):
                sigla = m.group(2)
                if ROMANO.match(sigla):
                    continue
                if m.group(1) and m.group(3):
                    definicao.setdefault(sigla, n)
                elif sigla not in definicao:
                    primeiro_uso.setdefault(sigla, n)
    nome = Path(arquivo).name
    antes = [(f"{nome}:{primeiro_uso[s]}", s, definicao[s]) for s in sorted(definicao)
             if s in primeiro_uso and primeiro_uso[s] < definicao[s]]
    sem = [(nome, s, primeiro_uso[s]) for s in sorted(primeiro_uso, key=primeiro_uso.get)
           if s not in definicao]
    return antes, sem

# ---------------------------------------------------------------- análise

def analisar(arquivos, max_palavras, max_frases_par):
    total_palavras = total_frases = 0
    longas, pars_longos, passivas, prolixas, valorativas, vagas, mesmos, ondes, repeticoes = ([] for _ in range(9))
    nao_mas, travessoes, trincas = [], [], []
    nominal_total = 0
    nominal_frases = []
    comprimentos = []

    avisos_siglas = {}
    conflitos = {}   # do glossário, e não do arquivo: um aviso por rótulo e glossários
    for arq in arquivos:
        nome = Path(arq).name
        for titulo, itens, rodape in siglas(arq):
            avisos_siglas.setdefault((titulo, rodape), []).extend(itens)
        for rotulo, definem in _glossario_e_conflitos(arq)[1]:
            conflitos[rotulo, tuple(definem)] = None
        for par in paragrafos(arq):
            fs = frases(par)
            if len(fs) > max_frases_par:
                pars_longos.append((f"{nome}:{par[0][0]}", len(fs)))
            conteudo = [w.lower() for w in palavras(" ".join(t for _, t in par))]
            cont = Counter(w for w in conteudo if len(w) > 4 and w not in STOP)
            rep = [(w, c) for w, c in cont.most_common() if c >= 3]
            if rep:
                repeticoes.append((f"{nome}:{par[0][0]}", rep[:4]))
            n_trav = len(TRAVESSAO.findall(" ".join(t for _, t in par)))
            if n_trav >= 2:
                travessoes.append((f"{nome}:{par[0][0]}", n_trav))
            n_nao_mas, trincas_par = len(nao_mas), []
            for linha, f in fs:
                loc = f"{nome}:{linha}"
                pw = palavras(f)
                if not pw:
                    continue
                total_frases += 1
                total_palavras += len(pw)
                comprimentos.append(len(pw))
                if len(pw) > max_palavras:
                    longas.append((loc, len(pw), f))
                for m in PASSIVA.finditer(f):
                    if m.group(2).lower() not in NAO_PARTICIPIO:
                        passivas.append((loc, m.group(0)))
                nom = NOMINAL.findall(f)
                nominal_total += len(nom)
                if len(nom) >= 4:
                    nominal_frases.append((loc, len(nom), f))
                for pad, motivo in PROLIXAS.items():
                    for m in re.finditer(pad, f, re.I):
                        prolixas.append((loc, m.group(0), motivo))
                for m in re.finditer(VALORATIVAS, f, re.I):
                    valorativas.append((loc, m.group(0)))
                for m in re.finditer(VAGAS, f, re.I):
                    vagas.append((loc, m.group(0)))
                for m in MESMO.finditer(f):
                    mesmos.append((loc, trecho(f, m)))
                for m in ONDE.finditer(f):
                    ondes.append((loc, trecho(f, m)))
                for m in NAO_MAS.finditer(f):
                    nao_mas.append((loc, trecho(f, m)))
                for m in TRINCA.finditer(f):
                    if not any(w.lower() in STOP or w.lower() in NUMERAIS for w in m.groups()):
                        trincas_par.append((loc, m.group(0)))
            # A trinca é marca fraca: só conta com outra marca no mesmo parágrafo.
            if n_trav or len(nao_mas) > n_nao_mas:
                trincas.extend(trincas_par)

    out = []
    p = out.append
    p("# Métricas de escrita (heurísticas — confirme lendo o trecho)\n")
    p(f"Arquivos: {', '.join(Path(a).name for a in arquivos)}")
    if not total_frases:
        p("Nenhuma frase encontrada.")
        return "\n".join(out)
    media = total_palavras / total_frases
    comprimentos.sort()
    mediana = comprimentos[len(comprimentos) // 2]
    p(f"Frases: {total_frases} | palavras: {total_palavras} | média: {media:.1f} palavras/frase "
      f"| mediana: {mediana} | maior: {comprimentos[-1]}")
    p(f"Referência: textos acadêmicos claros costumam ter média entre 15 e 25 palavras por frase.")
    p(f"Nominalizações (-ção, -mento, -ência, -ância): {nominal_total} "
      f"({100 * nominal_total / total_palavras:.1f} por 100 palavras)\n")

    def secao(titulo, itens, fmt, limite=25):
        if not itens:
            return
        p(f"## {titulo} ({len(itens)})\n")
        for it in itens[:limite]:
            p(fmt(it))
        if len(itens) > limite:
            p(f"- ... mais {len(itens) - limite}")
        p("")

    secao(f"Frases com mais de {max_palavras} palavras", longas,
          lambda x: f"- {x[0]} ({x[1]} palavras): {resumir(x[2])}")
    secao(f"Parágrafos com mais de {max_frases_par} frases", pars_longos,
          lambda x: f"- {x[0]}: {x[1]} frases")
    secao("Frases com 4+ nominalizações (ação escondida em substantivos?)", nominal_frases,
          lambda x: f"- {x[0]} ({x[1]}): {resumir(x[2])}")
    secao("Voz passiva analítica (verificar se esconde o agente)", passivas,
          lambda x: f"- {x[0]}: “{x[1]}”")
    secao("Expressões prolixas ou genéricas", prolixas,
          lambda x: f"- {x[0]}: “{x[1]}” — {x[2]}")
    secao("Adjetivos/advérbios valorativos ou de intensidade (Zobel, Wazlawick)", valorativas,
          lambda x: f"- {x[0]}: “{x[1]}”")
    secao("Termos vagos ou que envelhecem (“recente”, “atualmente”)", vagas,
          lambda x: f"- {x[0]}: “{x[1]}”")
    secao("“O mesmo” como pronome (Manual de Redação)", mesmos,
          lambda x: f"- {x[0]}: {x[1]}")
    secao("“Onde” — verificar se indica lugar", ondes,
          lambda x: f"- {x[0]}: {x[1]}")
    # Os títulos lembram que a lista checa o texto do agente, e não o do autor.
    secao("Marca de IA forte, no texto do agente: “não X, mas Y” (a metade negativa nega algo que o "
          "leitor pensa?)", nao_mas,
          lambda x: f"- {x[0]}: {x[1]}")
    secao("Marca de IA forte, no texto do agente: dois ou mais travessões no parágrafo", travessoes,
          lambda x: f"- {x[0]}: {x[1]} travessões")
    secao("Marca de IA fraca, no texto do agente: trinca “A, B e C” num parágrafo com outra marca (a fonte sustenta os três?)",
          trincas, lambda x: f"- {x[0]}: “{x[1]}”")
    for (titulo, rodape), itens in avisos_siglas.items():
        if itens:
            p(f"## {titulo}\n")
            p("\n".join(f"- {x}" for x in itens))
            p(f"{rodape}\n" if rodape else "")
    if conflitos:
        p("## Rótulos com formas diferentes em mais de um glossário\n")
        for rotulo, definem in conflitos:
            p(f"- {rotulo}: {', '.join(map(os.path.relpath, definem))}; vale a de {os.path.relpath(definem[-1])}")
        p("Vale o último lido. Se um dos glossários é cópia ou de outro documento, passe os certos por "
          "--glossario.\n")
    secao("Palavras repetidas 3+ vezes no mesmo parágrafo", repeticoes,
          lambda x: f"- {x[0]}: " + ", ".join(f"{w} ×{c}" for w, c in x[1]), limite=15)
    return "\n".join(out)


# ---------------------------------------------------------------- orçamento (passada de corte)

# Parágrafo curto ao lado de um longo, pelas 4 a 8 frases de principios-escrita.md,
# seção 5, e pelas 15 a 25 palavras por frase da referência deste relatório: curto é
# menos de duas frases longas (2 × 25), longo é oito frases curtas (8 × 15).
PARAGRAFO_CURTO = 50
PARAGRAFO_LONGO = 120

LinhaOrcamento = namedtuple("LinhaOrcamento", "arquivo numero onde palavras chaves inicio")


def orcamento(arquivos, alvo):
    """Tabela por parágrafo para a passada de corte: palavras, fontes distintas e o
    total contra o orçamento. A primeira palavra de cada parágrafo ajuda a achá-lo.
    Marca o parágrafo curto ao lado de um longo e lista as fontes citadas em mais de
    um parágrafo, os sinais do rebalanceamento (processo-e-corte.md, seção 6)."""
    out = ["# Orçamento (passada de corte)\n",
           "| § | linha | palavras | fontes | início |", "|---|---|---|---|---|"]
    linhas = []
    total, todas, uso = 0, set(), {}
    for arq in arquivos:
        nome = Path(arq).name
        brutas = Path(arq).read_text(encoding="utf-8").splitlines()
        for par in paragrafos(arq):
            w = len(palavras(" ".join(t for _, t in par)))
            if not w:
                continue
            ks = {k for _, k in chaves("\n".join(brutas[par[0][0] - 1:par[-1][0]]))}
            todas |= ks
            for k in ks:
                uso.setdefault(k, []).append(len(linhas) + 1)
            total += w
            linhas.append(LinhaOrcamento(arq, len(linhas) + 1, f"{nome}:{par[0][0]}", w, ks,
                                         resumir(par[0][1], 50)))
    for i, l in enumerate(linhas):
        vizinhos = [linhas[j] for j in (i - 1, i + 1) if 0 <= j < len(linhas) and linhas[j].arquivo == l.arquivo]
        balanca = " ⚖" if l.palavras < PARAGRAFO_CURTO and any(v.palavras >= PARAGRAFO_LONGO for v in vizinhos) else ""
        marca = " ⚑" if len(l.chaves) >= 3 else ""
        out.append(f"| {l.numero} | {l.onde} | {l.palavras}{balanca} | {len(l.chaves)}{marca} | {l.inicio} |")
    out.append("")
    out.append(f"Total: {total} palavras em {len(linhas)} parágrafos; {len(todas)} fontes distintas.")
    if alvo:
        dif = total - alvo
        out.append(f"Orçamento: {alvo} palavras; " +
                   (f"faltam cortar {dif} ({100 * dif / total:.0f}%)." if dif > 0 else "dentro do orçamento."))
    out.append("⚑ = três fontes ou mais no parágrafo: conferir se cada uma sustenta um elo diferente.")
    out.append(f"⚖ = menos de {PARAGRAFO_CURTO} palavras ao lado de um parágrafo de {PARAGRAFO_LONGO} ou mais: "
               "fundir, ou dividir o vizinho pelo tópico frasal (rebalancear).")
    repetidas = sorted((k, ns) for k, ns in uso.items() if len(ns) > 1)
    if repetidas:
        out.append(f"Fontes em mais de um parágrafo ({len(repetidas)}): "
                   + ", ".join(f"{k} (" + ", ".join(f"§{p}" for p in ns) + ")" for k, ns in repetidas)
                   + ". Conferir se é a mesma ideia duas vezes ou outra página.")
    unicas = sorted(k for k, ns in uso.items() if len(ns) == 1)
    if unicas:
        out.append(f"Fontes de um parágrafo só, que saem do texto se ele sair ({len(unicas)}): " + ", ".join(unicas))
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------- regras por parte

# Cada regra diz a fonte. ✗ é norma ("deve"); ⚠ é recomendação da norma
# ("convém") ou heurística por palavra-chave, que só aponta onde ler.
NORMA_6028 = "NBR 6028:2021, pelo guia da UNESP"
PARTES = ("resumo", "problema", "objetivos", "metodologia", "justificativa")

PALAVRAS_CHAVE = re.compile(r"^palavras-chave\s*:\s*(.*)$", re.I)
PRIMEIRA_PESSOA = re.compile(r"\b(eu|nós|meu|minha|meus|minhas|nosso|nossa|nossos|nossas)\b", re.I)
PERGUNTA_FECHADA = re.compile(r"^[“\"(]*(é|são|existe|existem|há|será|seria|pode|podem|"
                              r"deve|devem|vale|faz)\b", re.I)
OBJ_VAGO = re.compile(r"\b(estudar|conhecer|entender|compreender|explorar|discutir|abordar|refletir)\b", re.I)
OBJ_VERBO = re.compile(r"\b(analisar|comparar|demonstrar|avaliar|verificar)\b", re.I)
OBJ_CRITERIO = re.compile(r"\b(critérios?|segundo|quanto a|quanto à|quanto aos|quanto às|"
                          r"em relação|por|pel[oa]s?|com base)\b", re.I)
# Item de lista que abre com verbo no infinitivo: objetivo específico em lista.
ITEM_INFINITIVO = re.compile(r"^\s*(?:[-+]|\d+[.)])\s+([a-zà-ÿ]+(?:ar|er|ir))\b")
METODO = {
    "natureza": r"\bpesquisa (básica|aplicada)\b",
    "abordagem": r"\b(qualitativ[ao]s?|quantitativ[ao]s?|mist[ao])\b",
    "objetivos": r"\b(exploratóri[ao]|descritiv[ao]|explicativ[ao])\b",
    "procedimentos": r"\b(estudo de caso|estudos de caso|experimento|levantamento|survey|"
                     r"pesquisa bibliográfica|pesquisa documental|pesquisa-ação|revisão sistemática|"
                     r"mapeamento sistemático|revisão (da|de) literatura)\b",
}
# A classificação só vale na frase que fala deste trabalho: "Num experimento
# controlado com 127 estudantes" descreve o de outro autor. "O trabalho de
# Kiss" também é de outro, e "e não um experimento" nega o termo.
DESTE_TRABALHO = re.compile(r"\b(?:(?:este|esta|o presente|a presente|o|a)\s+(?:trabalho|pesquisa|"
                            r"estudo|monografia)\b(?!\s+d[eoa]s?\b)|quanto (?:ao|à|aos|às)\s+\w+)", re.I)
NEGA_TERMO = re.compile(r"\bnão\s+(?:é\s+)?(?:um|uma)?\s*$", re.I)
METODO_INSTRUMENTO = r"\b(entrevistas?|questionários?|observação|roteiros?|protocolos?|métricas?|" \
                     r"medidas?|contagem|testes?|heurísticas?|checklists?|instrumentos?|formulários?)\b"
METODO_CRITERIO = r"\bcritérios?\b"
METODO_LIMITE = r"\b(limitaç(ão|ões)|ameaças? à validade|validade|viés|vieses)\b"
JUSTIFICATIVA = {
    "lacuna": (r"\b(lacunas?|não há|nenhum (trabalho|estudo)|poucos (trabalhos|estudos)|"
               r"pouco (explorad|estudad)\w*|ainda não|carece\w*|faltam?|não exist\w+)\b",
               "Swales, estabelecer o nicho"),
    "relevância": (r"\b(relevan\w+|importância|impacto|amplamente|adoção|adotad\w+|mercado|"
                   r"indústria|profissionais|desenvolvedor\w*|ensino|na prática|mais usad\w+)\b",
                   "Swales, estabelecer o território; Heilmeier, pergunta 4"),
    "originalidade": (r"\b(origina(l|is|lidade)|inédit\w+|contribui\w*|diferente de|"
                      r"ao contrário de|nenhum outro)\b",
                      "Heilmeier, pergunta 3"),
}


def _no_intervalo(n, linhas):
    return linhas is None or linhas[0] <= n <= linhas[1]


def _trecho_da_parte(arquivos, linhas):
    """(arquivo, parágrafo) dentro do intervalo de linhas, se houver."""
    for arq in arquivos:
        for par in paragrafos(arq):
            if _no_intervalo(par[0][0], linhas):
                yield Path(arq).name, par


def _achados(arquivos, linhas, padrao):
    """Primeira ocorrência de cada frase que casa com o padrão: (local, trecho)."""
    out = []
    for nome, par in _trecho_da_parte(arquivos, linhas):
        for n, f in frases(par):
            m = re.search(padrao, f, re.I)
            if m:
                out.append((f"{nome}:{n}", trecho(f, m)))
    return out


def regras_resumo(arquivos, linhas):
    out, corpo, chaves_pc = [], [], None
    for nome, par in _trecho_da_parte(arquivos, linhas):
        texto = " ".join(t for _, t in par)
        m = PALAVRAS_CHAVE.match(texto)
        if m:
            chaves_pc = (f"{nome}:{par[0][0]}", m.group(1).strip())
        elif chaves_pc is None:
            corpo.append((nome, par))
    brutas = [l for arq in arquivos
              for n, l in enumerate(Path(arq).read_text(encoding="utf-8").splitlines(), 1)
              if _no_intervalo(n, linhas)]
    w = sum(len(palavras(" ".join(t for _, t in par))) for _, par in corpo)
    if len(corpo) != 1:
        out.append(f"✗ {len(corpo)} parágrafos antes das palavras-chave: o resumo é um parágrafo "
                   f"único ({NORMA_6028}, p. 10 do PDF)")
    if any(re.match(r"^\s*(?:[-+*]|\d+[.)])\s+", l) for l in brutas if not PALAVRAS_CHAVE.match(l.strip())):
        out.append(f"✗ lista no resumo: frases concisas, sem enumeração de tópicos ({NORMA_6028}, p. 10 do PDF)")
    if 150 <= w <= 500:
        out.append(f"✓ {w} palavras, dentro de 150 a 500")
    else:
        out.append(f"⚠ {w} palavras: convém de 150 a 500 em trabalho acadêmico ({NORMA_6028}, p. 14 do PDF)")
    if chaves_pc is None:
        out.append(f"✗ sem a linha \"Palavras-chave:\" logo abaixo do resumo ({NORMA_6028}, p. 12 do PDF)")
    else:
        local, lista = chaves_pc
        termos = [t.strip() for t in lista.rstrip(".").split(";")]
        problemas = []
        if not lista.endswith("."):
            problemas.append("não termina em ponto")
        if "," in lista and ";" not in lista:
            problemas.append("separadas por vírgula, e não por ponto e vírgula")
        maiusculas = [t for t in termos if t[:1].isupper()]
        if problemas:
            out.append(f"✗ {local}: palavras-chave {', '.join(problemas)} ({NORMA_6028}, p. 12 do PDF)")
        else:
            out.append(f"✓ {local}: {len(termos)} palavras-chave no formato")
        if maiusculas:
            out.append(f"⚠ {local}: com inicial maiúscula, {', '.join(maiusculas)}; só nome próprio e "
                       f"nome científico ({NORMA_6028}, p. 12-13 do PDF)")
    pessoa = [(f"{nome}:{n}", trecho(f, m)) for nome, par in corpo for n, f in frases(par)
              for m in [PRIMEIRA_PESSOA.search(f)] if m]
    for local, t in pessoa:
        out.append(f"⚠ {local}: primeira pessoa, \"{t}\"; é conveniente a terceira pessoa "
                   f"({NORMA_6028}, p. 11 do PDF; a voz ativa deixou de ser obrigatória, p. 5)")
    return out


def regras_problema(arquivos, linhas):
    out = []
    perguntas = [(f"{nome}:{n}", f) for nome, par in _trecho_da_parte(arquivos, linhas)
                 for n, f in frases(par) if f.rstrip("”\"’) ").endswith("?")]
    if not perguntas:
        out.append("⚠ nenhuma frase com ponto de interrogação: a pergunta de pesquisa está enunciada? "
                   "(Swales; Booth, Colomb & Williams, em estrutura-academica.md)")
        return out
    out.append(f"✓ {len(perguntas)} pergunta(s); confira se dizem a mesma coisa em todo lugar "
               "(Swales, problemas comuns da introdução):")
    for local, f in perguntas:
        out.append(f"  - {local}: {resumir(f)}")
    for local, f in perguntas:
        if PERGUNTA_FECHADA.match(f):
            out.append(f"⚠ {local}: pergunta de sim ou não; o que a resposta ensinaria ao leitor? "
                       "(heurística do Agente Turbo, sem fonte normativa)")
    return out


def _itens_infinitivo(arquivos, linhas):
    """Itens de lista que abrem com infinitivo, com as linhas de continuação."""
    for arq in arquivos:
        nome, brutas = Path(arq).name, Path(arq).read_text(encoding="utf-8").splitlines()
        org = Path(arq).suffix.lower() == ".org"
        limpar = limpar_linha_org if org else limpar_linha_tex
        for i, l in enumerate(brutas):
            if not (_no_intervalo(i + 1, linhas) and ITEM_INFINITIVO.match(l)):
                continue
            partes, j = [l], i + 1
            while j < len(brutas) and brutas[j].strip() and not re.match(r"^\s*(?:[-+]|\d+[.)])\s", brutas[j]):
                partes.append(brutas[j])
                j += 1
            # as citações saem do item já juntado, para a linha que só tinha uma não
            # parecer o fim dele, e o link quebrado de linha sair inteiro
            partes = sem_citacoes("\n".join(partes)).split("\n")
            texto = re.sub(r"^\s*(?:[-+]|\d+[.)])\s+", "", " ".join(limpar(x.strip()) for x in partes))
            yield f"{nome}:{i + 1}", re.sub(r"\s+", " ", texto).strip()


def regras_objetivos(arquivos, linhas):
    out = []
    frases_obj = [(f"{nome}:{n}", f) for nome, par in _trecho_da_parte(arquivos, linhas)
                  for n, f in frases(par) if re.search(r"\bobjetivos?\b", f, re.I)]
    todas = [f for _, par in _trecho_da_parte(arquivos, linhas) for _, f in frases(par)]
    if not any(re.search(r"objetivo geral", f, re.I) for f in todas):
        out.append("⚠ \"objetivo geral\" não aparece (Wazlawick, em estrutura-academica.md)")
    if not any(re.search(r"objetivos específicos|especificamente", f, re.I) for f in todas):
        out.append("⚠ \"objetivos específicos\" não aparece (Wazlawick)")
    frases_obj += list(_itens_infinitivo(arquivos, linhas))
    for local, f in frases_obj:
        m = OBJ_VAGO.search(f)
        if m:
            out.append(f"⚠ {local}: \"{m.group(0)}\" não é verificável; ao fim, como se diz que foi "
                       "atingido? (Wazlawick)")
        m = OBJ_VERBO.search(f)
        if m and not OBJ_CRITERIO.search(f):
            out.append(f"⚠ {local}: \"{m.group(0)}\" sem dizer em relação a quê e com que critério "
                       "(Wazlawick)")
    if not out:
        out.append(f"✓ {len(frases_obj)} frase(s) com objetivo, sem aviso")
    return out


def _classificacao(arquivos, linhas, padrao):
    """(deste trabalho, de outro): ocorrências do termo, separadas pela frase."""
    deste, outro = [], []
    for nome, par in _trecho_da_parte(arquivos, linhas):
        for n, f in frases(par):
            m = re.search(padrao, f, re.I)
            if not m or NEGA_TERMO.search(f[:m.start()]):
                continue
            (deste if DESTE_TRABALHO.search(f) else outro).append((f"{nome}:{n}", trecho(f, m)))
    return deste, outro


def regras_metodologia(arquivos, linhas):
    out = []
    for nome_c, padrao in METODO.items():
        deste, outro = _classificacao(arquivos, linhas, padrao)
        if deste:
            out.append(f"✓ classificação, {nome_c}: {deste[0][0]}, \"{deste[0][1]}\"")
        elif outro:
            out.append(f"⚠ classificação, {nome_c}: o termo só aparece em frase que não fala deste "
                       f"trabalho ({outro[0][0]}, \"{outro[0][1]}\"); a classificação está dita? "
                       "(estrutura-academica.md, seção \"Metodologia\")")
        else:
            out.append(f"⚠ classificação, {nome_c}: nenhum termo; só vale com a descrição concreta do "
                       "que foi feito (estrutura-academica.md, seção \"Metodologia\")")
    for rotulo, padrao, fonte in (
            ("instrumentos e dados", METODO_INSTRUMENTO, "estrutura-academica.md: como os dados foram obtidos"),
            ("critérios de análise", METODO_CRITERIO, "estrutura-academica.md: critérios definidos antes dos resultados"),
            ("limitações", METODO_LIMITE, "Zobel, ameaças à validade")):
        achou = _achados(arquivos, linhas, padrao)
        if achou:
            out.append(f"✓ {rotulo}: {len(achou)} frase(s), a primeira em {achou[0][0]}")
        else:
            out.append(f"⚠ {rotulo}: nenhum termo ({fonte})")
    return out


def regras_justificativa(arquivos, linhas):
    out, presentes = [], 0
    for eixo, (padrao, fonte) in JUSTIFICATIVA.items():
        achou = _achados(arquivos, linhas, padrao)
        if achou:
            presentes += 1
            locais = ", ".join(l for l, _ in achou[:5]) + (" …" if len(achou) > 5 else "")
            out.append(f"✓ {eixo}: {len(achou)} frase(s), em {locais} ({fonte})")
        else:
            out.append(f"⚠ {eixo}: nenhum marcador ({fonte})")
    if presentes < 2:
        out.append(f"⚠ só {presentes} de 3 razões; o Agente Turbo pede ao menos duas (heurística, sem "
                   "fonte normativa)")
    return out


def regras_parte(arquivos, parte, linhas=None):
    """Regras de uma parte do trabalho sobre os arquivos, ou só sobre as linhas dadas."""
    regras = {"resumo": regras_resumo, "problema": regras_problema, "objetivos": regras_objetivos,
              "metodologia": regras_metodologia, "justificativa": regras_justificativa}[parte]
    onde = f", linhas {linhas[0]}-{linhas[1]}" if linhas else ""
    out = [f"# Regras da parte: {parte}{onde}\n"]
    out += [f"- {l}" if not l.startswith("  ") else l for l in regras(arquivos, linhas)]
    return "\n".join(out) + "\n"


LEGENDA_PARTE = ("✗ = regra da norma; ⚠ = recomendação ou heurística por palavra: leia o trecho antes "
                 "de comentar; ✓ = encontrado.")


def trecho(f, m, janela=45):
    ini, fim = max(0, m.start() - janela), min(len(f), m.end() + janela)
    return ("…" if ini else "") + f[ini:fim] + ("…" if fim < len(f) else "")


def resumir(f, n=140):
    return f if len(f) <= n else f[:n] + "…"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("arquivos", nargs="+")
    ap.add_argument("--max-palavras", type=int, default=35)
    ap.add_argument("--max-frases-paragrafo", type=int, default=8)
    ap.add_argument("--orcamento", type=int, nargs="?", const=0, default=None,
                    help="tabela por parágrafo; com N, compara o total com N palavras")
    ap.add_argument("--glossario", action="append", default=[], metavar="ARQUIVO.tex",
                    help="entradas do glossaries (\\newglossaryentry, \\newacronym); sem a opção, "
                         "as que o mestre do projeto (.tex ou .org com \\loadglsentries) "
                         "mais perto do arquivo carrega (os empatados juntos)")
    ap.add_argument("--parte", action="append", choices=PARTES, default=[],
                    help="regras da parte (repetível); troca o relatório geral pelas regras")
    ap.add_argument("--linhas", metavar="INI-FIM",
                    help="com --parte, só os parágrafos que começam nessas linhas (a lista do resumo "
                         "e os itens de objetivo, pelas próprias linhas)")
    a = ap.parse_args()
    for g in a.glossario:
        if not Path(g).is_file():
            sys.exit(f"Glossário não encontrado: {g}")
    GLOSSARIO_OPCAO.extend(a.glossario)
    for arq in a.arquivos:
        if not Path(arq).is_file():
            sys.exit(f"Arquivo não encontrado: {arq}")
    linhas = None
    if a.linhas:
        m = re.fullmatch(r"(\d+)-(\d+)", a.linhas)
        if not m:
            sys.exit(f"--linhas espera INI-FIM, como 40-75: {a.linhas}")
        linhas = (int(m.group(1)), int(m.group(2)))
    if a.orcamento is not None:
        print(orcamento(a.arquivos, a.orcamento))
    if a.parte:
        for parte in a.parte:
            print(regras_parte(a.arquivos, parte, linhas))
        print(LEGENDA_PARTE)
        return
    print(analisar(a.arquivos, a.max_palavras, a.max_frases_paragrafo))


if __name__ == "__main__":
    main()
