#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""conferir-fontes.py — confere a matriz de fontes (texto/fontes/<chave>.org,
um arquivo por chave do refs.bib, ADR 0035) contra as citações do texto
(texto/<capítulo>.org), parágrafo por parágrafo, e das definições do
glossário (texto/latex/glossario.tex), entrada por entrada.

    uso: bin/conferir-fontes.py [texto/<capítulo>.org texto/latex/glossario.tex ...]
                                [--desde REV | --todas] [--paragrafos]
         padrão: cada capítulo de texto/ e o glossário

Cada título de texto/fontes/<chave>.org é uma afirmação que a fonte
<chave> sustenta, com o link de busca para o começo do parágrafo que a
cita (file:../<capítulo>.org::começo). Lista três problemas, e sai com
código 1 se houver algum:

- citação sem entrada: o parágrafo cita uma chave, e o arquivo dela não
  tem afirmação com o link para o parágrafo;
- entrada sem citação: uma afirmação aponta para um parágrafo que não
  cita mais a chave do arquivo dela;
- link quebrado: o título não tem link de busca, o link aponta para um
  arquivo que não é capítulo nem o glossário, a busca não casa com o texto
  ou casa num título (também na linha de planejamento e na gaveta
  :PROPERTIES: dele) ou no meio de um parágrafo; o começo vale depois do
  marcador de item e de cada @@latex:...@@ e citação que abrem a frase,
  em qualquer ordem (file:../intro.org::A avaliação se faz em três, no
  parágrafo que abre por
  @@latex:\\alvotexto{intro:rodadas}@@A avaliação se faz em três), e não
  dentro deles. O parágrafo que abre com outro link entre
  colchetes, como uma sigla, leva os colchetes escapados na busca, como o
  Org os aceita: file:../comparacao.org::As \\[\\[glspl:dc\\]\\] de.

O link se procura como o Org procura um link de texto: sem diferença de
maiúsculas e com qualquer espaço ou quebra de linha entre as palavras, na
primeira ocorrência. Parágrafo é o trecho entre linhas em branco, sem os
títulos, as linhas #+, os comentários, a linha de planejamento logo depois
do título e a gaveta :PROPERTIES: dele (paragrafos_org.gaveta_do_titulo, a
que vem logo depois do título ou do planejamento); o título e o bloco
comment, src ou example fecham o trecho e ficam de fora.

No capítulo, o § da saída é o que o PDF imprime na margem
(texto/latex/paragrafos.sty), pela regra do paragrafos_org.py da skill
escrita-academica, a mesma do metricas_texto.py: §17, ou §2.3 na seção
2; "§16, lista" (ou citação, continuação) no trecho que começa no que o
PDF põe dentro do §16, e "§16, nota" (a caixa da nota inline) ou "§16,
sem recuo" no que fica depois dele, sem número; "rodapé" na definição de
nota de rodapé, a que começa na coluna 0; "sem §" no trecho sem linha
de texto marcada, o que o PDF não imprime (a prosa da seção Footnotes
fora de uma definição, a subárvore COMMENT) e a tabela e a figura, que
ele imprime sem §; e "§1.21–1.25" no trecho que tem linhas em
parágrafos que o PDF numera à parte (os itens de uma lista de definição,
o texto antes e depois de uma nota inline, também no meio da linha, e o
que começa na lista do §1 e abre o §2, "§1–2"). A citação sem entrada
leva o § da primeira citação da chave no trecho, e, no --paragrafos,
nesse trecho, cada afirmação e cada chave sem entrada levam o § de cada
citação da chave, como "§1.24 ou §1.25". No glossário, o § é a ordem da
entrada no arquivo, §1, §2 e assim por diante. Valem as citações do
org-ref (cite:,
textcite:, [[cite:chave][p. N]], várias chaves separadas por vírgula ou
ponto e vírgula, e a forma do org-ref 3 com a página de cada chave,
[[cites:&a p. N;&b p. M]]), fora de comentários.

No glossário, cada \\newglossaryentry conta como um parágrafo, até a
seguinte, o link busca pelo rótulo, sem a barra invertida
(file:../latex/glossario.tex::newglossaryentry{notacao}), e valem as
citações do LaTeX (\\cite[p. N]{chave}, \\cites[p. N]{a}[p. M]{b},
\\citeauthor{chave}, \\citeyear{chave} e os outros de PARTE_TEX,
\\footcitetext{chave}, \\apud[p. N]{a}[p. M]{b}, \\volcite{volume}{chave}),
fora dos comentários (do % depois de um número par de barras invertidas,
nenhuma ou \\\\, até o fim da linha).

A citação sem entrada se aponta, por padrão, só nos parágrafos que já têm
alguma afirmação na matriz; os parágrafos de antes dela ficam de fora.
Com --desde REV, só nos parágrafos novos ou alterados desde REV (git show
REV:<capítulo>), como os da passada antes do commit (--desde HEAD); com
--todas, em todos. Os outros dois problemas se apontam sempre no capítulo
todo.

Com --paragrafos, antes dos problemas, cada parágrafo que cita uma fonte
ou tem afirmação, na ordem do texto, com as afirmações dele embaixo (o
título e o corpo), para a leitura da passada da porta aberta; com --desde,
só os parágrafos alterados.
"""
import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

# O § que o PDF imprime na margem, pela mesma regra do metricas_texto.py.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent
                       / ".claude/skills/escrita-academica/scripts"))
import paragrafos_org  # noqa: E402

TIPO_CITACAO = (r"(?:(?:[Tt]ext|[Pp]aren|[Aa]uto|[Ff]oot|[Ss]mart|[Ff]ull|no)?"
                r"[Cc]ite[a-z]*)\*?")
# A primeira alternativa é a forma do org-ref 3 com espaço dentro do link
# ([[cites:&a p. 93;&b p. 229]]), que a segunda cortaria no primeiro espaço;
# sem espaço ([[cite:&a;&b]], [[cite:a,&b]]), a segunda lê o link inteiro.
CITACAO = re.compile(
    r"\[\[" + TIPO_CITACAO + r":((?=[^]]*&)[^]]*\s[^]]*)\](?:\[[^]]*\])?\]"
    r"|(?<![\w-])" + TIPO_CITACAO + r":(&?[\w-]+(?:[,;]&?[\w-]+)*)")
# Na forma do org-ref 3, a chave é o & no começo do trecho entre pontos e
# vírgulas ou depois do pré-texto (&a, ver &a); o & colado a uma palavra
# (P&D) é texto.
CHAVE_ORG_REF_3 = re.compile(r"(?:^|(?<=[\s;]))&([\w-]+)")
# As citações do LaTeX do glossário: o comando e os argumentos dele, cada um
# com os opcionais antes das chaves. Só os comandos de várias fontes (\cites,
# \footcitetexts, \apud) repetem o argumento: depois do \cite, o grupo seguinte
# é texto, e eles aceitam antes os parênteses do texto da lista toda. O espaço e
# a quebra de linha entre as partes não mudam o comando. O opcional pode trazer
# um ] entre chaves. O \textapud do estilo abnt fica de fora: leva duas chaves e
# nada mais, e a lista de argumentos leria como chave o texto logo depois delas.
OPCIONAIS_TEX = r"(?:\[(?:\{[^}]*\}|[^]{])*\]\s*)*"
ARGUMENTO_TEX = OPCIONAIS_TEX + r"\{[^}]*\}"
# Os comandos do biblatex e do estilo abnt que imprimem uma parte da referência
# citam a chave do primeiro argumento, como o \cite. A lista os nomeia porque
# nem todo comando com "cite" no nome cita (\AtEveryCitekey), e o que ficar fora
# dela passa sem aviso.
PARTE_TEX = r"(?:author|lastname|title|year|yearorsh|date|url|field|name|list)"
CITACAO_TEX = re.compile(
    r"\\(?![A-Za-z]*[Vv]olcite)"
    r"(?:(?:[A-Za-z]*[Cc]ites|[Ff]ootcitetexts|apud)\*?\s*(?:\([^)]*\)\s*)*("
    + ARGUMENTO_TEX + r"(?:\s*" + ARGUMENTO_TEX + r")*)"
    r"|(?:[Ff]ootcitetext|[A-Za-z]*[Cc]ite" + PARTE_TEX + r"?)\*?\s*("
    + ARGUMENTO_TEX + "))")
# No \volcite e no \volcites, cada grupo leva dois argumentos, o volume e a chave
# ou a lista de chaves, e só o segundo conta. O volume pode trazer um nível de
# chaves dentro (\volcite{\textbf{2}}{a}).
VOLUME_TEX = OPCIONAIS_TEX + r"\{(?:[^{}]|\{[^{}]*\})*\}\s*"
VOLCITE_TEX = re.compile(
    r"\\[A-Za-z]*[Vv]olcite(?:s\*?\s*(?:\([^)]*\)\s*)*("
    + VOLUME_TEX + ARGUMENTO_TEX + r"(?:\s*" + VOLUME_TEX + ARGUMENTO_TEX
    + r")*)|\*?\s*(" + VOLUME_TEX + ARGUMENTO_TEX + "))")
CHAVES_TEX = re.compile(OPCIONAIS_TEX + r"\{([^}]*)\}")
CHAVES_DEPOIS_DO_VOLUME_TEX = re.compile(VOLUME_TEX + CHAVES_TEX.pattern)
CHAVE_TEX = re.compile(r"[^,\s]+")
# O % abre comentário depois de um número par de barras: \% é o sinal, e \\ é
# a quebra de linha, que fica.
COMENTARIO_TEX = re.compile(r"(?<!\\)((?:\\\\)*)%.*")
ENTRADA_TEX = re.compile(r"\s*\\(newglossaryentry.*)")
TITULO_ORG = re.compile(r"\*+\s")
COMENTARIO = re.compile(r"\s*#(\s|$)")
PALAVRA_CHAVE = re.compile(r"\s*#\+")
BLOCO_IGNORADO = re.compile(r"\s*#\+begin_(comment|src|example)\b", re.I)
# O começo de um parágrafo, antes da primeira palavra: o marcador de item e,
# em qualquer ordem, as peças que abrem a frase, o LaTeX inline
# (@@latex:\alvotexto{x}@@, a nota de linha própria @@latex:\notaproxima{...}@@)
# e a citação ([[textcite:chave][p. N]] ou textcite:chave), que ficam fora da
# busca (entre colchetes, a citação só caberia escapada). O .*? do LaTeX passa
# das quebras de linha porque o Trecho.texto junta as linhas com espaço.
MARCADOR = re.compile(r"\s*(?:[-+]|\d+[.)])\s+")
PECA_DA_ABERTURA = re.compile(
    r"@@latex:.*?@@\s*"
    r"|\[\[[a-z]*cite[a-z]*\*?:[^]]+\](?:\[[^]]*\])?\]\s*"
    r"|[a-z]*cite[a-z]*\*?:[\w,;&-]+(?:\s+|(?=@@latex:))")
# A busca aceita os colchetes escapados com barra invertida, como o
# org-link-bracket-re do Org 9.8 (As \[\[glspl:dc\]\] de), e os desfaz como
# o org-link-unescape: cada sequência de barras antes de um colchete ou do
# fim fica com a metade das barras, arredondada para baixo.
LINK = re.compile(r"\[\[file:([^]:]+)::((?:[^][\\]|\\(?:\\\\)*[][]|\\+[^][])+)"
                  r"\](?:\[[^]]*\])?\]")
ESCAPE = re.compile(r"(\\+)(?=[][]|\Z)")


def desescapar(busca):
    """A busca de um link do Org sem os escapes, como o Org a procura."""
    return ESCAPE.sub(lambda m: m.group(1)[:len(m.group(1)) // 2], busca)


def normalizar(texto):
    """Como o Org compara o texto de um link: palavras, sem maiúsculas."""
    return " ".join(texto.split()).casefold()


def citacoes(texto):
    """(posição, chave) de cada chave citada no texto, na ordem."""
    for m in CITACAO.finditer(texto):
        if m.group(1) is not None:
            for k in CHAVE_ORG_REF_3.finditer(m.group(1)):
                yield m.start(1) + k.start(), k.group(1)
            continue
        for chave in re.split(r"[,;]", m.group(2)):
            yield m.start(2), chave.lstrip("&")


def citacoes_tex(texto):
    """(posição, chave) de cada chave citada em LaTeX, na ordem."""
    return sorted(chaves_tex(CITACAO_TEX, CHAVES_TEX, texto)
                  + chaves_tex(VOLCITE_TEX, CHAVES_DEPOIS_DO_VOLUME_TEX, texto))


def chaves_tex(comando, argumentos, texto):
    """(posição, chave) nas citações que a expressão `comando` acha; o grupo 1
    de cada casamento da expressão `argumentos` é o argumento com as chaves."""
    achadas = []
    for m in comando.finditer(texto):
        for argumento in argumentos.finditer(m.group(m.lastindex)):
            inicio = m.start(m.lastindex) + argumento.start(1)
            for chave in CHAVE_TEX.finditer(argumento.group(1)):
                achadas.append((inicio + chave.start(), chave.group()))
    return achadas


class Trecho:
    """Um parágrafo (numero >= 1) ou um título do Org (numero None). No
    capítulo, marcas são as Marca do paragrafos_org das linhas dele, de onde
    sai o § que o PDF imprime; sem elas (None), como nas entradas do
    glossário, o rótulo é o número na ordem, e o trecho do capítulo sem
    linha de texto marcada (o que o PDF não imprime, a tabela, a figura)
    sai como "sem §"."""

    def __init__(self, linha, linhas, numero, ler=citacoes, marcas=None):
        self.linha = linha
        self.numero = numero
        self.marcas = marcas
        self.legivel = " ".join(" ".join(linhas).split())
        self.texto = self.legivel.casefold()
        self.citacoes = {}  # chave -> primeira linha em que aparece
        self.posicoes = {}  # chave -> (linha, coluna) de cada citação
        # O parágrafo inteiro, e não linha a linha: o link do org-ref 3, com
        # espaços, pode quebrar de linha no meio.
        bruto = "\n".join(linhas)
        for pos, chave in ler(bruto):
            n = linha + bruto.count("\n", 0, pos)
            coluna = pos - (bruto.rfind("\n", 0, pos) + 1)
            self.citacoes.setdefault(chave, n)
            self.posicoes.setdefault(chave, []).append((n, coluna))

    @property
    def rotulo(self):
        """O § do PDF (paragrafos_org.rotulo_do_trecho): o do parágrafo, os
        do primeiro e do último que o trecho junta (os itens de uma lista
        de definição, o texto antes e depois de uma nota inline: §1.21–1.25;
        §1–2 no que começa na lista do §1 e abre o §2), ou o do parágrafo em
        que o PDF o põe (§16, lista)."""
        if not self.numero:
            return "título"
        if self.marcas is None:
            return f"§{self.numero}"
        return paragrafos_org.rotulo_do_trecho(self.marcas) or "sem §"

    @property
    def varios(self):
        """Se o trecho tem linhas em parágrafos que o PDF numera à parte,
        também no que começa na lista do §1 e abre o §2."""
        return len(paragrafos_org.paragrafos_do_trecho(self.marcas or {})) > 1

    def rotulo_na(self, linha, coluna=0):
        """O § do PDF no ponto do trecho (o da citação), ou, sem marca até
        ele, o rótulo do trecho."""
        return (paragrafos_org.rotulo_na(self.marcas or {}, linha, coluna)
                or self.rotulo)


def trechos(texto):
    """Os parágrafos e os títulos do capítulo, na ordem do arquivo."""
    saida, atual, inicio, numero, bloco = [], [], 0, 0, None
    marcas = paragrafos_org.marcas(texto)
    linhas = texto.splitlines()
    # A linha de planejamento e a :PROPERTIES: do último título, que não saem
    # e ficam fora do parágrafo seguinte.
    do_titulo = set()

    def fechar():
        nonlocal atual, numero
        if atual:
            numero += 1
            fim = inicio + len(atual)
            saida.append(Trecho(inicio, atual, numero, marcas={
                n: marcas[n] for n in range(inicio, fim) if n in marcas}))
        atual = []

    for n, linha in enumerate(linhas, 1):
        if bloco:
            if re.match(rf"\s*#\+end_{bloco}\b", linha, re.I):
                bloco = None
            continue
        if n in do_titulo:
            continue
        if m := BLOCO_IGNORADO.match(linha):
            fechar()
            bloco = m.group(1)
        elif not linha.strip():
            fechar()
        elif TITULO_ORG.match(linha):
            fechar()
            do_titulo = set(paragrafos_org.gaveta_do_titulo(linhas, n))
            if n < len(linhas) and paragrafos_org.PLANEJAMENTO.match(
                    linhas[n].strip()):
                do_titulo.add(n + 1)
            saida.append(Trecho(n, [linha.lstrip("*")], None))
            # Num trecho sem número, depois do título: a busca que casa nelas,
            # onde o Org abriria o link, cai num título, e não no parágrafo
            # seguinte; e o título continua o mesmo para o --desde quando só
            # elas mudam.
            if do_titulo:
                saida.append(Trecho(n + 1, [linhas[k - 1]
                                            for k in sorted(do_titulo)], None))
        elif COMENTARIO.match(linha) or PALAVRA_CHAVE.match(linha):
            # Linha vazia no lugar, para a contagem das linhas do Trecho.
            if atual:
                atual.append("")
            continue
        else:
            if not atual:
                inicio = n
            atual.append(linha)
    fechar()
    return saida


def entradas_do_glossario(texto):
    """As entradas do texto/latex/glossario.tex, sem os comentários e sem a barra
    invertida do comando, que o link não leva; cada uma vai até a seguinte."""
    saida, atual, inicio = [], [], 0

    def fechar():
        if atual:
            saida.append(Trecho(inicio, atual, len(saida) + 1, citacoes_tex))

    for n, linha in enumerate(texto.splitlines(), 1):
        # Sem o comentário, a linha fica no lugar, para a contagem das linhas.
        linha = COMENTARIO_TEX.sub(r"\1", linha)
        if m := ENTRADA_TEX.match(linha):
            fechar()
            inicio, atual = n, [m.group(1)]
        elif atual:
            atual.append(linha)
    fechar()
    return saida


class Afirmacao:
    """Um título de texto/fontes/<chave>.org e o corpo embaixo dele."""

    def __init__(self, nome, linha, chave, titulo, pasta=None):
        self.nome, self.linha, self.chave = nome, linha, chave
        m = LINK.search(titulo)
        self.arquivo, self.busca = ((m.group(1), desescapar(m.group(2)))
                                    if m else (None, None))
        # O capítulo do link, resolvido como o Org o resolve: a partir da
        # pasta do arquivo da matriz; sem a pasta, fica sem destino.
        self.destino = (os.path.realpath(Path(pasta, self.arquivo))
                        if self.arquivo and pasta else None)
        # A página e o rótulo depois do link (", p. 7", " (estado)").
        self.resto = titulo[m.end():].rstrip() if m else titulo
        self.corpo = []


def matriz(texto, chave, nome, pasta=None):
    """As afirmações de um arquivo da matriz, na ordem dele."""
    saida = []
    for n, linha in enumerate(texto.splitlines(), 1):
        if re.match(r"\*\s", linha):
            saida.append(Afirmacao(nome, n, chave, linha, pasta))
        elif saida:
            saida[-1].corpo.append(linha)
    for a in saida:
        while a.corpo and not a.corpo[-1].strip():
            a.corpo.pop()
    return saida


def comecos(texto):
    """As posições do texto em que a busca cai no começo do parágrafo: o
    começo dele e o fim do marcador de item e de cada peça da abertura. A
    busca que cai dentro de uma peça, como as palavras de uma nota de linha
    própria, cai no meio do parágrafo."""
    pos = m.end() if (m := MARCADOR.match(texto)) else 0
    saida = {0, pos}
    while m := PECA_DA_ABERTURA.match(texto, pos):
        pos = m.end()
        saida.add(pos)
    return saida


def localizar(busca, partes):
    """O trecho onde a busca cai primeiro e se cai no começo dele."""
    alvo = normalizar(busca)
    for trecho in partes:
        i = trecho.texto.find(alvo)
        if i >= 0:
            return trecho, i in comecos(trecho.texto)
    return None, False


class Capitulo:
    """O resultado da conferência de um capítulo, com as afirmações cujo
    link aponta para ele."""

    def __init__(self, nome, texto, afirmacoes, anterior=None, todas=False,
                 partir=trechos):
        self.nome = nome
        self.partes = partir(texto)
        self.paragrafos = [t for t in self.partes if t.numero]
        self.problemas = []  # (tipo, arquivo, linha, mensagem)
        self.do_trecho = {}  # id(trecho) -> [Afirmacao]
        self.alterados = None
        if anterior is not None:
            antigos = {t.texto for t in partir(anterior)}
            self.alterados = {id(t) for t in self.partes
                              if t.texto not in antigos}

        for a in afirmacoes:
            alvo, no_comeco = localizar(a.busca, self.partes)
            if alvo is None:
                self.problema("link", a, f"«{a.busca}» não casa com o texto")
            elif not alvo.numero or not no_comeco:
                onde = "num título" if not alvo.numero else "no meio do parágrafo"
                self.problema("link", a, f"«{a.busca}» cai {onde} "
                              f"({nome}:{alvo.linha}, {alvo.rotulo})")
            else:
                self.do_trecho.setdefault(id(alvo), []).append(a)
                if a.chave not in alvo.citacoes:
                    self.problema("entrada", a,
                                  f"{alvo.rotulo} {a.chave}, que o parágrafo "
                                  f"({nome}:{alvo.linha}) não cita")

        for trecho in self.partes:
            if not self.na_conferencia(trecho, todas):
                continue
            for chave in self.sem_entrada(trecho):
                linha, coluna = trecho.posicoes[chave][0]
                self.problemas.append((
                    "citacao", nome, linha,
                    f"{trecho.rotulo_na(linha, coluna)} {chave}"))

    def problema(self, tipo, afirmacao, mensagem):
        self.problemas.append((tipo, afirmacao.nome, afirmacao.linha,
                               mensagem))

    @property
    def n_alterados(self):
        """Os parágrafos alterados desde --desde, ou None sem ele."""
        if self.alterados is None:
            return None
        return sum(id(t) in self.alterados for t in self.paragrafos)

    def na_conferencia(self, trecho, todas):
        if self.alterados is not None:
            return id(trecho) in self.alterados
        return todas or id(trecho) in self.do_trecho

    def sem_entrada(self, trecho):
        registradas = {a.chave for a in self.do_trecho.get(id(trecho), ())}
        return [c for c in trecho.citacoes if c not in registradas]

    def paragrafos_lidos(self):
        """Cada trecho com citação ou afirmação, e as afirmações dele, na
        ordem das citações."""
        for trecho in self.partes:
            afirmacoes = self.do_trecho.get(id(trecho), [])
            if not (trecho.citacoes or afirmacoes):
                continue
            if self.alterados is not None and id(trecho) not in self.alterados:
                continue
            ordem = list(trecho.citacoes)
            afirmacoes = sorted(afirmacoes, key=lambda a: (
                ordem.index(a.chave) if a.chave in ordem else len(ordem)))
            yield trecho, afirmacoes


def ler_matriz(pasta, nomear=str):
    """Todas as afirmações de pasta/*.org."""
    return [a for caminho in sorted(Path(pasta).glob("*.org"))
            for a in matriz(caminho.read_text(), caminho.stem,
                            nomear(caminho), pasta)]


TIPOS = [("citacao", "Citações sem entrada na matriz"),
         ("entrada", "Entradas da matriz sem citação no texto"),
         ("link", "Links quebrados na matriz")]


def imprimir_problemas(problemas):
    for tipo, cabecalho in TIPOS:
        deste = [p for p in problemas if p[0] == tipo]
        if deste:
            print(f"\n  {cabecalho} ({len(deste)}):")
            for _, arquivo, linha, mensagem in deste:
                print(f"    {arquivo}:{linha}: {mensagem}")


def imprimir_paragrafos(cap):
    for trecho, afirmacoes in cap.paragrafos_lidos():
        comeco = trecho.legivel if len(trecho.legivel) <= 60 \
            else trecho.legivel[:60] + "…"
        print(f"{cap.nome}:{trecho.linha}: {trecho.rotulo} «{comeco}»")

        def onde(chave):
            """O § de cada citação da chave no trecho que junta parágrafos
            do PDF; a afirmação não diz qual delas sustenta, e a chave
            citada em dois itens leva os dois."""
            if not trecho.varios or chave not in trecho.citacoes:
                return ""
            rotulos = dict.fromkeys(trecho.rotulo_na(n, c)
                                    for n, c in trecho.posicoes[chave])
            return f" ({' ou '.join(rotulos)})"

        for a in afirmacoes:
            nota = ("" if a.chave in trecho.citacoes
                    else " — o parágrafo não cita")
            print(f"  {a.nome}:{a.linha}: {a.chave}{a.resto}"
                  f"{onde(a.chave)}{nota}")
            for linha in a.corpo:
                print(f"    {linha}")
        for chave in cap.sem_entrada(trecho):
            print(f"  {chave}{onde(chave)}: sem entrada")
        print()


def relativo(caminho):
    """O caminho a partir da raiz do repositório em que ele está."""
    caminho = os.path.abspath(caminho)
    raiz = subprocess.run(
        ["git", "-C", os.path.dirname(caminho), "rev-parse", "--show-toplevel"],
        capture_output=True, text=True).stdout.strip()
    return os.path.relpath(caminho, raiz) if raiz else caminho


def texto_em(rev, caminho):
    """O capítulo na revisão rev, ou "" se ele não existia lá."""
    pasta = os.path.dirname(os.path.abspath(caminho))
    r = subprocess.run(
        ["git", "-C", pasta, "show", f"{rev}:./{os.path.basename(caminho)}"],
        capture_output=True, text=True, env={**os.environ, "LC_ALL": "C"})
    if r.returncode and "exists on disk, but not in" not in r.stderr \
            and "does not exist in" not in r.stderr:
        sys.exit(f"conferir-fontes: git show {rev}: {r.stderr.strip()}")
    return r.stdout if r.returncode == 0 else ""


def pasta_da_matriz(capitulo):
    """texto/fontes, vista do capítulo ou de texto/latex/glossario.tex."""
    pai = Path(os.path.abspath(capitulo)).parent
    return os.path.realpath(pai.parent / "fontes"
                            if e_glossario(capitulo) else pai / "fontes")


def e_glossario(caminho):
    return Path(caminho).name == "glossario.tex"


def main():
    raiz = subprocess.run(["git", "rev-parse", "--show-toplevel"],
                          capture_output=True, text=True).stdout.strip() or "."
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("capitulos", nargs="*")
    quais = ap.add_mutually_exclusive_group()
    quais.add_argument("--desde", metavar="REV")
    quais.add_argument("--todas", action="store_true")
    ap.add_argument("--paragrafos", action="store_true")
    args = ap.parse_args()

    capitulos = args.capitulos or [
        str(c) for c in sorted(Path(raiz, "texto").glob("*.org"))]
    if not capitulos:
        sys.exit("conferir-fontes: nenhum capítulo em texto/")
    if not args.capitulos and Path(raiz, "texto/latex/glossario.tex").exists():
        capitulos.append(str(Path(raiz, "texto/latex/glossario.tex")))

    por_pasta = {}  # pasta da matriz -> [Afirmacao]
    for capitulo in capitulos:
        pasta = pasta_da_matriz(capitulo)
        if pasta not in por_pasta:
            por_pasta[pasta] = ler_matriz(pasta, relativo)
    afirmacoes = [a for lista in por_pasta.values() for a in lista]
    destinos = {os.path.realpath(c) for c in capitulos}

    total = 0
    for capitulo in capitulos:
        nome = relativo(capitulo)
        destino = os.path.realpath(capitulo)
        deste = [a for a in afirmacoes if a.destino == destino]
        anterior = texto_em(args.desde, capitulo) if args.desde else None
        partir = entradas_do_glossario if e_glossario(capitulo) else trechos
        cap = Capitulo(nome, Path(capitulo).read_text(), deste, anterior,
                       args.todas, partir)
        if args.paragrafos:
            imprimir_paragrafos(cap)
        total += len(cap.problemas)
        resumo = f"{nome}: {len(cap.paragrafos)} parágrafos"
        if cap.n_alterados is not None:
            resumo += f", {cap.n_alterados} alterados desde {args.desde}"
        resumo += f", {len(deste)} afirmações"
        print(resumo + (f"; {len(cap.problemas)} problemas" if cap.problemas
                        else "; matriz em dia"))
        imprimir_problemas(cap.problemas)
        if cap.problemas:
            print()

    # Os títulos que não apontam para capítulo nenhum. Com capítulos na
    # linha de comando, o link para outro capítulo que existe fica para a
    # conferência dele.
    soltas = []
    for a in afirmacoes:
        if a.busca is None:
            soltas.append(("link", a.nome, a.linha,
                           "título sem link de busca para o parágrafo"))
        elif a.destino not in destinos and (
                not args.capitulos or not os.path.exists(a.destino)):
            soltas.append(("link", a.nome, a.linha,
                           f"aponta para {a.arquivo}, que não é capítulo"))
    if soltas:
        print(f"texto/fontes/: {len(soltas)} afirmações fora dos capítulos")
        imprimir_problemas(soltas)
        print()
    return 1 if total or soltas else 0


if __name__ == "__main__":
    sys.exit(main())
