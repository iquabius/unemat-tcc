#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Sugere o :largura de cada par lado a lado: a largura da coluna (a), em
caracteres do código, com que o Código fica mais baixo.

    bin/largura-do-par.py [--de 20] [--ate 76] [--passo 1] [--todas] [CAPITULO.tex ...]

Sem capítulo, lê os texto/latex/*.tex exportados. Compila, no LuaLaTeX e
com o preâmbulo do texto/latex/tcc.tex, cada par (o ladoalado do
texto/latex/src_code.sty) com a coluna (a) em cada largura da faixa e
com as colunas iguais, mede a altura do bloco numa caixa e imprime, por
par, a largura natural de cada coluna (a da maior linha), a altura com
as colunas iguais, a com a largura que o par já tem, quando ela cabe e
não passa do teto da faixa, e as larguras da menor altura, em sequências
de larguras vizinhas na faixa medida. A largura que não deixa espaço à
coluna (b) (o \\ladoalado@larguras do src_code.sty), também com o vão
largo que o par ganharia no PDF do latexdiff se a (b) fosse uma listagem
que o filtro pinta (conferido em todo par), contado com os algarismos da
exportação (o filtro pode contar mais nos números de antes), fica fora
da medida; a altura se mede com o vão estreito, o do PDF sem o
latexdiff. Também no par de (b) que não muda, a medida perde assim as
larguras em que a (b) só caberia com o vão estreito, onde ela ficaria
com no máximo a diferença entre os dois vãos para o código: uma coluna
de números com os algarismos da exportação e mais duas larguras de
algarismo, uns três caracteres do código com dois algarismos; o
readme.org diz quanto e por que elas não se medem à parte. O par vem
pelo rótulo do Código, o #+NAME do bloco ladoalado, onde o :largura vai
(readme.org, "Duas listagens lado a lado"); sem ele, pelo rótulo da
coluna (a); sem os dois, pelo capítulo e pela ordem dele. Com --todas,
imprime também a altura de cada largura medida. O par em que uma
referência cruzada roda na medida, como num título de coluna, ganha um
aviso: a medida a imprime como ??, e a altura vale para esse texto.

A menor altura não é sempre a melhor escolha: a coluna estreitada além
da largura natural pode partir as linhas dela nos pontos de quebra do
\\setminted, e a escolha é do autor. A largura do :largura vai escrita
no texto, e por isso o PDF do latexdiff sai com a mesma coluna (a): a
compilação não escolhe a largura; a (b) fica com o que sobra do vão
largo do par com a listagem do filtro na (b).
"""
import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import NamedTuple

from saida_do_latexdiff import DOCUMENTO, Leitura, depois_das_opcoes

LATEX = Path(__file__).resolve().parent.parent / "texto" / "latex"

INICIO = re.compile(r"\\begin\{ladoalado\}(?:\[(?P<digitos>\d+)\])?(?:\[(?P<largura>\d+)\])?")
FIM = "\\end{ladoalado}"
# A linha da legenda logo antes do \begin{ladoalado}, como a exportação
# a escreve: o \caption, o título curto, que se lê contadas as chaves,
# com o ] de dentro delas, e o rótulo na frente do título.
LEGENDA = "\\caption"
ROTULO = re.compile(r"\{\\label\{(?P<rotulo>[^}]*)\}[^\n]*\n")
# A língua do minted, depois das opções, e a quebra antes do código.
LINGUA = re.compile(r"\{([^}]*)\}\n")
# Quantos caracteres do fim do stdout e do stderr do latexmk que falha
# vão à mensagem de erro: o erro do LaTeX fica no fim.
FIM_DO_STDOUT = 2000
FIM_DO_STDERR = 1000
# A maior largura da faixa, em caracteres: no TCC, a coluna (a) deixa de
# caber acima de uns 80, e muito acima disso a conta dela no
# \ladoalado@larguras passa do maior comprimento do TeX, de quase
# 16384pt, e aborta a compilação antes do \ifdim que salta a medida.
TETO_DA_FAIXA = 200
# O caminho da pasta temporária, que vai no \input do corpo de cada par,
# só com os alfanuméricos do \w do Python, de qualquer escrita, o _, o .,
# o -, a / e o espaço sozinho entre dois deles. No caminho, compilaram o
# espaço, o ç e o ã; com o #, a compilação falhou, com dois espaços
# seguidos o TeX procurou o documento com um só, e o latexmk recusa a
# aspa sem par, o % e o ~.
CAMINHO_DO_INPUT = re.compile(r"[\w./-]+(?: [\w./-]+)*")
# O documento de medida não tem os rótulos do TCC, e uma referência
# cruzada que roda no corpo de um par sai como ??, numa largura que não
# é a do PDF. Cada comando de referência, copiado e redefinido depois do
# \begin{document}, escreve só no log (o \wlog, e não o terminal, que
# iria à mensagem de erro da compilação) o par em que rodou, com a
# estrela quando a tem, e segue como era, também \protected, como os do
# hyperref, que o \edef de um título deixa sem expandir (o
# \DeclareRobustCommand o expandiria até o \@ifstar, que não roda num
# \edef); o que o preâmbulo não define,
# como o \cref e o \Cref sem o cleveref, passa a imprimir o ??, com a
# estrela ou sem ela (os dois ramos do \medida@semrotulo são o mesmo: ele
# só come a estrela que a redefinição lhe repassa), em vez de parar a
# compilação. Quem decide se a
# referência roda é o TeX: o comentário, o código (que a roda no
# $...$ do mathescape do \setminted), o argumento opcional do
# \linhadocodigo da unemat-comp.cls (que, ausente ou vazio, chama o
# \ref*) e o que mais a lê. O \eqref, que chama o \ref, diz os dois.
REFERENCIAS_NO_LOG = r"""\newcommand\medida@aviso[1]{\wlog{REFERENCIA \medida@par\space#1}}%
\newcommand\medida@semrotulo{\@ifstar\medida@semrotulo@\medida@semrotulo@}%
\newcommand\medida@semrotulo@[1]{\textbf{??}}%
\newcommand\medida@referencia[1]{%
  \expandafter\providecommand\csname #1\endcsname{\medida@semrotulo}%
  \expandafter\NewCommandCopy\csname medida@#1\expandafter\endcsname\csname #1\endcsname
  \expandafter\protected\expandafter\def\csname #1\endcsname{%
    \@ifstar{\medida@aviso{#1*}\csname medida@#1\endcsname*}%
            {\medida@aviso{#1}\csname medida@#1\endcsname}}}%
\medida@referencia{ref}\medida@referencia{pageref}\medida@referencia{eqref}%
\medida@referencia{autoref}\medida@referencia{nameref}%
\medida@referencia{cref}\medida@referencia{Cref}%
\def\medida@par{}%"""


class Codigo(NamedTuple):
    """Um minted do par."""
    opcoes: str  # com os colchetes, ou vazio
    lingua: str
    codigo: str  # até o começo da linha do \end{minted}


class Par(NamedTuple):
    """Um par lado a lado do .tex."""
    rotulo: str
    digitos: int  # os algarismos dos números, o 1º argumento do ladoalado
    largura: int | None  # o :largura, o 2º argumento, ou None
    # O comprimento da maior linha de cada código, em caracteres, ou 0 no
    # código vazio.
    naturais: list[int]
    # O trecho do corpo do ladoalado antes de cada código e o que sobra
    # depois do último, sem o [rótulo] do \colunadecodigo nem as linhas do
    # \listagemalvo na forma que a exportação escreve.
    fatias: list[str]
    codigos: list[Codigo]


def pares(tex, capitulo="tex"):
    """Os pares (Par) do .tex. O ladoalado e os minted vêm do Leitura de
    bin/saida_do_latexdiff.py; o docstring do módulo diz como ele separa
    o código, o comentário e o código apagado, e o pares() toma só o
    ladoalado e os minted fora do código apagado, na ordem."""
    leitura = Leitura(tex)
    for ordem, a in enumerate(leitura.ambientes("ladoalado", apagado=False), 1):
        m = INICIO.match(tex, a.inicio)
        fim = a.fim - len(FIM)
        literais = [n for n in leitura.nos
                    if n.tipo == "literal" and n.nome == "minted" and not n.apagado
                    and m.end() <= n.inicio < fim]
        codigos, fatias, k = [], [], m.end()
        for n in literais:
            # As opções contadas as chaves, com o ] de dentro delas.
            abre = n.inicio + len("\\begin{minted}")
            fecha = depois_das_opcoes(tex, abre)
            lingua = fecha is not None and LINGUA.match(tex, fecha, n.fim)
            if not lingua:
                sys.exit(f"largura-do-par: o minted do par {capitulo}:{ordem} não tem a"
                         " forma da exportação, \\begin{minted}[...]{língua} e a quebra")
            # O código vai até o começo da linha do \end{minted}, sem o
            # recuo dele, que o LaTeX não lê como código e que viraria uma
            # linha a mais. No minted vazio, a quebra da LINGUA é a que
            # vem antes do \end{minted}, e o código fica vazio.
            linha_do_fim = tex.rindex("\n", 0, tex.rindex("\\end{minted}", 0, n.fim)) + 1
            codigo = tex[lingua.end():linha_do_fim]
            codigos.append(Codigo(tex[abre:fecha], lingua.group(1), codigo))
            fatias.append(tex[k:n.inicio])
            k = n.fim
        fatias.append(tex[k:fim])
        anterior = tex.rfind("\n", 0, max(a.inicio - 1, 0)) + 1
        curto = (depois_das_opcoes(tex, anterior + len(LEGENDA))
                 if tex.startswith(LEGENDA, anterior) else None)
        legenda = curto is not None and ROTULO.fullmatch(tex, curto, a.inicio)
        coluna_a = re.search(r"\\colunadecodigo\[([^]]*)\]", fatias[0])
        rotulo = (legenda and legenda.group("rotulo")) or (coluna_a and coluna_a.group(1)) \
            or f"{capitulo}:{ordem}"
        naturais = [max((len(linha) for linha in c.codigo.splitlines()), default=0)
                    for c in codigos]
        fatias = [re.sub(r"\\def\\listagemalvo\{[^}]*\}%\n|\\let\\listagemalvo\\undefined\n",
                         "", re.sub(r"\\colunadecodigo\[[^]]*\]", r"\\colunadecodigo", f))
                  for f in fatias]
        digitos = int(m.group("digitos") or 2)
        largura = int(m.group("largura")) if m.group("largura") else None
        yield Par(rotulo, digitos, largura, naturais, fatias, codigos)


def preambulo_do_tcc():
    """O texto/latex/tcc.tex até o \\begin{document}."""
    tex = (LATEX / "tcc.tex").read_text(encoding="utf-8")
    m = DOCUMENTO.search(tex)
    if not m:
        sys.exit("largura-do-par: o texto/latex/tcc.tex não tem o \\begin{document}")
    return tex[:m.start()]


def documento(lista, larguras, pasta):
    """O documento que mede cada par da LISTA com as colunas iguais (que
    imprime também a largura da coluna (a), em sp), com a largura que ele
    tem e com cada uma das LARGURAS, e os arquivos dos corpos dos pares,
    {nome: corpo}, que o documento lê da PASTA. Cada medida vai num
    listing, como o Código. A largura que não cabe salta a medida dentro
    de um \\ifdim, e o corpo do par, com os minted, vai num arquivo, lido
    pelo \\input: o trecho pulado traz só o \\input, e não o que o TeX
    leria ao pular, como o \\fi de um \\string\\fi num título, e o corpo
    não passa por argumento de macro, que estragaria um minted ou um
    verbatim. No log, o par vem pela ordem na LISTA (p0, p1...), e não
    pelo rótulo, que dois capítulos podem repetir. O preâmbulo é o do
    texto/latex/tcc.tex, com as cores e os comandos que as opções de um
    minted podem citar."""
    partes = [
        preambulo_do_tcc().rstrip("\n"),
        "\\newsavebox{\\caixapar}",
        "\\begin{document}",
        "\\makeatletter",
        REFERENCIAS_NO_LOG,
        # O caractere no tamanho do código (o \codigo@tamanho do
        # src_code.sty), como o \ladoalado@larguras o conta.
        "\\settowidth{\\dimen0}{\\codigo@tamanho\\ttfamily 0}",
        "\\typeout{CARACTERE \\number\\dimen0}",
    ]
    arquivos = {}
    for p, par in enumerate(lista):
        corpo = par.fatias[0]
        for c, depois in zip(par.codigos, par.fatias[1:]):
            # O \end{minted} no começo de uma linha.
            fim = "\n" if c.codigo and not c.codigo.endswith("\n") else ""
            corpo += (f"\\begin{{minted}}{c.opcoes}{{{c.lingua}}}\n{c.codigo}{fim}"
                      "\\end{minted}" + depois)
        nome = f"par{p}.tex"
        arquivos[nome] = corpo
        # O :largura do texto acima do teto da faixa fica de fora, como o
        # --ate: muito acima do teto, a conta estouraria. O relatório diz
        # que ele não cabe.
        digitos, largura = par.digitos, par.largura
        escrita = {largura} if largura and largura <= TETO_DA_FAIXA else set()
        tentativas = [None, *sorted(set(larguras) | escrita)]
        partes.append(f"\\def\\medida@par{{p{p}}}%")
        for k in tentativas:
            opcao = "" if k is None else f"[{k}]"
            # Com as colunas iguais, a largura da (a) sem a folga do fundo,
            # fora do ladoalado, que no Código começa direto na coluna (a).
            # Ela e o caractere vão ao log em sp, inteiros, para a divisão
            # não depender do arredondamento dos pontos.
            iguais = ([f"\\typeout{{IGUAIS p{p}"
                       " \\number\\dimexpr\\ladoalado@cola-\\ladoalado@moldura\\relax}"]
                      if k is None else [])
            partes += [
                f"\\ladoalado@larguras{{{digitos}}}{{{k or ''}}}%",
                *iguais,
                # A (b) tem de caber também com o vão largo do PDF do
                # latexdiff, que o par ganha quando a (b) muda.
                "\\ladoalado@largotrue"
                f"\\ladoalado@larguras{{{digitos}}}{{{k or ''}}}"
                "\\ladoalado@largofalse%",
                "\\ifdim\\ladoalado@colb>\\ladoalado@moldura",
                # Dentro do listing, com a entrelinha simples do flutuante
                # (setspace) e o \listagem@semlista (unemat-comp.cls), a
                # caixa mede o par como o Código.
                "\\begin{listing}[H]",
                "\\begin{lrbox}{\\caixapar}\\begin{minipage}{\\linewidth}",
                # O corpo se lê com o @ fora das letras, como no capítulo: um
                # \LaTeX@ do título seria, com o \makeatletter, um comando só.
                f"\\begin{{ladoalado}}[{digitos}]{opcao}\\makeatother"
                f"\\input{{{pasta}/{nome}}}\\makeatletter\\end{{ladoalado}}",
                "\\end{minipage}\\end{lrbox}",
                f"\\typeout{{MEDIDA p{p} {k or 0}"
                " \\the\\dimexpr\\ht\\caixapar+\\dp\\caixapar\\relax}",
                "\\end{listing}",
                "\\fi",
            ]
    partes.append("\\end{document}")
    return "\n".join(partes) + "\n", arquivos


def pontos(valor):
    return float(valor.removesuffix("pt"))


def medidas(log):
    """Do log: a largura de um caractere e a da coluna (a) com as colunas
    iguais por par, as duas em sp, as alturas por par, em pontos
    ({largura ou 0: altura}), e as referências que rodaram em cada par,
    sem repetir, na ordem do log ({par: [nome, ...]})."""
    caractere = re.search(r"^CARACTERE (\d+)$", log, re.M)
    if not caractere:
        sys.exit("largura-do-par: o log da compilação não traz a medida do caractere")
    iguais = {r: int(v) for r, v in re.findall(r"^IGUAIS (\S+) (\d+)$", log, re.M)}
    alturas = {}
    for rotulo, k, altura in re.findall(r"^MEDIDA (\S+) (\d+) (\S+)$", log, re.M):
        alturas.setdefault(rotulo, {})[int(k)] = pontos(altura)
    referencias = {}
    for rotulo, nome in re.findall(r"^REFERENCIA (\S+) (\S+)$", log, re.M):
        referencias.setdefault(rotulo, {})[nome] = None
    return (int(caractere.group(1)), iguais, alturas,
            {r: list(nomes) for r, nomes in referencias.items()})


def menores(alturas):
    """A menor altura entre as larguras medidas (fora a das colunas
    iguais, a 0) e as larguras com ela, em sequências de larguras
    vizinhas entre as medidas: [(primeira, última), ...]. Duas larguras
    com a menor altura e uma mais alta entre elas são duas sequências."""
    medidas_k = sorted((k, h) for k, h in alturas.items() if k)
    menor = min(h for _, h in medidas_k)
    sequencias, aberta = [], None
    for k, h in medidas_k:
        if h == menor:
            aberta = [k, k] if aberta is None else [aberta[0], k]
        elif aberta is not None:
            sequencias.append(tuple(aberta))
            aberta = None
    if aberta is not None:
        sequencias.append(tuple(aberta))
    return menor, sequencias


def relatorio(lista, caractere, iguais, alturas, referencias, larguras, todas=False,
              passo=1):
    linhas = []
    for p, par in enumerate(lista):
        # O log nomeia o par pela ordem na lista (documento()).
        h = alturas[f"p{p}"]
        base = h[0]
        largura = par.largura
        linhas.append(par.rotulo)
        linhas.append("  naturais: " + ", ".join(
            f"({chr(ord('a') + i)}) {n}" for i, n in enumerate(par.naturais)) + " caracteres")
        # Os caracteres que cabem inteiros, e não o arredondado: com 39,6,
        # a linha de 40 já quebra.
        linhas.append(f"  iguais: (a) com {iguais[f'p{p}'] // caractere} caracteres,"
                      f" {base:.0f}pt")
        if largura:
            atual = f"{h[largura]:.0f}pt" if largura in h else "não cabe"
            linhas.append(f"  atual: :largura {largura}, {atual}")
        na_faixa = {k: v for k, v in h.items() if k in larguras}
        if na_faixa:
            menor, sequencias = menores(na_faixa)
            texto = ", ".join(str(a) if a == b else f"{a} a {b}" for a, b in sequencias)
            de_tanto = f", medidas de {passo} em {passo}" if passo > 1 else ""
            if menor < base:
                linhas.append(f"  menor: {menor:.0f}pt ({100 * (base - menor) / base:.0f}%"
                              f" abaixo das iguais), com :largura {texto}{de_tanto}")
            else:
                linhas.append(f"  menor: as colunas iguais; nenhuma largura da faixa fica"
                              f" abaixo delas (a melhor, {menor:.0f}pt, com :largura"
                              f" {texto}{de_tanto})")
        else:
            linhas.append("  menor: nenhuma largura da faixa cabe no par")
        fora = [k for k in larguras if k not in h]
        if fora:
            linhas.append(f"  não cabem: a partir de :largura {min(fora)}")
        if todas:
            linhas.append("  " + " ".join(f"{k}:{v:.0f}" for k, v in sorted(h.items()) if k))
        if nomes := referencias.get(f"p{p}"):
            linhas.append("  aviso: a medida, sem os rótulos do TCC, imprime como ?? o que"
                          " rodou de " + ", ".join(f"\\{n}" for n in nomes))
    return "\n".join(linhas)


def compilar(lista, larguras):
    """Compila o documento das medidas na texto/latex/, com o latexmkrc
    do TCC, e devolve o log. O LaTeX roda no host pelo
    distrobox-host-exec quando não está no container; o diretório
    temporário fica na pasta de usuário, que o host e o container
    enxergam no mesmo caminho."""
    cache = Path.home() / ".cache"
    if not CAMINHO_DO_INPUT.fullmatch(str(cache)):
        sys.exit(f"largura-do-par: o caminho {cache} tem um caractere fora dos"
                 " alfanuméricos, do _, do ., do -, da / e do espaço sozinho, e o \\input do"
                 " corpo dos pares pode não o ler")
    if shutil.which("latexmk"):
        host = []
    elif shutil.which("distrobox-host-exec"):
        host = ["distrobox-host-exec"]
    else:
        sys.exit("largura-do-par: sem latexmk nem distrobox-host-exec")
    cache.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=cache, prefix="largura-do-par-") as tmp:
        doc, arquivos = documento(lista, larguras, tmp)
        (Path(tmp) / "largura.tex").write_text(doc, encoding="utf-8")
        for nome, codigo in arquivos.items():
            (Path(tmp) / nome).write_text(codigo, encoding="utf-8")
        r = subprocess.run(
            host + ["sh", "-c", 'cd "$1" && exec latexmk -lualatex -pvc- '
                    '-view=none -outdir="$2" -auxdir="$2" -interaction=nonstopmode '
                    '-halt-on-error "$2/largura.tex"', "sh", str(LATEX), tmp],
            capture_output=True, text=True)
        log = Path(tmp) / "largura.log"
        if r.returncode != 0 or not log.exists():
            sys.exit("largura-do-par: a compilação falhou:\n"
                     f"{r.stdout[-FIM_DO_STDOUT:]}{r.stderr[-FIM_DO_STDERR:]}")
        return log.read_text(encoding="utf-8", errors="replace")


def main():
    args = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    args.add_argument("capitulos", nargs="*", type=Path)
    args.add_argument("--de", type=int, default=20)
    args.add_argument("--ate", type=int, default=76)
    args.add_argument("--passo", type=int, default=1)
    args.add_argument("--todas", action="store_true")
    a = args.parse_args()
    if a.de < 1 or a.passo < 1 or a.ate < a.de or a.ate > TETO_DA_FAIXA:
        args.error(f"a faixa pede 1 <= --de <= --ate <= {TETO_DA_FAIXA} e --passo >= 1")
    capitulos = a.capitulos or sorted(LATEX.glob("*.tex"))
    lista = [p for c in capitulos for p in pares(c.read_text(encoding="utf-8"), c.stem)]
    if not lista:
        sys.exit("largura-do-par: nenhum ladoalado nos capítulos")
    larguras = list(range(a.de, a.ate + 1, a.passo))
    print(relatorio(lista, *medidas(compilar(lista, larguras)), larguras, a.todas, a.passo))


if __name__ == "__main__":
    main()
