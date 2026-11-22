# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Chaves citadas num texto em LaTeX ou em Org-mode com org-ref.

Lê \\cite, \\textcite, \\parencite, \\autocite, \\citeonline, \\apud e afins no
LaTeX, com o multicite do biblatex (\\cites[][p. 93]{a}[][p. 229]{b}) e o apud
(\\apud{a}{b}, \\textapud); cite:, textcite:, Textcite: e afins no Org, com e
sem colchetes ([[cite:chave][p. 2]]), e as formas do org-ref 3, cite:&a;&b e
[[cites:&a p. 93;&b p. 229]], mesmo quebradas de linha. Usado pelo
auditar_bib.py (citações sem entrada no .bib) e pelo metricas_texto.py (fontes
por parágrafo no --orcamento), para os dois lerem as mesmas chaves; o
metricas_texto.py também tira as citações do texto que mede, pelo citacoes().
"""
import re

# Com maiúscula, as formas do biblatex que o org-ref 3 também tem: antes do
# "cite" (Textcite:, Parencite:) ou nele mesmo, no começo do tipo (Cite:,
# Citeauthor:), como no LaTeX. O asterisco é das formas do natbib (citeauthor*:,
# citet*:).
TIPO_ORG = r"(?:Cite|[a-zA-Z]*cite)[a-z]*\*?"
# Na forma sem colchetes, que não tem a marca do link, só os tipos do org-ref,
# do natbib e do biblatex, e os dos estilos ABNT (biblatex-abnt e
# abntex2cite), que o teste dos tipos em tests/test_auditar_bib.py lista: um
# prefixo e um sufixo conhecidos em volta do "cite", para a palavra terminada
# em "cite" e colada aos dois-pontos ("Explicite:o", "Recite:") não virar
# citação.
TIPO_SOLTO = (r"(?:Cite|(?:no|[Tt]ext|[Pp]aren|[Ff]oot(?:full)?|[Ss]mart|super|[Aa]uto|full|plain|cf"
              r"|[Pp]?[Nn]ote|[Ff]note|(?:[AaFfPpSsTt]|[Ff]t)?[Vv]ol)?cite)"
              r"(?:t|p|alt|alp|num|texts?|(?:full)?author(?:online)?|year(?:par|orsh)?|lastname|title"
              r"|date|url|[tp]alias|online(?:ifnotcited)?|ifnotcited|s)?\*?")
# O caminho de um link do Org quebrado de linha: sem colchete, que abriria
# outro link ou fecharia este, e sem linha em branco, que fecha o parágrafo.
# Cada caractere casa com um ramo só, e o link sem fechar custa uma passada.
# Como no Org, só ]] ou ][descrição]] fecham o link: o ] solto de um
# parêntese não faz de um [[cite: sem fechar um link que engole o parágrafo.
CAMINHO_ORG = r"(?:[^][\n]|\n(?![ \t]*\n))*"
FIM_ORG = r"\](?=[][])"
# Entre os argumentos do multicite, como o biblatex os lê: espaço e uma quebra
# de linha, com o comentário que a precede (\cites{a}%), mas não a linha em
# branco, que fecha o parágrafo. O comentário só vem com a quebra, para o que
# está comentado não virar argumento, e tem até 200 caracteres: sem limite,
# cada \cites{a}% de uma linha longa olharia até o fim dela, e a leitura de
# muitos numa linha só seria quadrática.
ESPACO_TEX = r"[ \t]*(?:%[^\n]{0,200}\n[ \t]*|\n[ \t]*)?"
# As notas globais do multicite, (pré)(pós), e um grupo [pré][pós]{chaves}.
NOTAS_GLOBAIS = r"(?:" + ESPACO_TEX + r"\([^)\n]*\)){0,2}"
GRUPO_TEX = ESPACO_TEX + r"(?:\[[^]\n]*\]" + ESPACO_TEX + r"){0,2}\{[^}\n]+\}"
# Uma alternativa por forma; cada uma tem um grupo só, o das chaves. Juntas
# num regex, e não em padrões aplicados um a um, para o [[cites:...]] não ser
# lido duas vezes, por esta e pela quinta. A primeira é a do org-ref 3 com
# a página de cada chave, [[cites:&a p. 93;&b p. 229]]: tem & e espaço dentro
# (as lookaheads os procuram antes do colchete seguinte, onde o caminho para,
# e assim cada link sem fechar só olha até o próximo), e chave é só o que vem
# depois de um &. A segunda é o multicite do biblatex, com a página de cada
# chave, \cites(pré)(pós)[pré][pós]{a}[pré][pós]{b}: o comando termina em s
# (\cites, \textcites, \footcitetexts), ou é o \apud, que cita a obra lida
# por meio da que a cita (\apud[p. 3]{a}{b} no abntex2cite, multicite no
# biblatex-abnt). A terceira é a dos comandos de dois grupos, que param no
# segundo: o \textapud e o \apudonline, narrativos, e o \volcite, que traz o
# volume antes da chave (\volcite[pré]{volume}[páginas]{chave}). As duas vêm
# antes da quarta, o \cite de um grupo só, que leria o primeiro {...} e
# pararia. A quinta é o resto dos links, com as chaves separadas como em
# PARTES, abaixo. A primeira e a quinta terminam no ] que fecha o link, e a
# descrição se lê como texto; o fill-paragraph do Emacs pode quebrá-las de
# linha. Os grupos da segunda e da terceira podem estar separados por espaço
# ou ir para a linha seguinte (ESPACO_TEX). As outras não passam de uma
# linha. No LaTeX, o C logo depois da barra pode ser maiúsculo (\Cite,
# \Cites), para a citação no começo da frase; no meio do nome, o "Cite" é de
# macro de configuração (\AtNextCite, \DeclareCiteCommand), e não citação.
CITACAO = re.compile(
    r"\[\[" + TIPO_ORG + r":((?=[^][&]*&)(?=[^][\s]*\s)" + CAMINHO_ORG + r")" + FIM_ORG +
    r"|\\(?:(?:Cite|[a-zA-Z]*cite)[a-zA-Z]*s|apud)\*?" + NOTAS_GLOBAIS + r"((?:" + GRUPO_TEX + r")+)"
    r"|\\(?:textapud|apudonline|[a-zA-Z]*[vV]olcite)\*?" + NOTAS_GLOBAIS + r"((?:" + GRUPO_TEX + r"){2})"
    r"|\\(?:(?:Cite|[a-zA-Z]*cite)[a-zA-Z]*|citeonline)\*?(?:\[[^]\n]*\])*\{([^}\n]+)\}"
    r"|\[\[" + TIPO_ORG + r":(" + CAMINHO_ORG + r")" + FIM_ORG +
    r"|(?<![\w\[])" + TIPO_SOLTO + r":(&?[\w:.-]+(?:(?:,|;(?=&))&?[\w:.-]+)*)")
# Na forma do org-ref 3, chave é o & no começo do trecho entre pontos e
# vírgulas ou depois do pré-texto (&a, ver &a); o & colado a uma palavra
# (P&D) é texto.
CHAVE_ORG_REF_3 = re.compile(r"(?:^|(?<=[\s;]))&([\w:.-]+)")
# Nas outras formas, as chaves se separam por vírgula, como no LaTeX e no
# org-ref, ou por ponto e vírgula antes de um &, como no org-ref 3
# (cite:&a;&b). Fora disso, o ponto e vírgula fica na chave (b;c, \cite{h;i}),
# que sai como ausente do .bib, como sairia no PDF.
PARTES = re.compile(r"(?:[^,;]|;(?!\s*&))+")
# No multicite e nos comandos de dois grupos, cada {...} é um grupo de chaves;
# o [...] e o comentário que o ESPACO_TEX deixou passar (% até o fim da linha)
# se pulam inteiros, para o {} de dentro deles ([ver \emph{x}], % {velho}) não
# virar chave.
ARGUMENTO = re.compile(r"%[^\n]*|\[[^]\n]*\]|\{([^}\n]+)\}")
# Depois do ] com que o CITACAO termina o link do Org, o resto dele: o
# segundo ], ou a descrição ([p. 2]) e o ] que fecha o link.
FECHO_LINK = re.compile(r"\]|\[" + CAMINHO_ORG + r"\]\]")
# O nome do comando no começo da citação, sem os colchetes do link nem a barra.
COMANDO = re.compile(r"\[*\\?([a-zA-Z]*)")


def _chaves_da_citacao(m):
    g = m.lastindex
    if g == 1:
        for k in CHAVE_ORG_REF_3.finditer(m.group(1)):
            yield m.start(1) + k.start(1), k.group(1)
        return
    if g in (2, 3):
        grupos = [(m.start(g) + a.start(1), a.group(1)) for a in ARGUMENTO.finditer(m.group(g)) if a.group(1)]
        if "volcite" in COMANDO.match(m.group()).group(1).lower():
            grupos = grupos[1::2]   # {volume}{chave}: o volume não é chave
    else:
        grupos = [(m.start(g), m.group(g))]
    # cada chave com a posição dela, que pode estar noutra linha; a chave
    # que quebrou de linha sai numa só ([[cite:a\nb]] é "a b"), para não
    # partir a linha do relatório
    for inicio, grupo in grupos:
        for k in PARTES.finditer(grupo):
            chave = k.group().lstrip()
            yield inicio + k.end() - len(chave), " ".join(chave.split()).lstrip("&")


def chaves(texto):
    """(posição, chave) de cada chave citada no texto, na ordem. O espaço das
    pontas (\\cite{a,& b}) e a pontuação que fecha a frase (cite:a. e
    parencite:c:) ficam fora da chave."""
    for m in CITACAO.finditer(texto):
        for pos, chave in _chaves_da_citacao(m):
            chave = chave.strip().rstrip(".:;")
            if chave:
                yield pos, chave


def citacoes(texto):
    """(início, fim, comando) de cada citação no texto, na ordem: o trecho
    inteiro, com a descrição do link do Org ([[cite:a][p. 2]]), e o nome do
    comando, sem a barra (textcite, cites, Parencite)."""
    for m in CITACAO.finditer(texto):
        fim = m.end()
        if m.group().startswith("[["):
            f = FECHO_LINK.match(texto, fim)
            fim = f.end() if f else fim
        else:
            # a pontuação colada à forma sem colchetes (cite:a. ou
            # textcite:a:) fecha a frase, e não é da citação, como não é da chave
            fim -= len(m.group()) - len(m.group().rstrip(".:;"))
        yield m.start(), fim, COMANDO.match(m.group()).group(1)
