#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Testes do bin/realce-no-latexdiff.py, sem o latexdiff: os trechos vêm
da saída do latexdiff 1.4.0 (2026-10-10) para um realce acrescentado em
volta de um trecho igual, um realce que ficou, um trecho realçado com uma
palavra nova dentro e um realce que saiu. Os de comentário e de realce
aninhado são construídos.

    python3 -m unittest discover -s bin -p 'test_*.py'
"""
import importlib.util
import os
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path

import git_isolado  # noqa: F401, tira do ambiente o repositório herdado

SCRIPT = Path(os.environ.get("REALCE_NO_LATEXDIFF_SCRIPT",
                             Path(__file__).with_name("realce-no-latexdiff.py")))
spec = importlib.util.spec_from_file_location("realce_no_latexdiff", SCRIPT)
rd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rd)


class Marcar(unittest.TestCase):
    def test_troca_o_realce_pelos_marcadores(self):
        self.assertEqual(
            rd.marcar("é \\realce{uma avaliação}\\notapergunta{?}, pelas"),
            "é \\REALCEinicio{}uma avaliação\\REALCEfim{}\\notapergunta{?}, pelas")

    def test_chaves_dentro_do_trecho_e_escapadas_nao_fecham_o_realce(self):
        self.assertEqual(
            rd.marcar("\\realce{a \\emph{b} \\} c\n d} e"),
            "\\REALCEinicio{}a \\emph{b} \\} c\n d\\REALCEfim{} e")

    def test_definicao_do_preambulo_fica(self):
        preambulo = ("\\newcommand{\\realce}[1]{\\hl{#1}}\n"
                     "\\renewcommand{\\realce}[1]{#1}\n\\realcex{a}\n")
        self.assertEqual(rd.marcar(preambulo), preambulo)

    def test_realce_sem_a_chave_que_fecha_para_com_a_linha(self):
        with self.assertRaises(rd.RealceSemPar) as erro:
            rd.marcar("x\n\\realce{a {b}\nc")
        self.assertEqual((erro.exception.n, erro.exception.linha),
                         (2, "\\realce{a {b}"))

    def test_chave_em_comentario_dentro_do_trecho_nao_conta(self):
        self.assertEqual(
            rd.marcar("\\realce{a % um } {\n b} c"),
            "\\REALCEinicio{}a % um } {\n b\\REALCEfim{} c")

    def test_realce_em_comentario_fica(self):
        texto = "a % \\realce{b\nc \\% \\realce{d}\n"
        self.assertEqual(rd.marcar(texto), texto.replace(
            "\\realce{d}", "\\REALCEinicio{}d\\REALCEfim{}"))

    def test_realce_aninhado_fica_dentro_do_de_fora(self):
        self.assertEqual(
            rd.marcar("\\realce{a \\realce{b} c}"),
            "\\REALCEinicio{}a \\realce{b} c\\REALCEfim{}")

    def antes(self, nome, texto):
        """Roda o main() do "antes" sobre um .tex com texto; devolve o .tex."""
        arq = Path(self.enterContext(tempfile.TemporaryDirectory()), nome)
        arq.write_text(texto, encoding="utf-8")
        with mock.patch.object(sys, "argv", ["realce-no-latexdiff.py", "antes", str(arq)]):
            rd.main()
        return arq

    def test_antes_reescreve_o_arquivo_no_lugar(self):
        arq = self.antes("bom.tex", "a \\realce{b} c\n")
        self.assertEqual(arq.read_text(encoding="utf-8"),
                         "a \\REALCEinicio{}b\\REALCEfim{} c\n")

    def test_antes_para_no_realce_sem_par_com_o_arquivo_e_a_linha(self):
        with self.assertRaises(SystemExit) as erro:
            self.antes("ruim.tex", "a\n\\realce{b\n")
        self.assertRegex(str(erro.exception.code),
                         r"^realce-no-latexdiff\.py: .*ruim\.tex:2: "
                         r"\\realce sem a chave que fecha")

    def test_antes_sem_arquivo_para(self):
        with mock.patch.object(sys, "argv", ["realce-no-latexdiff.py", "antes"]):
            with self.assertRaises(SystemExit) as erro:
                rd.main()
        self.assertNotEqual(erro.exception.code, 0)


class Devolver(unittest.TestCase):
    def test_realce_acrescentado_volta_sem_marca_de_troca(self):
        tex = ("o trabalho é \\DIFaddbegin \\REALCEinicio{}\\DIFaddend "
               "uma avaliação qualitativa"
               "\\DIFaddbegin \\REALCEfim{}\\notapergunta[list]{nota \\textbf{x}?}"
               "\\DIFaddend , pelas DCs, de\n")
        self.assertEqual(rd.devolver(tex), (
            "o trabalho é \\DIFaddbegin \\DIFaddend "
            "\\realce{uma avaliação qualitativa}"
            "\\DIFaddbegin \\notapergunta[list]{nota \\textbf{x}?}"
            "\\DIFaddend , pelas DCs, de\n"))

    def test_realce_que_ficou_volta(self):
        self.assertEqual(
            rd.devolver("Três: igual \\REALCEinicio{}nada 10\\% muda\n"
                        "aqui\\REALCEfim{} fim.\n"),
            "Três: igual \\realce{nada 10\\% muda\naqui} fim.\n")

    def test_trecho_mudado_por_dentro_sai_sem_realce(self):
        self.assertEqual(
            rd.devolver("é \\REALCEinicio{}uma avaliação \\DIFaddbegin "
                        "\\DIFadd{só }\\DIFaddend qualitativa\\REALCEfim{}, pelas.\n"),
            "é uma avaliação \\DIFaddbegin \\DIFadd{só }\\DIFaddend "
            "qualitativa, pelas.\n")

    def test_realce_que_saiu_perde_os_marcadores_comentados(self):
        tex = ("Dois: \\DIFdelbegin %DIFDELCMD < \\REALCEinicio{}%%%\n"
               "\\DIFdelend Como a avaliação cabe ao autor\\DIFdelbegin "
               "%DIFDELCMD < \\REALCEfim{}%%%\n\\DIFdelend , fim.\n")
        self.assertEqual(rd.devolver(tex), (
            "Dois: \\DIFdelbegin %DIFDELCMD < %%%\n"
            "\\DIFdelend Como a avaliação cabe ao autor\\DIFdelbegin "
            "%DIFDELCMD < %%%\n\\DIFdelend , fim.\n"))

    def test_trecho_com_comentario_sai_sem_realce(self):
        self.assertEqual(
            rd.devolver("\\REALCEinicio{}a\\\\% um\n b\\REALCEfim{} c"),
            "a\\\\% um\n b c")

    def test_volta_cada_realce_do_paragrafo_por_si(self):
        self.assertEqual(
            rd.devolver("\\REALCEinicio{}a\\REALCEfim{} b \\REALCEinicio{}c "
                        "\\DIFdelbegin \\DIFdel{d}\\DIFdelend\\REALCEfim{} e"),
            "\\realce{a} b c \\DIFdelbegin \\DIFdel{d}\\DIFdelend{} e")

    def test_marcador_depois_de_comando_deixa_o_espaco(self):
        # "\realce{ele deixa} a" contra "\realce{ele deixam} a", pelo
        # bin/espaco-no-latexdiff.py: sem o {}, o TeX pula o espaço depois
        # do \DIFaddend e imprime "deixama".
        self.assertEqual(
            rd.devolver("par \\REALCEinicio{}ele deixa\\DIFaddbegin "
                        "\\DIFadd{m}\\DIFaddend \\REALCEfim{} a antiga"),
            "par ele deixa\\DIFaddbegin \\DIFadd{m}\\DIFaddend {} a antiga")

    def test_marcador_depois_da_quebra_de_linha_sai_sem_o_grupo(self):
        # "\realce{cão e \\f}i" contra "\realce{gatinho e \\f}i": o "f" é
        # texto, e o "fi" fica junto; a quebra de linha entre o \DIFaddend
        # e o marcador também deixa o {}.
        self.assertEqual(
            rd.devolver("O \\DIFdelbegin \\DIFdel{cão }\\DIFdelend \\DIFaddbegin "
                        "\\DIFadd{gatinho }\\DIFaddend e \\\\f\\REALCEfim{}i aqui"),
            "O \\DIFdelbegin \\DIFdel{cão }\\DIFdelend \\DIFaddbegin "
            "\\DIFadd{gatinho }\\DIFaddend e \\\\fi aqui")
        self.assertEqual(
            rd.devolver("deixa\\DIFaddbegin \\DIFadd{m}\\DIFaddend\n\\REALCEfim{} a"),
            "deixa\\DIFaddbegin \\DIFadd{m}\\DIFaddend\n{} a")

    def test_marcador_depois_de_outro_comando_sai_inteiro(self):
        # "\realce{gato aqui \MakeUppercase}{teste}" mudado por dentro: o {}
        # que ficasse depois do \MakeUppercase tomaria o argumento dele.
        self.assertEqual(
            rd.devolver("\\REALCEinicio{}gato \\DIFdelbegin \\DIFdel{aqui}"
                        "\\DIFdelend \\MakeUppercase\\REALCEfim{}{teste}"),
            "gato \\DIFdelbegin \\DIFdel{aqui}\\DIFdelend \\MakeUppercase{teste}")

    def test_realce_do_preambulo_volta(self):
        self.assertEqual(
            rd.devolver("\\title{\\REALCEinicio{}um título\\REALCEfim{}}\n"
                        "\\begin{document}\nx\n"),
            "\\title{\\realce{um título}}\n\\begin{document}\nx\n")

    def test_titulo_mudado_por_dentro_sai_sem_realce(self):
        # A saída do latexdiff 1.4.0, que marca o \title mudado.
        self.assertEqual(
            rd.devolver("\\title{\\REALCEinicio{}um titulo \\DIFdelbegin "
                        "\\DIFdel{velho }\\DIFdelend \\DIFaddbegin \\DIFadd{novo }"
                        "\\DIFaddend aqui\\REALCEfim{}}\n\\begin{document}\nx\n"),
            "\\title{um titulo \\DIFdelbegin \\DIFdel{velho }\\DIFdelend "
            "\\DIFaddbegin \\DIFadd{novo }\\DIFaddend aqui}\n\\begin{document}\nx\n")

    def test_verbatim_de_uma_definicao_do_preambulo_nao_abre_literal(self):
        tex = ("\\newenvironment{codigo}{\\VerbatimEnvironment"
               "\\begin{Verbatim}}{\\end{Verbatim}}\n\\begin{document}\n"
               "\\REALCEinicio{}a \\DIFaddbegin \\DIFadd{b}\\DIFaddend "
               "c\\REALCEfim{}\n\\begin{Verbatim}\nx\n\\end{Verbatim}\n")
        self.assertEqual(rd.devolver(tex), tex.replace(
            "\\REALCEinicio{}", "").replace("\\REALCEfim{}", ""))

    def test_realce_de_um_literal_volta_como_estava(self):
        self.assertEqual(
            rd.devolver("\\begin{document}\n\\begin{verbatim}\n"
                        "\\REALCEinicio{}a % b\\REALCEfim{}\n\\end{verbatim}\n"
                        "\\verb|\\REALCEinicio{}c\\REALCEfim{}|\n"),
            "\\begin{document}\n\\begin{verbatim}\n\\realce{a % b}\n"
            "\\end{verbatim}\n\\verb|\\realce{c}|\n")

    def test_marcador_que_sobra_num_literal_sai_sem_o_par_de_chaves(self):
        # O código de um literal com o texto "\DIFaddend" antes do marcador
        # de fim de um realce cujo início ficou noutra linha: no literal, o
        # {} seria impresso.
        self.assertEqual(
            rd.devolver("\\begin{document}\n\\begin{verbatim}\n"
                        "literal \\DIFaddend \\REALCEfim{} novo\n"
                        "\\end{verbatim}\n"),
            "\\begin{document}\n\\begin{verbatim}\n"
            "literal \\DIFaddend  novo\n\\end{verbatim}\n")


if __name__ == "__main__":
    unittest.main()
