#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Testes do bin/fonte-no-latexdiff.py, sem o latexdiff: os trechos do
\\TCCemph acrescentado, do \\TCCtextbf apagado num bloco de float e do
\\TCCemph igual vêm da saída do latexdiff 1.4.0 (2026-10-15) com
--append-safecmd='TCC[a-z]+', e os outros do devolver() seguem a forma dela.
Os casos com o latexdiff estão no test_latexdiff_tcc.py, os das aspas nos
dois motores.

    python3 -m unittest discover -s bin -p 'test_*.py'
"""
import importlib.util
import os
import unittest
from pathlib import Path

import git_isolado  # noqa: F401, tira do ambiente o repositório herdado

SCRIPT = Path(os.environ.get("FONTE_NO_LATEXDIFF_SCRIPT",
                             Path(__file__).with_name("fonte-no-latexdiff.py")))
spec = importlib.util.spec_from_file_location("fonte_no_latexdiff", SCRIPT)
fd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fd)


class Marcar(unittest.TestCase):
    def test_troca_os_quatro_comandos_de_termo_simples(self):
        self.assertEqual(
            fd.marcar("o \\emph{Observer\nPattern}, \\textbf{a} "
                      "\\textit{b} \\texttt{c-d}"),
            "o \\TCCemph{Observer\nPattern}, \\TCCtextbf{a} "
            "\\TCCtextit{b} \\TCCtexttt{c-d}")

    def test_argumento_com_comando_ou_chave_fica(self):
        texto = ("\\emph{fluxos\\footnote{Tradução de \\emph{streams}.}} "
                 "\\emph{\\gls{pr}} \\textbf{a {b}}")
        self.assertEqual(fd.marcar(texto), texto.replace(
            "\\emph{streams}", "\\TCCemph{streams}"))

    def test_definicao_e_outros_comandos_ficam(self):
        texto = "\\renewcommand{\\emph}[1]{x} \\emphx{a} \\textsc{b} \\emph {c}"
        self.assertEqual(fd.marcar(texto), texto)


class Devolver(unittest.TestCase):
    def test_termo_igual_volta_como_estava(self):
        self.assertEqual(
            fd.devolver("é o \\TCCemph{Observer\nPattern} \\cite{a}.\n"),
            "é o \\emph{Observer\nPattern} \\cite{a}.\n")

    def test_termo_acrescentado_sai_um_comando_por_palavra(self):
        tex = ("\\DIFaddbegin \\DIFadd{\\TCCemph{Observer Pattern}, que separa"
               "}\\DIFaddend , e o \\TCCemph{callback} fica.\n")
        self.assertEqual(fd.devolver(tex), (
            "\\DIFaddbegin \\DIFadd{\\emph{Observer} \\emph{Pattern}, que separa"
            "}\\DIFaddend , e o \\emph{callback} fica.\n"))

    def test_termo_apagado_em_float_quebra_tambem_na_linha(self):
        tex = ("\\DIFdelbeginFL \\DIFdelFL{a \\TCCtextbf{Programação Funcional\n"
               "Reativa}}\\DIFdelendFL \\TCCtexttt{x y}\n")
        self.assertEqual(fd.devolver(tex), (
            "\\DIFdelbeginFL \\DIFdelFL{a \\textbf{Programação} \\textbf{Funcional}\n"
            "\\textbf{Reativa}}\\DIFdelendFL \\texttt{x y}\n"))

    def test_termo_partido_num_comentario_volta_inteiro(self):
        # A nota apagada inteira, com o negrito partido entre linhas: o
        # latexdiff comenta cada linha, e o % não pode ir a uma linha ativa.
        tex = ("\\DIFdelbegin %DIFDELCMD < \\notamudou{\\TCCtextbf{As\n"
               "%DIFDELCMD < três rodadas} sai.}\n%DIFDELCMD < %%%\n\\DIFdelend \n")
        self.assertEqual(fd.devolver(tex), tex.replace("\\TCCtextbf", "\\textbf"))

    def test_preambulo_com_as_marcas_nao_muda_o_texto(self):
        tex = ("\\providecommand{\\DIFaddbegin}{} %DIF PREAMBLE\n"
               "\\providecommand{\\DIFaddend}{} %DIF PREAMBLE\n"
               "\\begin{document}\n\\TCCemph{a b}\n")
        self.assertEqual(fd.devolver(tex), tex.replace("\\TCCemph", "\\emph"))

    def test_ida_e_volta_fora_dos_blocos_e_identidade(self):
        texto = "\\emph{a b} \\textit{c} \\emph{d\\footnote{e}} \\emph{}\n"
        self.assertEqual(fd.devolver(fd.marcar(texto)), texto)


class Aspas(unittest.TestCase):
    def test_as_aspas_viram_duas_marcas_e_as_de_dentro_outro_nivel(self):
        self.assertEqual(
            fd.marcar("a \\enquote{b \\cite[p.~1]{c} \\enquote{d} \\emph{e}} f"),
            "a \\TCCabreaspas{o}b \\cite[p.~1]{c} \\TCCabreaspas{i}d\\TCCfechaaspas{i} "
            "\\TCCemph{e}\\TCCfechaaspas{o} f")

    def test_o_comentario_o_literal_e_o_sem_fecho_ficam(self):
        texto = ("% \\enquote{a\n\\% x {\\enquote{b % }\n c \\verb|\\enquote{v}| \\verb|\\enquote{|\n"
                 "\\begin{verbatim}\n\\enquote{w}\n\\end{verbatim}\n")
        self.assertEqual(fd.marcar(texto), texto)

    def test_o_sem_fecho_nao_esconde_os_seguintes(self):
        self.assertEqual(fd.marcar("\\verb|\\enquote{| \\enquote {b}"),
                         "\\verb|\\enquote{| \\TCCabreaspas{o}b\\TCCfechaaspas{o}")

    def test_a_chave_de_um_comentario_nao_fecha_as_aspas(self):
        self.assertEqual(fd.marcar("\\enquote{a % }\n b\\}} c"),
                         "\\TCCabreaspas{o}a % }\n b\\}\\TCCfechaaspas{o} c")

    def test_ida_e_volta_fora_dos_blocos_e_identidade(self):
        texto = ("\\begin{document}\n\\enquote{a \\enquote{b}\n\\emph{c}} "
                 "\\footnote{\\enquote{d}} \\enquote*{e}\n")
        self.assertEqual(fd.devolver(fd.marcar(texto)), texto)

    def test_com_uma_palavra_marcada_saem_os_sinais(self):
        tex = ("\\TCCabreaspas{o}a \\DIFdelbegin \\DIFdel{b}\\DIFdelend "
               "\\TCCabreaspas{i}c\\TCCfechaaspas{i}\\TCCfechaaspas{o} "
               "\\TCCabreaspas{o}d\\TCCfechaaspas{o}\n")
        self.assertEqual(fd.devolver(tex), (
            "\\textooquote{}a \\DIFdelbegin \\DIFdel{b}\\DIFdelend "
            "\\textoiquote{}c\\textciquote{}\\textcoquote{} \\enquote{d}\n"))

    def test_dentro_de_um_bloco_saem_os_sinais(self):
        tex = ("\\DIFaddbegin \\DIFadd{\\TCCabreaspas{o}a b\\TCCfechaaspas{o}}"
               "\\DIFaddend \n")
        self.assertEqual(fd.devolver(tex), (
            "\\DIFaddbegin \\DIFadd{\\textooquote{}a b\\textcoquote{}}\\DIFaddend \n"))


if __name__ == "__main__":
    unittest.main()
