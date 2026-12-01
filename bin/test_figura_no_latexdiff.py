#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Testes do bin/figura-no-latexdiff.py, sem o latexdiff: os trechos vêm
da saída do latexdiff 1.4.0 (2026-10-29), com o PICTUREENV do
bin/latexdiff-tcc.sh, para uma figura com um nó trocado e uma linha em
branco dentro, uma figura inteira acrescentada e outra apagada, duas
figuras trocadas no mesmo float, duas trocadas por uma, duas diferentes
no mesmo bloco, a palavra partida por um %, o par no piso, o mesmo
\\label abaixo dele, uma fora de float, uma dentro de um \\resizebox e
uma listagem minted com um tikzpicture dentro. O caso com o latexdiff e
o pdflatex está no test_latexdiff_tcc.py.

    python3 -m unittest discover -s bin -p 'test_*.py'
"""
import contextlib
import importlib.util
import io
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import git_isolado  # noqa: F401, tira do ambiente o repositório herdado

SCRIPT = Path(os.environ.get("FIGURA_NO_LATEXDIFF_SCRIPT",
                             Path(__file__).with_name("figura-no-latexdiff.py")))
spec = importlib.util.spec_from_file_location("figura_no_latexdiff", SCRIPT)
fd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fd)

# O PICTUREENV que o bin/latexdiff-tcc.sh passa ao filtro, pela mesma
# expansão da linha PICT= do script.
PICTUREENV = subprocess.run(
    ["bash", "-c", 'eval "$(grep "^PICT=" "$1")"; printf %s "${PICT#PICTUREENV=}"', "_",
     str(Path(__file__).with_name("latexdiff-tcc.sh"))],
    capture_output=True, text=True, check=True).stdout


def ativo(documento, trecho):
    """Se o trecho está numa linha do documento fora de comentário."""
    return any(trecho in linha for linha in documento.split("\n")
               if not linha.lstrip().startswith("%"))


def compila_tudo(documento):
    return True


def figuras(tex, compila=compila_tudo):
    """A saída do filtro; o que ele escreve no stderr fica em figuras.erros."""
    with contextlib.redirect_stderr(io.StringIO()) as erros:
        saida = fd.figuras(tex, PICTUREENV, compila)
    figuras.erros = erros.getvalue()
    return saida


def fig(texto):
    return "\\begin{tikzpicture}\n\\node (a) {%s};\n\\end{tikzpicture}" % texto


def comentada(texto):
    return "\n".join("%DIFDELCMD < " + linha for linha in texto.split("\n"))


PREAMBULO = "\\documentclass{article}\n\\usepackage{tikz}\n"
DOC = "\\begin{document}\nAntes da figura.\n\n"
FIM = "\nDepois da figura.\n\\end{document}\n"


def alterada(velho="Beta", novo="Gama", comentario=""):
    """A figura de dois nós com o segundo trocado, como o latexdiff a deixa."""
    return PREAMBULO + DOC + (
        "\\begin{figure}\n"
        "\\centering\n"
        "\\DIFdelbeginFL %DIFDELCMD < \\begin{tikzpicture}\n"
        "%DIFDELCMD < \\node (a) {Alfa};\n"
        "%DIFDELCMD < \n"
        "\n"
        "%DIFDELCMD < \\node[right=of a] (b) {" + velho + "};\n"
        "%DIFDELCMD < \\draw (a) -- (b);\n"
        "%DIFDELCMD < \\end{tikzpicture}\n"
        "%DIFDELCMD < %%%\n"
        "\\DIFdelendFL \\DIFaddbeginFL \\begin{tikzpicture}\n"
        "\\node (a) {Alfa};" + comentario + "\n"
        "\n"
        "\\node[right=of a] (b) {" + novo + "};\n"
        "\\draw (a) -- (b);\n"
        "\\end{tikzpicture}\n"
        "\\DIFaddendFL \\caption{A cadeia.}\n"
        "\\end{figure}\n") + FIM


ACRESCENTADA = PREAMBULO + DOC + (
    "\\DIFaddbegin \\begin{figure}\n"
    "\\centering\n"
    "\\begin{tikzpicture}\n"
    "\\node (a) {Alfa};\n"
    "\\end{tikzpicture}\n"
    "\\caption{\\DIFaddFL{A cadeia.}}\n"
    "\\end{figure}\n"
    "\n"
    "\\DIFaddend ") + FIM

APAGADA = PREAMBULO + DOC + (
    "\\DIFdelbegin %DIFDELCMD < \\begin{figure}\n"
    "%DIFDELCMD < \\centering\n"
    "%DIFDELCMD < \\begin{tikzpicture}\n"
    "%DIFDELCMD < \\node (a) {Alfa};\n"
    "%DIFDELCMD < \\end{tikzpicture}\n"
    "%DIFDELCMD < %%%\n"
    "%DIFDELCMD < \\caption{%\n"
    "{%DIFAUXCMD\n"
    "\\DIFdelFL{A cadeia.}}\n"
    "%DIFAUXCMD\n"
    "%DIFDELCMD < \\end{figure}\n"
    "%DIFDELCMD < %%%\n"
    "\\DIFdelend ") + FIM


# Os comandos que os casos de Texto tratam como definidos no documento.
DEFINIDOS = {"rodada", "tecnologia", "girar", "x"}


def pintadas(src, cmd="X"):
    """O src com todas as palavras de texto de nó pintadas."""
    toks = fd.tokens(src)
    return fd.pintar(toks, [(0, len(toks))], cmd, fd.TEXTO | DEFINIDOS)


class Alterada(unittest.TestCase):
    def setUp(self):
        self.saida = figuras(alterada())

    def test_velha_sai_do_comentario_na_moldura_de_antes(self):
        self.assertIn("{\\ifmmode\\else\\endgraf\\centering\\fi\n\\begin{tikzpicture}[DIFdelfigura=antes]\n"
                      "\\node (a) {Alfa};\n\n\n"
                      "\\node[right=of a] (b) {\\DIFdelfig{Beta}};\n", self.saida)
        self.assertNotIn("%DIFDELCMD < \\node", self.saida)

    def test_nova_na_moldura_de_depois_com_a_palavra_acrescentada(self):
        self.assertIn("%DIFDELCMD < %%%\n\\DIFdelendFL \\DIFaddbeginFL "
                      "\\begin{tikzpicture}[DIFaddfigura=depois]\n", self.saida)
        self.assertIn("(b) {\\DIFaddfig{Gama}};", self.saida)
        self.assertEqual(self.saida.count("\\DIFaddfig{"), 1)
        self.assertEqual(self.saida.count("\\DIFdelfig{"), 1)

    def test_definicoes_uma_vez_antes_do_documento(self):
        self.assertEqual(self.saida.count("DIFaddfigura/.style"), 1)
        self.assertLess(self.saida.index("\\providecommand{\\DIFaddfig}"),
                        self.saida.index("\\begin{document}"))

    def test_so_comentario_ou_espaco_mudou_fica_como_estava(self):
        tex = alterada(novo="Beta", comentario="  % outro comentário")
        self.assertEqual(figuras(tex), tex)

    def test_opcoes_da_figura_ficam_depois_do_estilo(self):
        tex = alterada().replace("\\begin{tikzpicture}\n", "\\begin{tikzpicture}[x=2cm]\n")
        saida = figuras(tex)
        self.assertIn("\\begin{tikzpicture}[DIFdelfigura=antes, x=2cm]\n", saida)
        self.assertIn("\\begin{tikzpicture}[DIFaddfigura=depois, x=2cm]\n", saida)

    def test_end_comentado_nao_fecha_a_figura(self):
        tex = alterada().replace("{Alfa};\n", "{Alfa}; % \\end{tikzpicture}\n")
        saida = figuras(tex)
        self.assertIn("\\draw (a) -- (b);\n\\end{tikzpicture}\\ifmmode\\else\\endgraf\\fi}\\ifmmode\\else\\medskip\\fi\n", saida)
        self.assertIn("[DIFaddfigura=depois]", saida)

    def test_opcoes_na_linha_seguinte_ficam_depois_do_estilo(self):
        tex = alterada().replace(
            "%DIFDELCMD < \\begin{tikzpicture}\n",
            "%DIFDELCMD < \\begin{tikzpicture}\n%DIFDELCMD < [x=2cm]\n").replace(
            "\\DIFaddbeginFL \\begin{tikzpicture}\n",
            "\\DIFaddbeginFL \\begin{tikzpicture}\n[x=2cm]\n")
        saida = figuras(tex)
        self.assertIn("\\begin{tikzpicture}[DIFdelfigura=antes, x=2cm]\n", saida)
        self.assertIn("\\begin{tikzpicture}[DIFaddfigura=depois, x=2cm]\n", saida)

    def test_velha_que_nao_compila_fica_comentada(self):
        # Como a que usa um comando que o preâmbulo novo não define mais.
        saida = figuras(alterada(velho="\\velho Beta"),
                        lambda documento: not ativo(documento, "\\velho"))
        self.assertIn("%DIFDELCMD < \\node[right=of a] (b) {\\velho Beta};", saida)
        self.assertNotIn("DIFdelfigura=", saida.split("\\begin{document}")[1])
        self.assertIn("[DIFaddfigura=figura alterada]", saida)
        self.assertIn("(b) {\\DIFaddfig{Gama}};", saida)

    def test_nova_pintada_que_nao_compila_sai_sem_pintura(self):
        saida = figuras(alterada(),
                        lambda documento: not ativo(documento, "\\DIFaddfig{"))
        self.assertIn("[DIFaddfigura=depois]\n\\node (a) {Alfa};\n\n"
                      "\\node[right=of a] (b) {Gama};", saida)
        self.assertIn("(b) {\\DIFdelfig{Beta}};", saida)

    def test_compila_o_tex_inteiro_uma_vez(self):
        documentos = []
        saida = figuras(alterada(), lambda d: documentos.append(d) or True)
        self.assertEqual(len(documentos), 1)
        # O .tex como sai, com a \difancora do latexdiff entre marcos definida.
        self.assertEqual(documentos[0].replace(fd.DIFANCORA, ""), saida)

    def test_figuras_que_so_quebram_no_documento_saem_como_sem_o_filtro(self):
        # Como um \newlength na velha e na nova: cada uma compila sozinha, e
        # o documento com as duas, não.
        chamadas = []

        def compila(documento):
            chamadas.append("Antes da figura" in documento)
            return not (ativo(documento, "[DIFdelfigura")
                        and ativo(documento, "[DIFaddfigura"))

        tex = alterada()
        self.assertEqual(figuras(tex, compila), tex)
        # O .tex com as figuras, o .tex sem elas, cada versão sozinha (a
        # velha pintada e sem pintura e a nova pintada) e o .tex com as
        # que passaram.
        self.assertEqual(chamadas, [True, True, False, False, False, True])
        self.assertIn("não compila com as figuras", figuras.erros)

    def test_tex_que_nao_compila_nem_sem_as_figuras_sai_com_elas(self):
        # O texto não aprovado no meio de uma edição: o erro não é das
        # figuras.
        chamadas = []
        saida = figuras(alterada(), lambda d: bool(chamadas.append(d)))
        self.assertEqual(len(chamadas), 2)
        self.assertIn("[DIFdelfigura=antes]", saida)

    def test_sem_pdflatex_sai_sem_as_figuras(self):
        # compila() devolve None quando não roda: nada se confere.
        tex = alterada()
        self.assertEqual(figuras(tex, lambda d: None), tex)

    def test_codigo_em_linha_com_figura_fica(self):
        exemplo = "|\\begin{tikzpicture}\\node{A};\\end{tikzpicture}|"
        # O espaço que o TeX pula depois do nome e o de antes do código.
        for comando in ("\\verb", "\\lstinline", "\\verb ", "\\lstinline ",
                        "\\mintinline{latex} "):
            tex = PREAMBULO + DOC + (
                "\\DIFaddbegin " + comando + exemplo + "\n\\DIFaddend ") + FIM
            self.assertEqual(figuras(tex), tex, comando)
            # Apagado, o latexdiff o comenta, e ele não se parte.
            tex = PREAMBULO + DOC + (
                "\\DIFdelbegin %DIFDELCMD < " + comando + exemplo
                + "\n%DIFDELCMD < %%%\n\\DIFdelend ") + FIM
            self.assertEqual(figuras(tex), tex, comando)
        # Entre chaves, com as do nó em quatro níveis.
        fundo = ("\\mintinline{latex}{\\begin{tikzpicture}"
                 "\\node{\\a{\\b{\\c{A}}}};\\end{tikzpicture}}")
        tex = PREAMBULO + DOC + "\\DIFaddbegin " + fundo + "\n\\DIFaddend " + FIM
        self.assertEqual(figuras(tex), tex)
        # A letra por delimitador depois do espaço, e o \mintinline que
        # passa da linha, com chaves ou com delimitador.
        figura = "\\begin{tikzpicture}\\node{A};\\end{tikzpicture}"
        for exemplo in ("\\verb x" + figura + "x",
                        "\\lstinline x" + figura + "x",
                        "\\mintinline{latex}x" + figura + "x",
                        "\\mintinline{latex}{\\a{\n" + figura + "\n}}",
                        "\\mintinline{latex}|\\a{\n" + figura + "\n|",
                        "\\verb\n|" + figura + "|",
                        "\\mintinline[]\n{latex}\n|" + figura + "|",
                        "\\mintinline{latex}[" + figura + "[",
                        "\\mintinline[\nbreaklines\n]{latex}|" + figura + "|",
                        "\\lstinline[language={[LaTeX]TeX}]|" + figura + "|",
                        "\\Verb|" + figura + "|",
                        "\\Verb*[commandchars=\\\\\\{\\}]|" + figura + "|",
                        "\\Verb{" + figura + "}",
                        "\\lstinline[basicstyle={{{\\ttfamily]}}}]|" + figura + "|",
                        "\\lstinline[basicstyle={\\def\\a{\\{}}]|" + figura + "|"):
            tex = PREAMBULO + DOC + "\\DIFaddbegin " + exemplo + "\n\\DIFaddend " + FIM
            self.assertEqual(figuras(tex), tex, exemplo)

    def test_codigo_em_linha_ate_onde_o_latex_o_aceita(self):
        achados = [m.span() for m in fd.VERB.finditer(
            "\\verbx|a| \\lstinline{a\nb} \\verb|a\nb| \\lstinlinex|a|"
            " \\lstinline\n\n|a| \\Verb\n\n|a|"
            " \\mintinline{js}\\DIFadd{|g(x)| }\\DIFaddend")]
        # O \verbx e o \lstinlinex são outros comandos; o \lstinline e o
        # \verb não passam da linha, e a linha vazia fecha o parágrafo
        # antes do código. A barra invertida do \DIFadd que o latexdiff põe
        # no código do \mintinline acrescentado não é delimitador.
        self.assertEqual(achados, [])

    def test_linha_em_branco_no_no_e_mudanca(self):
        tex = alterada(novo="Beta").replace("(b) {Beta};\n\\draw (a) -- (b);\n\\end",
                                            "(b) {Be\n\nta};\n\\draw (a) -- (b);\n\\end")
        saida = figuras(tex)
        self.assertIn("[DIFdelfigura=antes]", saida)
        self.assertIn("[DIFaddfigura=depois]", saida)

    def test_documento_comentado_no_preambulo_nao_e_o_comeco(self):
        tex = alterada().replace(PREAMBULO, "% antes do \\begin{document}\n" + PREAMBULO)
        saida = figuras(tex)
        self.assertTrue(saida.startswith("% antes do \\begin{document}\n" + PREAMBULO))
        self.assertLess(saida.index("%DIF FIGURAS TIKZ"),
                        saida.index("\n\\begin{document}"))

    def test_velha_pintada_que_nao_compila_sai_sem_pintura(self):
        saida = figuras(alterada(),
                        lambda documento: not ativo(documento, "\\DIFdelfig{"))
        self.assertIn("[DIFdelfigura=antes]\n\\node (a) {Alfa};\n\n\n"
                      "\\node[right=of a] (b) {Beta};", saida)
        self.assertIn("[DIFaddfigura=depois]", saida)

    def test_comando_definido_no_documento_e_de_texto(self):
        tex = alterada(velho="\\rodada{Beta}", novo="\\rodada{Gama}").replace(
            PREAMBULO, PREAMBULO + "\\newcommand{\\rodada}[1]{#1}\n")
        self.assertIn("(b) {\\rodada{\\DIFaddfig{Gama}}};", figuras(tex))

    def test_opcoes_depois_de_comentario_ficam_depois_do_estilo(self):
        tex = alterada().replace(
            "\\DIFaddbeginFL \\begin{tikzpicture}\n",
            "\\DIFaddbeginFL \\begin{tikzpicture}% escala\n[x=2cm]\n")
        self.assertIn("\\begin{tikzpicture}[DIFaddfigura=depois, x=2cm]\n",
                      figuras(tex))

    def test_marca_do_latexdiff_num_comentario_ou_listagem_fica(self):
        bloco = "\\DIFaddbegin " + fig("Exemplo").replace("\n", " ") + "\\DIFaddend\n"
        tex = PREAMBULO + DOC + "% " + bloco + FIM
        self.assertEqual(figuras(tex), tex)
        tex = PREAMBULO + DOC + "\\begin{verbatim}\n" + bloco + "\\end{verbatim}\n" + FIM
        self.assertEqual(figuras(tex), tex)

    def test_espaco_antes_de_comando_conta(self):
        tex = alterada(velho="A \\textbf{B}", novo="A\\textbf{B}")
        self.assertIn("[DIFdelfigura=antes]", figuras(tex))

    def test_quebra_de_linha_entre_argumentos_nao_conta(self):
        # O \rodada da figura da cadeia quebra a linha antes do último
        # argumento; juntar as linhas não muda o que se imprime.
        # A velha, de duas linhas, vem comentada linha a linha.
        tex = alterada(velho="\\rodada{A}\n%DIFDELCMD <     {B}", novo="\\rodada{A}{B}")
        self.assertEqual(figuras(tex), tex)
        tex = alterada(velho="\\textbf{A}\n%DIFDELCMD < \\emph{B}",
                       novo="\\textbf{A}\\emph{B}")
        self.assertEqual(figuras(tex), tex)

    def test_label_comentado_nao_identifica_a_figura(self):
        tex = PREAMBULO + DOC + (
            "\\DIFdelbegin " + comentada(fig("Alfa % \\label{b}") + fig("Beta"))
            + "%%%\n\\DIFdelend \\DIFaddbegin " + fig("Alfa novo")
            + fig("Beta novo\\label{b}") + "\\DIFaddend ") + FIM
        saida = figuras(tex)
        self.assertIn("\\node (a) {Alfa \\DIFaddfig{novo}};", saida)
        self.assertIn("\\node (a) {Beta \\DIFaddfig{novo}\\label{b}};", saida)

    def test_mesmo_label_repetido_ainda_forma_par(self):
        self.assertEqual(fd.alinhar([fig("Alfa\\label{a}")],
                                    [fig("Alfa\\label{a}"), fig("Beta\\label{a}")]),
                         {0: 0})

    def test_verbatim_comentado_nao_esconde_a_figura(self):
        tex = alterada().replace("\\begin{figure}\n", "% \\begin{verbatim}\n\\begin{figure}\n") \
            .replace("\\end{figure}\n", "\\end{figure}\n% \\end{verbatim}\n")
        self.assertIn("[DIFdelfigura=antes]", figuras(tex))

    def test_espaco_entre_palavras_conta_e_o_do_comentario_nao(self):
        # "A B" se imprime com espaço; "A%" com "B" na linha seguinte, sem.
        tex = alterada(velho="A B", novo="A%\nB")
        self.assertIn("[DIFdelfigura=antes]", figuras(tex))
        tex = alterada(velho="AB", novo="A%\nB")
        self.assertEqual(figuras(tex), tex)

    def test_figura_comentada_ou_no_verb_fica(self):
        tex = PREAMBULO + DOC + (
            "\\DIFaddbegin % " + fig("Alfa").replace("\n", " ") + "\n\\DIFaddend ") + FIM
        self.assertEqual(figuras(tex), tex)
        tex = PREAMBULO + DOC + (
            "\\DIFaddbegin \\verb[\\begin{tikzpicture}\\end{tikzpicture}[\n"
            "\\DIFaddend ") + FIM
        self.assertEqual(figuras(tex), tex)

    def test_ancoras_do_latexdiff_entre_marcos_ficam_antes_da_nova(self):
        tex = alterada().replace("\\DIFaddbeginFL \\begin{tikzpicture}",
                                 "\\DIFaddbeginFL \\difancora{1}\\difancora{2}\\begin{tikzpicture}")
        saida = figuras(tex)
        self.assertIn("[DIFdelfigura=antes]", saida)
        self.assertIn("\\DIFaddbeginFL \\difancora{1}\\difancora{2}"
                      "\\begin{tikzpicture}[DIFaddfigura=depois]\n", saida)

    def test_so_marca_mudou_mostra_as_duas_sem_pintar(self):
        tex = alterada(novo="Beta").replace("\\draw (a) -- (b);\n\\end",
                                            "\\draw[->] (a) -- (b);\n\\end")
        saida = figuras(tex)
        self.assertIn("[DIFdelfigura=antes]", saida)
        self.assertIn("[DIFaddfigura=depois]", saida)
        self.assertNotIn("fig{", saida.split("\\begin{document}")[1])


class SemPar(unittest.TestCase):
    def test_figura_acrescentada_ganha_a_moldura_de_nova(self):
        saida = figuras(ACRESCENTADA)
        self.assertEqual(saida.split("\\begin{document}")[1],
                         ACRESCENTADA.split("\\begin{document}")[1].replace(
                             "\\begin{tikzpicture}\n",
                             "\\begin{tikzpicture}[DIFaddfigura=figura nova]\n"))

    def test_figura_apagada_sai_do_comentario_onde_estava(self):
        saida = figuras(APAGADA)
        self.assertIn("%DIFDELCMD < \\centering\n{\\ifmmode\\else\\endgraf\\centering\\fi\n"
                      "\\begin{tikzpicture}[DIFdelfigura=figura apagada]\n"
                      "\\node (a) {Alfa};\n\\end{tikzpicture}\\ifmmode\\else\\endgraf\\fi}\n"
                      "%DIFDELCMD < %%%\n%DIFDELCMD < \\caption{%\n", saida)

    def test_figura_que_nao_mudou_e_documento_sem_figura_ficam(self):
        tex = PREAMBULO + DOC + "\\begin{tikzpicture}\n\\node {A};\n\\end{tikzpicture}\n" + FIM
        self.assertEqual(figuras(tex), tex)
        self.assertEqual(figuras(PREAMBULO + DOC + FIM), PREAMBULO + DOC + FIM)

    def test_sem_documento_fica(self):
        self.assertEqual(figuras(ACRESCENTADA[:ACRESCENTADA.index("\\begin{document}")]),
                         ACRESCENTADA[:ACRESCENTADA.index("\\begin{document}")])

    def test_preambulo_carrega_o_tikz_para_a_figura_apagada(self):
        # A versão nova pode não carregar mais o TikZ que a velha usava.
        self.assertIn("\\RequirePackage{tikz}\n", figuras(APAGADA))

    def test_figura_dentro_de_listagem_fica(self):
        # O \end{minted} numa linha própria, onde a exportação do Org o
        # põe e onde a leitura do bin/saida_do_latexdiff.py fecha o literal.
        tex = PREAMBULO + DOC + (
            "\\DIFaddbegin \\begin{minted}{latex}\n" + fig("Alfa") + "\n\\end{minted}\n\n"
            "\\DIFaddend ") + FIM
        self.assertEqual(figuras(tex), tex)
        tex = PREAMBULO + DOC + (
            "\\DIFdelbegin " + comentada("\\begin{minted}{latex}\n" + fig("Alfa")
                                         + "\n\\end{minted}") + "\n\\DIFdelend ") + FIM
        self.assertEqual(figuras(tex), tex)


class Varias(unittest.TestCase):
    """Os pares de um bloco com mais de uma figura, e o par fora de float."""

    def bloco(self, velhas, novas, fl="FL"):
        """O bloco como o latexdiff 1.4.0 o deixa para figuras seguidas: as
        velhas na mesma linha de comentário, e o %%% colado na última."""
        return PREAMBULO + DOC + (
            "\\DIFdelbegin%s %s%%%%%%\n\\DIFdelend%s \\DIFaddbegin%s %s\\DIFaddend%s "
            % (fl, comentada("".join(fig(v) for v in velhas)), fl, fl,
               "".join(fig(n) for n in novas), fl)) + FIM

    def test_duas_trocadas_saem_em_dois_pares(self):
        saida = figuras(self.bloco(["Alfa um", "Beta um"], ["Alfa dois", "Beta dois"]))
        self.assertEqual(saida.count("[DIFdelfigura=antes]"), 2)
        self.assertEqual(saida.count("[DIFaddfigura=depois]"), 2)
        for palavra in ("{Alfa \\DIFdelfig{um}}", "{Beta \\DIFdelfig{um}}",
                        "{Alfa \\DIFaddfig{dois}}", "{Beta \\DIFaddfig{dois}}"):
            self.assertIn(palavra, saida)
        self.assertLess(saida.index("{Alfa \\DIFdelfig{um}}"),
                        saida.index("{Beta \\DIFdelfig{um}}"))
        self.assertIn("\\ifmmode\\else\\endgraf\\fi}\\ifmmode\\else\\medskip\\fi\n%DIFDELCMD < %%%\n\\DIFdelendFL", saida)

    def test_uma_sai_e_outra_entra_sem_forcar_par(self):
        # A saiu, B mudou para B', C entrou: o par é só B com B'.
        saida = figuras(self.bloco(["Alfa", "Beta dois"], ["Beta tres", "Gama"]))
        self.assertIn("[DIFdelfigura=figura apagada]\n\\node (a) {Alfa};", saida)
        self.assertIn("[DIFdelfigura=antes]\n\\node (a) {Beta \\DIFdelfig{dois}};", saida)
        self.assertIn("[DIFaddfigura=depois]\n\\node (a) {Beta \\DIFaddfig{tres}};", saida)
        self.assertIn("[DIFaddfigura=figura nova]\n\\node (a) {Gama};", saida)

    def test_labels_diferentes_nao_formam_par(self):
        # a saiu, b mudou, c entrou.
        saida = figuras(self.bloco(["Alfa\\label{a}", "Beta\\label{b}"],
                                   ["Beta dois\\label{b}", "Gama\\label{c}"]))
        self.assertIn("[DIFdelfigura=figura apagada]\n\\node (a) {Alfa\\label{a}};", saida)
        self.assertEqual(saida.count("[DIFdelfigura=antes]"), 1)
        self.assertIn("[DIFaddfigura=figura nova]\n\\node (a) {Gama\\label{c}};", saida)

    def test_mesmo_label_forma_o_par_em_qualquer_ordem(self):
        saida = figuras(self.bloco(["Alfa um\\label{a}", "Beta dois\\label{b}"],
                                   ["Beta tres\\label{b}", "Alfa quatro\\label{a}"]))
        self.assertEqual(saida.count("[DIFdelfigura=antes]"), 2)
        self.assertEqual(saida.count("[DIFaddfigura=depois]"), 2)

    def test_mesmo_label_forma_o_par(self):
        # Os textos trocam de figura; o \label diz qual é qual.
        saida = figuras(self.bloco(["Alfa Alfa\\label{a}", "Beta Beta\\label{b}"],
                                   ["Beta Beta novo\\label{a}", "Alfa Alfa novo\\label{b}"]))
        self.assertEqual(saida.count("[DIFdelfigura=antes]"), 2)
        self.assertEqual(saida.count("[DIFaddfigura=depois]"), 2)

    def test_duas_por_uma_pareia_a_mais_parecida(self):
        saida = figuras(self.bloco(["Alfa um", "Beta dois"], ["Beta tres"]))
        self.assertIn("[DIFdelfigura=figura apagada]\n\\node (a) {Alfa um};", saida)
        self.assertIn("[DIFdelfigura=antes]\n\\node (a) {Beta \\DIFdelfig{dois}};", saida)
        self.assertIn("[DIFaddfigura=depois]\n\\node (a) {Beta \\DIFaddfig{tres}};", saida)

    def test_figuras_diferentes_nao_formam_par(self):
        # Abaixo do PISO na razão das palavras, a velha sai apagada e a
        # nova, nova, sem palavra pintada.
        saida = figuras(self.bloco(["Alfa Beta Gama Delta Epsilon"],
                                   ["Alfa Zeta Eta Teta Iota"]))
        self.assertIn("[DIFdelfigura=figura apagada]\n\\node (a) {Alfa Beta", saida)
        self.assertIn("[DIFaddfigura=figura nova]\n\\node (a) {Alfa Zeta", saida)
        self.assertNotIn("\\DIFaddfig{", saida)

    def test_palavra_partida_por_comentario_e_uma_so(self):
        # "AB" e "A%" seguido de "B" imprimem o mesmo: o par se forma, e a
        # figura fica como o latexdiff a deixou; com outra palavra mudada,
        # o par se forma e só ela se pinta.
        tex = self.bloco(["AB"], ["A%\nB"])
        self.assertEqual(figuras(tex), tex)
        saida = figuras(self.bloco(["AB C"], ["A%\nB D"]))
        self.assertIn("[DIFaddfigura=depois]\n\\node (a) {A%\nB \\DIFaddfig{D}};", saida)

    def test_par_no_piso(self):
        # Uma palavra de quatro em comum: razão 0,25, acima do PISO.
        saida = figuras(self.bloco(["Alfa Beta Gama Delta"], ["Alfa Zeta Eta Teta"]))
        self.assertIn("[DIFaddfigura=depois]", saida)

    def test_mesmo_label_forma_par_abaixo_do_piso(self):
        self.assertEqual(fd.alinhar([fig("Alfa\\label{a}")], [fig("Beta\\label{a}")]),
                         {0: 0})
        # Repetido num dos lados, o \label em comum ainda dispensa o piso.
        self.assertEqual(len(fd.alinhar([fig("Alfa\\label{a}"), fig("Gama\\label{a}")],
                                        [fig("Beta\\label{a}")])), 1)

    def test_par_fora_de_float(self):
        saida = figuras(self.bloco(["Alfa"], ["Alfa Beta"], fl=""))
        self.assertIn("\\DIFdelbegin {\\ifmmode\\else\\endgraf\\centering\\fi\n"
                      "\\begin{tikzpicture}[DIFdelfigura=antes]", saida)
        self.assertIn("\\DIFaddbegin \\begin{tikzpicture}[DIFaddfigura=depois]", saida)

    def test_par_dentro_de_resizebox(self):
        tex = PREAMBULO + DOC + (
            "\\DIFdelbeginFL " + comentada("\\resizebox{\\linewidth}{!}{%\n"
                                           + fig("Alfa") + "}\n%%%")
            + "\n\\DIFdelendFL \\DIFaddbeginFL \\resizebox{\\linewidth}{!}{%\n"
            + fig("Alfa Beta") + "}\n\\DIFaddendFL ") + FIM
        saida = figuras(tex)
        self.assertIn(" %DIFDELCMD < \\resizebox{\\linewidth}{!}{%\n{\\ifmmode\\else\\endgraf\\centering\\fi\n"
                      "\\begin{tikzpicture}[DIFdelfigura=antes]\n\\node (a) {Alfa};\n"
                      "\\end{tikzpicture}\\ifmmode\\else\\endgraf\\fi}\\ifmmode\\else\\medskip\\fi\n%DIFDELCMD < }\n", saida)
        self.assertIn("{%\n\\begin{tikzpicture}[DIFaddfigura=depois]\n"
                      "\\node (a) {Alfa \\DIFaddfig{Beta}};", saida)


class Texto(unittest.TestCase):
    """Só a palavra do texto de um nó se pinta: a cor na lista do \\foreach
    parou o pdflatex no protótipo de 2026-10-29, e a opção, a coordenada,
    a definição e o argumento que não é texto seguem a mesma regra."""

    def test_argumento_que_nao_e_texto_nao(self):
        # O contador do \roman pintado quebra o \csname; a chave do \cites
        # pintada some da bibliografia.
        src = "node {\\roman{contador} \\cites{velho2020}{outro2021} \\textcolor{red}{x}}"
        self.assertEqual(pintadas(src), src)

    def test_corpo_do_foreach_e_texto_de_no(self):
        self.assertEqual(pintadas("\\foreach \\i in {1,2} {\\node at (\\i,0) {Alfa};}"),
                         "\\foreach \\i in {1,2} {\\node at (\\i,0) {\\X{Alfa}};}")

    def test_grupo_de_caminho_e_tipo_de_pic_nao(self):
        src = "\\draw (0,0) -- (1,0) {[red] -| (2,0)};\n\\pic[red] {velho};"
        self.assertEqual(pintadas(src), src)

    def test_texto_do_no_e_argumento_de_comando_do_texto(self):
        self.assertEqual(
            pintadas("\\node[faixa, below=0.5cm of t] (r1) {\\rodada{1.ª rodada}{QP1: constrói}};"),
            "\\node[faixa, below=0.5cm of t] (r1) {\\rodada{\\X{1.ª rodada}}{\\X{QP1: constrói}}};")
        self.assertEqual(pintadas("node[midway, above=4pt] {a ligação,\\\\com a tela}"),
                         "node[midway, above=4pt] {\\X{a ligação,}\\\\\\X{com a tela}}")

    def test_opcoes_coordenadas_e_lista_do_foreach_nao(self):
        src = ("\\foreach \\r/\\c in {3/4, 6/4} \\node[marca, label={above:x}] at (m-\\r-\\c) {};\n"
               "\\draw[seta] (r1.south -| lit) -- (r2.north -| lit);")
        self.assertEqual(pintadas(src), src)

    def test_definicao_e_medida_nao(self):
        src = ("\\newcommand{\\passo}[2]{\\parbox[t][28pt][t]{2.9cm}{\\centering\\strut"
               "\\textbf{#1}\\\\#2}}")
        self.assertEqual(pintadas(src), src)
        self.assertEqual(pintadas("\\tikzset{caixa/.style={text width=2cm}}"),
                         "\\tikzset{caixa/.style={text width=2cm}}")

    def test_citacao_e_palavra_colada_em_comando_nao(self):
        self.assertEqual(pintadas("node {veja \\cite[p. 3]{chave2026} e\\enspace·\\enspace x}"),
                         "node {\\X{veja} \\cite[p. 3]{chave2026} \\X{e}\\enspace·\\enspace \\X{x}}")

    def test_celulas_da_matriz_sem_o_estilo_nem_o_ampersand(self):
        src = "\\matrix[cadeia] (t) {\n  |[rer] (lit)| \\tecnologia{Lit}{x} & Contador & 1 \\\\\n};"
        self.assertEqual(pintadas(src), "\\matrix[cadeia] (t) {\n  |[rer] (lit)| "
                         "\\tecnologia{\\X{Lit}}{\\X{x}} & \\X{Contador} & \\X{1} \\\\\n};")

    def test_argumento_de_comando_sem_letra_nao(self):
        # O ângulo do \rotatebox pintado parava o pdflatex ("Use of
        # \Grot@box@kv doesn't match its definition"): o comando definido no
        # documento com um número, como ele, fica sem cor no número.
        self.assertEqual(pintadas("node {\\girar{45}{Gama}}"),
                         "node {\\girar{45}{\\X{Gama}}}")

    def test_parametro_do_def_nao(self):
        src = "node {\\def\\x#1{#1 a}\\x{b}}"
        self.assertEqual(pintadas(src), "node {\\def\\x#1{#1 a}\\x{\\X{b}}}")

    def test_serie_nao_passa_de_uma_linha(self):
        self.assertEqual(pintadas("node {a b\nc}"), "node {\\X{a b}\n\\X{c}}")


LATEXMKRC = Path(__file__).resolve().parent.parent / "texto/latex/latexmkrc"
# O rc chama o add_hook, que só o latexmk define.
LER_RC = "sub add_hook {} do $ARGV[0] or die $@ || $!"


class Venv(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.raiz = Path(self.tmp.name).resolve()
        self.site = self.raiz / ".venv/lib/python3.13/site-packages"
        self.site.mkdir(parents=True)
        # O TCC_VENV de quem roda os testes não entra nas buscas.
        self.ambiente = {k: v for k, v in os.environ.items()
                         if k not in ("TCC_VENV", "PYTHONPATH")}
        self.tcc_venv = os.environ.pop("TCC_VENV", None)

    def tearDown(self):
        os.environ.pop("TCC_VENV", None)
        if self.tcc_venv is not None:
            os.environ["TCC_VENV"] = self.tcc_venv
        self.tmp.cleanup()

    def copia_fora(self):
        """Uma cópia do texto/ fora do repositório e de qualquer .venv,
        como a do git latexdiff em /tmp."""
        copia = self.raiz / "fora/copia/texto/latex"
        copia.mkdir(parents=True)
        (self.raiz / "fora/.git").mkdir()  # a busca para antes do .venv da raiz
        return copia

    def pythonpath_do_rc(self, cwd, **ambiente):
        """O PYTHONPATH que o texto/latex/latexmkrc deixa, lido em cwd."""
        try:
            saida = subprocess.run(
                ["perl", "-e", LER_RC + '; print $ENV{PYTHONPATH} // ""', str(LATEXMKRC)],
                cwd=cwd, env=dict(self.ambiente, **ambiente),
                capture_output=True, text=True, check=True)
        except FileNotFoundError:
            self.skipTest("sem perl")
        return saida.stdout

    def test_copia_fora_usa_o_tcc_venv(self):
        copia = self.copia_fora()
        self.assertIsNone(fd.site_do_venv(copia))
        os.environ["TCC_VENV"] = str(self.raiz / ".venv")
        self.assertEqual(fd.site_do_venv(copia), str(self.site))

    def test_venv_achado_vence_o_tcc_venv(self):
        outro = self.raiz / "outro/lib/python3.13/site-packages"
        outro.mkdir(parents=True)
        os.environ["TCC_VENV"] = str(self.raiz / "outro")
        self.assertEqual(fd.site_do_venv(self.raiz / "outro"), str(self.site))

    def test_tcc_venv_sem_site_packages_none_com_aviso(self):
        copia = self.copia_fora()
        os.environ["TCC_VENV"] = str(self.raiz / "fora")
        erro = io.StringIO()
        with contextlib.redirect_stderr(erro):
            self.assertIsNone(fd.site_do_venv(copia))
        self.assertIn("TCC_VENV=", erro.getvalue())

    def test_tcc_venv_relativo_sai_absoluto(self):
        # O motor roda noutro diretório: o caminho relativo não serviria lá.
        copia = self.copia_fora()
        original = os.getcwd()
        os.chdir(self.raiz / "fora")
        try:
            os.environ["TCC_VENV"] = "../.venv"
            self.assertEqual(fd.site_do_venv(copia), str(self.site))
        finally:
            os.chdir(original)

    def venv_com_colchete(self):
        site = self.raiz / "a[1]/.venv/lib/python3.13/site-packages"
        site.mkdir(parents=True)
        return site

    def test_tcc_venv_com_colchete(self):
        site = self.venv_com_colchete()
        os.environ["TCC_VENV"] = str(site.parents[2])
        self.assertEqual(fd.site_do_venv(self.copia_fora()), str(site))

    def test_rc_copia_fora_usa_o_tcc_venv(self):
        copia = self.copia_fora()
        self.assertEqual(self.pythonpath_do_rc(copia), "")
        self.assertEqual(
            self.pythonpath_do_rc(copia, TCC_VENV=str(self.raiz / ".venv")),
            str(self.site))

    def test_rc_tcc_venv_relativo_sai_absoluto(self):
        copia = self.copia_fora()  # raiz/fora/copia/texto/latex
        self.assertEqual(
            self.pythonpath_do_rc(copia, TCC_VENV="../../../../.venv"),
            str(self.site))

    def test_rc_tcc_venv_com_colchete(self):
        site = self.venv_com_colchete()
        self.assertEqual(
            self.pythonpath_do_rc(self.copia_fora(), TCC_VENV=str(site.parents[2])),
            str(site))

    def test_rc_tcc_venv_sem_site_packages_avisa(self):
        copia = self.copia_fora()
        try:
            saida = subprocess.run(
                ["perl", "-e", LER_RC, str(LATEXMKRC)],
                cwd=copia, env=dict(self.ambiente, TCC_VENV=str(self.raiz / "fora")),
                capture_output=True, text=True, check=True)
        except FileNotFoundError:
            self.skipTest("sem perl")
        self.assertIn("TCC_VENV=", saida.stderr)

    def test_rc_venv_achado_vence_o_tcc_venv(self):
        outro = self.raiz / "outro/lib/python3.13/site-packages"
        outro.mkdir(parents=True)
        self.assertEqual(
            self.pythonpath_do_rc(self.raiz, TCC_VENV=str(self.raiz / "outro"),
                                  PYTHONPATH="/x"),
            str(self.site) + ":/x")

    def test_acha_o_venv_subindo_das_pastas(self):
        worktree = self.raiz / ".claude/worktrees/ramo/bin"
        worktree.mkdir(parents=True)
        self.assertEqual(fd.site_do_venv(worktree), str(self.site))

    def test_o_venv_mais_proximo_vence(self):
        perto = self.raiz / "ramo/.venv/lib/python3.13/site-packages"
        perto.mkdir(parents=True)
        self.assertEqual(fd.site_do_venv(self.raiz / "ramo"), str(perto))

    def test_sem_venv_none(self):
        with tempfile.TemporaryDirectory() as vazio:
            self.assertIsNone(fd.site_do_venv(vazio))

    def test_para_no_checkout_principal(self):
        # O .venv de fora do repositório (o de self.raiz) não conta.
        repo = self.raiz / "repo"
        (repo / ".git").mkdir(parents=True)
        (repo / "bin").mkdir()
        self.assertIsNone(fd.site_do_venv(repo / "bin"))

    def test_worktree_passa_ao_checkout_principal(self):
        (self.raiz / ".git").mkdir()
        worktree = self.raiz / ".claude/worktrees/ramo"
        (worktree / "bin").mkdir(parents=True)
        (worktree / ".git").write_text("gitdir: ../../.git/worktrees/ramo\n")
        self.assertEqual(fd.site_do_venv(worktree / "bin"), str(self.site))

    def test_worktree_acha_o_texto_venv_do_checkout_principal(self):
        repo = self.raiz / "repo"
        (repo / ".git").mkdir(parents=True)
        site = repo / "texto/.venv/lib/python3.13/site-packages"
        site.mkdir(parents=True)
        worktree = repo / ".claude/worktrees/ramo"
        (worktree / "bin").mkdir(parents=True)
        (worktree / ".git").write_text("gitdir: ../../.git/worktrees/ramo\n")
        self.assertEqual(fd.site_do_venv(worktree / "bin"), str(site))

    def test_pdflatex_recebe_o_venv_no_pythonpath(self):
        chamadas = []

        def run(cmd, **kw):
            chamadas.append(kw["env"])
            return subprocess.CompletedProcess(cmd, 0)

        original_site, original_run = fd.site_do_venv, fd.subprocess.run
        fd.site_do_venv = lambda inicio: str(self.site)
        fd.subprocess.run = run
        try:
            self.assertTrue(fd.compilador([str(self.raiz)])("\\documentclass{article}"))
        finally:
            fd.site_do_venv, fd.subprocess.run = original_site, original_run
        self.assertEqual(chamadas[0]["PYTHONPATH"].split(":")[0], str(self.site))

    def test_compila_no_motor_dado(self):
        comandos = []

        def run(cmd, **kw):
            comandos.append(cmd[0])
            return subprocess.CompletedProcess(cmd, 0)

        original_run = fd.subprocess.run
        fd.subprocess.run = run
        try:
            fd.compilador([str(self.raiz)])("\\documentclass{article}")
            fd.compilador([str(self.raiz)], "lualatex")("\\documentclass{article}")
        finally:
            fd.subprocess.run = original_run
        self.assertEqual(comandos, ["pdflatex", "lualatex"])

    def test_motor_desconhecido_recusa(self):
        saida = subprocess.run(
            [sys.executable, str(SCRIPT), "--motor=xelatex", "tikzpicture", "."],
            input="", capture_output=True, text=True)
        self.assertNotEqual(saida.returncode, 0)
        self.assertIn("--motor=pdflatex|lualatex", saida.stderr)


if __name__ == "__main__":
    unittest.main()
