# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""saida_do_latexdiff.py — a leitura da saída do latexdiff comum aos
filtros de bin/ (bin/latexdiff-tcc.sh): por ora, o código em linha
(\\verb, \\Verb, \\lstinline, \\mintinline), que o
bin/figura-no-latexdiff.py reconhecia e os outros filtros pediam a ele.

    from saida_do_latexdiff import VERB
"""
import dataclasses
import re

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
