#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Testes do bin/nota-no-latexdiff.py, sem o latexdiff: os do devolver()
seguem a saída do latexdiff 1.4.0 com as opções do bin/latexdiff-tcc.sh, e os
do marcar() são sobre o .tex de entrada.

    python3 -m unittest discover -s bin -p 'test_*.py'
"""
import importlib.util
import os
import unittest
from pathlib import Path

import git_isolado  # noqa: F401, tira do ambiente o repositório herdado

SCRIPT = Path(os.environ.get("NOTA_NO_LATEXDIFF_SCRIPT",
                             Path(__file__).with_name("nota-no-latexdiff.py")))
spec = importlib.util.spec_from_file_location("nota_no_latexdiff", SCRIPT)
nd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(nd)


class Marcar(unittest.TestCase):
    def test_a_opcao_vai_para_o_comeco_do_argumento(self):
        self.assertEqual(
            nd.marcar("a\\notamudou[acima=1cm]{X} b\\notapergunta[inline]{Y}"),
            "a\\notamudou{\\TCCnotaopc{acima=1cm}X}\\NOTAfim{} b"
            "\\notapergunta{\\TCCnotaopc{inline}Y}\\NOTAfim{}")

    def test_a_opcao_com_chaves_e_colchetes_dentro(self):
        self.assertEqual(
            nd.marcar("\\notamudou[list,caption={\\textbf{1. [A] {\\emph{b}}}}]{X}"),
            "\\notamudou{\\TCCnotaopc{list,caption={\\textbf{1. [A] {\\emph{b}}}}}X}\\NOTAfim{}")

    def test_o_que_o_tex_pula_antes_da_chave_e_na_opcao_sai(self):
        for nota in ("\\notamudou [acima=1cm] {X}", "\\notamudou\n[acima=1cm]% }\n  {X}",
                     "\\notamudou[% } velho ]\n  acima=1cm]{X}"):
            self.assertEqual(nd.marcar(nota), "\\notamudou{\\TCCnotaopc{acima=1cm}X}\\NOTAfim{}")
        self.assertEqual(nd.marcar("\\notamudou {X}"), "\\notamudou{X}\\NOTAfim{}")

    def test_o_literal_e_o_comentario_ficam(self):
        texto = "\\verb|\\notamudou[a]{X}|\n% \\notamudou[a]{X}\n"
        self.assertEqual(nd.marcar(texto), texto)

    def test_a_definicao_a_sem_fecho_e_as_outras_ficam(self):
        texto = ("\\newcommand{\\notamudou}[2][]{\\todo[color=notamudou,#1]{#2}}\n"
                 "\\notaproxima[inline]{Y} \\notamudou[sem fim {Z}")
        self.assertEqual(nd.marcar(texto), texto)


class Devolver(unittest.TestCase):
    def test_ida_e_volta_e_identidade(self):
        texto = ("\\begin{document}\na\\notamudou[acima=1cm]{X}\n"
                 "\\notapergunta{Y}\\notamudou[list,caption={\\textbf{1}}]{Z}\n")
        self.assertEqual(nd.devolver(nd.marcar(texto)), texto)

    def test_a_opcao_mudada_sai_sem_marca(self):
        self.assertEqual(
            nd.devolver("\\notamudou{\\DIFdelbegin \\DIFdel{\\TCCnotaopc{acima=1cm}}"
                        "\\DIFdelend \\DIFaddbegin \\DIFadd{\\TCCnotaopc{acima=2cm}}"
                        "\\DIFaddend Uma nota.}\n"),
            "\\notamudou[acima=2cm]{Uma nota.}\n")

    def test_a_opcao_mudada_junto_da_palavra(self):
        self.assertEqual(
            nd.devolver("\\notamudou{\\DIFdelbegin \\DIFdel{\\TCCnotaopc{inline}"
                        "Primeira }\\DIFdelend \\DIFaddbegin \\DIFadd{Segunda }"
                        "\\DIFaddend nota.}\\notapergunta{\\DIFaddbegin \\DIFadd{"
                        "\\TCCnotaopc{acima=2cm}Outra }\\DIFaddend nota.}\n"),
            "\\notamudou{\\DIFdelbegin \\DIFdel{Primeira }\\DIFdelend \\DIFaddbegin "
            "\\DIFadd{Segunda }\\DIFaddend nota.}\\notapergunta[acima=2cm]{"
            "\\DIFaddbegin \\DIFadd{Outra }\\DIFaddend nota.}\n")

    def test_a_marca_que_so_tinha_a_opcao_numa_nota_nova(self):
        self.assertEqual(
            nd.devolver("\\DIFaddbegin \\notamudou{\\DIFadd{\\TCCnotaopc{inline}}"
                        "\\setanota{r}\\DIFadd{X}}\\DIFaddend \n"),
            "\\DIFaddbegin \\notamudou[inline]{\\setanota{r}\\DIFadd{X}}\\DIFaddend \n")

    def test_a_nota_comentada_tem_a_opcao_de_volta_no_comentario(self):
        self.assertEqual(
            nd.devolver("\\DIFdelbegin %DIFDELCMD < \\notamudou{\\TCCnotaopc{list,caption={A\n"
                        "%DIFDELCMD < b}}X}%%%\n\\DIFdelend \\notapergunta{Y}\n"),
            "\\DIFdelbegin %DIFDELCMD < \\notamudou[list,caption={A\n"
            "%DIFDELCMD < b}]{X}%%%\n\\DIFdelend \\notapergunta{Y}\n")

    def test_a_sigla_da_opcao_num_bloco_volta(self):
        self.assertEqual(
            nd.devolver("\\notamudou{\\DIFaddbegin \\DIFadd{\\TCCnotaopc{"
                        "caption={\\ADDgls{pr}}}X }\\DIFaddend y.}\n"),
            "\\notamudou[caption={\\gls{pr}}]{\\DIFaddbegin \\DIFadd{X }\\DIFaddend y.}\n")

    def test_a_marca_vazia_que_nao_era_da_opcao_fica(self):
        tex = ("\\begin{document}\n\\verb|\\DIFadd{}| \\DIFaddbegin \\DIFadd{}\\DIFaddend "
               "\\notamudou%s{%sX}\n")
        self.assertEqual(nd.devolver(tex % ("", "\\TCCnotaopc{inline}")), tex % ("[inline]", ""))

    def test_o_bloco_que_cruza_a_abertura_se_parte_nela(self):
        # Da saída do latexdiff para um par de textos aleatórios (2026-11-24).
        self.assertEqual(
            nd.devolver("\\DIFdelbegin \\DIFdel{tela}\\DIFdelend \\DIFaddbegin \\notamudou{"
                        "\\TCCnotaopc{inline}\\DIFaddend página \\DIFaddbegin \\DIFadd{fonte }"
                        "\\DIFaddend evento}\\NOTAfim{}\n"),
            "\\DIFdelbegin \\DIFdel{tela}\\DIFdelend \\notamudou[inline]{página "
            "\\DIFaddbegin \\DIFadd{fonte }\\DIFaddend evento}\n")

    def test_o_bloco_que_cruza_a_chave_que_fecha_se_parte_nela(self):
        bloco = "\\DIFaddbegin \\DIFadd{b}"
        self.assertEqual(
            nd.devolver("\\notamudou{a " + bloco + "}\nc \\DIFaddend d\n"),
            "\\notamudou{a " + bloco + "\\DIFaddend }\n\\DIFaddbegin c \\DIFaddend d\n")
        self.assertEqual(
            nd.devolver("\\notamudou{a " + bloco + "}\\DIFaddend\n\nd\n"),
            "\\notamudou{a " + bloco + "\\DIFaddend }\n\nd\n")

    def test_os_blocos_de_duas_notas_coladas_se_partem_na_ordem(self):
        # O fim da primeira e a abertura da segunda no mesmo lugar.
        self.assertEqual(
            nd.devolver("\\notamudou{a \\DIFaddbegin \\DIFadd{b}}\n"
                        "\\notamudou{\\DIFadd{c} \\DIFaddend d}\n"),
            "\\notamudou{a \\DIFaddbegin \\DIFadd{b}\\DIFaddend }\n"
            "\\notamudou{\\DIFaddbegin \\DIFadd{c} \\DIFaddend d}\n")

    def test_a_nota_dentro_de_um_bloco_e_a_comentada_ficam(self):
        for tex in ("\\DIFaddbegin \\notamudou{\\DIFadd{a}}\\DIFaddend \n",
                    "\\DIFdelbegin %DIFDELCMD < \\notamudou{a}%%%\n\\DIFdelend \n"):
            self.assertEqual(nd.devolver(tex), tex)

    def test_sem_nota_a_saida_fica(self):
        tex = "\\DIFaddbegin \\DIFadd{}\\DIFaddend \\begin{document}\nx\n"
        self.assertEqual(nd.devolver(tex), tex)


if __name__ == "__main__":
    unittest.main()
