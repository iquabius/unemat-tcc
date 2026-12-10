# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""saida_do_latexdiff.py — a leitura da saída do latexdiff 1.4.0 comum aos
filtros de bin/ (bin/latexdiff-tcc.sh).

    import saida_do_latexdiff as sd
    leitura = sd.ler(tex)             # do \\begin{document}; None sem ele
    leitura.codigo(k)                 # a posição k é código?
    leitura.dentro(a, b, "add")       # de a a b, dentro de um bloco novo?

Os filtros perguntam sobre a mesma saída as mesmas coisas: se uma
posição é código, comentário ou código apagado (o %DIFDELCMD < com que
o latexdiff comenta o que saiu), se está num código em linha ou num
ambiente literal, em que bloco \\DIFaddbegin...\\DIFaddend ou
\\DIFdelbegin...\\DIFdelend ela está, onde fecha um ambiente. Cada um
respondia com a sua regex, e cada caso raro (uma marca de bloco num
comentário, um \\end num código em linha, um % num \\verb) consertava um
filtro só. Esta leitura responde a todas de uma vez, numa passada da
esquerda para a direita (ler_nos()), e os filtros consultam o
resultado.

A leitura é uma lista plana de nós (No), que cobrem o corpo sem buraco
nem sobreposição, e os intervalos que saem deles: os blocos (Bloco) e os
ambientes (Ambiente). Não é uma árvore: o latexdiff abre um
\\DIFdelbegin dentro de um float e o fecha fora dele, e os blocos FL
cruzam os ambientes; uma árvore teria de escolher um aninhamento que a
saída não garante. As regex da forma de cada objeto (o par de listagens,
a figura velha nos comentários, a legenda da movida) ficam nos filtros.

Uma regra só para todos os filtros (decisão do autor de 2026-11-16,
tcc-439w):

- o comando começa na barra fora de comentário e de literal; o código
  apagado, depois do %DIFDELCMD < até o fim da linha, é código, com
  apagado=True, e o % dentro dele abre comentário;
- o comando logo depois de um \\string é texto: o \\string o imprime, e o
  \\string\\begin{minted} não abre ambiente, nem literal, nem bloco. O
  TeX pula os espaços, uma quebra de linha e os comentários entre os
  dois, e a linha em branco é o \\par, que o \\string imprime. Do
  código apagado, vale o comando apagado, também na linha apagada
  seguinte, e não o código de depois; a linha apagada vazia é a linha
  em branco da versão velha. Cada lado espera o comando dele, e o
  \\string de um lado não desfaz o do outro;
- a marca de bloco conta só como comando fora do código apagado: a de
  um comentário, a de um literal e a que o latexdiff comentou são texto;
- o bloco é a marca que abre seguida da que fecha, do mesmo lado, sem
  outra marca entre as duas;
- o literal é o código em linha (VERB) e o ambiente cujo conteúdo é
  texto (INICIO_LITERAL), do \\begin ao fim do \\end no começo de uma
  linha; no ambiente apagado, o \\end vem depois do prefixo. Os
  ambientes que o latexdiff não compara mas cujo conteúdo é código (o
  tikzpicture, o picture, o DIFnomarkup do PICTUREENV) não são literais:
  o filtro que os quer pergunta por ambientes().

O latexdiff não diz de que posição do .tex velho ou do novo veio cada
trecho da saída, e o que um filtro decide é quase sempre o que mudou,
que só a saída tem (docs/processo/decisoes-dos-filtros-do-latexdiff.md).
O que a saída perde do conteúdo de uma ilustração, o filtro o procura no
.tex de um dos lados pelo \\label do float: rotulo_do_float() dá o
rótulo do float em que está uma posição da saída, e float_na_fonte(), o
float com esse rótulo nos .tex de um diretório, se há um só.
"""
import bisect
import dataclasses
import functools
import importlib.util
import re
from pathlib import Path

# O começo do código em linha: o \verb inteiro, com o delimitador que ele
# escolhe, e o \lstinline, o \Verb do fancyvrb e o \mintinline até a chave
# que abre o código ou até o fim do código entre o delimitador que
# escolhem. Podem vir espaços, com uma quebra de linha no meio, depois do
# nome do comando, que o TeX pula, depois das opções e da linguagem e
# antes do código. As opções podem ter chaves em qualquer profundidade,
# com o ] dentro delas, e quebras de linha (depois_das_opcoes()). O
# delimitador não é espaço nem a barra invertida, que no .tex do
# latexdiff começa uma marca (o \mintinline{js}\DIFadd{|x|} do código
# acrescentado), só não pode ser letra colado ao nome do comando, de que
# ela faria parte, e não é [ no \lstinline e no \Verb, em que o [ abre as
# opções. O código do \verb, do \lstinline e do \Verb acaba na mesma
# linha, e o do \mintinline pode passar dela, como o pdflatex aceita
# (conferido em 2026-11-15).
ESPACO = r"[ \t]*(?:\n[ \t]*)?"
ESPACOS = re.compile(ESPACO)
NOME_VERB = re.compile(
    r"\\(?:(?P<verb>verb)|(?P<estrela>Verb)|lstinline|(?P<mint>mintinline))(?![a-zA-Z])")
CODIGO_VERB = re.compile(r"\*?(?P<d>[^\s*\\])[^\n]*?(?P=d)")
CODIGO_LST = re.compile(r"(?:(?P<chave>\{)|(?P<e>[^\s{\[\\])[^\n]*?(?P=e))")
LINGUAGEM = re.compile(rf"\{{[^}}\n]*\}}{ESPACO}")
CODIGO_MINT = re.compile(r"(?:(?P<mchave>\{)|(?P<f>[^\s{\\])[\s\S]*?(?P=f))")


def depois_das_opcoes(texto, k):
    """Onde acabam as opções [...] que começam em k, contadas as chaves,
    com o ] de dentro delas, em qualquer profundidade; k, sem opções; None,
    sem o ] que as fecha antes de dois fins de linha seguidos. O caractere
    depois de uma barra invertida, como a chave do \\{, não conta."""
    if not texto.startswith("[", k):
        return k
    nivel = 0
    escapado = False
    for j in range(k + 1, len(texto)):
        c = texto[j]
        if escapado:
            escapado = False
            continue
        if c == "\\":
            escapado = True
            continue
        if c == "]" and nivel == 0:
            return j + 1
        if c == "\n" and texto.startswith("\n", j + 1):
            return None
        nivel += (c == "{") - (c == "}")
    return None


def inicio_verb(texto, nome):
    """O casamento do código em linha cujo nome é o casamento nome, até a
    chave que abre o código ou até o fim do código entre o delimitador; ou
    None."""
    k = ESPACOS.match(texto, nome.end()).end()
    if nome["verb"]:
        return CODIGO_VERB.match(texto, k)
    if nome["estrela"] and texto.startswith("*", k):
        k = ESPACOS.match(texto, k + 1).end()
    fim = depois_das_opcoes(texto, k)
    if fim is None:
        return None
    if fim > k:
        k = ESPACOS.match(texto, fim).end()
    if not nome["mint"]:
        return CODIGO_LST.match(texto, k)
    if lingua := LINGUAGEM.match(texto, k):
        return CODIGO_MINT.match(texto, lingua.end())
    return None


@dataclasses.dataclass(frozen=True)
class EmLinha:
    """Um código em linha achado pelo VERB, com o span() e o end() de um
    re.Match, os que os chamadores usam."""
    inicio: int
    fim: int

    def span(self):
        return self.inicio, self.fim

    def end(self):
        return self.fim


class CodigoEmLinha:
    """O código em linha, com o match() e o finditer() de uma regex. O
    código entre chaves acaba na chave que fecha a que o abre, contadas as
    do meio em qualquer profundidade, e não se acha sem ela: no
    \\lstinline e no \\Verb, na mesma linha; no \\mintinline, em qualquer
    linha."""

    def _fim(self, texto, nome):
        if nome is None or (m := inicio_verb(texto, nome)) is None:
            return None
        grupos = m.groupdict()
        if grupos.get("chave") is None and grupos.get("mchave") is None:
            return EmLinha(nome.start(), m.end())
        uma_linha = grupos.get("chave") is not None
        nivel = 1
        for k in range(m.end(), len(texto)):
            c = texto[k]
            if c == "\n" and uma_linha:
                return None
            nivel += (c == "{") - (c == "}")
            if nivel == 0:
                return EmLinha(nome.start(), k + 1)
        return None

    def match(self, texto, pos=0):
        return self._fim(texto, NOME_VERB.match(texto, pos))

    def finditer(self, texto):
        pos = 0
        while nome := NOME_VERB.search(texto, pos):
            if trecho := self._fim(texto, nome):
                yield trecho
                pos = trecho.fim
            else:
                pos = nome.start() + 1


VERB = CodigoEmLinha()

# O \begin{document} no começo da linha, como o procura o awk das siglas
# do bin/latexdiff-tcc.sh, e não num comentário do preâmbulo.
DOCUMENTO = re.compile(r"(?m)^\\begin\{document\}")
# O \begin de um ambiente literal, cujo conteúdo é texto: o DIFverbatim é
# o verbatim que o latexdiff 1.4.0 marca como mudado, e o comment, o do
# VERBATIMENV padrão dele; os de [BL]Verbatim a VerbatimOut são os do
# fancyvrb.
INICIO_LITERAL = re.compile(
    r"\\begin\{(minted|[BL]?Verbatim\*?|SaveVerbatim\*?|VerbatimOut\*?|verbatim\*?"
    r"|DIFverbatim\*?|lstlisting|comment)\}")
# O prefixo com que o latexdiff comenta o código apagado; a linha em
# branco do código apagado sai com ele vazio.
PREFIXO = re.compile(r"%DIFDELCMD < ?")
# A linha apagada seguinte: o leitor acha o prefixo também depois de
# espaços.
LINHA_APAGADA = re.compile(r"[ \t]*%DIFDELCMD <")
# Os comentários que o latexdiff acrescenta: o %DIFAUXCMD, no fim de um
# comando que ele escreveu, e o %DIF > , no do código acrescentado.
AUXILIAR = re.compile(r"%DIF(?:AUXCMD| > ?)[^\n]*")
MARCA = re.compile(r"\\DIF(?P<lado>add|del)(?P<borda>begin|end)(?P<fl>FL)?(?![A-Za-z])")
COMANDO = re.compile(r"\\(?:[A-Za-z@]+\*?|.|\n|$)")
AMBIENTE = re.compile(r"\\(?P<borda>begin|end)\{(?P<nome>[^{}\n]*)\}")
PARADA = re.compile(r"[%\\\n]")
BRANCAS = re.compile(r"(?:[ \t]*\n)+")
# Os nós que são comentário: o que o TeX não lê.
COMENTARIOS = {"comentario", "prefixo", "auxiliar"}
# O float de uma ilustração, com ou sem a estrela, e o rótulo dele.
FLOAT = r"(?:figure|table|listing)\*?"
# O ambiente cujo \label acha a ilustração no .tex de um dos lados: o
# float e a listagemcorrida do texto/latex/src_code.sty, a listagem que
# atravessa páginas fora do float.
COM_ROTULO = r"(?:figure|table|listing|listagemcorrida)\*?"
ROTULO = re.compile(r"\\label\{([^{}\n]+)\}")


@functools.cache
def fim_literal(ambiente, apagado):
    """O \\end do ambiente literal, no começo de uma linha (depois de
    espaços), onde a exportação do Org o põe; no apagado, depois do
    prefixo do latexdiff, que pode vir depois de outro código na linha."""
    antes = r"[^%\n]*%DIFDELCMD < " if apagado else ""
    return re.compile(r"(?m)^%s[ \t]*\\end\{%s\}" % (antes, re.escape(ambiente)))


@dataclasses.dataclass(frozen=True)
class No:
    """Um trecho da saída do latexdiff, de inicio a fim (exclusive), em
    posições do .tex inteiro. tipo é um destes:

    - comando: a barra e o nome (\\begin, \\%, \\\\);
    - marca: o \\DIFaddbegin, o \\DIFdelendFL e os outros, com lado
      ("add" ou "del"), borda ("begin" ou "end") e fl;
    - literal: um código em linha ou um ambiente literal inteiro, do
      \\begin ao fim do \\end, com o nome ("verb" no código em linha);
    - comentario: do % ao fim da linha, sem a quebra;
    - prefixo: o %DIFDELCMD < do código apagado;
    - auxiliar: o %DIFAUXCMD e o %DIF > do latexdiff, ao fim da linha;
    - branca: as linhas em branco seguidas, com as quebras;
    - texto: o resto, com o comando que um \\string imprime.

    apagado diz que o nó vem depois de um prefixo, na mesma linha: o
    código apagado que o latexdiff comenta."""
    tipo: str
    inicio: int
    fim: int
    apagado: bool = False
    nome: str = None
    lado: str = None
    borda: str = None
    fl: bool = False


@dataclasses.dataclass(frozen=True)
class Bloco:
    """Um bloco que o latexdiff marca como mudado: inicio, no começo da
    marca que o abre, e fim, no fim da que o fecha; dentro e ate, o que
    há entre as duas."""
    lado: str
    fl: bool
    inicio: int
    dentro: int
    ate: int
    fim: int


@dataclasses.dataclass(frozen=True)
class Ambiente:
    """Um \\begin{nome} e o \\end{nome} que o fecha: inicio, no começo do
    \\begin, e fim, no fim do \\end; apagado, se o \\begin é código
    apagado."""
    nome: str
    inicio: int
    fim: int
    apagado: bool


class Leitura:
    """A saída do latexdiff lida uma vez, de desde ao fim: os nós em ordem,
    que cobrem o trecho sem buraco nem sobreposição, os blocos e as
    consultas sobre uma posição. A posição fora do trecho lido não está
    em nó nenhum."""

    def __init__(self, tex, desde=0):
        self.tex = tex
        self.desde = desde
        self.nos = list(ler_nos(tex, desde))
        self._inicios = [n.inicio for n in self.nos]
        self.marcas = [n for n in self.nos if n.tipo == "marca"]
        self.blocos = list(blocos(self.marcas))
        self._blocos = [b.inicio for b in self.blocos]

    def no_em(self, k):
        """O nó em que está a posição k, ou None fora do trecho lido."""
        i = bisect.bisect_right(self._inicios, k) - 1
        if i < 0 or k >= self.nos[i].fim:
            return None
        return self.nos[i]

    def comeca(self, k, *tipos, apagado=False):
        """O nó de um dos tipos que começa em k, ou None; com
        apagado=False, só o que não é código apagado."""
        no = self.no_em(k)
        if no is None or no.inicio != k or no.tipo not in tipos:
            return None
        return no if apagado or not no.apagado else None

    def comando(self, k, apagado=False):
        """Se em k começa um comando, uma marca ou um literal: a barra que
        o TeX lê; com apagado, também a do código apagado."""
        return self.comeca(k, "comando", "marca", "literal", apagado=apagado) is not None

    def codigo(self, k, apagado=True):
        """Se a posição k é código, fora de comentário; com apagado, o
        código apagado também conta."""
        no = self.no_em(k)
        return (no is not None and no.tipo not in COMENTARIOS
                and (apagado or not no.apagado))

    def literal_em(self, k):
        """O nó literal em que está a posição k, ou None."""
        no = self.no_em(k)
        return no if no is not None and no.tipo == "literal" else None

    def texto_em(self, k, apagado=True):
        """Se o caractere k é texto que o TeX lê ou, com apagado, código
        apagado, e não parte de um comando (a chave do \\{), de um comentário
        nem de um literal. Fora do trecho lido, como no preâmbulo, conta."""
        no = self.no_em(k)
        return no is None or (no.tipo == "texto" and (apagado or not no.apagado))

    def fim_do_par(self, k, fecha="}", apagado=True):
        """A posição depois da chave ou do colchete que fecha o argumento
        que abre em k, contadas as chaves que são texto (texto_em()); None, sem ele."""
        nivel = 0
        for m in re.compile(r"[{}\]]").finditer(self.tex, k + 1):
            if not self.texto_em(m.start(), apagado):
                continue
            if nivel == 0 and m[0] == fecha:
                return m.end()
            nivel += (m[0] == "{") - (m[0] == "}")
            if nivel < 0:
                return None
        return None

    def bloco_em(self, k):
        """O bloco em que está a posição k, das marcas inclusive, ou None."""
        i = bisect.bisect_right(self._blocos, k) - 1
        if i < 0 or k >= self.blocos[i].fim:
            return None
        return self.blocos[i]

    def dentro(self, inicio, fim, lado):
        """Se de inicio a fim está inteiro dentro de um bloco do lado,
        depois da marca que o abre e antes da que o fecha."""
        b = self.bloco_em(inicio)
        return (b is not None and b.lado == lado and b.inicio < inicio
                and fim <= b.ate)

    def ambientes(self, nomes, apagado=True, filtro=None):
        """Os ambientes cujo nome a regex nomes casa inteira, em ordem do
        \\begin: o \\begin e o \\end num comando (com apagado, também no
        código apagado), cada \\end fechando o último \\begin aberto do
        mesmo nome; o \\begin sem \\end fica de fora, e o ambiente literal
        também, que é um nó só e se acha por literal_em(). Com filtro,
        contam só o \\begin e o \\end em cuja posição ele dá verdadeiro."""
        regex = re.compile(nomes)
        abertos, saida = {}, []
        for no in self.nos:
            if no.tipo != "comando" or (no.apagado and not apagado):
                continue
            m = AMBIENTE.match(self.tex, no.inicio)
            if (not m or not regex.fullmatch(m["nome"])
                    or (filtro is not None and not filtro(no.inicio))):
                continue
            pilha = abertos.setdefault(m["nome"], [])
            if m["borda"] == "begin":
                pilha.append(no)
            elif pilha:
                b = pilha.pop()
                saida.append(Ambiente(m["nome"], b.inicio, m.end(), b.apagado))
        return sorted(saida, key=lambda a: a.inicio)

    def linhas_novas(self, a, b):
        """As linhas da versão nova de a a b, em (início, fim) no .tex, sem
        a quebra: a quebra de dentro de um bloco apagado é da versão velha
        e não separa linhas, e o bloco fica, inteiro, na linha em que
        começa. O texto dele não conta como texto da linha
        (tem_texto(pular=("del",)))."""
        linhas, k, q = [], a, a
        while (q := self.tex.find("\n", q, b)) >= 0:
            bloco = self.bloco_em(q)
            if bloco is None or bloco.lado != "del":
                linhas.append((k, q))
                k = q + 1
            q += 1
        linhas.append((k, b))
        return linhas

    def tem_texto(self, a, b, pular=(), ignorar=()):
        """Se de a a b há o que sai no PDF como texto: um comando, um
        literal ou um texto que não é só espaço. Não contam as marcas de
        bloco, os comentários, o código apagado, as linhas em branco, o
        que está num bloco de um dos lados de pular ("add", "del") nem o
        nó que está inteiro num dos trechos (início, fim) de ignorar."""
        i = max(bisect.bisect_right(self._inicios, a) - 1, 0)
        for no in self.nos[i:]:
            if no.inicio >= b:
                break
            if (no.fim <= a or no.apagado or no.tipo in COMENTARIOS
                    or no.tipo in ("marca", "branca")
                    or any(x <= no.inicio and no.fim <= y for x, y in ignorar)):
                continue
            bloco = self.bloco_em(no.inicio)
            if bloco is not None and bloco.lado in pular:
                continue
            if no.tipo == "texto" and not self.tex[max(a, no.inicio):min(b, no.fim)].strip():
                continue
            return True
        return False


@functools.cache
def script(nome):
    """O script bin/<nome>.py, cujo nome tem hífen e não se importa,
    carregado como módulo uma vez por processo: o filtro que usa a
    MOLDURA do bin/figura-no-latexdiff.py ou o ¶ do bin/marcar-quebras.py
    o pede aqui."""
    caminho = Path(__file__).resolve().with_name(nome + ".py")
    spec = importlib.util.spec_from_file_location(nome.replace("-", "_"), caminho)
    carregado = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(carregado)
    return carregado


def rotulo_do_float(leitura, k):
    """O \\label do float ou da listagemcorrida em que está a posição k
    (o figure, o table, o listing ou a listagemcorrida mais de dentro,
    com o \\begin no código ou no código apagado), ou None, se ele não
    tem um rótulo só. Conta o \\label cuja barra o TeX lê como comando,
    no código ou no código apagado, e não a segunda barra de um \\\\
    seguido de "label"."""
    floats = [a for a in leitura.ambientes(COM_ROTULO) if a.inicio < k < a.fim]
    if not floats:
        return None
    a = max(floats, key=lambda a: a.inicio)
    rotulos = {m[1] for m in ROTULO.finditer(leitura.tex, a.inicio, a.fim)
               if leitura.comando(m.start(), apagado=True)
               and not leitura.literal_em(m.start())}
    return rotulos.pop() if len(rotulos) == 1 else None


@functools.cache
def _leituras(diretorio):
    """A Leitura de cada .tex de diretorio e das subpastas, menos as
    pastas aux-* da compilação, em qualquer nível."""
    raiz = Path(diretorio)
    return [Leitura(p.read_text("utf-8", "surrogateescape"))
            for p in sorted(raiz.rglob("*.tex"))
            if not any(parte.startswith("aux-") for parte in p.relative_to(raiz).parts)]


def float_na_fonte(diretorio, rotulo):
    """O float (do \\begin ao fim do \\end) de um .tex de diretorio cujo
    único \\label é rotulo, e a Leitura dele, ou None, se não há um só
    em todos os .tex. É o casamento da posição da saída com a da fonte:
    o filtro acha o rótulo do float na saída (rotulo_do_float()) e
    procura o mesmo float no .tex de um dos lados."""
    achados = []
    for leitura in _leituras(diretorio):
        for a in leitura.ambientes(COM_ROTULO):
            if rotulo_do_float(leitura, a.inicio + 1) == rotulo:
                achados.append(Leitura(leitura.tex[a.inicio:a.fim]))
    return achados[0] if len(achados) == 1 else None


def ler(tex, desde=None):
    """A Leitura do corpo do .tex, do \\begin{document}; com desde, da
    posição dada. None se não há \\begin{document}."""
    if desde is None:
        m = DOCUMENTO.search(tex)
        if not m:
            return None
        desde = m.start()
    return Leitura(tex, desde)


def ler_nos(tex, k):
    """Os nós de tex a partir de k, em ordem (No)."""
    apagado = False  # depois de um prefixo, até o fim da linha
    # Por lado (o código apagado, True, e o outro, False), se um \string
    # espera o comando seguinte, que ele imprime: só o comando do mesmo
    # lado o consome, e o do outro lado (o código apagado depois de um
    # prefixo, ou o código depois do fim da linha apagada) não. Os
    # espaços, uma quebra de linha e os comentários no meio, o TeX os
    # pula; a linha em branco, que é o \par, o consome.
    espera = {False: False, True: False}
    depois_do_prefixo = k  # onde começa o código da linha apagada
    n = len(tex)
    linha = k == 0 or tex[k - 1] == "\n"  # k no começo de uma linha
    while k < n:
        if linha and (b := BRANCAS.match(tex, k)) and b.end() > k:
            yield No("branca", k, b.end())
            k, apagado = b.end(), False
            espera = {False: False, True: False}
            continue
        p = PARADA.search(tex, k)
        i = p.start() if p else n
        if i > k:
            yield No("texto", k, i, apagado)
            if tex[k:i].strip(" \t"):
                espera[apagado] = False
            k = i
            linha = False
            continue
        c = tex[k]
        if c == "\n":
            yield No("texto", k, k + 1, apagado)
            # o \string apagado segue só na linha apagada seguinte, e a
            # linha apagada vazia é a linha em branco da versão velha
            if apagado and (not LINHA_APAGADA.match(tex, k + 1)
                            or not tex[depois_do_prefixo:k].strip(" \t")):
                espera[True] = False
            k, apagado, linha = k + 1, False, True
            continue
        linha = False
        if c == "%":
            m = None if apagado else PREFIXO.match(tex, k)
            if m:
                yield No("prefixo", k, m.end())
                k, apagado, depois_do_prefixo = m.end(), True, m.end()
                continue
            m = AUXILIAR.match(tex, k)
            fim = tex.find("\n", k)
            fim = n if fim < 0 else fim
            yield No("auxiliar" if m else "comentario", k, fim, apagado)
            k = fim
            continue
        # a barra: o comando que um \string imprime, código em linha,
        # ambiente literal, marca ou comando
        if espera[apagado]:
            fim = max(COMANDO.match(tex, k).end(), k + 1)
            yield No("texto", k, fim, apagado)
            espera[apagado], k = False, fim
        elif v := VERB.match(tex, k):
            yield No("literal", k, v.end(), apagado, "verb")
            k = v.end()
        elif (m := INICIO_LITERAL.match(tex, k)) and (
                f := fim_literal(m[1], apagado).search(tex, m.end())):
            yield No("literal", k, f.end(), apagado, m[1])
            k = f.end()
        elif m := MARCA.match(tex, k):
            yield No("marca", k, m.end(), apagado, lado=m["lado"],
                     borda=m["borda"], fl=bool(m["fl"]))
            k = m.end()
        else:
            m = COMANDO.match(tex, k)
            fim = max(m.end(), k + 1)
            yield No("comando", k, fim, apagado, tex[k + 1:fim])
            if tex[k + 1:fim] == "string":
                espera[apagado] = True
            k = fim
        if tex[k - 1] == "\n":  # o comando \ seguido da quebra, o único que a inclui
            apagado, linha = False, True


def blocos(marcas):
    """Os blocos das marcas: cada marca que abre seguida da que fecha, do
    mesmo lado, sem outra marca entre as duas. A marca de código apagado
    não abre nem fecha bloco: o latexdiff comentou uma marca do texto."""
    marcas = [m for m in marcas if not m.apagado]
    for a, b in zip(marcas, marcas[1:]):
        if a.borda == "begin" and b.borda == "end" and a.lado == b.lado:
            yield Bloco(a.lado, a.fl, a.inicio, a.fim, b.inicio, b.fim)
