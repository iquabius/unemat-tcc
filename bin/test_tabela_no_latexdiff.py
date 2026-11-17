#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Testes do bin/tabela-no-latexdiff.py, sem o latexdiff nem o LaTeX: a
tabela inteira apagada e a nova vêm da forma que o latexdiff 1.4.0 lhes
deu em 2026-11-16, pelo bin/latexdiff-tcc.sh, num article com uma tabela
que saiu e outra que entrou.

    python3 -m unittest discover -s bin -p 'test_*.py'
"""
import contextlib
import importlib.util
import io
import tempfile
import unittest
from pathlib import Path

import git_isolado  # noqa: F401, tira do ambiente o repositório herdado

SCRIPT = Path(__file__).with_name("tabela-no-latexdiff.py")
spec = importlib.util.spec_from_file_location("tabela_no_latexdiff", SCRIPT)
td = importlib.util.module_from_spec(spec)
spec.loader.exec_module(td)

APAGADA = r"""\DIFdelbegin %DIFDELCMD < \begin{table}[htbp]
%DIFDELCMD < %%%
%DIFDELCMD < \caption{%
{%DIFAUXCMD
%DIFDELCMD < \label{tab:velha}%%%
\DIFdelFL{A tabela velha.}}
%DIFAUXCMD
%DIFDELCMD < \centering
%DIFDELCMD < \begin{tabular}{ll}
%DIFDELCMD < \hline
%DIFDELCMD < %%%
\DIFdelFL{Modelo }%DIFDELCMD < & %%%
\DIFdelFL{Exemplo }%DIFDELCMD < \\
%DIFDELCMD < \hline
%DIFDELCMD < \end{tabular}
%DIFDELCMD < %%%
\fonte{\DIFdelFL{Elaborada pelo autor.}}
%DIFAUXCMD
%DIFDELCMD < \end{table}
%DIFDELCMD <
\ifhmode\DIFdel{\P}\ \fi
%
%DIFDELCMD < %%%
\DIFdelend Choveu forte durante toda a madrugada.
"""

NOVA = r"""\DIFaddbegin \begin{table}[htbp]
\caption{\label{tab:nova}\DIFaddFL{A tabela nova.}}
\centering
\begin{tabular}{ll}
\hline
\DIFaddFL{Modelo }& \DIFaddFL{Exemplo }\\
\hline
\end{tabular}
\fonte{\DIFaddFL{Elaborada pelo autor.}}
\end{table}
\ifhmode\DIFadd{\P}\fi
\DIFaddend Os gatos dormem.
"""

# A tabela que continua, com uma célula trocada.
ALTERADA = r"""\begin{table}[htbp]
\caption{\label{tab:x}A tabela.}
\centering
\begin{tabular}{ll}
\hline
\DIFdelbeginFL \DIFdelFL{for }\DIFdelendFL \DIFaddbeginFL \DIFaddFL{map }\DIFaddendFL & x \\
\hline
\end{tabular}
\end{table}
"""

DOC = "\\documentclass{article}\n\\begin{document}\n%s\\end{document}\n"


# A forma que o latexdiff 1.4.0 deu em 2026-11-17 às duas tabelas apagadas
# de VELHO, num article sem elas: a do \resizebox e a com o \textbf e o
# \emph nas células, que abrem o %DIFAUXCMD dentro do tabular.
LARGA = r"""\DIFdelbegin %DIFDELCMD < \begin{table}[htbp]
%DIFDELCMD < %%%
%DIFDELCMD < \caption{%
{%DIFAUXCMD
%DIFDELCMD < \label{tab:larga}%%%
\DIFdelFL{A tabela larga.}}
%DIFAUXCMD
%DIFDELCMD < \centering
%DIFDELCMD < \small
%DIFDELCMD < \resizebox{\linewidth}{!}{%
%DIFDELCMD < \begin{tabular}{ll}
%DIFDELCMD < \hline
%DIFDELCMD < Modelo & Exemplo \\
%DIFDELCMD < \hline
%DIFDELCMD < \end{tabular}}
%DIFDELCMD < \end{table}
%DIFDELCMD < %%%
\DIFdelend Texto três.
"""

NEGRITO = r"""\DIFdelbegin %DIFDELCMD < \begin{table}[htbp]
%DIFDELCMD < %%%
%DIFDELCMD < \caption{%
{%DIFAUXCMD
%DIFDELCMD < \label{tab:negrito}%%%
\DIFdelFL{A tabela em negrito.}}
%DIFAUXCMD
%DIFDELCMD < \centering
%DIFDELCMD < \begin{tabular}{ll}
%DIFDELCMD < \hline
%DIFDELCMD < %%%
\textbf{\DIFdelFL{Modelo}} %DIFAUXCMD
%DIFDELCMD < & %%%
\emph{\DIFdelFL{Exemplo}} %DIFAUXCMD
%DIFDELCMD < \\
%DIFDELCMD < \hline
%DIFDELCMD < \end{tabular}
%DIFDELCMD < \end{table}
%DIFDELCMD < %%%
\DIFdelend Texto quatro.
"""

# O .tex velho das duas, num capítulo que o tcc.tex puxa pelo \input.
VELHO = r"""\begin{table}[htbp]
\caption{\label{tab:larga}A tabela larga.}
\centering
\small
\resizebox{\linewidth}{!}{%
\begin{tabular}{ll}
\hline
Modelo & Exemplo \\
\hline
\end{tabular}}
\end{table}

\begin{table}[htbp]
\caption{\label{tab:negrito}A tabela em negrito.}
\centering
\begin{tabular}{ll}
\hline
\textbf{Modelo} & \emph{Exemplo} \\
\hline
\end{tabular}
\end{table}
"""


def filtrar(corpo, compila=lambda documento: True, velho=None):
    erros = io.StringIO()
    with contextlib.redirect_stderr(erros):
        saida = td.tabelas(DOC % corpo, compila, velho)
    return saida, erros.getvalue()


class DaFonte(unittest.TestCase):
    """A apagada lida no .tex velho, pelo \\label do float."""

    def velho(self, capitulo=VELHO):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        Path(pasta.name, "tcc.tex").write_text(
            "\\documentclass{article}\n\\begin{document}\n\\input{cap}\n"
            "\\end{document}\n")
        Path(pasta.name, "cap.tex").write_text(capitulo)
        return pasta.name

    def test_auxcmd_dentro_do_tabular_sai_da_fonte(self):
        saida, erros = filtrar(NEGRITO, velho=self.velho())
        self.assertIn(
            "%DIFDELCMD < \\centering\n{\\DIFmolduraflutuafalse"
            "\\DIFmolduradatabela{DIFmolduraapagada}{tabela apagada}{%\n"
            "\\begin{tabular}{ll}\n\\hline\n"
            "\\textbf{Modelo} & \\emph{Exemplo} \\\\\n\\hline\n"
            "\\end{tabular}}}%\n%DIFDELCMD < \\end{table}", saida)
        self.assertEqual(erros, "")

    def test_auxcmd_sem_o_velho_fica_no_comentario(self):
        saida, erros = filtrar(NEGRITO)
        self.assertEqual(saida, DOC % NEGRITO)
        self.assertIn("%DIFAUXCMD", erros)

    def test_envoltorio_fica_no_comentario_mesmo_com_o_velho(self):
        self.assertEqual(filtrar(LARGA, velho=self.velho())[0], filtrar(LARGA)[0])

    def test_outra_primeira_linha_fica_com_o_comentario(self):
        velho = self.velho(VELHO.replace("{tabular}{ll}", "{tabular}{lll}"))
        saida, erros = filtrar(NEGRITO, velho=velho)
        self.assertEqual(saida, DOC % NEGRITO)

    def test_rotulo_repetido_fica_com_o_comentario(self):
        saida, _ = filtrar(NEGRITO, velho=self.velho(VELHO + VELHO))
        self.assertEqual(saida, DOC % NEGRITO)

    def test_rotulo_em_comentario_nao_conta(self):
        velho = self.velho(VELHO.replace("\\caption{\\label{tab:negrito}",
                                         "%\\label{tab:negrito}\n\\caption{"))
        saida, _ = filtrar(NEGRITO, velho=velho)
        self.assertEqual(saida, DOC % NEGRITO)


class Compilacao(unittest.TestCase):
    """A conferência da compilação, com um compila() que diz que compila
    o documento sem a palavra dada, que nunca compila ou que não acha o
    motor."""

    def test_sem_o_motor_sai_como_veio(self):
        self.assertEqual(filtrar(NOVA, lambda documento: None)[0], DOC % NOVA)

    def test_tabela_que_nao_compila_fica_como_veio(self):
        corpo = NOVA + APAGADA
        saida, erros = filtrar(
            corpo, lambda documento: "tabela apagada" not in documento)
        self.assertIn("{tabela nova}", saida)
        self.assertNotIn("{tabela apagada}", saida)
        self.assertIn("%DIFDELCMD < \\begin{tabular}{ll}", saida)
        self.assertIn("não compila", erros)

    def test_nenhuma_compila_sai_como_veio(self):
        saida, erros = filtrar(
            NOVA, lambda documento: "DIFmolduradatabela{" not in documento)
        self.assertEqual(saida, DOC % NOVA)
        self.assertIn("sai sem elas", erros)

    def test_erro_de_outro_lugar_sai_com_elas(self):
        saida, _ = filtrar(APAGADA, lambda documento: False)
        self.assertIn("{tabela apagada}", saida)


class TabelaNova(unittest.TestCase):
    def test_tabular_na_moldura_verde(self):
        saida, _ = filtrar(NOVA)
        self.assertIn("\\DIFmolduradatabela{DIFmolduranova}{tabela nova}{%\n"
                      "\\begin{tabular}{ll}\n", saida)
        self.assertIn("\\end{tabular}}%\n\n\\fonte", saida)

    def test_preambulo_com_a_moldura_comum(self):
        saida, _ = filtrar(NOVA)
        preambulo = saida.split("\\begin{document}")[0]
        self.assertIn("%DIF MOLDURA", preambulo)
        self.assertIn("\\newcommand{\\DIFmolduradatabela}", preambulo)


class TabelaApagada(unittest.TestCase):
    def test_sai_do_comentario_na_moldura_vermelha(self):
        saida, _ = filtrar(APAGADA)
        self.assertIn(
            "%DIFDELCMD < \\centering\n"
            "{\\DIFmolduraflutuafalse"
            "\\DIFmolduradatabela{DIFmolduraapagada}{tabela apagada}{%\n"
            "\\begin{tabular}{ll}\n\\hline\n%%%\n"
            "\\DIFdelFL{Modelo }& %%%\n\\DIFdelFL{Exemplo }\\\\\n"
            "\\hline\n\\end{tabular}}}%\n%DIFDELCMD < %%%\n", saida)

    def test_legenda_e_float_continuam_no_comentario(self):
        saida, _ = filtrar(APAGADA)
        self.assertIn("%DIFDELCMD < \\begin{table}[htbp]", saida)
        self.assertIn("%DIFDELCMD < \\end{table}", saida)

    def test_auxcmd_dentro_do_tabular_fica_no_comentario(self):
        corpo = APAGADA.replace(
            "%DIFDELCMD < \\hline\n%DIFDELCMD < \\end{tabular}",
            "%DIFDELCMD < \\hline\n{%DIFAUXCMD\n%DIFDELCMD < \\end{tabular}")
        saida, erros = filtrar(corpo)
        self.assertEqual(saida, DOC % corpo)
        self.assertIn("%DIFAUXCMD", erros)


class FicaComoVeio(unittest.TestCase):
    def test_tabela_com_celula_trocada(self):
        self.assertEqual(filtrar(ALTERADA)[0], DOC % ALTERADA)

    def test_tabular_em_ambiente_literal(self):
        corpo = "\\begin{verbatim}\n" + NOVA + "\\end{verbatim}\n"
        self.assertEqual(filtrar(corpo)[0], DOC % corpo)

    def test_tabular_comentado_fora_de_bloco_apagado(self):
        corpo = "% \\begin{tabular}{ll}\n% a & b\n% \\end{tabular}\n"
        self.assertEqual(filtrar(corpo)[0], DOC % corpo)

    def test_sem_begin_document(self):
        self.assertEqual(td.tabelas(NOVA, lambda documento: True), NOVA)


if __name__ == "__main__":
    unittest.main()
