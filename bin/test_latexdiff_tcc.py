#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Testes do bin/latexdiff-tcc.sh, com o latexdiff, o pdflatex e o
LuaLaTeX do TeX Live: os do PATH, quando o latexdiff e o pdflatex estão
nele, e senão os do host, pelo distrobox-host-exec. Num host sem o
latexdiff e sem o pdflatex, os testes são pulados.

O primeiro caso vem da introdução de 2026-10-15, reduzido: um parágrafo com
\\emph{inside-out} apagado inteiro e, no seguinte, a frase do \\emph{Observer
Pattern} reescrita. O latexdiff 1.4.0 casava a abertura do \\emph{inside-out}
com a do \\emph{Observer Pattern}, e o \\emph passava a cobrir o \\par entre
eles ("Paragraph ended before \\text@command was complete"). O segundo é o
\\emph com \\footnote do prog.tex (hoje o modelos.tex), que não pode ir
inteiro para o \\DIFdel.
O terceiro é um \\emph mais longo que a linha, apagado: dentro do \\sout, ele
tem de quebrar entre as palavras, sem sair pela margem. O quarto é uma
figura em TikZ com um nó alterado: sem o tikzpicture no PICTUREENV, o
latexdiff marca dentro do nó (nesta figura mínima o pdflatex ainda
compila; na figura da cadeia, em 2026-10-24, parou com "A node must have
a (possibly empty) label text"); com ele, a figura velha sai comentada e
a nova inteira, e o bin/figura-no-latexdiff.py mostra as duas, com a palavra
trocada pintada em cada uma. O FiguraConferidaNoLuaLaTeX e o
FiguraConferidaNoPdflatex conferem a figura velha no motor do PDF.
Seguem a mesma figura inteira acrescentada e apagada, cada uma na
moldura dela, duas figuras trocadas no mesmo float, que o latexdiff põe
num bloco só, e uma figura trocada fora de float, sem as marcas FL. Os
sete seguintes são figuras que o filtro tem de devolver como estavam, ou
quase, para o .tex compilar: a velha que usa um estilo TikZ que a nova
tirou do preâmbulo, sem e com o minted do TCC, que pede o shell escape
na compilação de teste, a pintada no argumento de cor de um comando do
documento, a de dentro da matemática, a que aloca um comprimento, que só
compila uma vez, a do argumento do \\textbf e a cujo \\newlength saiu
dela. O RotuloTrocadoNaLegenda é a figura que trocou de rótulo, como a
listagem do latexdiff ao vivo: no texto apagado, a referência ao rótulo
que saiu mostra o nome dele, e a ao que continua, o número; fora dele, a
referência indefinida continua "??", no LuaLaTeX e no pdflatex.
O EnunciadoDaPerguntaMudado é a QP1 reescrita em 90f17217, com
o \\glspl no enunciado do \\pergunta. O GlossarioMudado é um verbete
do glossário com outra descrição e outro que saiu junto do uso dele,
que o bin/glossario-no-latexdiff.py marca no lugar do
\\loadglsentries, e a marca chama o \\dif@abre e o
\\dif@fecha do bin/anotar-latexdiff.py. O GlossarioDescricaoNoTexto
compila nos dois motores o \\glsdesc do corpo, que imprime a descrição
marcada fora da lista do glossário. O GlossarioQueContinua compila
uma descrição nova que passa à página seguinte com o preâmbulo do montar
dele, e confere que a página da continuação entra no PDF só com as
páginas alteradas. O FonteMudada muda o argumento de dois \\fonte, com um
parágrafo apagado entre eles, e o FonteDaFormaAntigaParaANova é o PDF
entre dois marcos, com a linha da fonte que passou ao \\fonte; os dois
compilam nos dois motores, com o \\fonte lido da unemat-comp.cls. O
CorDaPalavraPintada, sem o
latexdiff, confere a cor da palavra pintada no nó de texto branco e no
de texto preto. O TituloEmMaiusculas é o apêndice novo de 2026-12-09 e
um título de capítulo mudado, que a unemat-comp.cls põe em maiúsculas
no corpo e no sumário.

    python3 -m unittest discover -s bin -p 'test_*.py'
"""
import importlib.util
import os
import re
import shutil
import subprocess
import tempfile
import textwrap
import unittest
from pathlib import Path

import git_isolado  # noqa: F401, tira do ambiente o repositório herdado

SCRIPT = Path(os.environ.get("LATEXDIFF_TCC_SCRIPT",
                             Path(__file__).with_name("latexdiff-tcc.sh"))).resolve()
ANOTAR = Path(os.environ.get("ANOTAR_LATEXDIFF_SCRIPT",
                             Path(__file__).with_name("anotar-latexdiff.py"))).resolve()
_spec = importlib.util.spec_from_file_location("anotar_latexdiff", ANOTAR)
anotar = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(anotar)

HOST = [] if shutil.which("latexdiff") and shutil.which("pdflatex") \
    else ["distrobox-host-exec"]
try:
    TEX = subprocess.run(HOST + ["sh", "-c", "command -v latexdiff pdflatex"],
                         capture_output=True).returncode == 0
except FileNotFoundError:
    TEX = False


def documento(corpo, preambulo=""):
    return ("\\documentclass{article}\n" + preambulo + "\\begin{document}\n"
            + textwrap.dedent(corpo) + "\\end{document}\n")


COMUM = """\
    O \\emph{callback} fragmenta o fluxo de controle: a sequência de passos que o
    programador tem em mente para uma operação fica dividida entre vários
    \\emph{callbacks} \\cite[p. 134-135]{fischer2007}.
    """

PARAGRAFO = (documento("""\
    Outra é o código escrito do avesso (\\emph{inside-out}), dividido em sub-rotinas que
    o \\emph{toolkit} chama quando ocorrem ações do usuário \\cite[p. 79]{myers1994}.

    Registrá-lo num produtor, que o chama de volta a cada ocorrência, é o
    \\emph{Observer Pattern} \\cite[p. 7]{blackheath2016}.
    """ + COMUM), documento("""\
    A forma tradicional de implementar programas que reagem a eventos é o
    \\emph{Observer Pattern}, que separa os observadores, que consomem os eventos, dos
    observáveis, que os produzem \\cite[p. 953]{salvaneschi2015}.
    """ + COMUM))

NOTA = (documento("""\
    \\begin{itemize}
    \\item \\emph{fluxos de eventos\\footnote{Tradução literal de
    \\emph{‘event streams’}, em inglês.}}: servem
    para modelar notificações, em \\textbf{tempo} real.
    \\end{itemize}
    """), documento("""\
    \\begin{itemize}
    \\item \\emph{fluxos de eventos\\footnote{Tradução de
    \\emph{‘event streams’}, em inglês.}}: servem
    para modelar notificações, em \\textbf{tempo de execução}.
    \\end{itemize}
    """))


def figura(no, preambulo=""):
    return documento(f"""\
    Antes da figura.

    \\begin{{figure}}
    \\centering
    \\begin{{tikzpicture}}
    \\node (a) {{Alfa}};

    \\node[right=of a] (b) {{{no}}};
    \\draw (a) -- (b);
    \\end{{tikzpicture}}
    \\caption{{A cadeia.}}
    \\end{{figure}}

    Depois da figura.
    """, "\\usepackage{tikz}\n\\usetikzlibrary{positioning}\n" + preambulo)


FIGURA = (figura("Beta"), figura("Gama"))


def sem_comentarios(tex):
    """O texto de cada linha até o primeiro % que não seja \\%."""
    return "\n".join(re.match(r"(?:[^\\%]|\\.)*", linha)[0]
                     for linha in tex.splitlines())


def corpo(tex):
    """O .tex depois do \\begin{document}: o preâmbulo do
    bin/listagem-no-latexdiff.py também chama o \\DIFlstinicio."""
    return tex.split("\\begin{document}", 1)[1]


@unittest.skipUnless(TEX, "sem latexdiff ou pdflatex no host")
class Latexdiff(unittest.TestCase):
    CASO = None
    GLOSSARIO = (None, None)  # o glossario.tex ao lado de cada tcc.tex
    SIGLAS = (None, None)  # o siglas.tex ao lado de cada tcc.tex
    MOTOR = None  # o terceiro argumento do script, quando há

    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.dir = Path(tmp.name)
        for lado, texto, gloss, siglas in zip(("velho", "novo"), cls.CASO,
                                              cls.GLOSSARIO, cls.SIGLAS):
            (cls.dir / lado).mkdir()
            (cls.dir / lado / "tcc.tex").write_text(texto, encoding="utf-8")
            if gloss is not None:
                (cls.dir / lado / "glossario.tex").write_text(gloss, encoding="utf-8")
            if siglas is not None:
                (cls.dir / lado / "siglas.tex").write_text(siglas, encoding="utf-8")
        latexdiff = subprocess.run(
            HOST + [str(SCRIPT), str(cls.dir / "velho/tcc.tex"),
                    str(cls.dir / "novo/tcc.tex")] + ([cls.MOTOR] if cls.MOTOR else []),
            capture_output=True, text=True)
        if latexdiff.returncode != 0:
            raise RuntimeError(
                f"{SCRIPT.name} saiu com {latexdiff.returncode}:\n{latexdiff.stderr}")
        cls.tex = latexdiff.stdout
        cls.erros = latexdiff.stderr
        (cls.dir / "latexdiff.tex").write_text(cls.tex, encoding="utf-8")

    def compila(self, vezes=1, motor="pdflatex", pasta=None):
        """Compila o .tex e devolve o .log; o glossário só sai na segunda."""
        pasta = pasta or self.dir
        for _ in range(vezes):
            pdf = subprocess.run(
                HOST + ["sh", "-c", 'cd "$1" && exec "$2" -interaction=nonstopmode '
                        '-halt-on-error latexdiff.tex', "sh", str(pasta), motor],
                capture_output=True, text=True)
            erros = [linha for linha in pdf.stdout.splitlines()
                     if linha.startswith("!")]
            self.assertEqual(pdf.returncode, 0, erros)
        return (pasta / "latexdiff.log").read_text(encoding="utf-8", errors="replace")


class EmphEntreParagrafos(Latexdiff):
    CASO = PARAGRAFO

    def test_compila(self):
        self.compila()

    def test_termo_enfatizado_apagado_fica_no_texto(self):
        # O --exclude-textcmd=emph o levaria para um comentário %DIFDELCMD.
        texto = sem_comentarios(self.tex)
        for termo, vezes in (("inside-out", 1), ("toolkit", 1), ("Observer", 2)):
            self.assertEqual(texto.count(termo), vezes, termo)


class EmphComNota(Latexdiff):
    CASO = NOTA

    def test_compila(self):
        self.compila()

    def test_termo_simples_entra_na_marca_sem_dividir_o_comando(self):
        texto = sem_comentarios(self.tex)
        self.assertIn("\\textbf{tempo}", texto)
        self.assertIn("\\textbf{execução}", texto)


class EmphLongoApagado(Latexdiff):
    CASO = (documento("""\
        Uma alternativa ao \\emph{callback} é a \\emph{Programação Funcional Reativa,
        que modela o comportamento do programa como valores que variam no tempo e
        reagem a eventos}, como mostram os exemplos.
        """), documento("""\
        Uma alternativa ao \\emph{callback}, como mostram os exemplos.
        """))

    def test_compila_sem_sair_pela_margem(self):
        self.assertNotIn("Overfull \\hbox", self.compila())


ASPAS = "\\usepackage{csquotes}\n"


class EspacosEmVoltaDasMarcas(Latexdiff):
    """O § 4.6 do capítulo de programação de 2026-11-28, que saía no PDF
    como "deixama antiga" e "preçoscria" (bin/espaco-no-latexdiff.py),
    com a marca por letra antes de pontuação, no meio da palavra e no fim
    da linha, e a troca de letra, que fica marcada na palavra; o trecho
    apagado colado começa também por \\emph ou vem depois dele, do
    "(2020)" e do \\enquote, o "(x)" de "f(x)", que já
    vinha colado, fica colado, e a figura fica sem a marca por letra,
    como no latexdiff."""
    CASO = (documento("""\
        Antes do par. O par dos preços cria uma lista
        nova e deixa a antiga como estava.
        Uma frase que fica igual. A função f(x) aqui, outra frase que fica igual.
        Uma frase que fica igual. Os cães \\emph{bravos} aqui, outra frase que fica igual.
        Uma frase que fica igual. O \\emph{framework} cria uma, outra frase que fica igual.
        Uma frase que fica igual. Em Silva (2020) cria uma, outra frase que fica igual.
        Uma frase que fica igual. O \\enquote{estado} cria uma, outra frase que fica igual.
        \\begin{figure}Uma legenda que fica igual, gato.\\end{figure}
        Uma frase que fica igual. Depois ele deixa. Outra frase que fica igual.
        Uma frase que fica igual. Depois ela canta
        bem. Outra frase que fica igual.
        Uma frase que fica igual. Os gatos pretos, outra frase que fica igual.
        Uma frase que fica igual. Ele canta. Outra frase que fica igual.
        Uma frase que fica igual. Ele cantou. Outra frase que fica igual.
        """, ASPAS), documento("""\
        Antes do par. No par dos preços, as duas versões criam uma lista
        nova e deixam a antiga como estava.
        Uma frase que fica igual. A função f, aqui, outra frase que fica igual.
        Uma frase que fica igual. Os cães, aqui, outra frase que fica igual.
        Uma frase que fica igual. O \\emph{framework}, as duas criam uma, outra frase que fica igual.
        Uma frase que fica igual. Em Silva (2020), as duas criam uma, outra frase que fica igual.
        Uma frase que fica igual. O \\enquote{estado}, as duas criam uma, outra frase que fica igual.
        \\begin{figure}Uma legenda que fica igual, gatos.\\end{figure}
        Uma frase que fica igual. Depois ele deixam. Outra frase que fica igual.
        Uma frase que fica igual. Depois ela cantam
        bem. Outra frase que fica igual.
        Uma frase que fica igual. Os gato pretos, outra frase que fica igual.
        Uma frase que fica igual. Ele caanta. Outra frase que fica igual.
        Uma frase que fica igual. Ele cantor. Outra frase que fica igual.
        """, ASPAS))

    def test_as_palavras_saem_separadas_no_pdf(self):
        # No LuaLaTeX, o fundo do lua-ul: o \sout e o \uwave do ulem no
        # pdflatex saem no pdftotext como sinais entre as letras.
        self.compila(motor="lualatex")
        texto = " ".join(subprocess.run(
            HOST + ["pdftotext", str(self.dir / "latexdiff.pdf"), "-"],
            capture_output=True, text=True, check=True).stdout.split())
        for trecho in ("preços cria , as duas", "deixam a antiga",
                       "função f(x) , aqui", "cães bravos , aqui",
                       "framework cria , as duas", "(2020) cria , as duas",
                       "estado” cria , as duas",
                       "ele deixam.", "cantam bem.", "gatos pretos,",
                       "Ele caanta."):
            self.assertIn(trecho, texto)

    def test_so_a_letra_leva_a_marca(self):
        texto = corpo(self.tex)
        self.assertIn("deixa\\DIFaddbegin \\DIFadd{m}\\DIFaddend{} a antiga", texto)
        self.assertIn("gato\\DIFdelbegin \\DIFdel{s}\\DIFdelend{} pretos", texto)
        self.assertIn("ca\\DIFaddbegin \\DIFadd{a}\\DIFaddend nta", texto)
        self.assertIn("\\DIFaddFL{gatos}", texto)  # na figura, a palavra inteira
        self.assertIn("\\DIFdel{cantou}", texto)  # a troca de letra fica inteira


class EspacosNoRealce(Latexdiff):
    """Os espaços em volta das marcas na borda do \\realce, com os
    marcadores do bin/realce-no-latexdiff.py entre a palavra e a marca: o
    trecho apagado logo depois do realce que ficou, a letra a mais no fim
    do realce de duas palavras, que sai sem ele, a troca no fim do
    realce mudado por dentro e o realce que saiu inteiro, cujos
    marcadores o latexdiff comenta (%DIFDELCMD)."""
    PREAMBULO = "\\newcommand{\\realce}[1]{#1}\n"
    CASO = (documento("""\
        Uma frase que fica igual. \\realce{O par dos preços} cria uma lista nova.
        Uma frase que fica igual. O par \\realce{ele deixa} a antiga, outra igual.
        Uma frase que fica igual. Antes \\realce{preços cria} uma lista, outra igual.
        Uma frase que fica igual. Os dois preços \\realce{somam uma lista nova} fim.
        """, PREAMBULO), documento("""\
        Uma frase que fica igual. \\realce{O par dos preços}, as duas criam uma lista nova.
        Uma frase que fica igual. O par \\realce{ele deixam} a antiga, outra igual.
        Uma frase que fica igual. Antes \\realce{preços, criam} uma lista, outra igual.
        Uma frase que fica igual. Os dois preços, as duas criam fim.
        """, PREAMBULO))

    def test_as_palavras_saem_separadas_no_pdf(self):
        self.compila(motor="lualatex")
        texto = " ".join(subprocess.run(
            HOST + ["pdftotext", str(self.dir / "latexdiff.pdf"), "-"],
            capture_output=True, text=True, check=True).stdout.split())
        for trecho in ("preços cria , as duas", "deixam a antiga",
                       "criam uma lista", "dois preços somam"):
            self.assertIn(trecho, texto)

    def test_o_realce_que_ficou_volta(self):
        self.assertIn("\\realce{O par dos preços}", corpo(self.tex))


# O \fonte da unemat-comp.cls, lido dela, com o \par e o \vspace, que não
# compilariam dentro do \sout se a marca cobrisse o comando inteiro.
CLASSE = Path(__file__).resolve().parent.parent / "texto/latex/unemat-comp.cls"
FONTE_PREAMBULO = re.search(
    r"^\\newlength\{\\fonteskip\}\n.*?\{\\centering\\small Fonte: #1\\par\}\}\n",
    CLASSE.read_text(encoding="utf-8"), re.M | re.S)[0]


def duas_fontes(primeira, meio, segunda):
    return documento(f"""\
    \\begin{{figure}}
    \\caption{{A primeira.}}
    \\centering
    Conteúdo da primeira.
    \\fonte{{{primeira}}}
    \\end{{figure}}
    {meio}
    \\begin{{table}}
    \\caption{{A segunda.}}
    \\centering
    Conteúdo da segunda.
    \\fonte{{{segunda}}}
    \\end{{table}}
    """, FONTE_PREAMBULO)


class FonteMudada(Latexdiff):
    """As duas fontes mudadas e o parágrafo entre elas apagado. Sem o
    --append-textcmd=fonte, a fonte velha vai para um comentário e some do
    PDF; com ele, o casamento de comandos de texto que o
    bin/fonte-no-latexdiff.py descreve poderia pôr o \\par entre as duas
    dentro do argumento de uma, e o PDF não compilaria."""
    CASO = (duas_fontes("elaborado pelo autor.",
                        "\nUm parágrafo que sai inteiro.\n",
                        "o autor, com as buscas de 2 de outubro."),
            duas_fontes("adaptado de Fulano (2020, p. 3).", "",
                        "o autor, com as buscas de 9 de outubro."))

    def test_compila_nos_dois_motores(self):
        self.compila()
        self.compila(motor="lualatex")

    def test_so_o_argumento_leva_a_marca(self):
        texto = sem_comentarios(self.tex)
        self.assertEqual(texto.count("\\fonte{"), 2)
        self.assertNotRegex(texto, r"\\DIF(?:add|del)(?:FL)?\{\\fonte")
        for marca in ("\\DIFdelFL{elaborado pelo autor}",
                      "\\DIFaddFL{adaptado de Fulano", "\\DIFdelFL{2 }",
                      "\\DIFaddFL{9 }"):
            self.assertIn(marca, texto)


# O todonotes e as notas para o orientador como no texto/latex/tcc.tex.
NOTAS_PREAMBULO = "".join(
    re.search(padrao, (CLASSE.parent / "tcc.tex").read_text(encoding="utf-8"), re.M)[0]
    + "\n" for padrao in (
        r"^\\usepackage\[.*\]\{todonotes\}$", r"^\\setuptodonotes\{.*\}$",
        r"^\\definecolor\{notamudou\}.*$", r"^\\definecolor\{notapergunta\}.*$",
        r"^\\newcommand\{\\notamudou\}.*$", r"^\\newcommand\{\\notapergunta\}.*$"))


def notas(rodadas, pergunta):
    return documento(f"""\
    Um parágrafo que não muda.

    \\notamudou[inline,list,prepend,caption={{\\textbf{{1. Rodadas}}}}]{{\\textbf{{As
    três rodadas são novas}}; {rodadas}}}

    Outro parágrafo, com uma nota na margem.\\notapergunta{{{pergunta}}}
    """, NOTAS_PREAMBULO)


class NotaMudada(Latexdiff):
    """A nota para o orientador que mudou por dentro, no corpo e na
    margem (a das rodadas, na introdução de 2026-11-24). Como comando
    que o latexdiff não conhece, a nota velha ia inteira para um
    comentário %DIFDELCMD, e a nova saía inteira e sem marca."""
    CASO = (notas("não se aplicando à notação, como Kiss observou ao deixar oito "
                  "delas de fora.", "Fica a primeira rodada?"),
            notas("pesando pouco. Kiss deixou oito de fora: cinco pesaram pouco.",
                  "Fica a segunda rodada?"))

    def test_compila_nos_dois_motores(self):
        self.compila()
        self.compila(motor="lualatex")

    def test_so_as_palavras_mudadas_levam_a_marca(self):
        texto = sem_comentarios(corpo(self.tex))
        self.assertEqual(texto.count("\\notamudou["), 1)
        self.assertEqual(texto.count("\\notapergunta{"), 1)
        self.assertNotIn("\\DIFdelbegin", texto.split("\\notamudou[")[0])
        for marca in ("\\DIFdel{não se aplicando", "\\DIFadd{pesando pouco",
                      "\\DIFdel{primeira }", "\\DIFadd{segunda }"):
            self.assertIn(marca, texto)


class NotaNovaInteira(Latexdiff):
    """A nota nova inteira sai com o texto no \\DIFadd, como o texto
    corrido novo (escolha do autor em 2026-11-24)."""
    CASO = (documento("Um parágrafo que não muda.\n"),
            documento("Um parágrafo que não muda.\n"
                      "\\notamudou[inline]{Uma nota que entra inteira.}\n",
                      NOTAS_PREAMBULO))

    def test_compila_nos_dois_motores(self):
        self.compila()
        self.compila(motor="lualatex")

    def test_o_texto_da_nota_leva_a_marca(self):
        self.assertIn("\\notamudou[inline]{\\DIFadd{Uma nota que entra inteira.}}",
                      sem_comentarios(corpo(self.tex)))


class NotaApagadaETrocada(Latexdiff):
    """A nota apagada inteira não se executa no PDF, como antes das notas
    serem marcadas por dentro: executada, a apagada que abre um assunto
    ([list,prepend,caption=...]) entraria na lista de assuntos, e a nota
    que trocou de cor, de \\notamudou para \\notapergunta, entraria nela
    duas vezes."""
    CASO = (documento("""\
    Um parágrafo que não muda.
    \\notamudou[inline,list,prepend,caption={1. Mudanças}]{Uma nota que troca de cor.}

    Outro parágrafo.\\notamudou[list,prepend,caption={2. Apagada}]{\\textbf{Uma
    nota} que sai.}
    """, NOTAS_PREAMBULO),
            documento("""\
    Um parágrafo que não muda.
    \\notapergunta[inline,list,prepend,caption={1. Mudanças}]{Uma nota que troca de cor.}

    Outro parágrafo.
    """, NOTAS_PREAMBULO))

    def test_compila_nos_dois_motores(self):
        self.compila()
        self.compila(motor="lualatex")

    def test_so_a_nota_nova_se_executa(self):
        texto = sem_comentarios(corpo(self.tex))
        self.assertEqual(re.findall(r"\\nota(?:mudou|pergunta)\b", texto),
                         ["\\notapergunta"])
        self.assertNotIn("que sai", texto)


class NotaApagadaAoLadoDeNovas(Latexdiff):
    """A nota apagada no lugar de duas novas, e a apagada ao lado de outra
    que mudou: o latexdiff 1.4.0 casa as notas de um trecho mudado pelo
    nome do comando, e as palavras da apagada saíam apagadas dentro de uma
    nova ou da mudada."""
    CASO = (documento("""\
    Um parágrafo que não muda, com várias palavras antes das notas.
    \\notamudou{Sai inteira zzum com zzdois as zztres palavras zzquatro dela.}
    Outro parágrafo que não muda, com várias palavras depois das notas.

    Um terceiro parágrafo, com duas notas coladas.
    \\notapergunta{Apagada zzcinco também zzseis sem zzsete par.}
    \\notapergunta{A pergunta que fica muda no fim, com o resto igual?}
    O parágrafo seguinte muda.
    """, NOTAS_PREAMBULO),
            documento("""\
    Um parágrafo que não muda, com várias palavras antes das notas.
    \\notamudou[color=red]{De cada modelo, a adequação ao problema.}
    \\notamudou[inline]{Uma nota que entra, com outro assunto.}
    Outro parágrafo que não muda, com várias palavras depois das notas.

    Um terceiro parágrafo, com duas notas coladas.
    \\notapergunta{A pergunta que fica muda no começo, com o resto igual?}
    O parágrafo seguinte mudou.
    """, NOTAS_PREAMBULO))

    def test_compila_nos_dois_motores(self):
        self.compila()
        self.compila(motor="lualatex")

    def test_a_apagada_fica_inteira_no_comentario(self):
        texto = sem_comentarios(corpo(self.tex))
        self.assertNotIn("zz", texto)
        self.assertNotRegex(self.tex, r"TCC[a-z]*\{|NOTAfim|nota(?:mudou|pergunta)TCC")
        comentarios = "".join(re.findall(r"%DIFDELCMD < ([^\n]*)", self.tex))
        for palavra in ("zzum", "zzquatro", "zzcinco", "zzsete"):
            self.assertIn(palavra, comentarios)
        self.assertIn("\\DIFdel{fim}", texto)
        self.assertIn("\\DIFadd{começo}", texto)


class NotaRepetidaMudada(Latexdiff):
    """Duas notas iguais, e uma delas muda: com a nota igual já casada
    impedindo a cópia mudada de formar par, a mudada saía inteira nova, sem
    as palavras marcadas."""
    CASO = tuple(documento(f"""\
    Antes.
    \\notamudou{{Nota repetida com palavras.}}
    Meio que fica.
    \\notamudou{{Nota repetida com {palavra}palavras.}}
    Depois.
    """, NOTAS_PREAMBULO) for palavra in ("", "outras "))

    def test_compila_nos_dois_motores(self):
        self.compila()
        self.compila(motor="lualatex")

    def test_so_a_palavra_nova_leva_a_marca(self):
        texto = sem_comentarios(corpo(self.tex))
        self.assertIn("\\notamudou{Nota repetida com \\DIFaddbegin \\DIFadd{outras }", texto)
        self.assertNotIn("DIFdel", texto)


def notas_com_opcao(antes, primeira, segunda, terceira, palavra, preambulo):
    return documento(f"""\
    Um parágrafo que não muda.

    \\notamudou{primeira}{{Uma nota que só muda de lugar, com várias palavras.}}

    Outro parágrafo.\\notapergunta{segunda}{{{palavra} pergunta com várias palavras iguais?}}

    Um parágrafo {antes}.\\notamudou{terceira}{{{palavra} nota com várias palavras iguais.}}
    """, preambulo)


NOTAS_DESLIGADAS = "\\usepackage{hyperref}\n" + NOTAS_PREAMBULO.replace(
    "\\usepackage[", "\\usepackage[disable,", 1)


class NotaComOpcaoMudada(Latexdiff):
    """A nota cujo argumento opcional mudou ([inline] que entra ou sai, o
    [color=...] que troca), sozinho, com a primeira palavra e com o texto
    de antes da nota. O latexdiff 1.4.0 abria o bloco acrescentado fora da
    nota e o fechava dentro do argumento dela, e a palavra apagada saía
    fora da nota, no texto corrido."""
    PREAMBULO = NOTAS_PREAMBULO
    CASO = (notas_com_opcao("velho, antes da nota", "", "[inline]",
                            "[color=red]", "Primeira", PREAMBULO),
            notas_com_opcao("novo, que vem antes", "[inline]", "",
                            "[color=green]", "Segunda", PREAMBULO))

    def test_compila_nos_dois_motores(self):
        self.compila()
        self.compila(motor="lualatex")

    def test_as_marcas_ficam_dentro_da_nota(self):
        texto = sem_comentarios(corpo(self.tex))
        self.assertNotIn("TCCnotaopc", self.tex)
        self.assertNotIn("\\DIFadd{}", texto)
        self.assertIn("\\notamudou[inline]{Uma nota que só muda", texto)
        trocada = ("\\DIFdelbegin \\DIFdel{Primeira }\\DIFdelend "
                   "\\DIFaddbegin \\DIFadd{Segunda }\\DIFaddend ")
        self.assertIn("\\notapergunta{" + trocada + "pergunta", texto)
        self.assertIn("\\DIFaddend \\notamudou[color=green]{" + trocada + "nota", texto)
        for nota in re.findall(r"\\nota(?:mudou|pergunta)(?:\[[^]]*\])?\{([^\n]*)\}\n", texto):
            for lado in ("add", "del"):
                self.assertEqual(nota.count(f"\\DIF{lado}begin"), nota.count(f"\\DIF{lado}end"))


class NotaComOpcaoMudadaDesligada(NotaComOpcaoMudada):
    """A mesma, com as notas desligadas (o [disable] da versão entregue),
    em que o \\DIFaddend cruzado sumiria com o argumento: no PDF com o
    preâmbulo do bin/anotar-latexdiff.py, as mudanças fecham."""
    CASO = tuple(t.replace(NOTAS_PREAMBULO, NOTAS_DESLIGADAS)
                 for t in NotaComOpcaoMudada.CASO)

    def test_as_mudancas_fecham_no_pdf_anotado(self):
        # O .aux do .tex anotado tem comandos do montar: numa pasta à parte.
        pasta = self.dir / "anotado"
        pasta.mkdir()
        (pasta / "difresumo.tex").write_text("", encoding="utf-8")
        (pasta / "latexdiff.tex").write_text(self.tex, encoding="utf-8")
        anotar.montar(pasta / "latexdiff.tex")
        for motor in ("pdflatex", "lualatex"):
            self.assertNotIn("Marcas do latexdiff abertas",
                             self.compila(motor=motor, pasta=pasta))


class NotaComTextoMudadoDepois(Latexdiff):
    """A nota que muda no fim, e a frase depois dela que ganha uma palavra
    antes e outra depois de uma palavra igual, ou as marcas das aspas em
    volta dela: o latexdiff 1.4.0 juntava a palavra igual à chave que fecha
    a nota velha, e a nova ficava dentro do bloco acrescentado, com a
    palavra apagada do corpo dentro da nota."""
    CASO = (documento("""\
    \\notamudou[inline]{A pergunta era uma só.}
    Agora a pergunta é outra.

    \\notapergunta{Fica a primeira?}
    Agora a resposta é outra.
    """, "\\usepackage{csquotes}\n" + NOTAS_PREAMBULO),
            documento("""\
    \\notamudou[inline]{A pergunta era uma só e outra.}
    \\enquote{Agora} a pergunta é outra.

    \\notapergunta{Fica a primeira, sim?}
    E Agora também a resposta é outra.
    """, "\\usepackage{csquotes}\n" + NOTAS_PREAMBULO))

    def test_compila_nos_dois_motores(self):
        self.compila()
        self.compila(motor="lualatex")

    def test_as_marcas_fecham_dentro_da_nota(self):
        texto = sem_comentarios(corpo(self.tex))
        self.assertNotIn("NOTAfim", self.tex)
        notas_ = re.findall(r"\\nota(?:mudou|pergunta)(?:\[inline\])?\{([^\n]*)\}", texto)
        self.assertEqual(len(notas_), 2)
        for nota in notas_:
            self.assertNotIn("Agora", nota)
            for lado in ("add", "del"):
                self.assertEqual(nota.count(f"\\DIF{lado}begin"), nota.count(f"\\DIF{lado}end"))


RODAPE = """\\footnote{Neste trabalho, o navegador é o Chrome Headless Shell
153.0.8010.12; o \\texttt{tsc} só confere os tipos \\cite[p. 3]{v82026}.}"""


class RodapeQueMudaDeLugar(Latexdiff):
    """A nota de rodapé igual nos dois lados, que troca de lugar com um
    trecho igual da frase, sai uma vez, sem marca, e o trecho sai apagado
    e acrescentado (o caso de texto/latex/modelos.tex de 2026-12-01). A
    que só um lado tem segue o tratamento do latexdiff."""
    CASO = (documento("O ambiente que o executa e lhe entrega os eventos é o mesmo\n"
                      "navegador" + RODAPE + ": no programa, é o ambiente que comanda.\n\n"
                      "Um parágrafo\\footnote{Uma nota que sai.} que fica.\n"),
            documento("O mesmo navegador" + RODAPE + " executa o programa e lhe entrega\n"
                      "os eventos: no programa, é o ambiente que comanda.\n\n"
                      "Um parágrafo que fica.\\footnote{Uma nota que entra.}\n"))

    def test_compila_nos_dois_motores(self):
        self.compila()
        self.compila(motor="lualatex")

    def test_a_nota_igual_sai_uma_vez_sem_marca(self):
        texto = sem_comentarios(corpo(self.tex))
        self.assertNotIn("TCCrodape", self.tex)
        self.assertEqual(texto.count("Chrome Headless"), 1)
        nota = re.search(r"\\footnote\{Neste trabalho.*?\}\.\}", texto, re.S)
        self.assertIsNotNone(nota)
        self.assertNotIn("\\DIF", nota[0])
        self.assertIn("\\DIFdel{ambiente que o executa e lhe entrega os eventos é o }", texto)
        self.assertIn("\\DIFadd{executa o programa e lhe entrega\nos eventos}", texto)

    def test_a_nota_de_um_lado_so_segue_o_latexdiff(self):
        texto = sem_comentarios(corpo(self.tex))
        self.assertIn("\\footnote{\\DIFdel{Uma nota que sai.}}", texto)
        self.assertIn("\\footnote{\\DIFadd{Uma nota que entra.}}", texto)
        self.assertEqual(texto.count("\\addtocounter{footnote}{-1}"), 1)


class RodapeQueOLatexdiffNaoCasa(Latexdiff):
    """A nota igual cujas palavras o latexdiff casa com as do corpo do
    outro lado, e não com as da nota, volta ao \\footnote e sai como o
    latexdiff a escreve sem o filtro, apagada e acrescentada inteira; a
    nota que mudou por dentro sai com as palavras marcadas, e a que passa
    a uma legenda depois do \\protect compila."""
    CASO = (documento("A\\footnote{um dois três quatro cinco seis} b c d e f g h.\n\n"
                      "Uma\\footnote{Uma nota que muda no fim.} frase.\n\n"
                      "Texto\\footnote{Nota que vai à legenda.}.\n"
                      "\\begin{figure}\\caption{Legenda}\\end{figure}\n"),
            documento("A um dois três quatro cinco seis b c d e f g"
                      " h\\footnote{um dois três quatro cinco seis}.\n\n"
                      "Uma\\footnote{Uma nota que muda no começo.} frase.\n\n"
                      "Texto.\n\\begin{figure}\\caption{Legenda nova"
                      "\\protect\\footnote{Nota que vai à legenda.}}\\end{figure}\n"))

    def test_compila_nos_dois_motores(self):
        self.compila()
        self.compila(motor="lualatex")

    def test_a_nota_nao_casada_sai_inteira_dos_dois_lados(self):
        texto = sem_comentarios(corpo(self.tex))
        self.assertNotIn("TCCrodape", self.tex)
        self.assertIn("\\footnote{\\DIFdel{um dois três quatro cinco seis}}", texto)
        self.assertIn("\\footnote{\\DIFadd{um dois três quatro cinco seis}}", texto)

    def test_a_nota_mudada_sai_com_as_palavras_marcadas(self):
        self.assertIn("\\footnote{Uma nota que muda no \\DIF", sem_comentarios(corpo(self.tex)))


def aspas(corpo_, nota):
    return documento(f"""\
    No corpo, \\enquote{{os conceitos {corpo_}}} ficam, e \\enquote{{esta citação}} também.

    \\notamudou[inline]{{Na nota, as \\enquote{{implementações pequenas do
    mesmo benchmark {nota}}} ficam.}}
    """, "\\usepackage{csquotes}\n" + NOTAS_PREAMBULO)


class EnquoteMudado(Latexdiff):
    """A palavra mudada entre aspas, no corpo e numa nota para o
    orientador. Como comando que o latexdiff não conhece, o \\enquote
    velho ia inteiro para um comentário %DIFDELCMD, e o novo saía sem
    marca."""
    CASO = (aspas("apropriados", "concretas"), aspas("adequados", "abstratas"))

    def test_compila_nos_dois_motores(self):
        self.compila()
        self.compila(motor="lualatex")

    def test_so_a_palavra_mudada_leva_a_marca(self):
        texto = sem_comentarios(corpo(self.tex))
        for velha, nova in (("apropriados", "adequados"), ("concretas", "abstratas")):
            self.assertIn(f"\\DIFdel{{{velha}}}", texto)
            self.assertIn(f"\\DIFadd{{{nova}}}", texto)
        self.assertIn("\\textooquote{}os conceitos ", texto)
        self.assertIn("\\enquote{esta citação}", texto)
        self.assertNotIn("TCC", texto)


class EnquoteEmParagrafosDiferentes(Latexdiff):
    """O caso do EmphEntreParagrafos com as aspas no lugar do \\emph: uma
    citação sai de um parágrafo, e outra entra noutro. Como comando de
    texto, o latexdiff 1.4.0 casava a abertura do \\enquote apagado com a
    do acrescentado."""
    CASO = tuple(t.replace("\\emph{", "\\enquote{").replace(
        "\\begin{document}", "\\usepackage{csquotes}\n\\begin{document}", 1)
        for t in PARAGRAFO)

    def test_compila_nos_dois_motores(self):
        self.compila()
        self.compila(motor="lualatex")

    def test_as_aspas_ficam_na_marca_de_cada_citacao(self):
        texto = sem_comentarios(corpo(self.tex))
        self.assertNotIn("TCC", texto)
        self.assertRegex(texto, r"\\DIFdel\{[^{}]*\\textooquote\{\}inside-out\\textcoquote\{\}")
        self.assertRegex(texto, r"\\DIFadd\{[^{}]*\\textooquote\{\}Observer")


class EnquoteNoTitulo(Latexdiff):
    """A palavra mudada entre aspas num título: os sinais do csquotes, que
    ele não define nas strings do PDF, saem no marcador como as aspas."""
    CASO = tuple(documento(f"""\
    \\section{{O \\enquote{{conceito {p}}} no título}}
    """, "\\usepackage{csquotes}\n\\usepackage{hyperref}\n") for p in ("velho", "novo"))

    def test_o_marcador_tem_as_aspas(self):
        for motor in ("pdflatex", "lualatex"):
            self.assertEqual(re.findall(r"removing `\\text\w+quote'", self.compila(motor=motor)), [])
            marcador = (self.dir / "latexdiff.out").read_text("utf-8", "replace")
            for aspa in ("201C", "201D"):
                self.assertIn(aspa, unicode_do_marcador(marcador))


def capitulos(primeiro, *apendices):
    """Um capítulo e os apêndices, na unemat-comp.cls, que põe o título
    do capítulo e do apêndice em maiúsculas no corpo e no sumário."""
    return ("\\documentclass[relatorio]{unemat-comp}\n\\begin{document}\n"
            f"\\tableofcontents\n\\chapter{{{primeiro}}}\nTexto.\n\\apendices{{}}\n"
            + "".join(f"\\chapter{{{t}}}\nTexto.\n" for t in apendices)
            + "\\end{document}\n")


class TituloEmMaiusculas(Latexdiff):
    """O \\chapter{\\DIFadd{...}} do apêndice novo de 2026-12-09, depois do
    \\apendices{}: o \\MakeUppercase da classe expandia o \\DIFadd e punha
    em maiúsculas o nome da cor do fundo, e o LuaLaTeX parava em
    "Undefined color `DIFADDFORTE'". O título do capítulo mudado tem as
    duas marcas. Compila na texto/latex/, com a classe e o latexmkrc do
    TCC, uma vez por motor."""
    CASO = (capitulos("Primeiro capítulo", "Revisão"),
            capitulos("Primeiro texto", "Revisão", "O código do domínio"))
    pdfs = {}

    def pdf(self, motor):
        """O texto do PDF compilado no motor, com o sumário. A compilação
        roda uma vez por motor, e a que falhou falha igual nos dois casos."""
        if motor not in self.pdfs:
            saida = self.dir / motor
            saida.mkdir()
            pdf = subprocess.run(
                HOST + ["sh", "-c", 'cd "$1" && exec latexmk -"$2" -pvc- -view=none '
                        '-outdir="$3" -auxdir="$3" -interaction=nonstopmode '
                        '-halt-on-error "$4"', "sh", str(CLASSE.parent), motor,
                        str(saida), str(self.dir / "latexdiff.tex")],
                capture_output=True, text=True)
            erros = [linha for linha in pdf.stdout.splitlines() if linha.startswith("!")]
            texto = pdf.returncode == 0 and subprocess.run(
                HOST + ["pdftotext", str(saida / "latexdiff.pdf"), "-"],
                capture_output=True, text=True, check=True).stdout
            self.pdfs[motor] = (pdf.returncode, erros or pdf.stdout[-2000:], texto)
        codigo, erros, texto = self.pdfs[motor]
        self.assertEqual(codigo, 0, erros)
        return texto

    def test_compila_com_o_sumario_nos_dois_motores(self):
        self.pdf("pdflatex")
        self.pdf("lualatex")

    def test_o_titulo_do_apendice_novo_sai_em_maiusculas(self):
        texto = self.pdf("lualatex")
        self.assertEqual(texto.count("APÊNDICE B – O CÓDIGO DO DOMÍNIO"), 2, texto)


class AcrescimoComParagrafo(Latexdiff):
    """O \\DIFadd aceita o \\par no argumento, como o \\renewcommand do
    latexdiff, que é \\long: o bin/par-no-latexdiff.py marca inteiro o
    título novo de uma coluna do par lado a lado, que pode ter um."""
    CASO = (documento("Antes.\n"), documento("Antes.\n\nDepois.\n"))

    def test_compila_com_o_par_dentro_da_marca(self):
        tex = self.tex.replace("\\end{document}",
                               "\\DIFadd{Primeiro.\\par Segundo.}\n\\end{document}")
        (self.dir / "latexdiff.tex").write_text(tex, encoding="utf-8")
        self.compila(motor="lualatex")


def unicode_do_marcador(saida):
    """Os caracteres que o .out escreve em dois octais do UTF-16, o
    primeiro até 077, em hexadecimal."""
    return " ".join(f"{int(a, 8):02X}{int(b, 8):02X}"
                    for a, b in re.findall(r"\\(0\d\d|040)\\(\d{3})", saida))


def tres_fontes(listagem, figura, tabela):
    return documento(f"""\
    \\begin{{figure}}
    \\caption{{O código.}}
    Conteúdo do código.
    {listagem}
    \\end{{figure}}
    \\begin{{figure}}
    \\caption{{A figura.}}
    \\centering
    Conteúdo da figura.

    {figura}
    \\end{{figure}}
    \\begin{{table}}
    \\caption{{A tabela.}}
    \\centering
    Conteúdo da tabela.

    {tabela}
    \\end{{table}}
    """, FONTE_PREAMBULO)


class FonteDaFormaAntigaParaANova(Latexdiff):
    """O PDF entre dois marcos: as três formas de antes do \\fonte (a do
    bin/listagens-org.el, a escrita à mão na figura e a da tabela do
    apêndice) no lado velho, e o \\fonte com o mesmo texto no novo.
    Nenhuma das três fica logo antes de um \\end{listing}, e o script não
    as troca; o caso confere que o documento compila."""
    CASO = (tres_fontes("{\\centering\\small Fonte: elaborado pelo autor.\\par}",
                        "\\small Fonte: elaborado pelo autor.",
                        "Fonte: o autor, com as buscas de 2 de outubro."),
            tres_fontes("\\fonte{elaborado pelo autor.}",
                        "\\fonte{elaborado pelo autor.}",
                        "\\fonte{o autor, com as buscas de 2 de outubro.}"))

    def test_compila_nos_dois_motores(self):
        self.compila()
        self.compila(motor="lualatex")


def listagem(codigo, fonte, preambulo=FONTE_PREAMBULO):
    return documento(f"""\
    \\begin{{listing}}[htbp]
    \\caption{{O relógio.}}
    \\begin{{minted}}[]{{html}}
    <script>
      let n = {codigo};
    </script>
    \\end{{minted}}
    {fonte}
    \\end{{listing}}
    """, "\\usepackage{minted}\n\\usepackage{xcolor}\n\\usepackage{tikz}\n"
         + preambulo)


class ListagemDaFormaAntigaComCodigoMudado(Latexdiff):
    """A primeira exportação depois do \\fonte: a fonte passa da forma que
    o bin/listagens-org.el escrevia antes ao \\fonte, e o código muda junto.
    Sem a troca da forma antiga nas cópias, o latexdiff junta a fonte ao
    bloco do minted, e o bin/listagem-no-latexdiff.py deixa o código velho
    num comentário, fora do PDF."""
    CASO = (listagem("0", "{\\centering\\small Fonte: elaborado pelo autor.\\par}"),
            listagem("1", "\\fonte{elaborado pelo autor.}"))

    def test_uma_listagem_comparada(self):
        texto = sem_comentarios(corpo(self.tex))
        self.assertEqual(texto.count("\\DIFlstinicio{"), 1)
        self.assertNotIn("\\begin{minted}", texto)
        self.assertEqual(texto.count("\\fonte{elaborado pelo autor.}"), 1)

    def test_compila_nos_dois_motores(self):
        self.compila()
        self.compila(motor="lualatex")


class FonteAntigaDentroDoCodigo(Latexdiff):
    """Uma listagem de LaTeX que mostra a linha da forma antiga como
    código: fora da posição do exportador, logo antes do \\end{listing},
    a linha fica como está."""
    CASO = (documento("""\
        \\begin{minted}{latex}
        {\\centering\\small Fonte: exemplo.\\par}
        \\end{minted}

        Texto antes.
        """, "\\usepackage{minted}\n" + FONTE_PREAMBULO),
            documento("""\
        \\begin{minted}{latex}
        {\\centering\\small Fonte: exemplo.\\par}
        \\end{minted}

        Texto depois.
        """, "\\usepackage{minted}\n" + FONTE_PREAMBULO))

    def test_codigo_fica_como_esta(self):
        self.assertIn("{\\centering\\small Fonte: exemplo.\\par}", self.tex)
        self.assertNotIn("\\fonte{exemplo.}", self.tex)


def listagem_que_mostra_a_fonte(texto):
    return documento(f"""\
    \\begin{{listing}}[htbp]
    \\caption{{O código.}}
    \\begin{{minted}}[]{{latex}}
    {{\\centering\\small Fonte: exemplo.\\par}}
    \\end{{minted}}
    {{\\centering\\small Fonte: elaborado pelo autor.\\par}}
    \\end{{listing}}

    {texto}
    """, "\\usepackage{minted}\n\\usepackage{xcolor}\n\\usepackage{tikz}\n"
         + FONTE_PREAMBULO)


class FonteAntigaNaUltimaLinhaDoCodigo(Latexdiff):
    """A linha da forma antiga como última linha do código de uma
    listagem: o \\end{minted} fica entre ela e o \\end{listing}, e só a
    fonte da listagem passa ao \\fonte."""
    CASO = (listagem_que_mostra_a_fonte("Texto antes."),
            listagem_que_mostra_a_fonte("Texto depois."))

    def test_so_a_fonte_da_listagem_trocada(self):
        self.assertIn("{\\centering\\small Fonte: exemplo.\\par}", self.tex)
        self.assertNotIn("\\fonte{exemplo.}", self.tex)
        self.assertIn("\\fonte{elaborado pelo autor.}", self.tex)


class ListagemEntreVersoesDeAntesDoFonte(Latexdiff):
    """Dois marcos de antes do \\fonte: a classe de nenhum dos dois o
    define, e a forma antiga, trocada pelo \\fonte nas cópias, só compila
    com o \\fonte que o preâmbulo do latexdiff dá."""
    CASO = (listagem("0", "{\\centering\\small Fonte: elaborado pelo autor.\\par}", ""),
            listagem("1", "{\\centering\\small Fonte: elaborado pelo autor.\\par}", ""))

    def test_uma_listagem_comparada(self):
        self.assertEqual(sem_comentarios(corpo(self.tex)).count("\\DIFlstinicio{"), 1)

    def test_compila_nos_dois_motores(self):
        self.compila()
        self.compila(motor="lualatex")


def com_listagem_do_laco(codigo):
    """O parágrafo e, com o código, o float da listagem depois dele."""
    float_ = ("\n\\begin{listing}[htbp]\n\\caption{O laço.}\n"
              f"\\begin{{minted}}[]{{js}}\n{codigo}\\end{{minted}}\n"
              "\\fonte{elaborado pelo autor.}\n\\end{listing}\n")
    return documento("Texto.\n" + (float_ if codigo else ""),
                     "\\usepackage{minted}\n\\usepackage{xcolor}\n"
                     "\\usepackage{tikz}\n" + FONTE_PREAMBULO)


LACO = "for (let i = 0; i < n; i++) {\n  f(i);\n}\n"


class ListagemApagadaInteira(Latexdiff):
    """O float da listagem apagado inteiro, com a legenda, o \\fonte e três
    linhas de código: o bin/listagem-no-latexdiff.py tira o código do
    comentário para o \\DIFlstapagada, e as linhas de baixo abrem a
    moldura em cima (o \\DIFlst@acima do \\DIFlst@destaque)."""
    CASO = (com_listagem_do_laco(LACO), com_listagem_do_laco(None))

    def test_codigo_sai_do_comentario(self):
        texto = sem_comentarios(corpo(self.tex))
        self.assertEqual(texto.count("\\DIFlstapagada{"), 1)
        self.assertIn("highlightlines={1-3}]", texto)

    def test_compila_nos_dois_motores(self):
        self.compila()
        self.compila(motor="lualatex")


class ListagemNovaInteira(Latexdiff):
    """O float da listagem acrescentado inteiro: o código sai no
    \\DIFlstnova, na moldura verde que abre em cima e embaixo entre as
    três linhas."""
    CASO = (com_listagem_do_laco(None), com_listagem_do_laco(LACO))

    def test_codigo_sai_como_nova(self):
        texto = sem_comentarios(corpo(self.tex))
        self.assertEqual(texto.count("\\DIFlstnova{"), 1)
        self.assertNotIn("\\begin{minted}", texto)
        self.assertIn("highlightlines={1-3}]", texto)

    def test_compila_nos_dois_motores(self):
        self.compila()
        self.compila(motor="lualatex")


class ComparadaSemCabecalho(Latexdiff):
    """A listagem comparada sai sem o cabeçalho "Antes" e "Depois" sobre
    as colunas de números: a cor, o sinal e a coluna que tem o número dizem
    o lado de cada linha (escolha do autor em 2026-11-17)."""
    CASO = (com_listagem_do_laco(LACO),
            com_listagem_do_laco(LACO.replace("f(i)", "g(i)")))

    def test_sem_antes_nem_depois(self):
        self.compila(motor="lualatex")
        texto = subprocess.run(HOST + ["pdftotext", str(self.dir / "latexdiff.pdf"), "-"],
                               capture_output=True, text=True, check=True).stdout
        self.assertIn("g(i);", texto)
        self.assertFalse({"Antes", "Depois"} & set(texto.split()), texto)


class QuebraDeLinhaNaComparada(Latexdiff):
    """A chamada que se parte em duas linhas: a quebra nova pinta do fim
    da linha até a beira (o \\DIFlstquebra), e a comparada compila nos dois
    motores, no \\highLight do lua-ul e no \\leaders do pdflatex. O b vira
    c porque o latexdiff não vê a mudança só de espaço e quebra, e a
    listagem sairia sem par."""
    CASO = (com_listagem_do_laco("f(a, b);\ng();\n"),
            com_listagem_do_laco("f(a,\n  c);\ng();\n"))

    def test_quebra_nova_compila_nos_dois_motores(self):
        self.assertIn("\\DIFlstquebra{}", sem_comentarios(corpo(self.tex)))
        self.assertRegex(sem_comentarios(corpo(self.tex)),
                         r"\\DIFlstdaquebra\{\\DIFPY\{\+w\}\{  \}\}")
        self.compila()
        self.compila(motor="lualatex")


class NumerosNaMargemDaComparada(Latexdiff):
    """Os números e o sinal da listagem do latexdiff ficam fora da coluna
    do texto, na margem da página, como na comparação do Cursor (pedido
    do autor de 2026-11-17), dois pontos menores que o código (escolhas
    do autor de 2026-11-18 e de 2026-11-21). A margem é o começo do
    "Margem." do parágrafo sem recuo."""
    CASO = tuple(com_listagem_do_laco(codigo).replace(
        "Texto.\n", "\\noindent Margem.\n\n")
        for codigo in (LACO, LACO.replace("f(i)", "g(i)")))
    # O código de cada linha, e os números e os sinais, que o pdftotext
    # separa do código pelo vão.
    CODIGO = ("for", "f(i);", "g(i);", "}")

    def test_numeros_fora_da_coluna_do_texto(self):
        self.compila(motor="lualatex")
        html = subprocess.run(HOST + ["pdftotext", "-bbox",
                                      str(self.dir / "latexdiff.pdf"), "-"],
                              capture_output=True, text=True, check=True).stdout
        palavras = [(float(x0), float(y0), float(x1), float(y1), w)
                    for x0, y0, x1, y1, w in re.findall(
                        r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" '
                        r'yMax="([\d.]+)">([^<]*)</word>', html)]
        margem = next(x0 for x0, _, _, _, w in palavras if w == "Margem.")
        codigo = [p for p in palavras if p[4] in self.CODIGO]
        # Os das linhas do código, e não o número da página.
        numeros = [p for p in palavras if re.fullmatch(r"\d+[-+]?|[-+]", p[4])
                   and any(abs(p[1] + p[3] - c[1] - c[3]) < 6 for c in codigo)]
        self.assertGreaterEqual(len(numeros), 3, palavras)
        self.assertTrue(codigo, palavras)
        for x0, y0, x1, y1, w in numeros:
            self.assertLess(x1, margem, w)
            # A altura da caixa do pdftotext é a do corpo da fonte: 8/10
            # da do código, a 10pt.
            self.assertAlmostEqual(y1 - y0, (codigo[0][3] - codigo[0][1]) * .8, delta=.1,
                                   msg=w)
        for x0, *_ in codigo:
            self.assertGreater(x0, margem)


class NumerosNaMargemDaNova(NumerosNaMargemDaComparada):
    """O mesmo na listagem nova inteira, cuja moldura começa na margem."""
    CASO = tuple(com_listagem_do_laco(codigo).replace(
        "Texto.\n", "\\noindent Margem.\n\n") for codigo in (None, LACO))


def com_tabela(linha):
    """Um documento com a tabela de uma linha de células, ou sem ela."""
    tabela = "" if linha is None else f"""\
    \\begin{{table}}[htbp]
    \\caption{{\\label{{tab:x}}A tabela.}}
    \\centering
    \\begin{{tabular}}{{ll}}
    \\hline
    Modelo & Exemplo \\\\
    \\hline
    {linha} \\\\
    \\hline
    \\end{{tabular}}
    \\end{{table}}

    """
    return documento(f"""\
    Choveu forte durante toda a madrugada sobre as montanhas do sul.

    {tabela}Os gatos dormem empilhados perto do fogão de lenha aceso.
    """)


class TabelaApagadaInteira(Latexdiff):
    """O float da tabela apagado inteiro: o bin/tabela-no-latexdiff.py tira
    o tabular do comentário, na moldura do float apagado."""
    CASO = (com_tabela("Imperativo & for"), com_tabela(None))

    def test_tabular_sai_do_comentario(self):
        texto = sem_comentarios(corpo(self.tex))
        self.assertIn("\\DIFmolduradatabela{DIFmolduraapagada}{tabela apagada}", texto)
        self.assertIn("\\begin{tabular}{ll}", texto)

    def test_compila_nos_dois_motores(self):
        self.compila()
        self.compila(motor="lualatex")


class IlustracoesApagadasDoTexVelho(Latexdiff):
    """A listagem apagada com duas linhas vazias seguidas, que o comentário
    do latexdiff junta numa: o bin/latexdiff-tcc.sh passa ao filtro o
    diretório do .tex velho, e ele a lê lá, pelo \\label."""
    FLOATS = (
        "\\begin{listing}[htbp]\n\\caption{\\label{code:vazias}O laço.}\n"
        "\\begin{minted}[]{js}\na();\n\n\nb();\n\\end{minted}\n\\end{listing}\n\n")
    PREAMBULO = "\\usepackage{minted}\n\\usepackage{xcolor}\n\\usepackage{tikz}\n"
    CASO = (documento("Texto.\n\n" + FLOATS + "Fim.\n", PREAMBULO),
            documento("Texto.\n\nFim.\n", PREAMBULO))

    def test_listagem_com_as_quatro_linhas(self):
        texto = sem_comentarios(corpo(self.tex))
        self.assertIn("highlightlines={1-4}]", texto)

    def test_compila_nos_dois_motores(self):
        self.compila()
        self.compila(motor="lualatex")


class TabelaComAuxcmdDoTexVelho(Latexdiff):
    """A tabela apagada com um \\textbf numa célula, que o %DIFAUXCMD
    deixa no comentário: o bin/latexdiff-tcc.sh passa ao filtro o
    diretório do .tex velho, e ele a lê lá, pelo \\label. Sem os pacotes
    do minted no preâmbulo, que mudam como o latexdiff marca a célula."""
    FLOATS = (
        "\\begin{table}[htbp]\n\\caption{\\label{tab:negrito}A tabela.}\n"
        "\\centering\n"
        "\\begin{tabular}{ll}\n\\hline\n\\textbf{Modelo} & \\emph{Exemplo} \\\\\n"
        "\\textit{Um} & \\underline{Dois} \\\\\n"
        "\\texttt{Tres} & \\textsc{Quatro} \\\\\n"
        "\\mbox{Cinco} & \\footnote{Seis} \\\\\n"
        "\\hline\n\\end{tabular}\n\\end{table}\n\n")
    CASO = (documento("Texto.\n\n" + FLOATS + "Fim.\n"),
            documento("Texto.\n\nFim.\n"))

    def test_sai_do_comentario(self):
        texto = sem_comentarios(corpo(self.tex))
        self.assertIn("{tabela apagada}{\n\\begin{tabular}{ll}\n\\hline\n"
                      "\\textbf{Modelo} & \\emph{Exemplo}", texto)

    def test_compila_nos_dois_motores(self):
        self.compila()
        self.compila(motor="lualatex")


class TabelaApagadaQueNaoCompila(Latexdiff):
    """A tabela apagada que usa o \\newcolumntype que saiu do preâmbulo:
    fora do comentário, ela derrubaria o PDF, e fica nele."""
    CASO = (documento("""\
        Choveu forte durante toda a madrugada sobre as montanhas do sul.

        \\begin{table}[htbp]
        \\caption{\\label{tab:x}A tabela.}
        \\centering
        \\begin{tabular}{Y}
        Modelo \\\\
        \\end{tabular}
        \\end{table}

        Os gatos dormem empilhados perto do fogão de lenha aceso.
        """, "\\usepackage{array}\n\\newcolumntype{Y}{l}\n"),
            documento("""\
        Choveu forte durante toda a madrugada sobre as montanhas do sul.

        Os gatos dormem empilhados perto do fogão de lenha aceso.
        """, "\\usepackage{array}\n"))

    def test_tabular_fica_no_comentario(self):
        self.assertNotIn("{tabela apagada}", sem_comentarios(corpo(self.tex)))
        self.assertIn("tabela-no-latexdiff.py: não compila", self.erros)

    def test_compila(self):
        self.compila()


class TabelaNovaInteira(Latexdiff):
    """O float da tabela acrescentado inteiro: o tabular na moldura do
    float novo."""
    CASO = (com_tabela(None), com_tabela("Declarativo & map"))

    def test_tabular_na_moldura(self):
        texto = sem_comentarios(corpo(self.tex))
        self.assertIn("\\DIFmolduradatabela{DIFmolduranova}{tabela nova}", texto)

    def test_compila_nos_dois_motores(self):
        self.compila()
        self.compila(motor="lualatex")


class FiguraTikzAlterada(Latexdiff):
    CASO = FIGURA

    def test_compila(self):
        self.compila()

    def test_figura_velha_e_nova_com_a_palavra_trocada_pintada(self):
        texto = sem_comentarios(self.tex)
        self.assertNotIn("Gama", sem_comentarios(self.CASO[0]))
        self.assertIn("\\begin{tikzpicture}[DIFdelfigura=antes]", texto)
        self.assertIn("\\node[right=of a] (b) {\\DIFdelfig{Beta}};", texto)
        self.assertIn("\\begin{tikzpicture}[DIFaddfigura=depois]", texto)
        self.assertIn("\\node[right=of a] (b) {\\DIFaddfig{Gama}};", texto)


# A velha usa o \velho, que o preâmbulo novo só define no LuaLaTeX: à
# mostra, ela só compila nele.
SO_NO_LUALATEX = (figura("\\velho", "\\newcommand\\velho{Beta}\n"),
                  figura("Gama", "\\ifdefined\\directlua\\newcommand\\velho{Beta}\\fi\n"))


class FiguraConferidaNoLuaLaTeX(Latexdiff):
    """O filtro das figuras confere no motor do PDF: no LuaLaTeX, a velha
    que o pdflatex recusaria sai à mostra."""
    CASO = SO_NO_LUALATEX
    MOTOR = "lualatex"

    def test_velha_a_mostra_e_compila(self):
        self.assertIn("[DIFdelfigura=antes]", sem_comentarios(self.tex))
        self.compila(motor="lualatex")


class FiguraConferidaNoPdflatex(Latexdiff):
    """Sem o motor, o filtro confere no pdflatex, e a velha que só o
    LuaLaTeX compila fica no comentário."""
    CASO = SO_NO_LUALATEX

    def test_velha_no_comentario(self):
        self.assertNotIn("[DIFdelfigura=antes]", sem_comentarios(self.tex))
        self.compila()


SEM_FIGURA = documento("""\
    Antes da figura.

    Depois da figura.
    """, "\\usepackage{tikz}\n\\usetikzlibrary{positioning}\n")


class FiguraTikzAcrescentada(Latexdiff):
    CASO = (SEM_FIGURA, figura("Beta"))

    def test_compila(self):
        self.compila()

    def test_figura_nova_na_moldura(self):
        self.assertIn("\\begin{tikzpicture}[DIFaddfigura=figura nova]",
                      sem_comentarios(self.tex))


class FiguraTikzApagada(Latexdiff):
    CASO = (figura("Beta"), SEM_FIGURA)

    def test_compila(self):
        self.compila()

    def test_figura_apagada_sai_do_comentario_na_moldura(self):
        texto = sem_comentarios(self.tex)
        self.assertIn("\\begin{tikzpicture}[DIFdelfigura=figura apagada]", texto)
        self.assertIn("\\node[right=of a] (b) {Beta};", texto)


def duas(um, dois, flutuante=True):
    figuras = "".join(f"\\begin{{tikzpicture}}\n\\node (a) {{{no}}};\n"
                      "\\end{tikzpicture}\n" for no in (um, dois))
    if flutuante:
        figuras = f"\\begin{{figure}}\n\\centering\n{figuras}\\caption{{C.}}\n\\end{{figure}}\n"
    return documento("Antes.\n\n" + figuras + "\nDepois.\n", "\\usepackage{tikz}\n")


class DuasFigurasNoMesmoFloat(Latexdiff):
    CASO = (duas("Alfa um", "Beta um"), duas("Alfa dois", "Beta dois"))

    def test_compila(self):
        self.compila()

    def test_cada_figura_no_seu_par(self):
        texto = sem_comentarios(self.tex)
        self.assertEqual(texto.count("[DIFdelfigura=antes]"), 2)
        self.assertEqual(texto.count("[DIFaddfigura=depois]"), 2)


class FigurasForaDeFloat(Latexdiff):
    CASO = (duas("Alfa", "Beta um", flutuante=False),
            duas("Alfa", "Beta dois", flutuante=False))

    def test_compila(self):
        self.compila()

    def test_par_fora_de_float(self):
        texto = sem_comentarios(self.tex)
        self.assertIn("\\node (a) {Beta \\DIFdelfig{um}};", texto)
        self.assertIn("\\node (a) {Beta \\DIFaddfig{dois}};", texto)


def com_estilo(nome, minted=False):
    # Com o minted do texto/latex/src_code.sty e uma listagem, o documento só
    # compila com o shell escape restrito, que chama o latexminted.
    preambulo = "\\usepackage{minted}\n\\setminted{style=bw}\n" if minted else ""
    listagem = "\\begin{minted}{python}\nx = 1\n\\end{minted}\n" if minted else ""
    return documento(f"""\
    Antes.

    \\begin{{tikzpicture}}\\node[{nome}] {{Alfa}};\\end{{tikzpicture}}

    Depois.
    """ + listagem, f"\\usepackage{{tikz}}\n{preambulo}\\tikzset{{{nome}/.style={{draw}}}}\n")


class EstiloTiradoDoPreambulo(Latexdiff):
    """A figura velha usa um estilo que a versão nova tirou do preâmbulo:
    fora do comentário, ela pararia o pdflatex ("I do not know the key
    '/tikz/caixa'")."""
    CASO = (com_estilo("caixa"), com_estilo("bloco"))

    def test_compila(self):
        self.compila()

    def test_velha_fica_comentada(self):
        texto = sem_comentarios(self.tex)
        self.assertNotIn("DIFdelfigura=", texto)
        self.assertIn("[DIFaddfigura=figura alterada]", texto)


class EstiloTiradoComMinted(EstiloTiradoDoPreambulo):
    """O mesmo, com o minted no preâmbulo, como no TCC: sem o shell escape
    na compilação de teste do filtro, o .tex sem as figuras também falhava,
    e a velha voltava sem conferência."""
    CASO = (com_estilo("caixa", minted=True), com_estilo("bloco", minted=True))


def rotulo(cor, matematica=False):
    figura = f"\\begin{{tikzpicture}}\\node {{\\rotulo{{{cor}}}{{Alfa}}}};\\end{{tikzpicture}}"
    if matematica:
        figura = f"\\[ {figura} \\]"
    return documento(f"Antes.\n\n{figura}\n\nDepois.\n",
                     "\\usepackage{tikz}\n\\newcommand{\\rotulo}[2]{\\textcolor{#1}{#2}}\n")


class ArgumentoQueNaoETexto(Latexdiff):
    """O nome da cor, argumento de um comando do documento, pintado parava
    o pdflatex ("Use of \\@undeclaredcolor doesn't match its definition"):
    a compilação de teste devolve as figuras sem pintura."""
    CASO = (rotulo("red"), rotulo("blue"))

    def test_compila(self):
        self.compila()

    def test_figuras_sem_pintura(self):
        texto = sem_comentarios(self.tex)
        self.assertIn("\\rotulo{blue}{Alfa}", texto)
        self.assertIn("[DIFdelfigura=antes]", texto)


class FiguraNaMatematica(Latexdiff):
    """Na matemática, o \\par do parágrafo da figura velha não cabe."""
    CASO = (rotulo("red", matematica=True), rotulo("blue", matematica=True))

    def test_compila(self):
        self.compila()

    def test_velha_e_nova_a_mostra(self):
        # Sem o \ifmmode, o filtro recuaria para o .tex sem as figuras.
        self.assertIn("[DIFdelfigura=antes]", sem_comentarios(self.tex))


def com_largura(texto):
    return documento(f"""\
    Antes.

    \\begin{{figure}}
    \\begin{{tikzpicture}}\\newlength{{\\largura}}\\setlength{{\\largura}}{{3cm}}
    \\node[draw, minimum width=\\largura] {{{texto}}};\\end{{tikzpicture}}
    \\caption{{C.}}
    \\end{{figure}}
    """, "\\usepackage{tikz}\n")


class AlocacaoNaFigura(Latexdiff):
    """O \\newlength da figura compila na velha e na nova, cada uma sozinha,
    e não nas duas juntas ("Command \\largura already defined"): o .tex sai
    como sem o filtro."""
    CASO = (com_largura("quatro vertentes"), com_largura("quatro bibliotecas"))

    def test_compila(self):
        self.compila()

    def test_figura_como_sem_o_filtro(self):
        self.assertNotIn("figura=", sem_comentarios(self.tex))
        # Pelo recuo do filtro, e não por uma exceção dele.
        self.assertIn("não compila com as figuras", self.erros)


def em_negrito(texto):
    return documento(f"Antes.\n\n\\textbf{{\\begin{{tikzpicture}}\\node[draw] {{{texto}}};"
                     "\\end{tikzpicture}}\n\nDepois.\n", "\\usepackage{tikz}\n")


class FiguraNoArgumentoDeUmComando(Latexdiff):
    """No argumento do \\textbf, que não é \\long, o \\par do parágrafo da
    figura velha parava o pdflatex ("Paragraph ended before
    \\text@command was complete")."""
    CASO = (em_negrito("quatro vertentes"), em_negrito("quatro bibliotecas"))

    def test_compila(self):
        self.compila()

    def test_velha_e_nova_a_mostra(self):
        # Com o \par, o filtro recuaria para o .tex sem as figuras.
        texto = sem_comentarios(self.tex)
        self.assertIn("[DIFdelfigura=antes]", texto)
        self.assertIn("quatro \\DIFaddfig{bibliotecas}", texto)


class DeclaracaoQueSaiuDaFigura(Latexdiff):
    """O \\newlength sai de dentro da figura para antes dela: a velha à
    mostra o declararia de novo ("Command \\largura already defined"), o
    que só o documento inteiro mostra."""
    CASO = (documento("""\
        Antes.

        \\begin{tikzpicture}\\newlength{\\largura}\\setlength{\\largura}{3cm}
        \\node[draw, minimum width=\\largura] {quatro vertentes};\\end{tikzpicture}
        """, "\\usepackage{tikz}\n"), documento("""\
        Antes.

        \\newlength{\\largura}\\setlength{\\largura}{3cm}
        \\begin{tikzpicture}
        \\node[draw, minimum width=\\largura] {quatro bibliotecas};\\end{tikzpicture}
        """, "\\usepackage{tikz}\n"))

    def test_compila(self):
        self.compila()

    def test_sai_sem_as_figuras(self):
        # Cada versão compila sozinha, e o documento com elas, não.
        self.assertNotIn("figura=", sem_comentarios(self.tex))
        self.assertIn("não compila com as figuras", self.erros)


def legenda(rotulo, texto, citacao=""):
    return documento(f"""\
    \\begin{{figure}}\\fbox{{um}}\\caption{{\\label{{fig:primeira}}A primeira.}}\\end{{figure}}

    No Código~\\ref{{{rotulo}}}, {citacao}{texto}.

    Fora do apagado, o \\ref{{code:inexistente}}.

    \\begin{{figure}}\\fbox{{dois}}\\caption{{\\label{{{rotulo}}}{texto}.}}\\end{{figure}}
    """, "\\usepackage{hyperref}\n")


class RotuloTrocadoNaLegenda(Latexdiff):
    """A figura do contador trocada pela do cronômetro, com outro rótulo,
    como as listagens do latexdiff ao vivo de 2026-11-14: o \\ref apagado
    aponta para o rótulo velho, que o latexdiff comenta, e saía "??" ao
    lado do número novo. O trecho apagado cita também a primeira figura,
    cujo rótulo continua e dá o número, e o texto que continua cita um
    rótulo que nunca existiu, que fica "??". O .tex leva o fundo do
    LuaLaTeX sob o \\ifLuaTeX, e o pdflatex compila o mesmo .tex com as
    marcas do ulem. O MOTOR lualatex repete o do latexdiff ao vivo; sem
    tikzpicture no caso, ele não muda o .tex."""
    CASO = (legenda("code:contador", "o contador",
                    "que segue a Figura~\\ref{fig:primeira}, "),
            legenda("code:cronometro", "o cronômetro"))
    MOTOR = "lualatex"

    def test_os_dois_ref_ficam_no_texto_apagado(self):
        # O nome e o número saem do LaTeX, e não de uma troca no .tex.
        texto = sem_comentarios(self.tex)
        self.assertIn("\\DIFdel{\\ref{code:contador}, que segue a Figura~"
                      "\\ref{fig:primeira}, o contador}", texto)
        self.assertNotIn("\\label{code:contador}", texto)

    def test_ref_apagado_mostra_o_nome_ou_o_numero(self):
        for motor in ("lualatex", "pdflatex"):
            with self.subTest(motor=motor):
                log = self.compila(vezes=2, motor=motor)
                self.assertEqual(re.findall(r"Reference `(.*)' on page .* undefined", log),
                                 ["code:inexistente"])
                pdf = subprocess.run(
                    HOST + ["pdftotext", str(self.dir / "latexdiff.pdf"), "-"],
                    capture_output=True, text=True, check=True).stdout
                pdf = " ".join(pdf.split())
                # Sem o acento, que o pdftotext separa da letra no pdflatex.
                self.assertIn("code:contador, que segue", pdf)
                self.assertIn("segue a Figura 1,", pdf)
                self.assertNotIn("fig:primeira", pdf)
                self.assertEqual(pdf.count("??"), 1)
                self.assertIn("Fora do apagado, o ??.", pdf)


def pagina_que_sai_no_apagado(apagado):
    """A legenda com um \\ref vai ao .lof por um \\write, que o TeX expande
    quando a página sai. A régua da altura do texto passa do fim da
    página, e o LaTeX só a solta no começo do parágrafo seguinte, que,
    aberto pelo \\DIFdel, a solta dentro dele. A régua é o \\vrule
    primitivo: o \\rule do LaTeX passa pelo \\@ifnextchar, que redefine o
    \\reserved@a depois do do \\item."""
    return documento(f"""\
    \\begin{{figure}}[h]\\centering\\fbox{{um}}
    \\caption{{Como a Figura~\\ref{{fig:um}}.}}\\label{{fig:um}}\\end{{figure}}

    \\begin{{itemize}}
    \\item \\vrule width 1pt height \\textheight\\relax

    {apagado}O texto que fica.
    \\item O item seguinte.
    \\end{{itemize}}
    """, "\\usepackage{hyperref}\n")


class PaginaQueSaiNoTextoApagado(Latexdiff):
    """A v0.13 contra a v0.12 parou o LuaLaTeX com "Use of \\@item doesn't
    match its definition", na página que saiu no começo de um parágrafo
    apagado, numa lista, com no .aux a entrada do .lof da legenda que
    cita a figura da grade do núcleo (\\ref{fig:grade-do-nucleo}): no
    \\write, o \\ref era o \\DIFrefapagado do \\DIFdel, que se expande e
    chama o \\@ifstar, e o TeX expandia o \\reserved@a que estivesse
    definido. Aqui, sem o conserto, o LuaLaTeX para no \\@item, como na
    v0.13, e o pdflatex, no \\@undeclaredcolor do \\color do \\DIFdel
    dele."""
    CASO = (pagina_que_sai_no_apagado("Uma frase saiu. "),
            pagina_que_sai_no_apagado(""))

    def test_o_paragrafo_comeca_no_apagado(self):
        self.assertIn("\n\\DIFdelbegin \\DIFdel{Uma frase saiu. }", self.tex)

    def test_compila_nos_dois_motores(self):
        for motor in ("lualatex", "pdflatex"):
            with self.subTest(motor=motor):
                self.compila(vezes=2, motor=motor)
                aux = (self.dir / "latexdiff.aux").read_text(encoding="utf-8")
                self.assertIn("Como a Figura~\\ref {fig:um}", aux)


# O \pergunta e o pdfcomment como na classe do TCC (texto/latex/unemat-comp.cls).
PERGUNTA = ("\\usepackage{hyperref}\n\\usepackage{glossaries}\n"
            "\\newglossaryentry{dc}{name={DC}, plural={DCs},\n"
            "  description={dimensão cognitiva}}\n"
            "\\usepackage{pdfcomment}\n"
            "\\pdfstringdefDisableCommands{%\n"
            "  \\def\\gls#1{\\glsentrytext{#1}}\\def\\glspl#1{\\glsentryplural{#1}}}\n"
            "\\newcommand*{\\pergunta}[3]{\\pdftooltip{\\hyperlink{perg:#1}{#2}}{#3}}\n")
QP1_VELHA = ("pelas \\glspl{dc}, como difere a usabilidade da notação do código "
             "de interfaces gráficas entre modelos de programação que vão do "
             "imperativo ao declarativo na propagação, do estado aos derivados e "
             "à tela, e na orquestração, do evento ao estado?")
QP1_NOVA = ("pelas \\glspl{dc}, como difere a usabilidade da notação do código "
            "de interfaces gráficas entre modelos de programação que respondem à "
            "combinação de fluxos de eventos e ao gerenciamento de estado de "
            "modos que vão do imperativo ao declarativo?")


def pergunta(enunciado):
    return documento(f"""\
    \\hypertarget{{perg:p1}}{{}}Pergunta-se: \\gls{{dc}}.

    A \\pergunta{{p1}}{{QP1}}{{{enunciado}}} é exploratória, e a
    \\pergunta{{p11}}{{QP1.1}}{{Como muda essa diferença?}} também.
    """, PERGUNTA)


class EnunciadoDaPerguntaMudado(Latexdiff):
    """A QP1 de 8aadcdfd e a de 90f17217, com o \\glspl no enunciado: o
    \\pergunta apagado ia para o comentário %DIFDELCMD, de onde o \\DELglspl
    saía com a chave do fim, e o LuaLaTeX parava em "Too many }'s".
    Declarado seguro, o \\pergunta velho sai inteiro no \\DIFdel e o novo
    no \\DIFadd, o que não mudou sai sem marca, e a sigla fica no balão."""
    CASO = (pergunta(QP1_VELHA), pergunta(QP1_NOVA))
    MOTOR = "lualatex"

    def test_compila_nos_dois_motores_com_a_sigla_no_balao(self):
        # Sem o \pdfstringdefDisableCommands do script, o hyperref tira o
        # \DELglspl e o \ADDglspl do balão, com este aviso.
        for motor in ("lualatex", "pdflatex"):
            log = self.compila(motor=motor)
            self.assertNotIn("Token not allowed", log, motor)

    def test_velha_e_nova_inteiras_na_marca(self):
        texto = sem_comentarios(self.tex)
        self.assertNotIn("DIFDELCMD", self.tex)
        velha = QP1_VELHA.replace("\\glspl", "\\DELglspl")
        nova = QP1_NOVA.replace("\\glspl", "\\ADDglspl")
        self.assertRegex(texto, r"\\DIFdel\{\\pergunta\{p1\}\{QP1\}\{"
                         + re.escape(velha) + r"\}\s*\}")
        self.assertRegex(texto, r"\\DIFadd\{\\pergunta\{p1\}\{QP1\}\{"
                         + re.escape(nova) + r"\}\s*\}")
        self.assertIn("\\pergunta{p11}{QP1.1}{Como muda essa diferença?} também",
                      texto)


def verbete(rotulo, descricao):
    return (f"\\newglossaryentry{{{rotulo}}}{{name={{{rotulo}}},\n"
            f"  description={{{descricao}}}}}\n")


# O \dif@abre e o \dif@fecha fazem as vezes do que o bin/anotar-latexdiff.py
# define.
GLOSSARIES = ("\\usepackage{glossaries}\n\\makenoidxglossaries\n"
              "\\loadglsentries{glossario}  % os termos\n"
              "\\makeatletter\\newcommand\\dif@abre{\\typeout{DIF-ABRE}}"
              "\\newcommand\\dif@fecha{\\typeout{DIF-FECHA}}\\makeatother\n")


class GlossarioMudado(Latexdiff):
    """O verbete do núcleo muda de descrição, e o do entorno sai, junto do
    único uso dele no texto: a descrição velha e a nova saem no glossário,
    e o \\DELgls do texto apagado acha o rótulo que saiu."""
    CASO = (documento("""\
        O \\gls{nucleo} e o \\gls{entorno}.

        \\printnoidxglossaries
        """, GLOSSARIES), documento("""\
        O \\gls{nucleo}.

        \\printnoidxglossaries
        """, GLOSSARIES))
    GLOSSARIO = (verbete("nucleo", "As \\emph{sete} interfaces.")
                 + verbete("entorno", "O Cycle.js."),
                 verbete("nucleo", "As \\emph{cinco} interfaces."))

    def test_compila_e_marca_a_pagina(self):
        # Uma chamada por campo marcado que sai no glossário: a descrição
        # do núcleo, com a velha e a nova, e a do entorno, que saiu e o
        # texto apagado usa (o \DIFglsusou o põe na lista); o título dele,
        # sem o text, fica sem marca. Cada uma abre e fecha, para a página
        # da continuação também entrar.
        log = self.compila(vezes=2)
        self.assertEqual((log.count("DIF-ABRE"), log.count("DIF-FECHA")), (3, 3))

    def test_compila_no_lualatex(self):
        # O fundo do lua-ul no glossário, no \DIFdel e no \DELgls do texto.
        log = self.compila(vezes=2, motor="lualatex")
        self.assertEqual((log.count("DIF-ABRE"), log.count("DIF-FECHA")), (3, 3))
        self.assertIn("lua-ul.sty", log)

    def test_fundo_num_lugar_so(self):
        # As marcas do texto, da sigla e do glossário passam pelo \DIFfundo,
        # o único \highLight da saída.
        texto = sem_comentarios(self.tex)
        self.assertEqual(texto.count("\\highLight"), 1)
        self.assertIn("\\providecommand{\\DIFfundo}[2]{{\\protect\\highLight[#1]{#2}}}",
                      texto)

    def test_descricao_velha_e_nova_no_lugar_do_loadglsentries(self):
        texto = sem_comentarios(self.tex)
        self.assertNotIn("\\loadglsentries{glossario}", texto)
        # O \emph{sete} conta como uma palavra, no tom forte; o resto, no claro.
        self.assertIn("\\DIFglsdel{\\DIFglsdeligual{As }"
                      "\\DIFglsdelmudou{\\emph{sete}}"
                      "\\DIFglsdeligual{ interfaces.}}"
                      "\\DIFglsrecuo{nucleo}"
                      "\\DIFglsadd{\\DIFglsaddigual{As }"
                      "\\DIFglsaddmudou{\\emph{cinco}}"
                      "\\DIFglsaddigual{ interfaces.}}", texto)
        self.assertIn("\\DIFglsdel{\\DIFglsdelmudou{O Cycle.js.}}", texto)
        self.assertIn("\\DELgls{entorno}", texto)
        self.assertIn("\\DIFglssaiu{entorno}", texto)


BIBLATEX = ("\\usepackage[backend=biber,backref]{biblatex}\n"
            "\\addbibresource{refs.bib}\n"
            "\\makeatletter\\newcommand\\dif@abre{\\typeout{DIF-ABRE}}"
            "\\newcommand\\dif@fecha{\\typeout{DIF-FECHA}}\\makeatother\n")
REFS = "".join(f"@book{{{chave}, author={{{autor}}}, title={{{titulo}}}, "
               f"publisher={{Editora}}, year={{{ano}}}}}\n"
               for chave, autor, titulo, ano in (
                   ("ammerlaan2015", "Ammerlaan, Erik", "Old Habits Die Hard", 2015),
                   ("fica2020", "Fica, Ana", "Livro que fica", 2020),
                   ("nova2024", "Nova, Beto", "Livro novo", 2024)))


@unittest.skipUnless(TEX, "sem latexdiff ou pdflatex")
class BibliografiaComFonteQueSaiEOutraQueEntra(Latexdiff):
    """As duas citações de Ammerlaan saem do texto, e a de Nova entra: a
    referência de Ammerlaan continua na lista, pela citação apagada e
    pelo \\nocite que o filtro põe para as chaves que saíram, e
    ganha a marca do que saiu, e a de Nova, a do que entrou; a de Fica,
    citada nos dois lados, fica sem marca. Cada marca chama o \\dif@abre
    e o \\dif@fecha, para a página da referência contar entre as páginas
    com marca."""
    CASO = (documento("""\
        \\textcite[p. 506]{ammerlaan2015} sugerem o hábito, como em
        \\textcite{fica2020}, com a classe grande \\cite[p. 505]{ammerlaan2015}.

        \\printbibliography
        """, BIBLATEX), documento("""\
        Como em \\textcite{fica2020} e \\textcite{nova2024}.

        \\printbibliography
        """, BIBLATEX))

    def compila_com_biber(self, motor):
        (self.dir / "refs.bib").write_text(REFS, encoding="utf-8")
        self.compila(motor=motor)
        biber = subprocess.run(HOST + ["sh", "-c", 'cd "$1" && exec biber latexdiff',
                                       "sh", str(self.dir)],
                               capture_output=True, text=True)
        self.assertEqual(biber.returncode, 0, biber.stdout[-2000:])
        return self.compila(motor=motor)

    def test_marca_a_que_saiu_e_a_que_entrou(self):
        texto = sem_comentarios(self.tex)
        self.assertIn("\\csdef{DIFbib@saiu@ammerlaan2015}{}", texto)
        self.assertIn("\\csdef{DIFbib@entrou@nova2024}{}", texto)
        self.assertNotIn("fica2020}{}", texto)

    def test_compila_no_lualatex_e_marca_a_pagina(self):
        log = self.compila_com_biber("lualatex")
        self.assertEqual((log.count("DIF-ABRE"), log.count("DIF-FECHA")), (2, 2))
        self.assertIn("lua-ul.sty", log)

    def test_compila_no_pdflatex_e_marca_a_pagina(self):
        log = self.compila_com_biber("pdflatex")
        self.assertEqual((log.count("DIF-ABRE"), log.count("DIF-FECHA")), (2, 2))


@unittest.skipUnless(TEX, "sem latexdiff ou pdflatex")
class BibliografiaComNociteApagado(BibliografiaComFonteQueSaiEOutraQueEntra):
    """O \\nocite apagado vai para um comentário %DIFDELCMD, como a
    citação de outros lugares que o latexdiff comenta, e o biblatex não o
    vê: a referência continua na lista, pelo \\nocite que o filtro
    acrescenta, com a marca do que saiu."""
    CASO = (documento("""\
        \\nocite{ammerlaan2015}Como em \\textcite{fica2020}.

        \\printbibliography
        """, BIBLATEX), documento("""\
        Como em \\textcite{fica2020}.

        \\printbibliography
        """, BIBLATEX))

    def test_marca_a_que_saiu_e_a_que_entrou(self):
        texto = sem_comentarios(self.tex)
        self.assertIn("\\csdef{DIFbib@saiu@ammerlaan2015}{}", texto)
        self.assertNotIn("\\nocite{ammerlaan2015}Como", texto)

    def test_compila_no_lualatex_e_marca_a_pagina(self):
        log = self.compila_com_biber("lualatex")
        self.assertEqual((log.count("DIF-ABRE"), log.count("DIF-FECHA")), (1, 1))

    def test_compila_no_pdflatex_e_marca_a_pagina(self):
        log = self.compila_com_biber("pdflatex")
        self.assertEqual((log.count("DIF-ABRE"), log.count("DIF-FECHA")), (1, 1))


def termo(rotulo, descricao):
    return (f"\\newglossaryentry{{{rotulo}}}{{name={{{rotulo}}}, "
            f"sort={{{rotulo}}},\n  text={{{rotulo}}}, "
            f"description={{{descricao}}}}}\n")


class GlossarioTermoInteiro(Latexdiff):
    """No glossário do estilo list, de que o termos da classe deriva, o
    "entorno" sai junto do único uso no texto e o "núcleo" entra, os dois
    com o text e o sort: o título marcado vai para o rótulo do \\item, que
    o \\glstarget põe numa caixa."""
    CASO = (documento("""\
        O \\gls{entorno}.

        \\printnoidxglossaries
        """, GLOSSARIES), documento("""\
        O \\gls{nucleo}.

        \\printnoidxglossaries
        """, GLOSSARIES))
    GLOSSARIO = (termo("entorno", "O Cycle.js."),
                 termo("nucleo", "As cinco interfaces."))

    def test_compila_e_marca_titulo_e_descricao(self):
        # O título e a descrição do núcleo e do entorno: quatro marcas.
        for motor in ("lualatex", "pdflatex"):
            log = self.compila(vezes=2, motor=motor)
            self.assertEqual((log.count("DIF-ABRE"), log.count("DIF-FECHA")),
                             (4, 4), motor)
        texto = sem_comentarios(self.tex)
        self.assertIn("name={\\DIFglsadd{\\DIFglsaddmudou{nucleo}}}", texto)
        self.assertIn("name={\\DIFglsdel{\\DIFglsdelmudou{entorno}}}", texto)


def sigla(rotulo, nome, descricao):
    return (f"\\newglossaryentry{{{rotulo}}}{{type=\\acronymtype, "
            f"name={{{nome}}}, sort={{{nome}}},\n  text={{{nome}}}, "
            f"description={{{descricao}}}}}\n")


# A lista de siglas da classe, uma longtable fora de lista (o estilo siglas
# do texto/latex/unemat-comp.cls), e as siglas carregadas antes do glossário,
# como no texto/latex/tcc.tex.
SIGLAS = ("\\usepackage{longtable}\n\\usepackage[acronym]{glossaries}\n"
          "\\makenoidxglossaries\n"
          "\\newglossarystyle{siglas}{\\setglossarystyle{long}%\n"
          "  \\renewenvironment{theglossary}"
          "{\\begin{longtable}[l]{@{}p{.18\\textwidth}p{.7\\textwidth}@{}}}"
          "{\\end{longtable}}}\n"
          "\\loadglsentries{siglas}\n\\loadglsentries{glossario}\n"
          "\\makeatletter\\newcommand\\dif@abre{\\typeout{DIF-ABRE}}"
          "\\newcommand\\dif@fecha{\\typeout{DIF-FECHA}}\\makeatother\n")


def lista_de_siglas(corpo):
    return documento(corpo + """
        \\printnoidxglossary[type=\\acronymtype, style=siglas]
        \\printnoidxglossary[type=main]
        """, SIGLAS)


class SiglasMudadas(Latexdiff):
    """Na lista de siglas, a API muda de forma longa, a DIEL entra, a XML
    sai junto do único uso dela no texto, e o termo "núcleo" vai do
    glossário para as siglas: a velha e a nova descrição na mesma célula, a
    sigla nova e a que saiu com o título marcado, e o rótulo que muda de
    lista definido uma vez só."""
    CASO = (lista_de_siglas("O \\gls{api}, o \\gls{xml} e o \\gls{nucleo}.\n"),
            lista_de_siglas("O \\gls{api}, o \\gls{diel} e o \\gls{nucleo}.\n"))
    SIGLAS = (sigla("api", "API", "Application Programming Interface")
              + sigla("xml", "XML", "Extensible Markup Language"),
              sigla("api", "API", "Application Programming Interface, a fronteira")
              + sigla("diel", "DIEL", "Declarative Interaction Event Log")
              + sigla("nucleo", "NUC", "As cinco interfaces."))
    GLOSSARIO = ("\\newglossaryentry{nucleo}{name={nucleo}, sort={nucleo},\n"
                 "  text={nucleo}, description={As cinco interfaces.}}\n",
                 "")
    MOTOR = "lualatex"

    def test_compila_e_marca_as_tres_siglas(self):
        # API: a descrição velha e a nova (2); DIEL: o título e a descrição
        # (2); XML, que saiu e o texto apagado usa: o título e a descrição
        # (2); o núcleo, novo nas siglas: o título e a descrição (2).
        for motor in ("lualatex", "pdflatex"):
            log = self.compila(vezes=2, motor=motor)
            self.assertEqual((log.count("DIF-ABRE"), log.count("DIF-FECHA")),
                             (8, 8), motor)

    def test_forma_longa_na_linha_da_sigla(self):
        # A célula p{} da longtable começa em modo vertical, e a cor do
        # pdflatex, aberta ali, a fazia descer uma linha: a forma longa
        # marcada saía embaixo da sigla, e não ao lado.
        for motor in ("lualatex", "pdflatex"):
            self.compila(vezes=2, motor=motor)
            texto = subprocess.run(
                HOST + ["pdftotext", "-layout",
                        str(self.dir / "latexdiff.pdf"), "-"],
                capture_output=True, text=True, check=True).stdout
            for linha in (r"API +Application Programming Interface$",
                          r"DIEL +Declarative Interaction Event Log",
                          r"NUC +As cinco interfaces",
                          r"XML +Extensible Markup Language"):
                self.assertRegex(texto, re.compile(linha, re.M), motor)

    def test_rotulo_que_muda_de_lista_se_define_uma_vez(self):
        texto = sem_comentarios(self.tex)
        self.assertEqual(texto.count("\\newglossaryentry{nucleo}"), 1)
        self.assertNotIn("\\DIFglssaiu{nucleo}", texto)
        self.assertIn("\\DIFglssaiu{xml}", texto)
        self.assertIn("name={\\DIFglsadd{\\DIFglsaddmudou{DIEL}}}", texto)
        self.assertIn("name={\\DIFglsdel{\\DIFglsdelmudou{XML}}}", texto)
        self.assertNotIn("\\loadglsentries", texto)


class GlossarioDescricaoNoTexto(Latexdiff):
    """O \\glsdesc no corpo imprime a descrição marcada fora da lista do
    glossário: o \\DIFglsrecuo vira um espaço, e não o \\par com o
    \\makelabel, que fora de uma lista é o erro "Lonely \\item"."""
    CASO = (documento("""\
        O \\gls{nucleo}: \\glsdesc{nucleo}

        \\printnoidxglossaries
        """, GLOSSARIES), ) * 2
    GLOSSARIO = (verbete("nucleo", "As sete interfaces."),
                 verbete("nucleo", "As cinco interfaces."))

    def test_compila_nos_dois_motores(self):
        self.assertIn("\\DIFglsrecuo{nucleo}", self.tex)
        self.compila(vezes=2)
        self.compila(vezes=2, motor="lualatex")


# Uma página e um terço de texto, medida pelo \pagetotal no article, para a
# descrição que começa no alto da primeira página, depois do título do
# glossário, continuar na segunda e acabar antes do fim dela.
DESCRICAO_LONGA = "Nova. " + "palavra " * 600 + "fimdadescricao."


class GlossarioQueContinua(Latexdiff):
    """A descrição nova do verbete começa na primeira página e continua na
    segunda, e o glossário acaba ali; a terceira página não mudou. Com o
    preâmbulo do montar do bin/anotar-latexdiff.py, que pede o hyperref,
    como a classe do TCC o carrega, o \\DIFglsadd abre e
    fecha a conta das marcas, e a página da continuação também entra no PDF
    só com as páginas alteradas; a marca que só gravava a página do começo
    (o \\dif@pagina) deixava a segunda de fora. Os \\dif@abre e \\dif@fecha
    de teste do GLOSSARIES ficam no preâmbulo, e o do montar, que vem
    depois, os redefine."""
    CASO = (documento("""\
        O \\gls{nucleo}.

        \\printnoidxglossaries

        \\clearpage
        Depois.
        """, "\\usepackage{hyperref}\n" + GLOSSARIES), ) * 2
    GLOSSARIO = (verbete("nucleo", "Curta."), verbete("nucleo", DESCRICAO_LONGA))

    def test_página_da_continuação_entra(self):
        subprocess.run([str(ANOTAR), "montar", str(self.dir / "latexdiff.tex")],
                       check=True)
        (self.dir / "difresumo.tex").write_text("", encoding="utf-8")
        self.compila(vezes=2)
        texto = subprocess.run(HOST + ["pdftotext", str(self.dir / "latexdiff.pdf"), "-"],
                               capture_output=True, text=True, check=True).stdout
        paginas = texto.split("\f")
        # O caso só vale se a descrição começa na primeira página, acaba na
        # segunda e a terceira tem só o Depois.
        self.assertEqual([("palavra" in p, "fimdadescricao" in p, "Depois" in p)
                          for p in paginas[:3]],
                         [(True, False, False), (True, True, False),
                          (False, False, True)])
        aux = (self.dir / "latexdiff.aux").read_text(encoding="utf-8", errors="replace")
        self.assertEqual(sorted({p["fisica"] for p in anotar.paginas_alteradas(aux)}),
                         [1, 2])


def movidas(no_comeco, quebra="\\clearpage", palavras=300, hyperref=True, pacotes=""):
    """A figura, a listagem e a tabela no começo do texto, ou no fim,
    depois da quebra e das palavras: entre as duas versões, elas mudam
    de lugar. Com poucas palavras, o latexdiff casaria as ilustrações e
    marcaria o texto como movido."""
    floats = (
        "\\begin{figure}[htbp]\n\\caption{\\label{fig:a}A figura.}\n\\centering\n"
        "\\begin{tikzpicture}\n\\node[draw] {Estado A};\n\\end{tikzpicture}\n"
        "\\end{figure}\n\n"
        "\\begin{listing}[htbp]\n\\caption{\\label{code:a}A listagem.}\n"
        "\\begin{minted}[]{js}\nconst xs = [1, 2, 3];\n\\end{minted}\n"
        "\\end{listing}\n\n"
        "\\begin{table}[htbp]\n\\caption{\\label{tab:a}A tabela.}\n\\centering\n"
        "\\begin{tabular}{ll}\na & b \\\\\n\\end{tabular}\n\\end{table}\n\n")
    meio = " ".join(f"palavra{i}" for i in range(palavras))
    return documento(
        "Texto um.\n\n" + (floats if no_comeco else "") + "Texto dois. " + meio
        + "\n\n" + quebra + "\nTexto três.\n\n" + ("" if no_comeco else floats),
        "\\usepackage{minted}\n\\usepackage{tikz}\n" + pacotes
        + ("\\usepackage{hyperref}\n" if hyperref else ""))


class Movidas(Latexdiff):
    """A figura, a listagem e a tabela que mudam da primeira página para
    a terceira: o bin/movida-no-latexdiff.py põe o \\DIFmovida antes da
    marca de cada uma, nos dois lugares, e a aba diz a página do outro
    lugar, com o link a ele."""
    CASO = (movidas(True), movidas(False))

    def test_cada_ilustracao_nos_dois_lugares(self):
        texto = sem_comentarios(corpo(self.tex))
        for tipo, rotulo in (("figura", "fig:a"), ("listagem", "code:a"),
                             ("tabela", "tab:a")):
            for lado in ("velha", "nova"):
                self.assertEqual(
                    texto.count("\\DIFmovida{%s}{%s}{%s}" % (lado, tipo, rotulo)), 1)

    def paginas(self, motor):
        self.compila(vezes=2, motor=motor)
        aux = (self.dir / "latexdiff.aux").read_text(encoding="utf-8")
        return dict(re.findall(r"\\newlabel\{DIFmovida-(\w+-[\w:]+)\}\{\{[^{}]*\}\{(\d+)\}",
                               aux))

    def test_paginas_e_rotulos_nos_dois_motores(self):
        for motor in ("pdflatex", "lualatex"):
            with self.subTest(motor=motor):
                paginas = self.paginas(motor)
                for rotulo in ("fig:a", "code:a", "tab:a"):
                    self.assertEqual(paginas["velha-" + rotulo], "1")
                    self.assertEqual(paginas["nova-" + rotulo], "3")
                texto = subprocess.run(
                    HOST + ["pdftotext", str(self.dir / "latexdiff.pdf"), "-"],
                    capture_output=True, text=True).stdout
                # O ActualText dá a aba numa linha, como a busca a acha.
                for tipo in ("figura", "listagem", "tabela"):
                    self.assertEqual(texto.count(tipo + " movida p/ a p. 3\n"), 1, texto)
                    self.assertEqual(texto.count(tipo + " movida da p. 1\n"), 1, texto)
                self.assertEqual(texto.count("movida"), 6, texto)
                # A legenda do lugar velho, numa linha própria, com o
                # número do novo: sem o caption, o parágrafo centrado.
                for legenda in ("Figure 1 – A figura.", "Listing 1 – A listagem.",
                                "Table 1 – A tabela."):
                    self.assertEqual(texto.count("\n" + legenda + "\n"), 1, texto)


class MovidasComCaption(Latexdiff):
    """O documento com o pacote caption, como o do TCC: a legenda do lugar
    velho é o \\caption* do tipo, sem entrada na lista."""
    CASO = (movidas(True, pacotes="\\usepackage{caption}\n"),
            movidas(False, pacotes="\\usepackage{caption}\n"))

    def test_legenda_no_lugar_velho(self):
        self.compila(vezes=2, motor="lualatex")
        texto = subprocess.run(
            HOST + ["pdftotext", str(self.dir / "latexdiff.pdf"), "-"],
            capture_output=True, text=True).stdout
        for legenda in ("Figure 1 – A figura.", "Listing 1 – A listagem.",
                        "Table 1 – A tabela."):
            self.assertEqual(texto.count("\n" + legenda + "\n"), 1, texto)
        # Só a figura nova entra na lista de figuras.
        aux = (self.dir / "latexdiff.aux").read_text(encoding="utf-8")
        self.assertEqual(aux.count("\\@writefile{lof}"), 1, aux)

    def test_espaco_depois_do_lugar_velho(self):
        # A tabela é a última do lugar velho: do "b" da linha dela ao
        # "Texto dois.", o entrelinhamento (12pt no article) e o
        # \intextsep do \DIFmovidafim (12pt menos 2pt de encolhimento).
        self.compila(vezes=2, motor="lualatex")
        html = subprocess.run(HOST + ["pdftotext", "-f", "1", "-l", "1", "-bbox",
                                      str(self.dir / "latexdiff.pdf"), "-"],
                              capture_output=True, text=True, check=True).stdout
        palavras = [(float(x), float(y), w) for x, y, w in re.findall(
            r'<word xMin="([\d.]+)" yMin="([\d.]+)"[^>]*>([^<]*)</word>', html)]
        i = next(i for i, (_, _, w) in enumerate(palavras) if w == "dois.")
        b = next(y for _, y, w in reversed(palavras[:i]) if w == "b")
        self.assertGreaterEqual(palavras[i][1] - b, 12 + 10)
        # O "Texto dois." abre um parágrafo novo nas duas versões, e
        # leva o recuo: o \par depois do \DIFmovidafim desfaz o
        # \@doendpe.
        margem = min(x for x, _, w in palavras if w.startswith("palavra"))
        self.assertGreater(palavras[i - 1][0] - margem, 5)


class MovidasNoMeioDoParagrafo(Latexdiff):
    """As ilustrações sem linha em branco antes da figura nem depois da
    tabela: na versão nova, o "Texto dois." continua o parágrafo do
    "Texto um."; na velha, as linhas em branco entre os floats já
    fecham esse parágrafo, mas ficam dentro do bloco apagado e não
    contam. No lugar velho, ele sai sem recuo, depois do espaço do
    \\DIFmovidafim, como na nova."""
    CASO = (movidas(True).replace("Texto um.\n\n", "Texto um.\n")
            .replace("\\end{table}\n\nTexto dois.", "\\end{table}\nTexto dois."),
            movidas(False).replace("Texto um.\n\nTexto dois.", "Texto um.\nTexto dois."))

    def test_continuacao_sem_recuo(self):
        self.compila(vezes=2, motor="lualatex")
        html = subprocess.run(HOST + ["pdftotext", "-f", "1", "-l", "1", "-bbox",
                                      str(self.dir / "latexdiff.pdf"), "-"],
                              capture_output=True, text=True, check=True).stdout
        palavras = [(float(x), w) for x, w in
                    re.findall(r'<word xMin="([\d.]+)"[^>]*>([^<]*)</word>', html)]
        inicio = [x for (x, w), (_, w2) in zip(palavras, palavras[1:])
                  if w == "Texto" and w2 == "dois."]
        self.assertEqual(len(inicio), 1, palavras)
        # A margem é a menor posição das palavras do parágrafo, que
        # passam de uma linha; o "Texto" de "Texto dois." começa nela.
        margem = min(x for x, w in palavras if w.startswith("palavra"))
        self.assertAlmostEqual(inicio[0], margem, delta=.5)


class MovidasComAQuebraRemovida(MovidasNoMeioDoParagrafo):
    """A versão velha tinha uma linha em branco depois das ilustrações, e
    a nova continua o parágrafo do "Texto um.": a linha em branco é só
    do bloco apagado, e o "Texto dois." sai sem recuo, como na nova."""
    CASO = (movidas(True).replace("Texto um.\n\n", "Texto um.\n"),
            MovidasNoMeioDoParagrafo.CASO[1])


class MovidasComAFonteEAQuebraRemovida(Latexdiff):
    """A tabela termina na "Fonte:", em modo horizontal, como as
    ilustrações do TCC, e só a versão velha tinha a linha em branco
    depois dela: o ¶ do bin/marcar-quebras.py sai depois da "Fonte:",
    antes do \\par do \\DIFmovidafim, que o apagaria."""
    CASO = tuple(lado.replace("\\end{table}", "Fonte: o autor.\n\\end{table}")
                 for lado in MovidasComAQuebraRemovida.CASO)

    def test_pilcrow_depois_da_fonte(self):
        self.compila(vezes=2, motor="lualatex")
        texto = subprocess.run(
            HOST + ["pdftotext", "-f", "1", "-l", "1", str(self.dir / "latexdiff.pdf"), "-"],
            capture_output=True, text=True, check=True).stdout
        self.assertIn("Fonte: o autor. ¶", texto)


class MovidasNaMesmaPagina(Latexdiff):
    """As três mudam de lugar dentro da mesma página: as abas dizem
    "nesta p.", sem número."""
    CASO = (movidas(True, quebra="", palavras=60), movidas(False, quebra="", palavras=60))

    def test_nesta_pagina(self):
        self.compila(vezes=2, motor="lualatex")
        texto = subprocess.run(
            HOST + ["pdftotext", str(self.dir / "latexdiff.pdf"), "-"],
            capture_output=True, text=True).stdout
        self.assertEqual(texto.count(" movida nesta p.\n"), 6, texto)
        self.assertNotIn("p/ a p.", texto)


class MovidasSemHyperref(Latexdiff):
    """O documento sem o hyperref: a aba sai sem o link, e o ActualText
    não depende dele."""
    CASO = (movidas(True, hyperref=False), movidas(False, hyperref=False))

    def test_compila_nos_dois_motores(self):
        for motor in ("pdflatex", "lualatex"):
            with self.subTest(motor=motor):
                self.compila(vezes=2, motor=motor)
                texto = subprocess.run(
                    HOST + ["pdftotext", str(self.dir / "latexdiff.pdf"), "-"],
                    capture_output=True, text=True).stdout
                self.assertEqual(texto.count("figura movida p/ a p. 3\n"), 1, texto)


@unittest.skipUnless(TEX, "sem latexdiff ou pdflatex no host")
class CorDaPalavraPintada(unittest.TestCase):
    """A palavra pintada no nó de texto branco, como na caixa roxa do
    núcleo, sai no tom claro, e no de texto preto, no azul ou no vermelho
    escuro: o \\DIFfigcor do preâmbulo do bin/figura-no-latexdiff.py, compilado,
    escreve no .log a cor em que cada palavra sai."""

    def test_tom_claro_so_no_texto_claro(self):
        self.assertEqual(self.cores("pdflatex"),
                         {"add-claro": "A8DCFF", "add-escuro": "0000FF",
                          "del-claro": "FFC8C8", "del-escuro": "A80000"})

    def test_figura_nova_em_verde_no_lualatex(self):
        # Como o \DIFadd do fundo do bin/latexdiff-tcc.sh.
        self.assertEqual(self.cores("lualatex"),
                         {"add-claro": "A8F0A8", "add-escuro": "006400",
                          "del-claro": "FFC8C8", "del-escuro": "A80000"})

    def cores(self, motor):
        spec = importlib.util.spec_from_file_location(
            "figura_no_latexdiff", SCRIPT.with_name("figura-no-latexdiff.py"))
        filtro = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(filtro)
        nos = "".join(
            f"\\node[{opcoes}] {{\\{cmd}{{\\cor{{{nome}}}x}}}};\n"
            for nome, cmd, opcoes in (
                ("add-claro", "DIFaddfig", "fill=black, text=white"),
                ("add-escuro", "DIFaddfig", "draw"),
                ("del-claro", "DIFdelfig", "fill=black, text=white"),
                ("del-escuro", "DIFdelfig", "fill=yellow")))
        tex = documento(
            "\\begin{tikzpicture}\n" + nos + "\\end{tikzpicture}\n",
            "\\usepackage{tikz}\n" + filtro.PREAMBULO
            + "\\newcommand{\\cor}[1]{\\extractcolorspec{.}\\spec"
            "\\expandafter\\convertcolorspec\\spec{HTML}\\html\\typeout{COR #1 \\html}}\n")
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "cor.tex").write_text(tex, encoding="utf-8")
            pdf = subprocess.run(
                HOST + ["sh", "-c", 'cd "$1" && exec "$2" -interaction=nonstopmode '
                        '-halt-on-error cor.tex', "sh", tmp, motor],
                capture_output=True, text=True)
            self.assertEqual(pdf.returncode, 0, pdf.stdout[-2000:])
            log = Path(tmp, "cor.log").read_text(encoding="utf-8", errors="replace")
        return dict(re.findall(r"^COR (\S+) (\S+)$", log, re.M))


def codigo_js(codigo):
    return documento(
        "\\begin{listing}[htbp]\n\\caption{O laço.}\n\\begin{minted}[]{js}\n"
        f"{codigo}\\end{{minted}}\n\\fonte{{elaborado pelo autor.}}\n\\end{{listing}}\n",
        "\\usepackage{minted}\n\\usepackage{xcolor}\n\\usepackage{tikz}\n"
        + FONTE_PREAMBULO)


def caminhos_do_svg(svg):
    """Os <path> do SVG do pdftocairo: os atributos, os pontos M e L pelo
    transform do próprio path e a escala vertical dele."""
    for atributos in re.findall(r"<path ([^>]*)/>", svg):
        a = dict(re.findall(r'([\w-]+)="([^"]*)"', atributos))
        m = [float(n) for n in re.findall(r"[-\d.]+", a.get("transform", ""))] \
            or [1, 0, 0, 1, 0, 0]
        pontos = [(m[0] * x + m[2] * y + m[4], m[1] * x + m[3] * y + m[5])
                  for x, y in ((float(x), float(y)) for x, y in
                               re.findall(r"[ML] ([-\d.]+) ([-\d.]+)", a.get("d", "")))]
        if pontos:
            yield a, pontos, abs(m[3])


def cor_do_filtro(nome, filtro):
    """A cor rgb que o preâmbulo do filtro define, como três frações."""
    texto = SCRIPT.with_name(filtro).read_text(encoding="utf-8")
    return tuple(float(n) for n in re.search(
        rf"\\(?:define|provide)color\{{{nome}\}}\{{rgb\}}\{{([\d.]+),([\d.]+),([\d.]+)\}}",
        texto).groups())


def medida_do_filtro(nome, filtro="figura-no-latexdiff.py"):
    """A medida em pt que o preâmbulo do filtro dá ao \\providecommand."""
    texto = SCRIPT.with_name(filtro).read_text(encoding="utf-8")
    return float(re.search(rf"\\providecommand\{{\\{nome}\}}\{{([\d.]+)pt\}}", texto)[1])


def mesma_cor(rgb, cor):
    pct = [float(n) / 100 for n in re.findall(r"([\d.]+)%", rgb)]
    return len(pct) == 3 and all(abs(p - c) < .01 for p, c in zip(pct, cor))


def extremos(pontos):
    """A caixa dos pontos de um caminho: esquerda, alto, direita, baixo."""
    xs, ys = [x for x, _ in pontos], [y for _, y in pontos]
    return min(xs), min(ys), max(xs), max(ys)


# O fundo do código, como o texto/latex/src_code.sty o define, em frações.
FUNDO = tuple(int(c, 16) / 255 for c in re.findall(
    "..", re.search(r"\\definecolor\{fundodocodigo\}\{HTML\}\{(\w{6})\}",
                    (CLASSE.parent / "src_code.sty").read_text(encoding="utf-8"))[1]))
# Uma linha comum da comparada, longa, que quebra.
LINHA_QUE_QUEBRA = ("const resultado = calcular(primeiroArgumento, segundoArgumento, "
                    "terceiroArgumento, quartoArgumento, quintoArgumento);\n")


@unittest.skipUnless(TEX and shutil.which("pdftocairo"), "sem latexdiff, pdflatex ou pdftocairo")
class TracoDeCimaRenteABeira(Latexdiff):
    """Na listagem comparada, o traço de cima da caixa das linhas apagadas
    fica rente à beira do fundo da linha, com o traço inteiro por dentro
    dele, como a borda da comparação do Cursor, e não meio traço abaixo,
    encostado no código. Cada linha apagada ou acrescentada tem a própria
    caixa, fechada e rente ao fundo dela nos quatro lados, também quando
    as linhas se seguem. O pdftocairo dá em SVG o traço e o fundo. A
    primeira linha, igual nos dois lados, quebra."""
    CASO = (codigo_js(LINHA_QUE_QUEBRA
                      + "for (let i = 0; i < n; i++) {\n  f(i);\n  g(i);\n  k(i);\n}\n"),
            codigo_js(LINHA_QUE_QUEBRA
                      + "for (let i = 0; i < n; i++) {\n    f(i);\n}\nh();\nm();\n"))

    def caminhos(self):
        if not hasattr(type(self), "svg"):
            self.compila()
            svg = self.dir / "latexdiff.svg"
            subprocess.run(["pdftocairo", "-svg", "-f", "1", "-l", "1",
                            str(self.dir / "latexdiff.pdf"), str(svg)], check=True)
            type(self).svg = svg.read_text(encoding="utf-8")
        return list(caminhos_do_svg(self.svg))

    def test_uma_caixa_por_linha_rente_nos_quatro_lados(self):
        espessura = medida_do_filtro("DIFmolduraespessura")
        caminhos = self.caminhos()
        for borda, fundo in (("DIFmolduraapagada", "DIFlstdel"),
                             ("DIFmolduranova", "DIFlstadd")):
            cor_da_borda = cor_do_filtro(borda, "figura-no-latexdiff.py")
            cor_do_fundo = cor_do_filtro(fundo, "listagem-no-latexdiff.py")
            # As caixas das linhas, na espessura da moldura, sem as da
            # faixa do recuo, estreitas.
            caixas = [(a, p, e) for a, p, e in caminhos
                      if mesma_cor(a.get("stroke", ""), cor_da_borda)
                      and "stroke-dasharray" in a
                      and abs(float(a["stroke-width"]) * e - espessura) < .02
                      and extremos(p)[2] - extremos(p)[0] > 100]
            fundos = [extremos(p) for a, p, _ in caminhos
                      if mesma_cor(a.get("fill", ""), cor_do_fundo)
                      and extremos(p)[2] - extremos(p)[0] > 100]
            self.assertEqual(len(caixas), 2, borda)
            for a, pontos, escala in caixas:
                self.assertIn("Z", a["d"])
                meio = float(a["stroke-width"]) * escala / 2
                x0, y0, x1, y1 = extremos(pontos)
                fora = (x0 - meio, y0 - meio, x1 + meio, y1 + meio)
                # O fundo da linha, o mais largo dos que começam no alto
                # dela: o realce do fvextra e o que o filtro estende até a
                # beira do fundo cinza.
                alto = min(fundos, key=lambda f: abs(f[1] - fora[1]))[1]
                linha = max((f for f in fundos if abs(f[1] - alto) < .05),
                            key=lambda f: f[2] - f[0])
                for medida, beira in zip(fora, linha):
                    self.assertAlmostEqual(medida, beira, delta=.05)

    def test_faixa_do_recuo_da_beira_do_fundo_e_fechada(self):
        # A faixa da linha que só mudou de recuo (o f(i), com o recuo
        # maior, em verde) começa onde começam as caixas das linhas
        # mudadas, na beira do fundo cinza, e vai até \DIFlst@faixa depois
        # do começo do código, que fica a folga do fundo para dentro; o
        # traço dela fecha nos quatro lados. O fundo dela, multiplicado,
        # o pdftocairo põe num grupo de composição com filtro e
        # transform próprios, que o caminhos_do_svg() não lê, e por isso
        # a medida é a do traço, rente à beira de fora da faixa.
        texto = SCRIPT.with_name("listagem-no-latexdiff.py").read_text(encoding="utf-8")
        folga = float(re.search(r"\\DIFlst@fundosep=([\d.]+)pt", texto)[1])
        largura = folga + float(re.search(r"\\def\\DIFlst@faixa\{([\d.]+)pt\}", texto)[1])
        espessura = medida_do_filtro("DIFmolduraespessura")
        caminhos = self.caminhos()
        esquerda = min(extremos(p)[0] for a, p, _ in caminhos
                       if mesma_cor(a.get("fill", ""), FUNDO))
        cor_da_borda = cor_do_filtro("DIFmolduranova", "figura-no-latexdiff.py")
        faixas = [(a, p, e) for a, p, e in caminhos
                  if mesma_cor(a.get("stroke", ""), cor_da_borda)
                  and "stroke-dasharray" in a
                  and abs(float(a["stroke-width"]) * e - espessura) < .02
                  and extremos(p)[2] - extremos(p)[0] < 100]
        self.assertEqual(len(faixas), 1)
        a, pontos, escala = faixas[0]
        self.assertIn("Z", a["d"])
        meio = float(a["stroke-width"]) * escala / 2
        x0, y0, x1, y1 = extremos(pontos)
        self.assertAlmostEqual(x0 - meio, esquerda, delta=.05)
        self.assertAlmostEqual(x1 + meio - esquerda, largura, delta=.05)

    def test_realce_e_caixa_ate_a_beira_do_fundo(self):
        # Dos lados, o realce e a caixa de cada linha mudada cobrem a
        # folga do fundo cinza do Verbatim, até a beira dele, sem uma
        # faixa cinza entre eles e a beira. A beira é o extremo dos
        # preenchimentos no fundo: o quadro preenchido do fvextra, com a
        # folga dos lados, por dentro da borda dos lados, que o estilo
        # atual desenha em zero.
        espessura = medida_do_filtro("DIFmolduraespessura")
        largura_minima = 100  # mais larga que a faixa do recuo
        sobre = 1  # pt de altura em comum que conta como sobreposição
        caminhos = self.caminhos()
        cinzas = [extremos(p) for a, p, _ in caminhos if mesma_cor(a.get("fill", ""), FUNDO)]
        self.assertTrue(cinzas)
        esquerda, direita = min(c[0] for c in cinzas), max(c[2] for c in cinzas)
        cores = [FUNDO]
        for borda, fundo in (("DIFmolduraapagada", "DIFlstdel"),
                             ("DIFmolduranova", "DIFlstadd")):
            cor_da_borda = cor_do_filtro(borda, "figura-no-latexdiff.py")
            cor_do_fundo = cor_do_filtro(fundo, "listagem-no-latexdiff.py")
            cores.append(cor_do_fundo)
            caixas = [(a, p, e) for a, p, e in caminhos
                      if mesma_cor(a.get("stroke", ""), cor_da_borda)
                      and "stroke-dasharray" in a
                      and abs(float(a["stroke-width"]) * e - espessura) < .02
                      and extremos(p)[2] - extremos(p)[0] > largura_minima]
            self.assertEqual(len(caixas), 2, borda)
            realces = [extremos(p) for a, p, _ in caminhos
                       if mesma_cor(a.get("fill", ""), cor_do_fundo)]
            for a, pontos, escala in caixas:
                meio = float(a["stroke-width"]) * escala / 2
                x0, y0, x1, y1 = extremos(pontos)
                self.assertAlmostEqual(x0 - meio, esquerda, delta=.05, msg=borda)
                self.assertAlmostEqual(x1 + meio, direita, delta=.05, msg=borda)
                # O realce da mesma linha, de uma beira à outra.
                linha = [r for r in realces if min(y1, r[3]) - max(y0, r[1]) > sobre]
                self.assertTrue(linha, borda)
                self.assertAlmostEqual(min(r[0] for r in linha), esquerda, delta=.05, msg=fundo)
                self.assertAlmostEqual(max(r[2] for r in linha), direita, delta=.05, msg=fundo)
        # Rente a cada beira, o fundo e os realces cobrem a listagem de
        # cima a baixo, sem vão: também nas continuações da linha que
        # quebra, cuja folga o \vrule do lado do quadro pinta na altura da
        # linha inteira.
        for x in (esquerda + .5, direita - .5):
            faixas = sorted((y0, y1) for a, p, _ in caminhos
                            if any(mesma_cor(a.get("fill", ""), c) for c in cores)
                            for x0, y0, x1, y1 in [extremos(p)] if x0 <= x <= x1)
            fim = faixas[0][1]
            for y0, y1 in faixas[1:]:
                self.assertLessEqual(y0, fim + .05, f"vão em x = {x:.2f}, de {fim} a {y0}")
                fim = max(fim, y1)
            self.assertAlmostEqual(fim, max(c[3] for c in cinzas), delta=.05)
        # E nenhum cinza se pinta depois, por cima da caixa: o fancyvrb
        # pintava a folga da direita depois do código da linha. O cinza da
        # linha de baixo sobe só a sobra do bgcolorboxoverlap (0,25pt) sobre
        # a de cima, e por isso conta só o que cobre mais de 1pt da altura.
        for k, (a, p, _) in enumerate(caminhos):
            if "stroke-dasharray" not in a:
                continue
            x0, y0, x1, y1 = extremos(p)
            for a2, p2, _ in caminhos[k + 1:]:
                if not mesma_cor(a2.get("fill", ""), FUNDO):
                    continue
                c0, d0, c1, d1 = extremos(p2)
                if min(y1, d1) - max(y0, d0) > sobre:
                    self.assertLessEqual(min(x1, c1) - max(x0, c0), .05,
                                         f"cinza {(c0, d0, c1, d1)} sobre {(x0, y0, x1, y1)}")

    def test_traco_de_cima_rente_ao_fundo(self):
        caminhos = self.caminhos()
        cor_da_borda = cor_do_filtro("DIFmolduraapagada", "figura-no-latexdiff.py")
        cor_do_fundo = cor_do_filtro("DIFlstdel", "listagem-no-latexdiff.py")
        espessura = medida_do_filtro("DIFmolduraespessura")
        # Uma das caixas das linhas apagadas, as mais largas das tracejadas
        # vermelhas, e o fundo vermelho das linhas.
        caixa, pontos, escala = max(
            ((a, p, e) for a, p, e in caminhos
             if mesma_cor(a.get("stroke", ""), cor_da_borda) and "stroke-dasharray" in a),
            key=lambda c: max(x for x, _ in c[1]) - min(x for x, _ in c[1]))
        traco = float(caixa["stroke-width"]) * escala
        self.assertAlmostEqual(traco, espessura, delta=.02)
        borda = min(y for _, y in pontos) - traco / 2
        fundos = [min(y for _, y in p) for a, p, _ in caminhos
                  if mesma_cor(a.get("fill", ""), cor_do_fundo)
                  and max(x for x, _ in p) - min(x for x, _ in p) > 100]
        self.assertTrue(fundos)
        self.assertAlmostEqual(min(fundos, key=lambda y: abs(y - borda)), borda, delta=.05)


@unittest.skipUnless(TEX, "sem latexdiff ou pdflatex no host")
class MolduraDaFigura(unittest.TestCase):
    """A moldura da figura (o \\DIFmolduradafigura do PREAMBULO do
    bin/figura-no-latexdiff.py), compilada: na figura nova, a moldura e a
    aba flutuam na altura, e o tikzpicture marcado sai na largura da
    linha e na altura do desenho sem ela, também com scale=.5; a apagada,
    que volta fora do float, sai na largura da linha, com a moldura
    dentro da caixa, também com x e y trocados, sem a folga dobrada nem
    a moldura deslocada."""

    def test_largura_da_linha_e_scale(self):
        spec = importlib.util.spec_from_file_location(
            "figura_no_latexdiff", SCRIPT.with_name("figura-no-latexdiff.py"))
        filtro = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(filtro)
        figuras = {
            "pura": "\\draw (0,0) rectangle (2,1);",
            "meia": "[DIFaddfigura=nova]\\draw (0,0) rectangle (2,1);",
            "escala": "[DIFaddfigura=nova, scale=.5]\\draw (0,0) rectangle (4,2);",
            "x": "[DIFdelfigura=nova, x=.5cm, y=.5cm]\\draw (0,0) rectangle (4,2);",
        }
        corpo = "".join(
            f"\\sbox0{{\\begin{{tikzpicture}}{fig}\\end{{tikzpicture}}}}"
            f"\\typeout{{CAIXA {nome} \\the\\wd0/\\the\\ht0}}\n"
            for nome, fig in figuras.items())
        tex = documento(corpo + "\\typeout{LINHA \\the\\linewidth}\n",
                        "\\usepackage{tikz}\n" + filtro.PREAMBULO)
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "moldura.tex").write_text(tex, encoding="utf-8")
            pdf = subprocess.run(
                HOST + ["sh", "-c", 'cd "$1" && exec pdflatex -interaction=nonstopmode '
                        '-halt-on-error moldura.tex', "sh", tmp],
                capture_output=True, text=True)
            self.assertEqual(pdf.returncode, 0, pdf.stdout[-2000:])
            log = Path(tmp, "moldura.log").read_text(encoding="utf-8", errors="replace")
        caixas = {nome: (float(wd), float(ht)) for nome, wd, ht in
                  re.findall(r"^CAIXA (\S+) ([\d.]+)pt/([\d.]+)pt$", log, re.M)}
        linha = float(re.search(r"^LINHA ([\d.]+)pt$", log, re.M)[1])
        # O traço por dentro da caixa arredonda a largura em centésimos de pt.
        self.assertAlmostEqual(caixas["meia"][0], linha, delta=.01)
        self.assertAlmostEqual(caixas["meia"][1], caixas["pura"][1], delta=.01)
        self.assertAlmostEqual(caixas["escala"][0], caixas["meia"][0], delta=.01)
        self.assertAlmostEqual(caixas["escala"][1], caixas["meia"][1], delta=.01)
        self.assertAlmostEqual(caixas["x"][0], linha, delta=.01)
        # A apagada: o desenho, a folga de 2mm em cima e embaixo e o traço,
        # que passa metade para fora da folga dos dois lados.
        traco = medida_do_filtro("DIFmolduraespessura")
        self.assertAlmostEqual(caixas["x"][1],
                               caixas["pura"][1] + 2 * 2 * 72.27 / 25.4 + traco,
                               delta=.1)


@unittest.skipUnless(TEX, "sem latexdiff ou pdflatex no host")
class MolduraDaTabela(unittest.TestCase):
    """A moldura da tabela (o \\DIFmolduradatabela do PREAMBULO do
    bin/tabela-no-latexdiff.py), compilada: a tabela estreita sai na
    largura da linha, sem o Overfull que as âncoras do nó dariam."""

    def test_largura_da_linha(self):
        modulos = {}
        for nome in ("figura", "tabela"):
            spec = importlib.util.spec_from_file_location(
                nome, SCRIPT.with_name(f"{nome}-no-latexdiff.py"))
            modulos[nome] = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(modulos[nome])
        tabela = ("\\DIFmolduradatabela{DIFmolduranova}{tabela nova}"
                  "{\\begin{tabular}{ll}a&b\\end{tabular}}")
        tex = documento(tabela + "\n", "\\usepackage{tikz}\n" + modulos["figura"].MOLDURA
                        + modulos["tabela"].PREAMBULO)
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "tabela.tex").write_text(tex, encoding="utf-8")
            pdf = subprocess.run(
                HOST + ["sh", "-c", 'cd "$1" && exec pdflatex -interaction=nonstopmode '
                        '-halt-on-error tabela.tex', "sh", tmp],
                capture_output=True, text=True)
            self.assertEqual(pdf.returncode, 0, pdf.stdout[-2000:])
            log = Path(tmp, "tabela.log").read_text(encoding="utf-8", errors="replace")
        self.assertNotIn("Overfull", log)


# Mais larga que a moldura, com a cadeia de métodos sem espaço, que só
# quebra antes do ponto ou depois do parêntese, sem partir um nome.
LINHA_LONGA = ("const pontuacao = calcularPontuacaoFinal(jogadorAtual, partidaEmAndamento)"
               ".ajustarPelasRegrasDoCampeonato(historicoDePartidas)"
               ".somarBonusDaRodada(bonusDaRodada);")


def quebras_fora_do_lugar(linhas):
    """As quebras das linhas do PDF que partem a LINHA_LONGA fora de um
    espaço, de antes do ponto e de depois do parêntese, da vírgula e do >
    (a quebra do \\setminted do texto/latex/src_code.sty): os dois
    caracteres em volta de cada uma."""
    letras = [k for k, c in enumerate(LINHA_LONGA) if c != " "]
    fora, feitas = [], 0
    for linha in linhas[:-1]:
        feitas += len(linha.replace(" ", ""))
        antes, depois = letras[feitas - 1], letras[feitas]
        if not (depois - antes > 1 or LINHA_LONGA[depois] == "."
                or LINHA_LONGA[antes] in "(,>"):
            fora.append(LINHA_LONGA[antes] + LINHA_LONGA[depois])
    return fora


def tres_floats(conteudo, preambulo="", par=False, largura=None):
    """Um documento da unemat-comp.cls com a figura, o código e a tabela,
    cada um com a legenda e a fonte; sem o conteúdo, só as legendas e as
    fontes, que o latexdiff não marca quando o conteúdo entra. O
    preâmbulo vai antes do \\begin{document}. O código tem uma linha
    mais larga que a moldura, que quebra. Com o par, o código vai na
    coluna da direita de um ladoalado (texto/latex/src_code.sty), e a da
    esquerda leva uma linha só; sem o conteúdo, as duas colunas ficam
    vazias. Com a largura, a coluna da esquerda tem esses caracteres, e
    a da direita, o resto."""
    figura = ("\\begin{tikzpicture}\\draw (0,0) rectangle (3,1.5);\\end{tikzpicture}\n"
              if conteudo else "")
    codigo = ("\\begin{minted}[]{js}\nfor (let i = 0; i < n; i++) {\n  f(i);\n"
              f"  {LINHA_LONGA}\n}}\n\\end{{minted}}\n" if conteudo else "")
    if par:
        esquerda = "\\begin{minted}[]{js}\nlet a = 1;\n\\end{minted}\n" if conteudo else ""
        opcoes = f"[2][{largura}]" if largura else ""
        codigo = (f"\\begin{{ladoalado}}{opcoes}\n\\colunadecodigo{{Esquerda}}\n" + esquerda
                  + "\\colunadecodigo{Direita}\n" + codigo + "\\end{ladoalado}\n")
    tabela = ("\\begin{tabular}{ll}\n\\hline\nModelo & Exemplo \\\\\n\\hline\n"
              "Imperativo & for \\\\\n\\hline\n\\end{tabular}\n" if conteudo else "")
    return ("\\documentclass[relatorio]{unemat-comp}\n"
            f"{preambulo}\\begin{{document}}\nTexto antes.\n\n"
            "\\begin{figure}[h]\n\\caption{Legendafig da figura.}\n\\centering\n"
            f"{figura}\\fonte{{elaborado pelo autor.}}\n\\end{{figure}}\n\n"
            "\\begin{listing}[h]\n\\caption{Legendalst da listagem.}\n"
            f"{codigo}\\fonte{{elaborado pelo autor.}}\n\\end{{listing}}\n\n"
            "\\begin{table}[h]\n\\caption{Legendatab da tabela.}\n\\centering\n"
            f"{tabela}\\fonte{{elaborado pelo autor.}}\n\\end{{table}}\n\n"
            "Texto depois.\n\\end{document}\n")


@unittest.skipUnless(TEX and shutil.which("pdftotext"), "sem latexdiff, pdflatex ou pdftotext")
class MesmaAlturaComESemOLatexdiff(unittest.TestCase):
    """A figura, o código e a tabela novos tomam no PDF do latexdiff a
    mesma altura que no PDF sem ele (pedido do autor de 2026-11-16): da
    palavra que abre a legenda ao "Fonte:", a mesma distância. A moldura
    e a aba flutuam por cima; a moldura da listagem ocupa o lugar do
    fundo e da borda do minted, e a linha longa quebra nos mesmos pontos
    nos dois PDFs (escolha do autor de 2026-11-17). Compila na texto/latex/, com
    a classe, o minted e o latexmkrc do TCC. A legenda e a fonte já
    estão na versão velha: o realce delas pelo latexdiff muda a altura
    da linha, e não é da moldura. O par que se forma de duas listagens
    que já existiam, e o que volta a elas, ficam de fora (exceção do
    AGENTS.md, seção "Texto", de 2026-11-19): a legenda apagada da
    segunda volta abaixo da nova, e o título apagado da coluna, acima do
    código, e a "Fonte:" pode descer com eles; o ParLadoALado confere o
    lugar deles."""

    PREAMBULO = ""
    PAR = False
    LARGURA = None
    # O quanto o código da coluna (b) começa mais à direita no PDF do
    # latexdiff, em bp: zero fora do par.
    DESLOCAMENTO = 0

    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.dir = Path(tmp.name)
        # A versão velha fica sem a largura: o par a ganha junto com o
        # conteúdo, e o latexdiff apaga o \begin{ladoalado} dela.
        (cls.dir / "velho.tex").write_text(
            tres_floats(False, cls.PREAMBULO, cls.PAR), encoding="utf-8")
        (cls.dir / "novo.tex").write_text(
            tres_floats(True, cls.PREAMBULO, cls.PAR, cls.LARGURA), encoding="utf-8")

    def palavras(self, nome, motor):
        """As palavras do PDF compilado, em ordem de leitura, com a
        esquerda e o alto de cada uma."""
        pdf = subprocess.run(
            HOST + ["sh", "-c", 'cd "$1" && exec latexmk -"$2" -pvc- -view=none '
                    '-outdir="$3" -auxdir="$3" -interaction=nonstopmode -halt-on-error "$3/$4"',
                    "sh", str(CLASSE.parent), motor, str(self.dir), nome + ".tex"],
            capture_output=True, text=True)
        self.assertEqual(pdf.returncode, 0, pdf.stdout[-2000:])
        html = subprocess.run(["pdftotext", "-bbox", str(self.dir / (nome + ".pdf")), "-"],
                              capture_output=True, text=True, check=True).stdout
        return [(float(x), float(y), w) for x, y, w in
                re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)"[^>]*>([^<]*)</word>', html)]

    @staticmethod
    def distancias(palavras):
        return {w: next(y2 for _, y2, w2 in palavras[i:] if w2 == "Fonte:") - y
                for i, (_, y, w) in enumerate(palavras) if w.startswith("Legenda")}

    @staticmethod
    def linhas_da_longa(palavras):
        """A LINHA_LONGA como o PDF a quebra: o texto de cada linha,
        entre a do "const" e a do "}" que fecha o laço, pela posição,
        porque a ordem de leitura do pdftotext põe as palavras da aba no
        meio das do código. Uma palavra entra na linha de cima quando o
        alto dela fica a menos de 3pt do da primeira palavra da linha.
        Pula o número e o sinal, que têm caracteres fora da LINHA_LONGA,
        a aba ("listagem nova") e a seta da quebra (o ↪ do fvextra), que
        o pdftotext lê como ",→" ou como "," seguido de "→"."""
        letras = set(LINHA_LONGA) - {" "}
        y0 = next(y for _, y, w in palavras if w == "const")
        y1 = next(y for _, y, w in palavras if w == "}" and y > y0)
        linhas = []
        for y, x, w in sorted((y, x, w) for x, y, w in palavras if y0 - 1 <= y < y1 - 1):
            if linhas and y - linhas[-1][0] < 3:
                linhas[-1][1].append((x, w))
            else:
                linhas.append((y, [(x, w)]))
        resultado = []
        for _, linha in linhas:
            ws = [w for _, w in sorted(linha)]
            ws = [w for k, w in enumerate(ws)
                  if set(w) <= letras and w not in ("listagem", "nova")
                  and not (w == "," and k + 1 < len(ws) and ws[k + 1].startswith("→"))]
            if ws:
                resultado.append(" ".join(ws))
        return resultado

    def mesma_altura(self, motor):
        latexdiff = subprocess.run(
            HOST + [str(SCRIPT), str(self.dir / "velho.tex"), str(self.dir / "novo.tex"), motor],
            capture_output=True, text=True)
        self.assertEqual(latexdiff.returncode, 0, latexdiff.stderr)
        texto = sem_comentarios(corpo(latexdiff.stdout))
        for marca in ("[DIFaddfigura=figura nova]", "\\DIFlstnova{",
                      "\\DIFmolduradatabela{DIFmolduranova}{tabela nova}"):
            self.assertIn(marca, texto)
        (self.dir / f"diff-{motor}.tex").write_text(latexdiff.stdout, encoding="utf-8")
        (self.dir / f"novo-{motor}.tex").write_text(
            tres_floats(True, self.PREAMBULO, self.PAR, self.LARGURA), encoding="utf-8")
        palavras_sem = self.palavras(f"novo-{motor}", motor)
        palavras_com = self.palavras(f"diff-{motor}", motor)
        sem, com = self.distancias(palavras_sem), self.distancias(palavras_com)
        self.assertEqual(sorted(sem), ["Legendafig", "Legendalst", "Legendatab"])
        for legenda, distancia in sem.items():
            if legenda == "Legendalst" and self.DESLOCAMENTO:
                continue  # a coluna (b) mais estreita pode quebrar mais
            self.assertAlmostEqual(com[legenda], distancia, delta=.05, msg=legenda)
        # O código começa na mesma posição horizontal nos dois, salvo a
        # coluna (b) do par, que o vão largo empurra: a altura mede a
        # folga de cima e a de baixo da listagem, e não a dos lados.
        x_sem = next(x for x, _, w in palavras_sem if w == "for")
        x_com = next(x for x, _, w in palavras_com if w == "for")
        self.assertAlmostEqual(x_com - x_sem, self.DESLOCAMENTO, delta=.3)
        # A mesma altura não prova a quebra: sem quebra nos dois, a
        # linha passaria da página nos dois, com a altura igual.
        linhas = self.linhas_da_longa(palavras_sem)
        self.assertEqual("".join(linhas).replace(" ", ""), LINHA_LONGA.replace(" ", ""))
        self.assertGreater(len(linhas), 1, linhas)
        self.assertEqual(quebras_fora_do_lugar(linhas), [], linhas)
        linhas_com = self.linhas_da_longa(palavras_com)
        if self.DESLOCAMENTO:
            self.assertEqual("".join(linhas_com).replace(" ", ""),
                             LINHA_LONGA.replace(" ", ""))
            self.assertEqual(quebras_fora_do_lugar(linhas_com), [], linhas_com)
        else:
            self.assertEqual(linhas_com, linhas)
        return palavras_sem, palavras_com

    def test_lualatex(self):
        self.mesma_altura("lualatex")

    def test_pdflatex(self):
        self.mesma_altura("pdflatex")


class MesmaAlturaComOutroSetminted(MesmaAlturaComESemOLatexdiff):
    """A mesma altura com outro tamanho de fonte e outra altura de linha no
    \\setminted do documento: a listagem do latexdiff lê os dois do
    \\setminted, e não do texto/latex/src_code.sty de hoje."""

    PREAMBULO = "\\setminted{fontsize=\\scriptsize,baselinestretch=1.3}\n"


class MesmaAlturaComOutraReguaDoFundo(MesmaAlturaComESemOLatexdiff):
    """A mesma altura com outra régua do fundo do minted: o
    bgcolorboxoverlap em zero, que o fvextra guarda como \\relax, e um
    bgcolorvphantom mais alto que o \\strut. A régua da listagem nova (o
    \\DIFlst@strut do bin/listagem-no-latexdiff.py) tem de ler a sobra
    com a guarda do fvextra, senão o TeX para no \\dimexpr, e medir o
    \\vphantom, senão as linhas da listagem nova ficam mais baixas. A
    sobra vai no \\fvset global, que o minted e o Verbatim da listagem
    nova leem, porque o \\setminted do minted 3.7 não conhece o
    bgcolorboxoverlap; o \\vphantom vai no \\setminted, que o filtro lê
    como o tamanho da fonte."""

    PREAMBULO = ("\\fvset{bgcolorboxoverlap=0pt}\n"
                 "\\setminted{bgcolorvphantom=\\vphantom{\\rule{0pt}{2em}}}\n")


class MesmaAlturaNoParLadoALado(MesmaAlturaComESemOLatexdiff):
    """As listagens novas nas duas colunas de um par lado a lado (o
    ladoalado do texto/latex/src_code.sty). Sem o latexdiff, o vão
    entre as colunas cabe só os números de dois algarismos (o [2]); com
    a listagem nova na coluna (b), o PDF do latexdiff toma o vão largo,
    que cabe os números dela, de um algarismo, o caractere entre eles, o
    sinal e o número de antes, dois algarismos a mais (escolhas do autor
    de 2026-11-21). As duas colunas iguais repartem a diferença, e a (b)
    começa um algarismo (de 4,13bp, o 0 da DejaVu Sans Mono a 0,86 de
    8pt) mais à direita; a linha longa dela pode quebrar em outro
    ponto, sempre num dos lugares do \\setminted. A figura e a tabela
    continuam na mesma altura."""

    PAR = True
    DESLOCAMENTO = 4.13

    def test_aba_da_coluna_da_esquerda_na_margem(self):
        # A aba "listagem nova" da coluna da esquerda vai à margem
        # esquerda, antes dos números dela, e não ao vão entre as colunas,
        # onde cobria os números da direita; a da direita fica na margem
        # direita, depois do código (escolha do autor de 2026-11-18).
        latexdiff = subprocess.run(
            HOST + [str(SCRIPT), str(self.dir / "velho.tex"), str(self.dir / "novo.tex"),
                    "lualatex"],
            capture_output=True, text=True)
        self.assertEqual(latexdiff.returncode, 0, latexdiff.stderr)
        (self.dir / "abas.tex").write_text(latexdiff.stdout, encoding="utf-8")
        self.palavras("abas", "lualatex")
        html = subprocess.run(["pdftotext", "-bbox", str(self.dir / "abas.pdf"), "-"],
                              capture_output=True, text=True, check=True).stdout
        caixas = [(float(x0), float(y0), float(x1), w) for x0, y0, x1, w in re.findall(
            r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)"[^>]*>([^<]*)</word>', html)]
        let = next(c for c in caixas if c[3] == "let")
        numero = next(c for c in caixas if c[3] == "1+" and abs(c[1] - let[1]) < 3)
        direita = next(c for c in caixas if c[3] == "for")
        abas = sorted(c for c in caixas if c[3] == "listagem")
        self.assertEqual(len(abas), 2, abas)
        self.assertLess(abas[0][2], numero[0])
        self.assertGreater(abas[1][0], direita[0])


class MesmaAlturaNoParComOutroTamanho(MesmaAlturaNoParLadoALado):
    """O par lado a lado com o código em \\scriptsize, pelo
    \\codigo@tamanho do texto/latex/src_code.sty: o fontsize do
    \\setminted e o vão do par o seguem, e a (b) começa um algarismo dos
    números de 6pt (3,10bp, o 0 da DejaVu Sans Mono a 0,86 de 6pt) mais à
    direita, e não um dos de 8pt do \\footnotesize, de 4,13bp. O \\def, e
    não o \\renewcommand, compila também com um estilo sem a macro, em
    que o teste falha pelo deslocamento."""

    PREAMBULO = "\\makeatletter\\def\\codigo@tamanho{\\scriptsize}\\makeatother\n"
    DESLOCAMENTO = 3.10


class MesmaAlturaNoParComLargura(MesmaAlturaNoParLadoALado):
    """A mesma altura no par com a coluna da esquerda estreitada a 12
    caracteres, pouco mais que os 10 do "let a = 1;" (o segundo argumento
    do ladoalado), que a versão velha não tinha: a coluna da direita fica
    com o resto nos dois PDFs, e o vão largo do PDF do latexdiff sai
    inteiro dela, que começa dois algarismos mais à direita."""

    LARGURA = 12
    DESLOCAMENTO = 2 * 4.13

    def mesma_altura(self, motor):
        # A mesma altura, a quebra e o deslocamento da (b) passariam
        # também com a mesma largura errada nos dois PDFs, como o :largura
        # 20 no lugar dos 12. A coluna (b) começa
        # depois da (a), de 12 caracteres do código mais a folga do fundo
        # dos dois lados, e do vão dos números: o estreito no PDF sem o
        # latexdiff e, no dele, o largo, o DESLOCAMENTO a mais; a folga de
        # dentro de cada coluna é a mesma e se anula na distância. O
        # caractere, a folga (o \ladoalado@moldura) e o vão estreito se
        # medem num documento da mesma classe, com o motor do PDF, em sp;
        # o pdftotext dá as posições em pontos PostScript.
        palavras_sem, palavras_com = super().mesma_altura(motor)
        (self.dir / f"medidas-{motor}.tex").write_text(
            "\\documentclass[relatorio]{unemat-comp}\n\\begin{document}\n\\makeatletter\n"
            "\\settowidth{\\dimen0}{\\footnotesize\\ttfamily 0}\n"
            "\\typeout{CARACTERE \\number\\dimen0}\n"
            "\\ladoalado@larguras{2}{}\n\\typeout{VAO \\number\\ladoalado@vao}\n"
            "\\typeout{MOLDURA \\number\\ladoalado@moldura}\nx\n\\end{document}\n",
            encoding="utf-8")
        self.palavras(f"medidas-{motor}", motor)
        log = (self.dir / f"medidas-{motor}.log").read_text(encoding="utf-8", errors="replace")
        caractere, vao, moldura = (int(re.search(rf"^{nome} (\d+)$", log, re.M)[1])
                                   for nome in ("CARACTERE", "VAO", "MOLDURA"))
        esperada = (self.LARGURA * caractere + moldura + vao) / 65536 * 72 / 72.27
        for nome, palavras, vao_a_mais, delta in (("sem", palavras_sem, 0, .05),
                                                  ("com", palavras_com, self.DESLOCAMENTO, .3)):
            with self.subTest(pdf=nome):
                x_a = next(x for x, _, w in palavras if w == "let")
                x_b = next(x for x, _, w in palavras if w == "for")
                self.assertAlmostEqual(x_b - x_a, esperada + vao_a_mais, delta=delta)

    def test_largura_sem_espaco_para_a_coluna_b_da_erro(self):
        # O :largura que não deixa à coluna da direita mais que a folga
        # do fundo para no \PackageError do ladoalado, em vez de dar a
        # ela uma largura negativa.
        larga = tres_floats(True, self.PREAMBULO, self.PAR, 200)
        (self.dir / "larga.tex").write_text(larga, encoding="utf-8")
        r = subprocess.run(
            HOST + ["sh", "-c", 'cd "$1" && exec latexmk -lualatex -pvc- -view=none '
                    '-outdir="$2" -auxdir="$2" -interaction=nonstopmode -halt-on-error '
                    '"$2/larga.tex"', "sh", str(CLASSE.parent), str(self.dir)],
            capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        log = (self.dir / "larga.log").read_text(encoding="utf-8", errors="replace")
        self.assertIn("O :largura 200 nao deixa largura a coluna (b)", log)

    def test_colunas_iguais_sem_espaco_dao_erro_sem_o_largura(self):
        # Sem o :largura, o par numa linha mais estreita que o vão e as
        # duas molduras para no \PackageError próprio, que não fala de
        # um :largura que o par não tem.
        estreita = tres_floats(True, self.PREAMBULO, self.PAR).replace(
            "\\begin{ladoalado}\n", "\\begin{minipage}{10pt}\\begin{ladoalado}\n").replace(
            "\\end{ladoalado}\n", "\\end{ladoalado}\\end{minipage}\n")
        (self.dir / "estreita.tex").write_text(estreita, encoding="utf-8")
        r = subprocess.run(
            HOST + ["sh", "-c", 'cd "$1" && exec latexmk -lualatex -pvc- -view=none '
                    '-outdir="$2" -auxdir="$2" -interaction=nonstopmode -halt-on-error '
                    '"$2/estreita.tex"', "sh", str(CLASSE.parent), str(self.dir)],
            capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        log = (self.dir / "estreita.log").read_text(encoding="utf-8", errors="replace")
        self.assertIn("A linha do par 1 nao cabe", log)
        self.assertNotIn(":largura", log.split("A linha do par")[0][-200:])

    def test_corpo_que_abre_com_colchete_nao_vira_largura(self):
        # Sem o :largura, a exportação escreve o [2] e quebra a linha: o
        # [ do começo do corpo, na linha seguinte, fica no corpo, e não
        # vira o segundo argumento.
        doc = tres_floats(True, self.PREAMBULO, self.PAR).replace(
            "\\begin{ladoalado}\n", "\\begin{ladoalado}[2]\n[Nota]\n")
        self.assertIn("[Nota]", doc)
        (self.dir / "colchete.tex").write_text(doc, encoding="utf-8")
        r = subprocess.run(
            HOST + ["sh", "-c", 'cd "$1" && exec latexmk -lualatex -pvc- -view=none '
                    '-outdir="$2" -auxdir="$2" -interaction=nonstopmode -halt-on-error '
                    '"$2/colchete.tex"', "sh", str(CLASSE.parent), str(self.dir)],
            capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout[-2000:])

    def test_marca_com_largura_so_do_vao_estreito_fica_estreita(self):
        # A marca que o .aux guarda para o par (a de outro par, depois de
        # um par entrar antes dele) com o :largura 82, que deixa largura à
        # (b) só com o vão estreito: o par fica estreito, com um aviso, e
        # a compilação segue até a passada que lê as marcas novas.
        marca = "\\makeatletter\\ladoalado@marcado{1}{00}\\makeatother\n"
        larga = tres_floats(True, self.PREAMBULO + marca, self.PAR, 82)
        (self.dir / "marcada.tex").write_text(larga, encoding="utf-8")
        r = subprocess.run(
            HOST + ["sh", "-c", 'cd "$1" && exec latexmk -lualatex -pvc- -view=none '
                    '-outdir="$2" -auxdir="$2" -interaction=nonstopmode -halt-on-error '
                    '"$2/marcada.tex"', "sh", str(CLASSE.parent), str(self.dir)],
            capture_output=True, text=True)
        log = (self.dir / "marcada.log").read_text(encoding="utf-8", errors="replace")
        self.assertEqual(r.returncode, 0, log[-2000:])
        self.assertIn("nao cabe com o vao largo", log.replace("\n", ""))

    def test_largura_so_do_vao_estreito_com_a_b_do_filtro_da_erro(self):
        # O mesmo :largura 82 no PDF do latexdiff, com a listagem nova na
        # coluna (b): a marca é a deste par, e a compilação para, em vez
        # de deixar com o vão estreito os números da (b) sobre a (a).
        (self.dir / "novo82.tex").write_text(
            tres_floats(True, self.PREAMBULO, self.PAR, 82), encoding="utf-8")
        latexdiff = subprocess.run(
            HOST + [str(SCRIPT), str(self.dir / "velho.tex"), str(self.dir / "novo82.tex"),
                    "lualatex"],
            capture_output=True, text=True)
        self.assertEqual(latexdiff.returncode, 0, latexdiff.stderr)
        (self.dir / "filtro82.tex").write_text(latexdiff.stdout, encoding="utf-8")
        r = subprocess.run(
            HOST + ["sh", "-c", 'cd "$1" && exec latexmk -lualatex -pvc- -view=none '
                    '-outdir="$2" -auxdir="$2" -interaction=nonstopmode -halt-on-error '
                    '"$2/filtro82.tex"', "sh", str(CLASSE.parent), str(self.dir)],
            capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        log = (self.dir / "filtro82.log").read_text(encoding="utf-8", errors="replace")
        self.assertIn("nao deixa largura a coluna (b) com o vao largo", log.replace("\n", ""))


def par_de_linhas(linhas_b, linguagem="js", largura=20, preambulo="", linhas_a=1):
    """Um documento da unemat-comp.cls com um par lado a lado de colunas
    (a) com a largura em caracteres, com linhas_a linhas, e (b) com
    linhas_b linhas na linguagem, numa página de 60cm de altura, para as
    cem caberem nela. O [N] é o que a exportação escreveria: os
    algarismos do maior número de linhas das duas colunas. O preâmbulo
    vai antes do \\begin{document}."""
    a = "let a = 1;\n" + "".join(f"g({k});\n" for k in range(2, linhas_a + 1))
    b = "".join(f"f({k});\n" for k in range(1, linhas_b + 1))
    algarismos = len(str(max(linhas_a, linhas_b)))
    return ("\\documentclass[relatorio]{unemat-comp}\n"
            f"\\geometry{{paperheight=60cm}}\n{preambulo}\\begin{{document}}\nTexto antes.\n\n"
            "\\begin{listing}[h]\n\\caption{Legendalst do par.}\n"
            f"\\begin{{ladoalado}}[{algarismos}][{largura}]\n\\colunadecodigo{{Esquerda}}\n"
            f"\\begin{{minted}}[]{{js}}\n{a}\\end{{minted}}\n"
            f"\\colunadecodigo{{Direita}}\n\\begin{{minted}}[]{{{linguagem}}}\n" + b
            + "\\end{minted}\n"
            "\\end{ladoalado}\n\\fonte{elaborado pelo autor.}\n\\end{listing}\n\n"
            "Texto depois.\n\\end{document}\n")


class ParComparadoAoVivo(unittest.TestCase):
    """O PDF do latexdiff de um par_de_linhas, a VELHO contra a NOVO (as
    linhas e a linguagem da (b)), com o LARGURA, o PREAMBULO e as
    LINHAS_A da (a), compilado como o bin/latexdiff-ao-vivo.sh o
    compila."""

    VELHO = (100, "js")
    NOVO = (99, "js")
    LARGURA = 20
    PREAMBULO = ""
    LINHAS_A = 1

    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.dir = Path(tmp.name)
        for nome, (linhas, linguagem) in (("velho", cls.VELHO), ("novo", cls.NOVO)):
            (cls.dir / f"{nome}.tex").write_text(
                par_de_linhas(linhas, linguagem, cls.LARGURA, cls.PREAMBULO, cls.LINHAS_A),
                encoding="utf-8")
        latexdiff = subprocess.run(
            HOST + [str(SCRIPT), str(cls.dir / "velho.tex"), str(cls.dir / "novo.tex"),
                    "lualatex"],
            capture_output=True, text=True)
        assert latexdiff.returncode == 0, latexdiff.stderr
        (cls.dir / "latexdiff.tex").write_text(latexdiff.stdout, encoding="utf-8")
        # Como o bin/latexdiff-ao-vivo.sh: o rc do gancho depois do da
        # texto/latex/, e o PDF de cada passada copiado para o do Evince.
        cls.compilacao = subprocess.run(
            HOST + ["env", f"AO_VIVO_PDF={cls.dir / 'evince.pdf'}", "sh", "-c",
                    'cd "$1" && exec latexmk -lualatex -synctex=1 -pvc- -view=none -r "$3" '
                    '-outdir="$2" -auxdir="$2" -interaction=nonstopmode -halt-on-error '
                    '"$2/latexdiff.tex"', "sh", str(CLASSE.parent), str(cls.dir),
                    str(Path(__file__).with_name("latexdiff-ao-vivo.latexmkrc"))],
            capture_output=True, text=True, errors="replace")


@unittest.skipUnless(TEX and shutil.which("pdftotext"), "sem latexdiff, pdflatex ou pdftotext")
class VaoLargoComOsNumerosDeAntes(ParComparadoAoVivo):
    """A coluna (b) que cai de 100 para 99 linhas: a exportação conta os
    algarismos só nos números de depois (o [2] do ladoalado), e o
    bin/listagem-no-latexdiff.py desenha os números de antes e os de
    depois com três. O vão largo cabe os três, e os números da (b) ficam
    os 6pt do respiro longe da coluna (a), sem entrar nela (AGENTS.md,
    seção "Texto"). A primeira passada, que ainda não leu a marca do par
    no .aux, sai com o vão estreito, e o bin/latexdiff-ao-vivo.latexmkrc
    não a publica no Evince."""

    def test_numeros_de_tres_algarismos_fora_da_coluna_a(self):
        self.assertEqual(self.compilacao.returncode, 0, self.compilacao.stdout[-2000:])
        html = subprocess.run(["pdftotext", "-bbox", str(self.dir / "latexdiff.pdf"), "-"],
                              capture_output=True, text=True, check=True).stdout
        caixas = [(float(x0), float(x1), w) for x0, x1, w in re.findall(
            r'<word xMin="([\d.]+)" yMin="[\d.]+" xMax="([\d.]+)"[^>]*>([^<]*)</word>', html)]
        let = next(c for c in caixas if c[2] == "let")
        um = next(c for c in caixas if c[2] == "1;")
        caractere = (um[1] - let[0]) / len("let a = 1;")
        # A beira direita da coluna (a): o código começa a folga do fundo
        # (3pt) depois da beira esquerda, e a coluna tem os 20 caracteres
        # e a folga dos dois lados.
        pt = 72 / 72.27
        beira = let[0] - 3 * pt + 20 * caractere + 6 * pt
        # O 100 da linha apagada, que na listagem sem par vem colado ao
        # sinal ("100−") e começa mais à direita que o da comparada.
        cem = next(c for c in caixas if c[2].startswith("100"))
        self.assertGreater(cem[0] - beira, 6 * pt - .5)

    def test_passada_com_o_vao_estreito_nao_vai_ao_evince(self):
        self.assertEqual(self.compilacao.returncode, 0, self.compilacao.stdout[-2000:])
        saida = self.compilacao.stdout + self.compilacao.stderr
        passadas = len(re.findall(r"Running '[^']*lualatex", saida))
        copiadas = saida.count("PDF da passada copiado")
        self.assertGreater(passadas, 1, saida[-2000:])
        self.assertEqual(copiadas, passadas - 1, saida[-2000:])


class VaoLargoComALinguagemTrocada(VaoLargoComOsNumerosDeAntes):
    """A (b) que passa de JavaScript para Python, de 100 para 99 linhas,
    sai em duas listagens do filtro, a apagada, com três algarismos, e a
    nova, com dois: a marca do par fica com os três, e não com os da
    última, que deixariam a apagada pedindo o vão largo, com o aviso, a
    cada passada, e nenhuma iria ao Evince."""

    NOVO = (99, "python")


class VaoLargoComAMarcaVelhaMenor(VaoLargoComOsNumerosDeAntes):
    """A marca de outra compilação, com dois algarismos, para a (b) que
    agora pede três: a primeira passada sai com o vão de dois, avisa, e
    não vai ao Evince."""

    PREAMBULO = "\\makeatletter\\ladoalado@marcado{1}{00}\\makeatother\n"


@unittest.skipUnless(TEX and shutil.which("pdftotext"), "sem latexdiff, pdflatex ou pdftotext")
class VaoLargoComAMarcaVelhaMaior(ParComparadoAoVivo):
    """A marca de outra compilação, com três algarismos, para a (b) que
    cai de 99 para 98 linhas, que pede dois, com o :largura 79, que só
    cabe com o vão de dois: o par recua ao estreito, com um aviso, e a
    compilação segue, em vez de parar no erro do :largura."""

    VELHO = (99, "js")
    NOVO = (98, "js")
    LARGURA = 79
    PREAMBULO = "\\makeatletter\\ladoalado@marcado{1}{000}\\makeatother\n"

    def test_compila_sem_o_erro_do_largura(self):
        self.assertEqual(self.compilacao.returncode, 0, self.compilacao.stdout[-2000:])


class VaoLargoComAColunaALonga(VaoLargoComAMarcaVelhaMaior):
    """A (a) de 100 linhas, que leva a exportação ao [3], ao lado de uma
    (b) que cai de 9 para 8 linhas, com o :largura 79: o vão largo do par
    marcado cabe os números de um algarismo da (b), e não os três do [3],
    com que a (b) não caberia, e a compilação segue."""

    VELHO = (9, "js")
    NOVO = (8, "js")
    PREAMBULO = ""
    LINHAS_A = 100


def duas_ou_par(par, muda="b"):
    """Um documento da unemat-comp.cls com as duas listagens do desconto,
    cada uma no seu float, com a legenda e a fonte, ou, com o par, as duas
    nas colunas de um Código só (o ladoalado do texto/latex/src_code.sty),
    com a legenda da primeira acrescida. Com o muda "b", a coluna (a) não
    muda, e a (b) junta três linhas numa, que o
    bin/listagem-no-latexdiff.py compara; com o "a", a (b) não muda, e a
    (a) troca o f(x) pelo g(x) na terceira linha."""
    f = "g" if par and muda == "a" else "f"
    laco = ("\\def\\listagemalvo{code:for}%\n\\begin{minted}[]{js}\n"
            f"const ds = [];\nfor (const x of xs) {{\n  ds.push({f}(x));\n}}\n"
            "\\end{minted}\n\\let\\listagemalvo\\undefined\n")
    junta = par and muda == "b"
    mapa = ("\\def\\listagemalvo{code:map}%\n\\begin{minted}[]{js}\n"
            + ("const ds = xs.map(f);\n" if junta else "const ds = xs\n  .map(\n    f);\n")
            + "\\end{minted}\n\\let\\listagemalvo\\undefined\n")
    fonte = "\\fonte{elaborado pelo autor.}\n\\end{listing}\n"
    if par:
        listagens = ("\\begin{listing}[h]\n\\caption{\\label{code:par}O laço for e o map.}\n"
                     "\\begin{ladoalado}[1]\n\\colunadecodigo[code:for]{Laço for}\n" + laco
                     + "\\colunadecodigo[code:map]{O map}\n" + mapa
                     + "\\end{ladoalado}\n" + fonte)
    else:
        listagens = ("\\begin{listing}[h]\n\\caption{\\label{code:for}O laço for.}\n"
                     + laco + fonte + "\n\\begin{listing}[h]\n"
                     "\\caption{\\label{code:map}Legendamap da segunda.}\n" + mapa + fonte)
    return ("\\documentclass[relatorio]{unemat-comp}\n\\begin{document}\n"
            "Texto antes.\n\n" + listagens + "\nTexto depois.\n\\end{document}\n")


@unittest.skipUnless(TEX and shutil.which("pdftotext"), "sem latexdiff, pdflatex ou pdftotext")
class ParLadoALado(unittest.TestCase):
    """Duas listagens que viram as colunas de um Código só, e o contrário
    (bin/par-no-latexdiff.py, variante escolhida pelo autor em
    2026-11-19): a legenda apagada da segunda sai de dentro da coluna (a)
    e vai abaixo da legenda nova, cada coluna cujo código já existia ganha
    a aba "listagem antes na largura toda" no canto de cima do quadro do
    código, e os dois quadros começam na mesma altura; no contrário, o
    título apagado da coluna volta acima do código, com a aba "listagem
    antes na coluna (a)". Compila no LuaLaTeX e no pdflatex, na
    texto/latex/, com a classe, o minted e o latexmkrc do TCC."""

    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.dir = Path(tmp.name)
        for nome, par in (("duas", False), ("par", True)):
            (cls.dir / f"{nome}.tex").write_text(duas_ou_par(par), encoding="utf-8")
        cls.tex = {}
        for sentido, (velho, novo) in (("ida", ("duas", "par")), ("volta", ("par", "duas"))):
            for motor in ("lualatex", "pdflatex"):
                latexdiff = subprocess.run(
                    HOST + [str(SCRIPT), str(cls.dir / f"{velho}.tex"),
                            str(cls.dir / f"{novo}.tex"), motor],
                    capture_output=True, text=True)
                if latexdiff.returncode != 0:
                    raise RuntimeError(f"{SCRIPT.name} saiu com {latexdiff.returncode}:\n"
                                       f"{latexdiff.stderr}")
                cls.tex[sentido, motor] = latexdiff.stdout
                (cls.dir / f"{sentido}-{motor}.tex").write_text(latexdiff.stdout,
                                                                encoding="utf-8")

    def palavras(self, nome, motor):
        """As palavras da primeira página, com a esquerda e o alto."""
        opcao = "-lualatex" if motor == "lualatex" else "-pdf"
        pdf = subprocess.run(
            HOST + ["sh", "-c", 'cd "$1" && exec latexmk "$2" -pvc- -view=none '
                    '-outdir="$3" -auxdir="$3" -interaction=nonstopmode -halt-on-error "$3/$4"',
                    "sh", str(CLASSE.parent), opcao, str(self.dir), nome + ".tex"],
            capture_output=True, text=True)
        self.assertEqual(pdf.returncode, 0, pdf.stdout[-2000:])
        html = subprocess.run(["pdftotext", "-f", "1", "-l", "1", "-bbox",
                               str(self.dir / (nome + ".pdf")), "-"],
                              capture_output=True, text=True, check=True).stdout
        return [(float(x), float(y), w) for x, y, w in
                re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)"[^>]*>([^<]*)</word>', html)]

    def test_ida_com_a_legenda_e_as_abas(self):
        sem = sem_comentarios(corpo(self.tex["ida", "lualatex"]))
        self.assertIn("\\DIFlegendaapagada{", sem)
        self.assertIn("\\DIFlstlargura{1}{listagem antes~na largura~toda}", sem)
        self.assertIn("\\DIFlstlargura{0}{listagem antes~na largura~toda}", sem)
        self.assertNotIn("\\fonte{\\DIFdel", sem)

    def test_ida_aba_no_canto_e_colunas_alinhadas(self):
        for motor in ("lualatex", "pdflatex"):
            with self.subTest(motor=motor):
                palavras = self.palavras(f"ida-{motor}", motor)
                # A legenda apagada da segunda, abaixo da legenda nova e
                # acima do título da coluna (a).
                alto = {w: y for _, y, w in reversed(palavras)}
                self.assertLess(alto["Código"], alto["Legendamap"])
                self.assertLess(alto["Legendamap"], alto["(a)"])
                # O primeiro "const" de cada coluna, na mesma altura, e a
                # aba da coluna entre o título dela e esse "const": no
                # canto de cima do quadro, e não na altura do título.
                # Na (b), a linha apagada e a acrescentada abrem com "const":
                # vale a de cima.
                const = [(x, y) for x, y, w in palavras if w == "const"]
                meio = (min(x for x, _ in const) + max(x for x, _ in const)) / 2
                esquerda = min(((x, y) for x, y in const if x < meio), key=lambda p: p[1])
                direita = min(((x, y) for x, y in const if x > meio), key=lambda p: p[1])
                self.assertAlmostEqual(esquerda[1], direita[1], delta=1)
                abas = sorted((x, y) for x, y, w in palavras if w == "listagem")
                self.assertEqual(len(abas), 2, abas)
                titulo = next(y for _, y, w in palavras if w == "(a)")
                for x, y in abas:
                    self.assertGreater(y, titulo + 5)
                    self.assertLessEqual(y, esquerda[1] + 1)
                self.assertLess(abas[0][0], esquerda[0])
                self.assertGreater(abas[1][0], direita[0])

    def test_numero_do_par_guarda_a_ancora_da_linha(self):
        # Dentro do par, o número da linha ainda passa pela âncora que a
        # unemat-comp.cls põe em cada linha (o \hypertarget do coderef),
        # sem a coluna vazia do sinal; fora dele, com ela.
        doc = duas_ou_par(True).replace(
            "\\end{ladoalado}\n",
            "\\end{ladoalado}\n\\makeatletter\\typeout{FORA \\meaning\\theFancyVerbLine}"
            "\\makeatother\n").replace(
            "\\colunadecodigo[code:map]",
            "\\makeatletter\\typeout{DENTRO \\ifladoalado@dentro sim\\else nao\\fi}"
            "\\typeout{ANCORA \\meaning\\theFancyVerbLine}\\makeatother\n"
            "\\colunadecodigo[code:map]")
        (self.dir / "ancora.tex").write_text(doc, encoding="utf-8")
        self.palavras("ancora", "lualatex")
        log = (self.dir / "ancora.log").read_text(encoding="utf-8", errors="replace")
        log = log.replace("\n", "")
        self.assertIn("DENTRO sim", log)
        ancora = log[log.index("ANCORA"):log.index("FORA")]
        self.assertIn("hypertarget", ancora)

    def test_aba_da_a_fora_dos_numeros_com_o_vao_estreito(self):
        # Só a (a) muda: a (b) fica como o minted a deixa, o par fica com
        # o vão estreito, e a aba da (a) ainda começa além dos dois números
        # e do sinal da comparada, na margem.
        for nome, par in (("duas-a", False), ("par-a", True)):
            (self.dir / f"{nome}.tex").write_text(duas_ou_par(par, "a"), encoding="utf-8")
        latexdiff = subprocess.run(
            HOST + [str(SCRIPT), str(self.dir / "duas-a.tex"), str(self.dir / "par-a.tex"),
                    "lualatex"],
            capture_output=True, text=True)
        self.assertEqual(latexdiff.returncode, 0, latexdiff.stderr)
        sem = sem_comentarios(corpo(latexdiff.stdout))
        self.assertIn("\\DIFlstlargura{1}{listagem antes~na largura~toda}", sem)
        (self.dir / "ida-a.tex").write_text(latexdiff.stdout, encoding="utf-8")
        self.palavras("ida-a", "lualatex")
        html = subprocess.run(["pdftotext", "-f", "1", "-l", "1", "-bbox",
                               str(self.dir / "ida-a.pdf"), "-"],
                              capture_output=True, text=True, check=True).stdout
        caixas = [(float(x0), float(x1), w) for x0, x1, w in re.findall(
            r'<word xMin="([\d.]+)" yMin="[\d.]+" xMax="([\d.]+)"[^>]*>([^<]*)</word>', html)]
        codigo = min(x0 for x0, _, w in caixas if w == "const")
        numeros = [x0 for x0, x1, w in caixas
                   if x1 < codigo and re.fullmatch(r"[\d" + SINAIS + r"]+", w)]
        self.assertTrue(numeros, caixas)
        # A aba da (a), na margem: a beira direita dela é a da palavra que
        # vai mais longe, numa das três linhas do texto.
        aba = [x1 for x0, x1, w in caixas
               if x0 < codigo and w in ("listagem", "antes", "na", "largura", "toda")]
        self.assertEqual(len(aba), 5, caixas)
        self.assertLess(max(aba), min(numeros), (aba, numeros))

    def test_volta_com_o_titulo_apagado(self):
        sem = sem_comentarios(corpo(self.tex["volta", "lualatex"]))
        self.assertIn("\\DIFcolunaapagada{a}{\\DIFdel{Laço for}}", sem)
        self.assertIn("\\DIFlstlargura{0}{listagem antes~na coluna~(a)}", sem)
        for motor in ("lualatex", "pdflatex"):
            with self.subTest(motor=motor):
                # O título apagado ("Laço for", com maiúscula; a legenda diz
                # "laço"), abaixo da legenda e acima do código da coluna.
                palavras = self.palavras(f"volta-{motor}", motor)
                alto = {w: y for _, y, w in reversed(palavras)}
                self.assertLess(alto["Código"], alto["Laço"])
                self.assertLess(alto["Laço"], alto["const"])
                self.assertIn("antes", alto)


DEZ_LINHAS = "".join(f"let x{k} = {k};\n" for k in range(1, 11))
# O laço da comparada: o f(i) só muda de recuo (o ›), o h(i) sai (o -) e o
# g(i) entra (o +).
LACO_ANTES = "for (let i = 0; i < n; i++) {\n  f(i);\n  h(i);\n}\n"
LACO_DEPOIS = "for (let i = 0; i < n; i++) {\n    f(i);\n  g(i);\n}\n"
SINAIS = "−+‹›"


def tres_listagens(nova):
    """Um documento da unemat-comp.cls com a listagem normal de dez linhas,
    igual nas duas versões, e a do laço, que muda; com a nova, também a
    listagem nova, de outro código, para o latexdiff não a parear com a do
    laço. Um parágrafo separa as listagens: sem ele, o latexdiff emenda o
    float novo ao do laço, e o filtro não compara as duas do laço."""
    def listagem(legenda, codigo):
        return ("\\begin{listing}[h]\n"
                f"\\caption{{{legenda}}}\n\\begin{{minted}}[]{{js}}\n{codigo}"
                "\\end{minted}\n\\fonte{elaborado pelo autor.}\n\\end{listing}\n\n")
    return ("\\documentclass[relatorio]{unemat-comp}\n\\begin{document}\n"
            "\\noindent Margem.\n\n"
            + listagem("A normal.", DEZ_LINHAS) + "Entre a normal e a do laço.\n\n"
            + listagem("A comparada.", LACO_DEPOIS if nova else LACO_ANTES)
            + "Depois da do laço.\n\n"
            + (listagem("A nova.", "const y = [1, 2];\nconst z = y.map(h);\n")
               if nova else "")
            + "\\end{document}\n")


@unittest.skipUnless(TEX and shutil.which("pdftotext") and shutil.which("pdftocairo"),
                     "sem latexdiff, pdflatex, pdftotext ou pdftocairo")
class NumerosComoOsDoLatexdiff(unittest.TestCase):
    """Na listagem normal do minted (texto/latex/src_code.sty), a coluna
    vazia depois do número da linha acaba onde acaba a coluna do sinal nas
    listagens do latexdiff, a 2pt da beira de fora da borda, que começa
    na margem do texto, e o número sai na fonte do código, dois pontos
    menor que ele (escolhas do autor de 2026-11-18 e, os dois pontos, de
    2026-11-21); os números de toda listagem saem no cinza neutro, e o
    sinal, no preto (pedidos do autor de 2026-11-17); e a borda da
    normal e a da comparada saem na cor e nas espessuras do src_code.sty
    (escolhas do autor em 2026-11-18).
    Compila no
    LuaLaTeX, na texto/latex/, com a classe, o minted e o latexmkrc do TCC.
    A margem é o começo do "Margem." do parágrafo sem recuo."""

    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.dir = Path(tmp.name)
        for nome, nova in (("velho", False), ("novo", True)):
            (cls.dir / f"{nome}.tex").write_text(tres_listagens(nova), encoding="utf-8")
        latexdiff = subprocess.run(
            HOST + [str(SCRIPT), str(cls.dir / "velho.tex"), str(cls.dir / "novo.tex"),
                    "lualatex"], capture_output=True, text=True)
        if latexdiff.returncode != 0:
            raise RuntimeError(f"{SCRIPT.name} saiu com {latexdiff.returncode}:\n"
                               f"{latexdiff.stderr}")
        cls.tex = latexdiff.stdout
        (cls.dir / "diff.tex").write_text(cls.tex, encoding="utf-8")
        pdf = subprocess.run(
            HOST + ["sh", "-c", 'cd "$1" && exec latexmk -lualatex -pvc- -view=none '
                    '-outdir="$2" -auxdir="$2" -interaction=nonstopmode -halt-on-error '
                    '"$2/diff.tex"', "sh", str(CLASSE.parent), str(cls.dir)],
            capture_output=True, text=True)
        if pdf.returncode != 0:
            raise RuntimeError(f"latexmk saiu com {pdf.returncode}:\n{pdf.stdout[-2000:]}")
        html = subprocess.run(["pdftotext", "-f", "1", "-l", "1", "-bbox",
                               str(cls.dir / "diff.pdf"), "-"],
                              capture_output=True, text=True, check=True).stdout
        palavras = [(float(x0), float(y0), float(x1), float(y1), w)
                    for x0, y0, x1, y1, w in re.findall(
                        r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" '
                        r'yMax="([\d.]+)">([^<]*)</word>', html)]
        cls.margem = next(x0 for x0, _, _, _, w in palavras if w == "Margem.")
        # Os números e os sinais na margem da página, à esquerda do texto,
        # e o "let" do código da normal.
        cls.numeros = [p for p in palavras if p[2] < cls.margem
                       and re.fullmatch(f"\\d+[{SINAIS}]?|[{SINAIS}]", p[4])]
        cls.codigo = [p for p in palavras if p[4] == "let" and p[0] > cls.margem]
        subprocess.run(["pdftocairo", "-svg", "-f", "1", "-l", "1",
                        str(cls.dir / "diff.pdf"), str(cls.dir / "diff.svg")],
                       capture_output=True, check=True)
        cls.svg = svg = (cls.dir / "diff.svg").read_text(encoding="utf-8")
        # Cada glifo, com a posição da linha de base e a cor do grupo dele.
        cls.glifos = [(float(x), float(y), [float(v) for v in re.findall(r"[\d.]+", cor)])
                      for cor, grupo in re.findall(
                          r'<g fill="rgb\(([^)]*)\)"[^>]*>(.*?)</g>', svg, re.S)
                      for x, y in re.findall(r'<use [^>]*x="([\d.]+)" y="([\d.]+)"', grupo)]

    def test_todas_as_listagens_no_pdf(self):
        sem = sem_comentarios(corpo(self.tex))
        for marca in ("\\begin{minted}", "\\DIFlstinicio{", "\\DIFlstnova{"):
            self.assertIn(marca, sem)
        # As dez da normal, as cinco da comparada e as duas da nova.
        self.assertEqual(len({round(p[1] + p[3]) for p in self.numeros}), 17,
                         self.numeros)

    def test_mesma_distancia_da_moldura(self):
        # Em cada linha, a palavra mais à direita na margem: o número de
        # depois, com o sinal ou sem ele, ou só o sinal, na linha apagada.
        # Sem o sinal, a coluna dele, vazia, tem a largura de um caractere.
        direita = {}
        for p in self.numeros:
            linha = round(p[1] + p[3])
            if linha not in direita or p[2] > direita[linha][2]:
                direita[linha] = p
        for x0, _, x1, _, w in direita.values():
            borda = x1 if w[-1] in SINAIS else x1 + (x1 - x0) / len(w)
            self.assertAlmostEqual(self.margem - borda, 2, delta=.3, msg=w)

    def test_dois_pontos_menor_que_o_codigo(self):
        # Cada caractere da margem com 8/10 da largura e da altura dos do
        # "let", a 10pt.
        self.assertEqual(len(self.codigo), 10, self.codigo)
        x0, y0, x1, y1, _ = self.codigo[0]
        for nx0, ny0, nx1, ny1, w in self.numeros:
            self.assertAlmostEqual((nx1 - nx0) / len(w), (x1 - x0) / 3 * .8, delta=.05, msg=w)
            self.assertAlmostEqual(ny1 - ny0, (y1 - y0) * .8, delta=.05, msg=w)

    def test_numeros_cinza_e_sinal_preto(self):
        digitos, sinais = 0, []
        for x0, y0, x1, y1, w in self.numeros:
            largura = (x1 - x0) / len(w)
            for k, c in enumerate(w):
                x = x0 + k * largura
                cor = next((cor for gx, gy, cor in self.glifos
                            if abs(gx - x) < .5 and y0 <= gy <= y1 + 1), None)
                self.assertIsNotNone(cor, f"{w}: nenhum glifo em x = {x:.2f}")
                if c.isdigit():
                    digitos += 1
                    # O numerodalinha, 767676: 46,3% em cada canal.
                    for v in cor:
                        self.assertAlmostEqual(v, 46.27, delta=.1, msg=w)
                else:
                    sinais.append(c)
                    self.assertEqual(max(cor), 0, w)
        self.assertGreaterEqual(digitos, 17)
        # O da apagada é o sinal de menos (U+2212), e não o hífen.
        self.assertEqual(sorted(sinais), sorted("›−+++"))

    def test_borda_na_cor_e_na_espessura(self):
        # A borda da normal e a da comparada, no 7C99B6 do bordadocodigo:
        # só o alto e o pé, em 0,6pt; os lados, que o fancyvrb desenharia
        # linha a linha, ficam em zero, e o fundo marca a beira (escolha
        # do autor de 2026-11-21). A nova não tem borda: a moldura
        # tracejada fica no lugar dela.
        estilo = (CLASSE.parent / "src_code.sty").read_text(encoding="utf-8")
        cor = re.search(r"\\definecolor\{bordadocodigo\}\{HTML\}\{(\w+)\}", estilo)[1]
        self.assertEqual(cor, "7C99B6")
        borda = tuple(int(cor[k:k + 2], 16) / 255 for k in (0, 2, 4))
        tracos = [(float(a["stroke-width"]) * escala, pontos)
                  for a, pontos, escala in caminhos_do_svg(self.svg)
                  if mesma_cor(a.get("stroke", ""), borda)]
        def largura(pontos):
            return max(x for x, _ in pontos) - min(x for x, _ in pontos)
        largura_minima = 100  # mais largo que um traço de lado
        altos = [(e, p) for e, p in tracos if largura(p) > largura_minima]
        visiveis = [(e, p) for e, p in tracos if e > .01]
        self.assertEqual(len(altos), 4, altos)
        self.assertEqual(len(visiveis), len(altos), visiveis)
        normal, comparada = DEZ_LINHAS.count("\n"), LACO_ANTES.count("\n") + 1
        for espessura, _ in altos:
            self.assertAlmostEqual(espessura, .6, delta=.01)
        esquerda = min(min(x for x, _ in p) for _, p in altos)
        # Nas linhas dentro da borda, a coluna do sinal acaba a 2pt da
        # beira de fora do alto e do pé, que é a beira do fundo; o
        # test_mesma_distancia_da_moldura mede contra a margem, com
        # 0,3pt de tolerância.
        topo = min(min(y for _, y in p) for _, p in altos)
        pe = max(max(y for _, y in p) for _, p in altos)
        direita_da_linha = {}
        for p in self.numeros:
            linha = round(p[1] + p[3])
            if topo < p[1] < pe and (linha not in direita_da_linha
                                     or p[2] > direita_da_linha[linha][2]):
                direita_da_linha[linha] = p
        self.assertEqual(len(direita_da_linha), normal + comparada)
        fins = [x1 if w[-1] in SINAIS else x1 + (x1 - x0) / len(w)
                for x0, _, x1, _, w in direita_da_linha.values()]
        # O pdftotext põe o fim da caixa do glifo uns 0,12pt além do
        # avanço, o mesmo em todas as linhas, que some na diferença entre
        # elas: daí o delta de 0,01pt.
        self.assertLess(max(fins) - min(fins), .01)
        for fim in fins:
            self.assertAlmostEqual(esquerda - fim, 2, delta=.15)


@unittest.skipUnless(TEX and shutil.which("pdftotext") and shutil.which("pdftocairo"),
                     "sem pdflatex, pdftotext ou pdftocairo")
class CodigoNoMeioDoTextoSemFundo(unittest.TestCase):
    """O \\mintinline do texto/latex/src_code.sty sai sem o fundo cinza e
    sem a folga do \\setminted, que o \\setmintedinline herdaria: o
    código começa onde a palavra de antes acaba e nenhum preenchimento sai
    na cor do fundo (F6F8FA). Compila no pdflatex e no LuaLaTeX, na
    texto/latex/, com a classe e o minted do TCC."""

    def compila(self, motor):
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp)
            (pasta / "inline.tex").write_text(
                "\\documentclass[relatorio]{unemat-comp}\n\\begin{document}\n"
                "\\noindent Xantes\\mintinline{js}{let x = 1;}Xdepois\n\\end{document}\n",
                encoding="utf-8")
            pdf = subprocess.run(
                HOST + ["sh", "-c", 'cd "$1" && exec latexmk -"$2" -pvc- -view=none '
                        '-outdir="$3" -auxdir="$3" -interaction=nonstopmode -halt-on-error '
                        '"$3/inline.tex"', "sh", str(CLASSE.parent), motor, str(pasta)],
                capture_output=True, text=True)
            self.assertEqual(pdf.returncode, 0, pdf.stdout[-2000:])
            html = subprocess.run(["pdftotext", "-bbox", str(pasta / "inline.pdf"), "-"],
                                  capture_output=True, text=True, check=True).stdout
            subprocess.run(["pdftocairo", "-svg", str(pasta / "inline.pdf"),
                            str(pasta / "inline.svg")], capture_output=True, check=True)
            svg = (pasta / "inline.svg").read_text(encoding="utf-8")
        palavras = [(float(x0), float(x1), w) for x0, x1, w in re.findall(
            r'<word xMin="([\d.]+)" yMin="[\d.]+" xMax="([\d.]+)"[^>]*>([^<]*)</word>', html)]
        return palavras, svg

    def sem_fundo(self, motor):
        palavras, svg = self.compila(motor)
        # O LuaLaTeX junta o "Xantes" e o "let" numa palavra só, que só
        # sai assim sem a folga; o pdflatex as separa.
        antes = next(p for p in palavras if p[2].startswith("Xantes"))
        if antes[2] == "Xantes":
            codigo = next(p for p in palavras if p[2] == "let")
            self.assertAlmostEqual(codigo[0], antes[1], delta=.05)
        else:
            self.assertEqual(antes[2], "Xanteslet")
        # Nenhum preenchimento na cor do fundo.
        fundos = [a for a, _, _ in caminhos_do_svg(svg) if mesma_cor(a.get("fill", ""), FUNDO)]
        self.assertEqual(fundos, [])

    def test_pdflatex(self):
        self.sem_fundo("pdflatex")

    def test_lualatex(self):
        self.sem_fundo("lualatex")


class MesmoCinzaEMesmoVao(unittest.TestCase):
    """O cinza dos números, o vão até a borda, a cor do fundo e a folga
    dele, e a cor e as duas espessuras da borda estão escritos duas
    vezes: no texto/latex/src_code.sty e no
    bin/listagem-no-latexdiff.py, cujo \\providecolor só vale onde o
    estilo não carrega. Os dois têm de ser iguais, ou a listagem normal e
    as do latexdiff deixam de bater."""

    def test_mesmo_cinza_e_mesmo_vao(self):
        estilo = (CLASSE.parent / "src_code.sty").read_text(encoding="utf-8")
        filtro = SCRIPT.with_name("listagem-no-latexdiff.py").read_text(encoding="utf-8")
        for nome in ("numerodalinha", "fundodocodigo", "bordadocodigo"):
            cor = r"color\{" + nome + r"\}\{HTML\}\{(\w+)\}"
            self.assertEqual(re.search(r"\\define" + cor, estilo)[1],
                             re.search(r"\\provide" + cor, filtro)[1], nome)
        for chave, medida in (("numbersep", "vao"), ("bgcolorpadding", "fundosep"),
                              ("framerule", "bordalado"),
                              ("framerulealtoepe", "bordaaltoepe")):
            self.assertEqual(re.search(rf"\b{chave}=([\d.]+pt)", estilo)[1],
                             re.search(rf"\\DIFlst@{medida}=([\d.]+pt)", filtro)[1], chave)
        self.assertIn("bgcolor=fundodocodigo,", estilo)
        self.assertIn("rulecolor=bordadocodigo,", estilo)


del Latexdiff

if __name__ == "__main__":
    unittest.main()
