# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""O número que o PDF do TCC imprime na margem de cada parágrafo de um .org.

O pacote texto/latex/paragrafos.sty numera na margem direita os parágrafos
de cada capítulo: §1, §2... antes da primeira seção, §2.1, §2.2... dentro
da seção 2, com as subseções na conta da seção. O autor cita o parágrafo
por esse número, e o metricas_texto.py (--orcamento) e o
bin/conferir-fontes.py dão o mesmo, por marcas() e rotulo_do_trecho().

A regra do pacote, lida no .org como o ox-latex o exporta (os parágrafos
se separam por linha em branco, por título e por comentário, # x ou o
bloco comment, que a exportação troca por uma linha em branco, e que, na
coluna do marcador de uma lista ou antes, a fecham; a linha de
gaveta (:INFO:, :END:), a gaveta :PROPERTIES: do título
(gaveta_do_titulo()), a linha de planejamento logo depois dele
(DEADLINE:, SCHEDULED:, CLOSED:) e a palavra-chave #+NOME: não separam
nem imprimem parágrafo, salvo as que a regra abaixo nomeia: a nota
inline num #+LATEX:, o #+LATEX:, lido como uma linha do export latex, o
#+INCLUDE de um src ou example, que o LaTeX põe numa lista, e o #+NAME e
o #+CAPTION da tabela, que a fazem flutuante; o # seguido de outra
coisa, como #hashtag ou #+ texto, e a linha :NOME: valor fora da gaveta
de propriedades são texto; a linha de prosa se lê no LaTeX que ela passa
ao PDF (_latex_com_colunas()): a que não imprime nada, como
\\vspace{1em} sozinho, se lê como a palavra-chave, e o comando que acaba
o parágrafo (QUEBRA_LATEX) separa como o comentário e, no meio da linha,
abre o parágrafo do texto depois dele, como a nota inline abaixo):

- o título de nível 1 (*) é a seção: avança o número dela e recomeça a
  conta, salvo com o :UNNUMBERED: que não é nil na gaveta :PROPERTIES:
  dele ou com o num:nil do #+OPTIONS (opcoes()), que o fazem um
  \\section*, que não mexe nos contadores; os de nível 2 em diante não
  mudam a conta, e o \\section num #+LATEX: ou no export latex, sim; da
  seção Footnotes de qualquer nível (secao_das_notas()) e dos subtítulos
  dela, só a definição de nota sai, no rodapé, e a prosa fora dela não
  sai; a subárvore que subarvore_fora() diz não sai; da :ARCHIVE:, só o
  título sai;
- conta o parágrafo de texto, que tem recuo, também o das linhas que vão
  ao LaTeX como estão (o export latex e o tex, o latex-environment da
  prosa, o \\begin{...} no começo da linha até o \\end{...}, e o #+LATEX:),
  lidas da esquerda para a direita, com a pilha dos ambientes abertos: como no
  TeX, o trecho abre o parágrafo se, depois dos comandos do começo que não
  o abrem no modo vertical (_onde_abre(): os de NAO_ABRE_*, como
  \\vspace{1em}, e os que ela trata à parte) e das chaves de grupo, sobra
  algo: a letra, outro comando (\\textbf{...}, \\ref{x}) ou a caixa
  (\\begin{tikzpicture}); dentro de um ambiente, o que conta é o que
  caixa() e contexto() em marcas() dizem, também para a prosa e o item
  do .org; o \\end do ambiente em lista (AMBIENTE_EM_LISTA) age como o
  fim do bloco em lista do Org, abaixo, e o \\begin seguinte desfaz esse
  efeito; o comando que acaba o parágrafo separa, também no fim ou no
  começo de uma linha com texto, e o texto depois dele que começa por
  \\noindent fica sem §; só a linha em branco separa, e não a só de
  comentário (% x); o bloco ou o latex-environment recuado sob um item
  fica no item, como a linha de texto, e o menos recuado fecha a lista;
- o bloco especial (#+begin_note, ou outro fora de figure, quote,
  citacao, verse, center, src, example, export e comment) vira um
  ambiente de mesmo nome; o note, que a classe não define, o LaTeX acusa
  como erro e imprime o corpo como o texto de fora, e as linhas dele
  contam como as do .org em volta; o termos, a lista da classe, se lê
  como o \\begin dela (BLOCO_CONHECIDO);
- conta, numa lista de definição (a que começa por - termo :: texto, que
  dá o tipo à lista inteira), cada item e cada parágrafo dele, salvo o
  que começa por \\noindent;
- não conta, porque fazem parte do parágrafo que os introduz: o item das
  outras listas e os parágrafos dele, e a citação longa (#+begin_quote,
  #+begin_citacao) e os outros blocos que o LaTeX põe numa lista (verse,
  center e, sem legenda, o src no minted, o example no verbatim e a
  tabela sem legenda nem nome no center), a linha de largura fixa (: x)
  no verbatim e o link de imagem que ocupa a linha ([[file:x.png]]) no
  center;
- não conta o texto que segue a lista ou um desses blocos sem linha em
  branco no meio, que continua o parágrafo de antes, salvo depois da
  citação longa fora de lista ou no item de uma lista de definição: a
  classe troca o quote pela citacao, cujo fim acaba o parágrafo, e o texto
  colado depois dela é parágrafo novo;
- não conta a nota \\todo inline (\\notamudou[inline]{...},
  \\notalegenda) do LaTeX que a linha passa ao PDF (NOTA_LATEX), fora do
  código, que fica numa caixa sem recuo, e o texto que vem depois dela
  no mesmo parágrafo do .org, na mesma linha ou na seguinte, é parágrafo
  novo, também no item da lista de definição; no item da outra lista,
  fica no item, sem §; a nota desligada (\\notaproxima, [disable]) não
  imprime nada, e a da margem não abre nem acaba o parágrafo; as opções
  da nota se leem separadas por vírgula, e [noinline] não é inline;
- não conta o parágrafo que começa por \\noindent (abre_sem_recuo()),
  também num #+LATEX: de linha própria, nem o que a régua
  (-----) abre, sem recuo, com o texto colado depois dela; nem a definição
  de nota de rodapé ([fn:N] na coluna 0), que vai até a próxima, até um
  título ou até duas linhas em branco, como no Org; o rodapé inline
  ([fn:: x]) e a chamada [fn:N] no começo de uma linha recuada ficam no
  parágrafo em que estão;
- a figura (#+begin_figure), o bloco de exportação que o ox-latex não
  passa ao LaTeX (EXPORTA_AO_LATEX), o
  src com legenda (#+CAPTION) e a tabela com legenda ou nome (#+NAME), que
  viram flutuante (o example com legenda continua no verbatim, como sem
  ela, e o src com nome, no minted), e o link de imagem sozinho no
  parágrafo com legenda, que vira figura, não imprimem parágrafo e não
  separam: o texto depois deles continua o parágrafo de antes, se não
  houver linha em branco antes nem depois;
- a gaveta :LOGBOOK: não sai (org-export-with-drawers); as outras
  imprimem o corpo no parágrafo em que estão.

Ganha uma Marca cada linha que marcas() lê como texto; o título, a
palavra-chave e a régua ficam sem ela.
A Marca leva o número do parágrafo numerado em que a linha começa, sem o
§ (o último aberto, "" antes do primeiro e no rodapé), se ela abre esse
parágrafo, o tipo do trecho ("parágrafo", "lista", "citação",
"continuação", "nota", "rodapé" ou "sem recuo") e, em meio, a coluna e o
número de cada parágrafo que abre no meio dela, "" no trecho sem recuo
(notas_no_meio() e linha_latex() em marcas()).
rotulo() diz como se chama a linha: "§17" no parágrafo que o PDF numera,
"§16, lista" (ou "§16, citação", "§16, continuação") no trecho que o PDF
põe dentro do §16, e "§16, nota" (a caixa da nota inline) ou "§16, sem
recuo" no que fica depois dele, sem número;
rotulo_do_trecho(), um trecho de várias linhas, com o intervalo
("§1.21–1.25") quando ele junta parágrafos numerados; rotulo_na(), o
ponto de uma linha, e paragrafo_na(), o número do parágrafo do PDF nesse
ponto; continua(), se duas linhas seguidas ficam no mesmo trecho: o mesmo
número e o mesmo tipo, sem abrir parágrafo.
"""
import re
from collections import namedtuple

# rotulo: o número do parágrafo, sem o § ("2.3", "" antes do primeiro);
# meio: ((coluna, número), ...) dos § que abrem no meio da linha, contada
# de 0, com o número "" no trecho sem recuo (notas_no_meio() e
# linha_latex() em marcas()).
Marca = namedtuple("Marca", "rotulo novo tipo meio", defaults=((),))

TITULO = re.compile(r"(\*+)\s+(.*)")
OPCOES = re.compile(r"\s*#\+options:(.*)", re.I)
# O * só marca item recuado; na coluna 0, é título.
ITEM = re.compile(r"(\s*)(?:[-+]|\d+[.)]|(?<=\s)\*)(?:\s+|$)")
DEFINICAO = re.compile(r"\s*(?:[-+]|(?<=\s)\*)\s+.*?\s::(?:\s|$)")
BLOCO = re.compile(r"\s*#\+begin_(\w+)(?:\s+(\w+))?", re.I)
INCLUSAO = re.compile(r"\s*#\+include:.*\s(src|example)\b", re.I)
LEGENDA = re.compile(r"\s*#\+caption:", re.I)
NOME = re.compile(r"\s*#\+name:", re.I)
COMENTARIO = re.compile(r"#(?:\s|$)")
# A palavra-chave (#+NOME: valor) e a linha do bloco especial (#+end_note);
# o #+ sem o nome e os dois-pontos (#+ texto) é texto.
PALAVRA_CHAVE = re.compile(r"#\+(?:\S+?:|(?:begin|end)_\S)", re.I)
# Estas, na linha sem os espaços das pontas.
LARGURA_FIXA = re.compile(r":(?:\s|$)")
REGUA = re.compile(r"-{5,}")
LOGBOOK = re.compile(r":LOGBOOK:\s*$", re.I)
# A gaveta, em fullmatch: a linha que a abre ou fecha (:INFO:, :END:). A
# :PROPERTIES: do título (gaveta_do_titulo()) não sai; a linha :NOME: valor
# fora dela é texto.
GAVETA = re.compile(r":[\w-]+:")
PROPRIEDADES = re.compile(r":PROPERTIES:", re.I)
# Uma linha da gaveta de propriedades, sem os espaços das pontas: o nome
# entre dois-pontos e, quando há, depois de um espaço, o valor
# (:CUSTOM_ID: sec:x, :UNNUMBERED:).
PROPRIEDADE = re.compile(r":\S+:(?:\s.*)?")
# A linha de planejamento, logo depois do título: não sai
# (org-export-with-planning), também em minúsculas.
PLANEJAMENTO = re.compile(r"(?:DEADLINE|SCHEDULED|CLOSED):", re.I)
# A definição de nota de rodapé, na linha inteira: só na coluna 0, como no
# Org. O [fn:: x] inline e a chamada [fn:1] no começo de uma linha recuada
# (onde o preenchimento pode pô-la) ficam no parágrafo em que estão.
RODAPE = re.compile(r"\[fn:[-\w]+\]")
# O comando que acaba o parágrafo: o texto seguinte, sem linha em branco no
# meio, abre outro. Na linha de prosa, lido no LaTeX que ela passa ao PDF
# (_latex_com_colunas()); num #+LATEX: de linha própria, por QUEBRA_CHAVE;
# a linha de dentro do export latex se lê por TOKEN_LATEX.
QUEBRA_LATEX = re.compile(
    r"\\(par|clearpage|cleardoublepage|newpage|FloatBarrier)(?![a-zA-Z])")
QUEBRA_CHAVE = re.compile(r"#\+latex:\s*" + QUEBRA_LATEX.pattern + r"\s*$",
                          re.I)
# O que a linha de prosa passa ao LaTeX de outro jeito: o código e o
# verbatim (~x~, =x=), que o PDF imprime como texto, e o @@formato:...@@.
LITERAL = re.compile(r"(?<![^\s\-('\"{])([~=])(?=\S)(.*?)(?<=\S)\1"
                     r"(?=[\s\-.,;:!?')\"}\[]|$)|@@([\w-]+):((?s:.*?))@@")
# Os comandos que, no modo vertical, entre um parágrafo e outro, não abrem
# parágrafo: o LaTeX segue no modo vertical depois deles. _onde_abre() lê
# outros à parte; o comando que ela não conhece, como o \textbf, abre um.
NAO_ABRE_SEM_ARGUMENTO = {
    "centering", "raggedright", "raggedleft", "smallskip", "medskip",
    "bigskip", "par", "clearpage", "cleardoublepage", "newpage", "pagebreak",
    "nopagebreak", "FloatBarrier", "hline", "phantomsection",
    "nointerlineskip", "relax", "normalfont", "tiny", "scriptsize",
    "footnotesize", "small", "normalsize", "large", "Large", "LARGE", "huge",
    "Huge", "bfseries", "mdseries", "itshape", "slshape", "scshape",
    "upshape", "rmfamily", "sffamily", "ttfamily", "singlespacing",
    "onehalfspacing", "doublespacing", "selectfont", "vfill"}
NAO_ABRE_COM_ARGUMENTO = {
    "vspace", "addvspace", "label", "caption", "setlength", "addtolength",
    "setcounter", "addtocounter", "newcommand", "renewcommand",
    "providecommand", "addcontentsline", "index", "selectlanguage", "todo",
    "end", "enlargethispage", "linespread", "thispagestyle"}
# O \vskip leva a medida sem chaves (\vskip 1em plus 2pt, \vskip\baselineskip),
# e o \def, o nome e os parâmetros antes do grupo (\def\x#1{...}).
MEDIDA = (r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)\s*"
          r"(?:pt|em|ex|cm|mm|in|bp|pc|dd|cc|sp|fil+)")
COLA = re.compile(
    rf"\s*(?:{MEDIDA}|\\[a-zA-Z]+)?(?:\s*(?:plus|minus)\s*{MEDIDA})*")
# O \needspace fica fora: a classe não carrega o pacote dele, e o LaTeX,
# sem o comando, imprime o argumento, que abre parágrafo.
# O \begin destes ambientes, que o LaTeX põe numa lista, também não abre
# parágrafo, e o \end deles age como o fim do bloco em lista do Org: o
# texto colado depois continua o parágrafo de antes (o \@endpe); o
# quote e a citacao, que a classe troca pela citacao, o acabam, como o
# FECHA_O_PARAGRAFO. O termos é a lista da classe.
AMBIENTE_EM_LISTA = re.compile(
    r"(?:center|flushleft|flushright|itemize|enumerate|description|quote|"
    r"quotation|verse|citacao|verbatim|Verbatim|minted|lstlisting|list|"
    r"trivlist|termos)\*?")
AMBIENTE_QUE_FECHA = re.compile(r"quote|citacao")
# Com o flutuante, o ambiente cujo \begin não abre parágrafo; o de outro,
# fora o transparente abaixo, abre (_onde_abre()).
AMBIENTE_SEM_PARAGRAFO = re.compile(
    AMBIENTE_EM_LISTA.pattern + r"|(?:figure|table)\*?")
# O ambiente de fonte e de espaçamento: o \begin dele não abre parágrafo, e
# contexto() diz quando o de dentro conta.
AMBIENTE_TRANSPARENTE = re.compile(
    r"tiny|scriptsize|footnotesize|small|normalsize|large|Large|LARGE|huge|"
    r"Huge|normalfont|bfseries|mdseries|itshape|slshape|scshape|upshape|"
    r"rmfamily|sffamily|ttfamily|singlespace|onehalfspace|doublespace")
# A nota \todo no LaTeX, com as opções: a inline é uma caixa entre dois \par.
NOTA_LATEX = r"\\(nota\w*|todo)\s*(?:\[([^]]*)\])?(?=\{)"
# Na linha do LaTeX, o que muda o lugar do texto: o \begin e o \end, o \item,
# o comando que acaba o parágrafo, o título (o \section também muda a conta)
# e a nota.
TOKEN_LATEX = re.compile(
    r"\\(begin|end)\{([^}]*)\}|\\(item)(?![a-zA-Z])"
    r"|" + QUEBRA_LATEX.pattern
    + r"|\\(chapter|(?:sub)*section)(?![a-zA-Z])(\*?)|" + NOTA_LATEX)
# O comando cujo argumento o LaTeX compõe numa caixa, fora do parágrafo em
# que ele está, como no \ifinner do pacote: o \par ali não o acaba.
CAIXA_LATEX = re.compile(
    r"\\(?:footnote|footnotetext|marginpar|parbox|mbox|fbox)(?![a-zA-Z])")
# O latex-environment do Org: o \begin{nome} no começo da linha, fora de
# bloco, até a linha do \end{nome}; o Org o passa ao LaTeX como está.
LATEX_CRU = re.compile(r"[ \t]*\\begin\{([A-Za-z0-9*]+)\}")
# Os blocos do Org que só têm texto, sem outros elementos dentro: a linha
# #+begin_ ou \begin{...} que eles mostram não abre nada.
BLOCO_SEM_ELEMENTOS = {"example", "src", "export", "comment", "verse"}
# Os formatos do bloco de exportação que o ox-latex passa ao LaTeX
# (org-latex-export-block); o de outro formato não sai.
EXPORTA_AO_LATEX = {"latex", "tex"}
COMANDO = re.compile(r"\\([a-zA-Z]+)\*?")
# O link sem descrição para um arquivo que o ox-latex inclui como imagem.
IMAGEM = re.compile(r"\[\[(?:file:)?[^][]+\.(?:pdf|jpe?g|png|eps|ps|svg|"
                    r"tikz|pgf)\]\]", re.I)
# Os blocos que o LaTeX põe numa lista (o quote e o verse, o center, o
# Verbatim do minted, o verbatim do example, o center da tabela, e o
# #+begin_citacao, ambiente da classe): o texto
# depois deles, sem linha em branco, continua o parágrafo, salvo o que
# segue o quote fora de lista ou no item de uma lista de definição
# (FECHA_O_PARAGRAFO), que abre outro. Com legenda, o src e a tabela viram
# flutuante (o example continua no verbatim); a figura e o export de outro
# formato não deixam nada no lugar, o comment separa como uma linha em
# branco, e o export latex imprime as linhas dele (linha_latex()).
BLOCO_EM_LISTA = {"quote", "citacao", "verse", "center", "src", "example"}
# Os blocos que esta regra conhece. O outro (#+begin_note, #+begin_aviso), o
# ox-latex o exporta como \begin{note}...\end{note}, um ambiente de mesmo
# nome; os que a classe não define, como o note, o LaTeX acusa como erro,
# segue e imprime o corpo como o texto de fora, e as linhas do bloco se
# leem como as do .org em volta, com o #+begin_ e o #+end_ como
# palavras-chave; o de nome em AMBIENTE_EM_LISTA (o termos, da classe)
# se lê como o \begin e o \end dele.
BLOCO_CONHECIDO = BLOCO_EM_LISTA | {"figure", "export", "comment"}
# A classe troca o quote pela citacao (unemat-comp.cls), e o \par do
# \endspacing desliga o \@endpe: o texto colado depois dela ganha §.
FECHA_O_PARAGRAFO = {"quote", "citacao"}
FLUTUANTE_COM_LEGENDA = {"src"}
# A nota no @@latex:...@@ pode vir depois de outro LaTeX do mesmo trecho
# (@@latex:}\notamudou[inline]{x}@@, que fecha o grupo aberto antes).
NOTA = re.compile(r"(@@latex:(?:(?!@@).)*?|#\+latex:\s*)\\(nota\w*|todo)\s*"
                  r"(?:\[([^]]*)\])?\{", re.I)
NOINDENT = re.compile(r"\\noindent(?![a-zA-Z])")
# No Org, duas linhas em branco seguidas fecham a lista e a nota de rodapé.
BRANCAS_QUE_FECHAM = 2


def _fim_do_grupo(s, i):
    """A posição depois do grupo {...} que abre em s[i]."""
    prof = 0
    j = i
    while j < len(s):
        if s[j] == "\\":
            j += 2
            continue
        prof += {"{": 1, "}": -1}.get(s[j], 0)
        if not prof:
            return j + 1
        j += 1
    return len(s)


def _tipo_da_nota(nome, opcoes):
    """(inline, desligada) da nota \\nome[opcoes]{...}, com as opções
    separadas por vírgula."""
    opcoes = {o.strip() for o in (opcoes or "").split(",")}
    return ("inline" in opcoes or nome == "notalegenda",
            "disable" in opcoes or nome == "notaproxima")


def _sem_codigo(s):
    """A linha de prosa s com x no lugar do código e do verbatim (~x~,
    =x=, de LITERAL), que o PDF imprime como texto, do mesmo tamanho."""
    return LITERAL.sub(lambda m: "x" * len(m.group()) if m.group(1)
                       else m.group(), s)


def _notas(s):
    """(início, fim, inline, desligada) de cada nota \\todo da linha s: no
    @@latex:...@@, em qualquer ponto fora do código (_sem_codigo()), com o
    fim depois do @@ que o fecha, ou num #+LATEX: que ocupa a linha (s sem
    os espaços das pontas)."""
    s = _sem_codigo(s)
    for m in NOTA.finditer(s):
        palavra_chave = m.group(1).startswith("#")
        if palavra_chave and m.start():
            continue
        fim = _fim_do_grupo(s, m.end() - 1)
        fecho = "" if palavra_chave else "@@"
        if not s.startswith(fecho, fim) or (palavra_chave and s[fim:]):
            continue
        yield (m.start(), fim + len(fecho), *_tipo_da_nota(m.group(2),
                                                           m.group(3)))


def _nota(s):
    """(inline, desligada) se a linha s, sem os espaços das pontas, é só uma
    nota \\todo; senão None."""
    for inicio, fim, inline, desligada in _notas(s):
        if inicio == 0 and fim == len(s):
            return inline, desligada
    return None


def _com_a_nota_aberta(linhas, n):
    """(texto, última) da linha n, contada de 1, unida por "\\n" às
    seguintes quando uma nota @@latex: abre nela e só fecha (no @@) numa
    linha seguinte do mesmo parágrafo; senão, a própria linha e n."""
    s = linhas[n - 1]
    for m in NOTA.finditer(s):
        if (m.group(1).startswith("#")
                or _fim_do_grupo(s, m.end() - 1) < len(s)):
            continue
        junta, k = s, n
        while k < len(linhas) and linhas[k].strip():
            junta, k = junta + "\n" + linhas[k], k + 1
            fim = _fim_do_grupo(junta, m.end() - 1)
            if fim < len(junta):
                return (junta, k) if junta.startswith("@@", fim) else (s, n)
        break
    return s, n


def _depois_dos_argumentos(t, j):
    """A posição depois dos argumentos ([...] e {...}) que começam em t[j],
    e o primeiro {...}, sem as chaves, ou None."""
    primeiro = None
    while True:
        k = j
        while k < len(t) and t[k].isspace():
            k += 1
        if t.startswith("[", k) and "]" in t[k:]:
            j = t.index("]", k) + 1
        elif t.startswith("{", k):
            fim = _fim_do_grupo(t, k)
            if primeiro is None:
                primeiro = t[k + 1:fim - 1]
            j = fim
        else:
            return j, primeiro


def imprime(t):
    """Se a linha t do LaTeX, sem os espaços das pontas e sem o comentário,
    abre um parágrafo no modo vertical (_onde_abre())."""
    return _onde_abre(t) is not None


def abre_sem_recuo(t):
    """Se o parágrafo que a linha t do LaTeX abre começa por \\noindent,
    também depois dos comandos que não o abrem (\\small\\noindent)."""
    i = _onde_abre(t)
    return i is not None and bool(NOINDENT.match(t, i))


def _onde_abre(t):
    """A posição em que a linha t do LaTeX, sem os espaços das pontas e sem
    o comentário, abre um parágrafo no modo vertical, ou None: a do que
    sobra depois dos comandos do começo que não o abrem (NAO_ABRE_*, o
    \\vskip com a medida, o \\def, o \\begin de AMBIENTE_SEM_PARAGRAFO ou
    de um transparente, a nota \\nota...) e das chaves de grupo. O comando
    que ela não conhece conta como o que abre, ainda que só mude um
    estado."""
    i = 0
    while i < len(t):
        if t[i].isspace() or t[i] in "{}":
            i += 1
            continue
        m = COMANDO.match(t, i)
        if not m:
            return i
        nome = m.group(1)
        if nome in NAO_ABRE_SEM_ARGUMENTO:
            # Só o argumento opcional, como em \pagebreak[4].
            i = m.end()
            if t.startswith("[", i) and "]" in t[i:]:
                i = t.index("]", i) + 1
            continue
        if nome == "vskip":
            i = COLA.match(t, m.end()).end()
            continue
        if nome == "def":
            grupo = t.find("{", m.end())
            i = _fim_do_grupo(t, grupo) if grupo >= 0 else len(t)
            continue
        if not (nome in NAO_ABRE_COM_ARGUMENTO or nome == "begin"
                or re.fullmatch(r"nota\w*", nome)):
            return m.start()
        i, ambiente = _depois_dos_argumentos(t, m.end())
        if nome == "begin" and not (
                AMBIENTE_SEM_PARAGRAFO.fullmatch(ambiente or "")
                or AMBIENTE_TRANSPARENTE.fullmatch(ambiente or "")):
            return m.start()
    return None


def sem_comentario_tex(l):
    """A linha do LaTeX sem o comentário: do % depois de um número par de
    barras invertidas (nenhuma, \\\\) até o fim."""
    return re.sub(r"^((?:[^\\%]|\\.)*)%.*", r"\1", l)


def _sem_caixas(t):
    """A linha t do LaTeX com espaços no lugar do que está nos argumentos
    de cada CAIXA_LATEX, do mesmo tamanho: nada ali abre ou acaba o
    parágrafo de fora."""
    saida = list(t)
    for m in CAIXA_LATEX.finditer(t):
        fim = _depois_dos_argumentos(t, m.end())[0]
        saida[m.end():fim] = [c if c in "[]{}" else " "
                              for c in t[m.end():fim]]
    return "".join(saida)


def _latex_com_colunas(s):
    """(t, colunas): o LaTeX t que a linha de prosa s passa ao PDF, com o
    conteúdo de cada @@latex:...@@ no lugar dele, sem o @@ de outro formato,
    com x no lugar de cada caractere do código e do verbatim (LITERAL), com
    os marcadores, e _sem_caixas(); e a coluna de s de cada caractere de
    t."""
    t, colunas, pos = [], [], 0
    for m in LITERAL.finditer(s):
        t.append(s[pos:m.start()])
        colunas += range(pos, m.start())
        if m.group(1):
            t.append("x" * (m.end() - m.start()))
            colunas += range(m.start(), m.end())
        elif m.group(3).lower() == "latex":
            t.append(m.group(4))
            colunas += range(m.start(4), m.end(4))
        pos = m.end()
    t.append(s[pos:])
    colunas += range(pos, len(s))
    return _sem_caixas("".join(t)), colunas


def latex_da_prosa(s):
    """O LaTeX que a linha de prosa s passa ao PDF (_latex_com_colunas()),
    para imprime()."""
    return _latex_com_colunas(s)[0]


def _fechos(linha):
    """(t, colunas, fechos): o LaTeX da linha de prosa e as colunas
    (_latex_com_colunas()), e os trechos (início, fim) de t que fecham o
    parágrafo, na ordem: cada nota inline ligada (NOTA_LATEX) e cada comando
    que acaba o parágrafo (QUEBRA_LATEX) fora de uma nota."""
    t, colunas = _latex_com_colunas(linha)
    notas = []
    for m in re.finditer(NOTA_LATEX, t):
        if not notas or m.start() >= notas[-1][1]:
            inline, desligada = _tipo_da_nota(m.group(1), m.group(2))
            notas.append((m.start(), _fim_do_grupo(t, m.end()),
                          inline and not desligada))
    quebras = [q.span() for q in QUEBRA_LATEX.finditer(t)
               if not any(i <= q.start() < f for i, f, _ in notas)]
    return t, colunas, sorted([(i, f) for i, f, fecha in notas if fecha]
                              + quebras)


def ambientes_crus(linhas):
    """{início: fim} de cada latex-environment do Org (LATEX_CRU), contadas
    de 1, fora dos blocos que só têm texto."""
    saida, bloco, n = {}, None, 0
    while n < len(linhas):
        l = linhas[n]
        if bloco:
            if re.match(rf"\s*#\+end_{bloco}\b", l, re.I):
                bloco = None
        elif ((m := BLOCO.match(l))
              and m.group(1).lower() in BLOCO_SEM_ELEMENTOS):
            bloco = re.escape(m.group(1))
        elif m := LATEX_CRU.match(l):
            fim = re.compile(
                rf"[ \t]*\\end\{{{re.escape(m.group(1))}\}}[ \t]*$")
            k = next((k for k in range(n, len(linhas))
                      if fim.match(linhas[k])), None)
            if k is not None:
                saida[n + 1] = k + 1
                n = k + 1
                continue
        n += 1
    return saida


def latex_da_chave(s):
    """O LaTeX do #+LATEX: da linha s, sem os espaços das pontas e sem o
    comentário, ou None se ela não é um #+LATEX:."""
    m = re.match(r"#\+latex:(.*)", s, re.I)
    return sem_comentario_tex(m.group(1)).strip() if m else None


def _fora_do_texto_cru(linhas):
    """(n, linha), contada de 0, de cada linha fora do corpo dos blocos que
    só têm texto (BLOCO_SEM_ELEMENTOS) e dos latex-environment, em que o
    Org não lê palavra-chave nem título."""
    crus = ambientes_crus(linhas)
    bloco, n = None, 0
    while n < len(linhas):
        l = linhas[n]
        if bloco:
            if re.match(rf"\s*#\+end_{bloco}\b", l, re.I):
                bloco = None
        elif n + 1 in crus:
            n = crus[n + 1]
            continue
        else:
            if ((m := BLOCO.match(l))
                    and m.group(1).lower() in BLOCO_SEM_ELEMENTOS):
                bloco = re.escape(m.group(1))
            yield n, l
        n += 1


def estados(linhas):
    """As palavras de estado do título no arquivo: as do #+TODO (e do
    #+SEQ_TODO, #+TYP_TODO) fora de _fora_do_texto_cru(), sem o | e a
    tecla entre parênteses, ou, sem elas, as do Emacs -Q, TODO e DONE."""
    achadas = [re.sub(r"\(.*\)$", "", p)
               for _, l in _fora_do_texto_cru(linhas)
               if (m := re.match(r"\s*#\+(?:seq_|typ_)?todo:(.*)", l, re.I))
               for p in m.group(1).split() if p != "|"]
    return tuple(achadas) or ("TODO", "DONE")


def comentada(titulo, palavras=("TODO", "DONE")):
    """Se o título (o texto depois dos *) abre uma subárvore COMMENT, também
    depois da palavra de estado e da prioridade (* TODO [#A] COMMENT x)."""
    estado = "|".join(re.escape(p) for p in palavras)
    return bool(re.match(
        rf"(?:(?:{estado})\s+)?(?:\[#\w\]\s+)?COMMENT(?: |$)", titulo))


def subarvore_fora(titulo, palavras=("TODO", "DONE"), opcoes=None):
    """Se o título (o texto depois dos *) abre uma subárvore que não sai no
    PDF: a COMMENT (comentada()), a :noexport: e, pelo tasks:nil e pelo
    arch:nil das opcoes(), a da tarefa e a :ARCHIVE:."""
    opcoes = opcoes or {}
    estado = "|".join(re.escape(p) for p in palavras)
    return bool(comentada(titulo, palavras)
                or re.search(r"\s:(?:[^\s:]+:)*noexport:(?:[^\s:]+:)*\s*$",
                             titulo)
                or opcoes.get("tasks") == "nil"
                and re.match(rf"(?:{estado})(?:\s|$)", titulo)
                or opcoes.get("arch") == "nil" and arquivada(titulo))


def arquivada(titulo):
    """Se o título tem a etiqueta :ARCHIVE:: o Org exporta só o título
    (org-export-with-archived-trees), e o corpo e os subtítulos não saem."""
    return bool(re.search(r"\s:(?:[^\s:]+:)*ARCHIVE:(?:[^\s:]+:)*\s*$",
                          titulo))


def secao_das_notas(titulo, palavras=("TODO", "DONE")):
    """Se o título (o texto depois dos *) é o da seção Footnotes, que o Org
    reconhece sem a palavra de estado, a prioridade e as etiquetas
    (* TODO Footnotes :x:)."""
    estado = "|".join(re.escape(p) for p in palavras)
    titulo = re.sub(rf"^(?:(?:{estado})\s+)?(?:\[#\w\]\s+)?", "", titulo)
    return re.sub(r"\s:(?:[^\s:]+:)+\s*$", "", titulo).strip() == "Footnotes"


def gaveta_do_titulo(linhas, n):
    """As linhas, contadas de 1, da gaveta :PROPERTIES: do título da linha
    n, do :PROPERTIES: ao :END:: a que vem logo depois dele ou da linha de
    planejamento logo depois dele, como no Org; vazio sem ela, e também
    quando uma linha antes do :END: não é uma propriedade (:NOME:, com ou
    sem valor),
    como o título seguinte ou uma linha de texto, que o Org não aceita na
    gaveta de propriedades.
    Noutro lugar, também depois de uma linha em branco, a :PROPERTIES: é
    uma gaveta comum, que imprime o corpo."""
    k = n   # a linha depois do título, contada de 0
    if k < len(linhas) and PLANEJAMENTO.match(linhas[k].strip()):
        k += 1
    if k < len(linhas) and PROPRIEDADES.fullmatch(linhas[k].strip()):
        for fim in range(k + 1, len(linhas)):
            if re.fullmatch(r":END:", linhas[fim].strip(), re.I):
                return range(k + 1, fim + 2)
            if not PROPRIEDADE.fullmatch(linhas[fim].strip()):
                break
    return range(0)


def opcoes(linhas):
    """{nome: valor} das opções dos #+OPTIONS (num:nil dá {"num": "nil"}),
    com o último valor de cada uma, fora de bloco ou num bloco com
    elementos (quote, center, #+begin_note); o que _fora_do_texto_cru()
    deixa de fora o Org exporta como texto, e o da subárvore COMMENT a
    exportação apaga antes de ler as opções."""
    palavras = estados(linhas)
    saida, comentario = {}, 0
    for _, l in _fora_do_texto_cru(linhas):
        if (t := TITULO.match(l)) and (not comentario
                                       or len(t.group(1)) <= comentario):
            comentario = len(t.group(1)) if comentada(t.group(2), palavras) \
                else 0
        elif not comentario and (m := OPCOES.match(l)):
            saida.update(re.findall(r"(?<!\S)([^\s:]+):(\S+)", m.group(1)))
    return saida


def _numero(secao, conta):
    return f"{secao}.{conta}" if secao else f"{conta}"


def marcas(texto):
    """{linha: Marca} das linhas de texto que a regra acima marca (sem os
    títulos, as tabelas e os blocos que não deixam nada no lugar), contadas
    de 1."""
    linhas = texto.splitlines()
    saida = {}
    secao, conta, rotulo = 0, 0, ""
    # Com o num:nil (ou num:0) do #+OPTIONS (opcoes()), todo título de
    # nível 1 é um \section*, como com o :UNNUMBERED:.
    escolhas = opcoes(linhas)
    sem_numero = escolhas.get("num") in ("nil", "0")
    palavras = estados(linhas)   # as palavras de estado do título
    bloco = None            # o tipo do bloco aberto
    em_lista_latex = False  # o bloco aberto fica numa lista do LaTeX
    exportacao = False      # o bloco aberto é um export latex
    pilha = []              # os ambientes abertos no LaTeX (export latex,
                            # latex-environment, #+LATEX:), de fora para dentro
    crus = ambientes_crus(linhas)   # {início: fim} dos latex-environment
    cru_ate = 0             # a última linha do latex-environment aberto
    legenda = False       # um #+CAPTION espera o bloco ou a tabela
    nome = False            # um #+NAME espera a tabela, que flutua
    tabela_flutuante = False  # nas linhas de uma tabela com legenda ou nome
    tabela_ate = 0          # a última linha de tabela
    em_rodape = 0           # o nível da seção Footnotes, também nos
                            # subtítulos dela
    em_definicao = False    # numa definição [fn:N] fora da seção Footnotes
    logbook = False         # na gaveta :LOGBOOK:, que não sai
    lista = []              # (recuo do marcador, é de definição), de fora
                            # para dentro
    branca = True           # houve linha em branco desde o último texto
    brancas = 0
    depois_de_lista = False  # o último elemento foi uma lista ou um bloco
                             # em lista
    atual = None            # a Marca do parágrafo aberto, para as linhas
                            # que o continuam
    # A nota @@latex: que quebra de linha: as linhas que a continuam, até
    # nota_ate, levam a marca do ponto em que começam (continuacao()).
    nota_de, nota_ate, caixas, meio_junto = 0, 0, [], []

    def contar():
        """Abre um parágrafo numerado e dá o número dele."""
        nonlocal conta, rotulo
        conta += 1
        rotulo = _numero(secao, conta)
        return rotulo

    def abrir(n, conta_este, tipo):
        nonlocal atual
        if conta_este:
            contar()
        saida[n] = Marca(rotulo, conta_este, tipo)
        atual = Marca(rotulo, False, tipo)   # a das linhas que continuam

    def continuacao(n):
        """A Marca da linha n, que continua a nota aberta na linha nota_de:
        a do ponto da linha unida em que ela começa."""
        base = saida.get(nota_de)
        if base is None:
            return None
        inicio = sum(len(linhas[k - 1]) + 1 for k in range(nota_de, n))
        fim = inicio + len(linhas[n - 1])
        antes = [r for c, r in meio_junto if c <= inicio]
        if any(i <= inicio < f for i, f in caixas):
            tipo = "nota"
        elif antes:
            tipo = "parágrafo" if antes[-1] else "sem recuo"
        else:
            tipo = base.tipo
        return Marca(next((r for r in reversed(antes) if r), base.rotulo),
                     False, tipo,
                     tuple((c - inicio, r) for c, r in meio_junto
                           if inicio <= c <= fim))

    def fim_de_lista_latex():
        nonlocal depois_de_lista, branca
        depois_de_lista, branca = True, False

    def separa():
        """A linha em branco que a exportação põe no lugar do comentário
        e o comando que acaba o parágrafo: a linha seguinte abre outro."""
        nonlocal branca, depois_de_lista
        branca, depois_de_lista = True, False

    def paragrafo(n, primeira, s):
        """A linha de texto fora de lista: continua o parágrafo aberto ou
        abre outro."""
        nonlocal depois_de_lista
        if not primeira and atual is not None and not depois_de_lista:
            saida[n] = atual   # o parágrafo continua
        elif depois_de_lista and not primeira:
            abrir(n, False, "continuação")
        elif abre_sem_recuo(latex_da_prosa(s)):
            abrir(n, False, "sem recuo")
        else:
            abrir(n, True, "parágrafo")
        depois_de_lista = False

    def na_lista(n, primeira, s):
        """A linha de texto dentro de um item: parágrafo novo dentro dele,
        depois de linha em branco, ou a continuação do que está aberto."""
        if primeira and abre_sem_recuo(latex_da_prosa(s)):
            abrir(n, False, "sem recuo")
        elif primeira:
            abrir(n, lista[-1][1], "parágrafo" if lista[-1][1] else "lista")
        else:
            saida[n] = atual

    def caixa():
        """O ambiente aberto que não é lista nem transparente, como a figure
        e a minipage, em que nada conta, como no \\ifinner do pacote: nem a
        linha do LaTeX, nem a prosa e o item do .org; None sem ele."""
        return next((a for a in pilha if not AMBIENTE_EM_LISTA.fullmatch(a)
                     and not AMBIENTE_TRANSPARENTE.fullmatch(a)), None)

    def contexto():
        """O ambiente do LaTeX que decide a linha, ou None fora de todos: a
        caixa(); senão, o mais de dentro, que o pacote olha numa lista (no
        small dentro do description, nada conta), e None nos transparentes
        fora de outro ambiente e de uma lista do Org."""
        if caixa():
            return caixa()
        if not pilha or not lista and all(AMBIENTE_TRANSPARENTE.fullmatch(a)
                                          for a in pilha):
            return None
        return pilha[-1]

    def linha_latex(n, linha):
        """Uma linha que vai ao LaTeX como está (a do export latex, a do
        latex-environment da prosa, a do #+LATEX:, com a palavra-chave
        trocada por espaços), lida da esquerda para a direita (TOKEN_LATEX),
        sem o que está nas caixas (_sem_caixas()), com a pilha dos
        ambientes: onde contexto() é None ou o description, o texto e o
        \\item se marcam por abre(), e o comando que acaba o parágrafo e a
        nota inline separam; noutro ambiente, nada conta; o título separa,
        e o \\end de um ambiente em lista age como o fim do bloco em lista
        do Org. O trecho que abre depois do começo da linha vai em
        Marca.meio."""
        nonlocal branca, atual, secao, conta, rotulo
        u = _sem_caixas(sem_comentario_tex(linha))
        if not u.strip():
            # Só a linha em branco separa; a de comentário some, e o texto
            # antes e depois dela fica no mesmo parágrafo.
            if not linha.strip() and contexto() in (None, "description"):
                separa()
            return
        marcada, meio = False, []

        def abre(col, item=False):
            """O texto (ou o \\item) na coluna col, num lugar que conta."""
            nonlocal marcada, branca, atual
            descricao = contexto() == "description"
            texto = col   # o do item, depois do rótulo
            if item:
                texto += re.match(r"\\item\s*(?:\[[^]]*\])?", u[col:]).end()
            sem = abre_sem_recuo(u[texto:].strip())
            if not marcada:
                primeira, branca = branca, False
                if descricao and (item or primeira or atual is None):
                    abrir(n, not sem, "sem recuo" if sem else "parágrafo")
                elif descricao:
                    saida[n] = atual
                elif lista:
                    na_lista(n, primeira, u[col:].strip())
                else:
                    paragrafo(n, primeira, u[col:].strip())
                marcada = True
            elif item or branca:
                # Depois de uma separação na mesma linha: outro parágrafo,
                # que conta fora de lista, no item de definição e no
                # description, salvo o que começa por \noindent, que vai em
                # Marca.meio com o número "".
                branca = False
                if sem:
                    meio.append((col, ""))
                    atual = Marca(rotulo, False, "sem recuo")
                elif descricao or not lista or lista[-1][1]:
                    meio.append((col, contar()))
                    atual = Marca(rotulo, False, "parágrafo")

        pos = 0
        for m in [*TOKEN_LATEX.finditer(u), None]:
            fim = m.start() if m else len(u)
            trecho = u[pos:fim]
            if (contexto() in (None, "description") and trecho.strip()
                    and imprime(trecho.strip())):
                abre(pos + len(trecho) - len(trecho.lstrip()))
            if m is None:
                break
            pos = m.end()
            onde = contexto()
            if m.group(1) == "begin":
                nome = m.group(2)
                if depois_de_lista and onde in (None, "description"):
                    # O \begin desliga o \@endpe do fim da lista: o texto
                    # seguinte é parágrafo novo, com recuo.
                    separa()
                if (onde in (None, "description")
                        and not AMBIENTE_SEM_PARAGRAFO.fullmatch(nome)
                        and not AMBIENTE_TRANSPARENTE.fullmatch(nome)):
                    abre(m.start())   # a caixa ou a fórmula
                pilha.append(nome)
            elif m.group(1) == "end":
                nome = m.group(2)
                if nome in pilha:
                    del pilha[len(pilha) - 1 - pilha[::-1].index(nome)]
                if (contexto() in (None, "description")
                        and not AMBIENTE_TRANSPARENTE.fullmatch(nome)):
                    if (AMBIENTE_QUE_FECHA.fullmatch(nome)
                            and (not lista or lista[-1][1])):
                        separa()
                    elif AMBIENTE_EM_LISTA.fullmatch(nome):
                        fim_de_lista_latex()
            elif m.group(3):   # \item
                if onde == "description":
                    abre(m.start(), item=True)
            elif m.group(5):   # o título; o \section, como o de nível 1
                pos = _depois_dos_argumentos(u, m.end())[0]
                if m.group(5) == "chapter" and not m.group(6):
                    secao, conta, rotulo = 0, 0, ""
                elif m.group(5) == "section" and not m.group(6):
                    secao, conta, rotulo = secao + 1, 0, ""
                separa()
            elif m.group(7):   # a nota; a inline, uma caixa entre dois \par
                pos = _fim_do_grupo(u, m.end())
                inline, desligada = _tipo_da_nota(m.group(7), m.group(8))
                if inline and not desligada and onde in (None, "description"):
                    separa()
            elif onde in (None, "description"):
                separa()   # o comando que acaba o parágrafo
        if meio:
            saida[n] = saida[n]._replace(meio=tuple(meio))

    def notas_no_meio(n, primeira, linha):
        """Cada nota inline ligada da linha e cada comando que acaba o
        parágrafo no LaTeX que ela passa ao PDF (_fechos()) fecham o
        parágrafo; o texto depois deles abre outro, salvo o que só os segue
        no começo do parágrafo, cujo § a linha já abriu."""
        nonlocal branca, atual, meio_junto
        t, colunas, fechos = _fechos(linha)
        aberto = (not primeira or not fechos
                  or imprime(t[:fechos[0][0]].strip()))
        meio, tipo = [], None
        for k, (_, fim) in enumerate(fechos):
            # O que segue, lido como a linha do LaTeX: abre parágrafo, com
            # recuo ou sem ele (\noindent, com o número ""), ou não abre
            # (\relax).
            depois = t[fim:fechos[k + 1][0] if k + 1 < len(fechos) else None]
            if imprime(depois.strip()):
                coluna = colunas[fim] if fim < len(t) else len(linha)
                if aberto and abre_sem_recuo(depois.strip()):
                    meio.append((coluna, ""))
                    tipo = "sem recuo"
                elif aberto:
                    meio.append((coluna, contar()))
                    tipo = "parágrafo"
                aberto = True
        if fechos and not imprime(t[fechos[-1][1]:].strip()):
            branca = True   # o \par depois da caixa: a linha seguinte abre
        if meio:            # parágrafo
            # Na nota quebrada em várias linhas, as colunas são da linha
            # unida: as da primeira ficam nela, e continuacao() dá as outras.
            meio_junto = meio
            saida[n] = saida[n]._replace(meio=tuple(
                (c, r) for c, r in meio if c <= len(linhas[n - 1])))
        if tipo:
            atual = Marca(rotulo, False, tipo)

    fora = 0   # o nível do título COMMENT, :noexport: ou :ARCHIVE: cuja
               # subárvore não sai
    titulo_em = None        # a linha do último título
    gaveta_ate = 0          # a última linha da gaveta de propriedades dele
    for n, linha in enumerate(linhas, 1):
        s = linha.strip()
        recuo = len(linha) - len(linha.lstrip())
        if n <= nota_ate:
            if (m := continuacao(n)) is not None:
                saida[n] = m
            continue
        if fora:
            m = TITULO.match(linha)
            if not m or len(m.group(1)) > fora:
                continue
            fora = 0
        if n <= cru_ate:   # dentro do latex-environment da prosa
            linha_latex(n, linha)
            continue
        if bloco:
            if re.match(rf"\s*#\+end_{bloco}\b", linha, re.I):
                if bloco in FECHA_O_PARAGRAFO and (not lista or lista[-1][1]):
                    separa()
                elif em_lista_latex:
                    fim_de_lista_latex()
                bloco = None
            elif exportacao and not (em_rodape or em_definicao):
                # A linha vai ao LaTeX como está; recuado sob um item, o
                # bloco fica nele. Na definição de rodapé, fica na caixa.
                linha_latex(n, linha)
            elif em_lista_latex and s and not em_rodape:
                saida[n] = Marca(rotulo, False, "citação")
            continue
        if logbook:
            logbook = not re.match(r":END:\s*$", s, re.I)
            continue
        if (em_rodape and (m := TITULO.match(linha))
                and len(m.group(1)) > em_rodape):
            em_definicao = False   # o título fecha a definição
            continue   # o subtítulo da Footnotes, que não sai
        if (m := TITULO.match(linha)) and subarvore_fora(m.group(2), palavras,
                                                         escolhas):
            fora = len(m.group(1))
            continue
        if m:
            # A Footnotes, de qualquer nível, como no Org.
            em_rodape = (len(m.group(1))
                         if secao_das_notas(m.group(2), palavras) else 0)
            # Na gaveta :PROPERTIES: do título, o :UNNUMBERED: faz dele um
            # \section*, que não avança a seção nem recomeça a conta,
            # também no da :ARCHIVE:.
            gaveta = gaveta_do_titulo(linhas, n)
            sem_secao = sem_numero or any(
                re.match(r":UNNUMBERED:\s+(?!nil\b)\S", linhas[k - 1].strip(),
                         re.I) for k in gaveta)
            if len(m.group(1)) == 1 and not em_rodape and not sem_secao:
                secao, conta, rotulo = secao + 1, 0, ""
            lista, branca, depois_de_lista, atual = [], True, False, None
            em_definicao = legenda = nome = False
            titulo_em, gaveta_ate = n, max(gaveta, default=n)
            if arquivada(m.group(2)):
                fora = len(m.group(1))   # o título sai, o corpo não
            continue
        if n <= gaveta_ate:
            continue   # a gaveta de propriedades do título, que não sai
        if titulo_em is not None and n == titulo_em + 1 \
                and PLANEJAMENTO.match(s):
            continue   # a linha de planejamento do título, que não sai
        if em_rodape:
            # Na Footnotes, só a definição sai, no rodapé; a prosa fora
            # dela e a dos subtítulos, não.
            if not s:
                brancas += 1
                if brancas >= BRANCAS_QUE_FECHAM:
                    em_definicao = False
                continue
            brancas = 0
            em_definicao = em_definicao or bool(RODAPE.match(linha))
            if em_definicao and not (COMENTARIO.match(s)
                                     or PALAVRA_CHAVE.match(s)):
                saida[n] = Marca("", False, "rodapé")
            continue
        if n in crus and not em_definicao:
            # O latex-environment: as linhas vão ao LaTeX como as do export
            # latex, e o recuo decide a lista, como no bloco.
            if lista and recuo <= lista[0][0]:
                depois_de_lista = True
            while lista and recuo <= lista[-1][0]:
                lista.pop()
            cru_ate = crus[n]
            brancas = 0
            linha_latex(n, linha)
            continue
        if m := BLOCO.match(linha):
            if m.group(1).lower() not in BLOCO_CONHECIDO:
                # O #+begin_ do bloco especial: palavra-chave, salvo o da
                # lista, que se lê como o \begin dela.
                if AMBIENTE_EM_LISTA.fullmatch(m.group(1)):
                    linha_latex(n, rf"\begin{{{m.group(1)}}}")
                continue
            bloco = m.group(1).lower()
            exportacao = (bloco == "export"
                          and (m.group(2) or "").lower() in EXPORTA_AO_LATEX)
            # Recuado sob um item, o bloco fica nele, como a linha de texto;
            # menos recuado, fecha a lista (o quote em coluna 0 depois de um
            # item fica fora dela).
            if lista and recuo <= lista[0][0]:
                depois_de_lista = True
            while lista and recuo <= lista[-1][0]:
                lista.pop()
            em_lista_latex = bloco in BLOCO_EM_LISTA and not (
                legenda and bloco in FLUTUANTE_COM_LEGENDA)
            legenda = nome = False
            if bloco == "comment":
                separa()   # a exportação o troca por uma linha em branco
            continue
        if not s:
            # Na caixa(), a linha em branco não separa o parágrafo de fora.
            branca, brancas = branca or not caixa(), brancas + 1
            if brancas >= BRANCAS_QUE_FECHAM:
                lista, em_definicao = [], False
            depois_de_lista = False
            continue
        if LEGENDA.match(s):
            legenda = True
            continue
        if NOME.match(s):
            nome = True
            continue
        if m := INCLUSAO.match(s):
            if not (legenda and m.group(1).lower() in FLUTUANTE_COM_LEGENDA):
                fim_de_lista_latex()
            legenda = nome = False
            continue
        t, _, fechos = _fechos(s)
        if (COMENTARIO.match(s) or QUEBRA_CHAVE.match(s)
                or not imprime(t.strip())
                and any(QUEBRA_LATEX.match(t, i) for i, _ in fechos)):
            # A exportação troca o comentário por uma linha em branco, e o
            # comando acaba o parágrafo, num #+LATEX: ou na linha de prosa
            # que não imprime nada. Na coluna do marcador ou antes, fecham a
            # lista; na caixa(), nada.
            if caixa():
                continue
            while lista and recuo <= lista[-1][0]:
                lista.pop()
            separa()
            continue
        linha, ate = _com_a_nota_aberta(linhas, n)
        if ate > n:
            s = linha.strip()
            nota_de, nota_ate, meio_junto = n, ate, []
            caixas = [(i, f) for i, f, inline, desligada in _notas(linha)
                      if inline and not desligada]
        nota = _nota(s)
        # A palavra-chave é o #+ seguido do nome e de dois-pontos; o #
        # seguido de outra coisa (#hashtag, #+ texto) é texto, como no Org.
        if PALAVRA_CHAVE.match(s) and not (nota and nota[0] and not nota[1]):
            t = latex_da_chave(s)
            fim = re.match(r"#\+end_(\S+)", s, re.I)
            if fim and AMBIENTE_EM_LISTA.fullmatch(fim.group(1)):
                linha_latex(n, rf"\end{{{fim.group(1)}}}")   # o do termos
            if t is None:
                continue   # palavra-chave: nem texto, nem separação
            # O #+LATEX: é uma linha do export latex: abre o parágrafo ou o
            # continua, como a linha de texto, separa, ou não imprime nada.
            if imprime(t):
                if lista and recuo <= lista[0][0]:
                    depois_de_lista = True
                while lista and recuo <= lista[-1][0]:
                    lista.pop()
                brancas = 0
            linha_latex(n, re.sub(r"#\+latex:", lambda c: " " * len(c.group()),
                                  linha, count=1, flags=re.I))
            continue
        elif not nota and not imprime(latex_da_prosa(s)):
            # A linha de prosa só de comandos que não abrem parágrafo
            # (\vspace{1em}), que o Org passa ao LaTeX como está: como a
            # palavra-chave, nem texto, nem separação.
            continue
        if caixa():
            continue   # o texto, o item, a tabela: nada conta nem separa
        if LOGBOOK.match(s):
            logbook = True
            continue
        if GAVETA.fullmatch(s):
            continue   # o começo ou o fim da gaveta
        if LARGURA_FIXA.match(s):
            # O verbatim, numa lista do LaTeX, como o example.
            if s[1:].strip() and not em_definicao:
                saida[n] = Marca(rotulo, False, "citação")
            legenda = nome = False
            fim_de_lista_latex()
            continue
        if s.startswith("|"):
            # A tabela com legenda ou nome vira flutuante (o table do
            # ox-latex), da primeira linha dela à última; a seguinte, depois
            # de outra linha, começa sem.
            if tabela_ate != n - 1:
                tabela_flutuante = legenda or nome
            tabela_ate = n
            if not tabela_flutuante:
                fim_de_lista_latex()
            legenda = nome = False
            continue   # tabela
        primeira, brancas, branca = branca, 0, False
        if IMAGEM.fullmatch(s) and not em_definicao:
            # Sozinha no parágrafo e com legenda, vira figura, que não deixa
            # nada no lugar; senão, fica num center, como o bloco.
            seguinte = linhas[n].strip() if n < len(linhas) else ""
            sozinha = (not seguinte or seguinte.startswith("#")
                       or TITULO.match(linhas[n]) or seguinte.startswith("|"))
            if legenda and sozinha:
                branca = primeira
            else:
                fim_de_lista_latex()
            legenda = nome = False
            continue
        legenda = nome = False   # o texto toma a legenda e o nome para si
        if REGUA.fullmatch(s) and not em_definicao:
            # O \noindent\rule abre um parágrafo sem recuo, que o texto
            # colado depois da régua continua.
            while lista and recuo <= lista[-1][0]:
                lista.pop()
            atual = Marca(rotulo, False, "sem recuo")
            depois_de_lista = False
            continue
        if nota:
            inline, desligada = nota
            if desligada or (primeira and not inline):
                # A desligada não imprime nada, e a da margem, no começo do
                # parágrafo, vai à margem sem abri-lo: ele ainda não abriu.
                branca = primeira
                continue
            if inline:
                saida[n] = Marca(rotulo, False, "nota")
                separa()   # \par antes e depois da caixa
                continue
        if RODAPE.match(linha):
            em_definicao = True
        if em_definicao:
            saida[n] = Marca("", False, "rodapé")
            continue
        if m := ITEM.match(linha):
            while lista and lista[-1][0] > recuo:
                lista.pop()
            # O Org dá à lista o tipo do primeiro item: o item seguinte, com
            # ou sem " :: ", segue o da lista (description ou itemize).
            if lista and lista[-1][0] == recuo:
                definicao = lista[-1][1]
            else:
                definicao = bool(DEFINICAO.match(linha))
                lista.append((recuo, definicao))
            # O texto do item que começa por \noindent fica sem §.
            texto = latex_da_prosa(
                linha[(DEFINICAO.match(linha) or m).end():]).strip()
            if definicao and abre_sem_recuo(texto):
                abrir(n, False, "sem recuo")
            else:
                abrir(n, definicao, "parágrafo" if definicao else "lista")
            depois_de_lista = False
            if definicao:   # no item de definição, a nota também abre §
                notas_no_meio(n, False, linha)
            continue
        if lista and recuo <= lista[0][0]:
            depois_de_lista = True   # a linha fecha a lista
        while lista and recuo <= lista[-1][0]:
            lista.pop()
        if lista:
            na_lista(n, primeira, s)
            if lista[-1][1]:
                notas_no_meio(n, primeira, linha)
            continue
        if contexto() not in (None, "description"):
            continue   # numa caixa ou numa lista aberta por um \begin antes
        paragrafo(n, primeira, s)
        notas_no_meio(n, primeira, linha)
    return saida


# Os tipos do trecho que o PDF põe dentro do parágrafo numerado de antes; a
# caixa da nota inline e o parágrafo sem recuo ficam depois dele, à parte.
DENTRO_DO_PARAGRAFO = {"parágrafo", "lista", "citação", "continuação"}


def rotulo(marca, sinal="§"):
    """Como se chama a linha com esta marca: "§17" no parágrafo que o PDF
    numera, "§16, lista" no trecho com outro tipo depois do §16, só o tipo
    antes do primeiro § da seção; sinal="" tira o §."""
    if marca.tipo == "parágrafo":
        return sinal + marca.rotulo
    if not marca.rotulo:
        return marca.tipo
    return f"{sinal}{marca.rotulo}, {marca.tipo}"


def abertos(marcas_do_trecho, sinal="§"):
    """[(linha, coluna, rótulo)] dos § que o PDF imprime nas linhas de
    marcas_do_trecho ({linha: Marca}), na ordem: o da linha que abre o
    parágrafo (coluna 0) e os do meio dela; sinal="" dá só o número."""
    saida = []
    for n, m in sorted(marcas_do_trecho.items()):
        if m.novo:
            saida.append((n, 0, sinal + m.rotulo))
        saida.extend((n, c, sinal + r) for c, r in m.meio if r)
    return saida


def paragrafos_do_trecho(marcas_do_trecho):
    """Os números, sem o §, dos parágrafos do PDF em que o trecho tem
    linhas, na ordem: o da primeira linha, quando ela fica num § aberto
    antes (a lista do §1), e os que o trecho abre."""
    numeros = [r for _, _, r in abertos(marcas_do_trecho, sinal="")]
    if marcas_do_trecho:
        primeira = min(marcas_do_trecho)
        if not marcas_do_trecho[primeira].novo and (
                antes := paragrafo_na(marcas_do_trecho, primeira)):
            numeros.insert(0, antes)
    return list(dict.fromkeys(numeros))


def rotulo_do_trecho(marcas_do_trecho, sinal="§"):
    """O § de um trecho de linhas ({linha: Marca}): o do parágrafo que ele
    abre, o primeiro e o último quando tem linhas em vários (§1.21–1.25,
    também §1–2 no que começa na lista do §1 e abre o §2), o rótulo da
    primeira linha quando não abre nenhum (§16, lista), e None sem marca;
    sinal="" tira o §."""
    numerados = (paragrafos_do_trecho(marcas_do_trecho)
                 if abertos(marcas_do_trecho) else [])
    if len(numerados) == 1:
        return sinal + numerados[0]
    if numerados:
        return f"{sinal}{numerados[0]}–{numerados[-1]}"
    if marcas_do_trecho:
        return rotulo(marcas_do_trecho[min(marcas_do_trecho)], sinal)
    return None


def _depois_do_meio(marca, meio):
    """A Marca do trecho que abre no último ponto de meio (Marca.meio),
    "parágrafo" ou, com o número "", "sem recuo"; None sem ponto."""
    if not meio:
        return None
    numerados = [marca.rotulo] + [r for _, r in meio if r]
    return Marca(numerados[-1], False,
                 "parágrafo" if meio[-1][1] else "sem recuo")


def _no_ponto(marcas_do_trecho, linha, coluna):
    """(marca, a Marca do trecho aberto no meio da linha dela antes do
    ponto ou None)."""
    antes = [n for n in marcas_do_trecho if n <= linha]
    if not antes:
        return None, None
    n = max(antes)
    m = marcas_do_trecho[n]
    return m, _depois_do_meio(m, [(c, r) for c, r in m.meio
                                  if n < linha or c <= coluna])


def rotulo_na(marcas_do_trecho, linha, coluna=0):
    """O rótulo no ponto (linha, coluna), contada de 0: o da última marca
    até a linha, ou o do trecho que abre no meio dela antes da coluna; None
    sem marca até a linha."""
    m = trecho_na(marcas_do_trecho, linha, coluna)
    return rotulo(m) if m else None


def paragrafo_na(marcas_do_trecho, linha, coluna=0):
    """O número, sem o §, do parágrafo numerado em que o PDF põe o ponto
    (linha, coluna): "16" também na lista e na citação dentro do §16; None
    fora de um parágrafo numerado (na nota inline, no parágrafo sem recuo,
    no rodapé, antes do primeiro § da seção) e sem marca até a linha."""
    m = trecho_na(marcas_do_trecho, linha, coluna)
    if m and m.rotulo and m.tipo in DENTRO_DO_PARAGRAFO:
        return m.rotulo
    return None


def trecho_na(marcas_do_trecho, linha, coluna=0):
    """A Marca do trecho em que fica o ponto (linha, coluna), contada de 0:
    a da última marca até a linha, ou a do trecho que abre no meio dela
    antes da coluna; None sem marca até a linha."""
    m, meio = _no_ponto(marcas_do_trecho, linha, coluna)
    return meio or m


def continua(antes, depois, por_tipo=True):
    """Se a linha com a marca depois, a seguinte de texto depois da linha
    com a marca antes, fica no mesmo trecho: o mesmo número e o mesmo tipo,
    contado o § que abriu no meio da de antes, sem abrir parágrafo. A
    lista colada ao parágrafo fica no parágrafo do PDF e sai noutro trecho,
    porque o tipo muda; com por_tipo=False, a mudança entre os tipos de
    DENTRO_DO_PARAGRAFO não corta, e a outra (para a nota, o sem recuo)
    corta. A linha sem marca (None) só continua outra sem marca."""
    if antes is None or depois is None:
        return antes is depois
    fim = _depois_do_meio(antes, antes.meio) or antes
    if depois.novo or depois.rotulo != fim.rotulo:
        return False
    return depois.tipo == fim.tipo or (
        not por_tipo and {depois.tipo, fim.tipo} <= DENTRO_DO_PARAGRAFO)
