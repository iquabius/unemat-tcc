#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Testes do bin/rodape-no-latexdiff.py, sem o latexdiff: os do soltas() e
do devolver() seguem a saída do latexdiff 1.4.0 com as marcas declaradas
seguras, como no bin/latexdiff-tcc.sh, e os do marcar() e do fechar() são
sobre o .tex de entrada. Os casos com o latexdiff e a compilação estão no
test_latexdiff_tcc.py.

    python3 -m unittest discover -s bin -p 'test_*.py'
"""
import importlib.util
import os
import unittest
from pathlib import Path

import git_isolado  # noqa: F401, tira do ambiente o repositório herdado

SCRIPT = Path(os.environ.get("RODAPE_NO_LATEXDIFF_SCRIPT",
                             Path(__file__).with_name("rodape-no-latexdiff.py")))
spec = importlib.util.spec_from_file_location("rodape_no_latexdiff", SCRIPT)
rd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rd)

INI, FIM = "\\TCCrodapeini{a}", "\\TCCrodapefim{a}"


def marcar_lados(velho, novo):
    """Os dois textos com as notas marcadas, como o passo "antes" os deixa."""
    nomes = rd.nomes_das_copias(*([a for *_, a in rd.achar(t)] for t in (velho, novo)))
    return rd.marcar(velho, nomes[0]), rd.marcar(novo, nomes[1])


class Marcar(unittest.TestCase):
    def test_a_nota_igual_nos_dois_lados_se_abre(self):
        velho = "a b\\footnote{X \\texttt{y}.}: c\n"
        novo = "b\\footnote{X\n  \\texttt{y}.\n} a c\n"
        self.assertEqual(marcar_lados(velho, novo),
                         ("a b" + INI + "X \\texttt{y}." + FIM + ": c\n",
                          "b" + INI + "X\n  \\texttt{y}.\n" + FIM + " a c\n"))

    def test_a_nota_que_mudou_ou_so_de_um_lado_fica(self):
        velho = "a\\footnote{X.} b\\footnote{Y.}\n"
        novo = "a\\footnote{X mudou.}\n"
        self.assertEqual(marcar_lados(velho, novo), (velho, novo))

    def test_a_nota_do_preambulo_fica(self):
        texto = ("\\documentclass{article}\n\\newcommand{\\aviso}{\\footnote{x}}\n"
                 "\\begin{document}\n"
                 "a\\footnote{x}\n")
        velho, _ = marcar_lados(texto, texto)
        self.assertEqual(velho, texto.replace("a\\footnote{x}", "a" + INI + "x" + FIM))

    def test_o_begin_document_de_uma_listagem_nao_abre_o_corpo(self):
        texto = ("a\\footnote{x}\n\\begin{minted}{latex}\n\\begin{document}\n"
                 "b\\footnote{x}\n\\end{minted}\n")
        velho, _ = marcar_lados(texto, texto)
        self.assertEqual(velho, texto.replace("a\\footnote{x}", "a" + INI + "x" + FIM))

    def test_o_literal_aberto_no_preambulo_nao_esconde_o_corpo(self):
        texto = ("\\documentclass{article}\n\\newcommand{\\abre}{\\begin{verbatim}}\n"
                 "\\begin{document}\na\\footnote{x}\n\\begin{verbatim}\ny\n\\end{verbatim}\n")
        velho, _ = marcar_lados(texto, texto)
        self.assertEqual(velho, texto.replace("a\\footnote{x}", "a" + INI + "x" + FIM))

    def test_o_begin_document_de_um_comentario_no_preambulo_nao_abre_o_corpo(self):
        texto = ("  \\documentclass{article}\n\\begin{comment}\n\\begin{document}\n"
                 "z\\footnote{N}\n\\end{comment}\n\\footnote{P}\n\\begin{document}\n"
                 "a\\footnote{x}\n")
        velho, _ = marcar_lados(texto, texto)
        self.assertEqual(velho, texto.replace("a\\footnote{x}", "a" + INI + "x" + FIM))

    def test_a_chave_de_um_comentario_difdelcmd_nao_fecha_a_nota(self):
        velho = "a\\footnote{X\n%DIFDELCMD < }\nY}\n"
        novo = "a\\footnote{X\n%DIFDELCMD < }\nZ}\n"
        self.assertEqual(marcar_lados(velho, novo), (velho, novo))

    def test_a_linha_em_branco_dentro_da_nota_conta(self):
        velho, novo = "a\\footnote{X\n\nY}\n", "a\\footnote{X Y}\n"
        self.assertEqual(marcar_lados(velho, novo), (velho, novo))

    def test_as_copias_formam_par_na_ordem_e_a_que_sobra_fica(self):
        velho, novo = marcar_lados("\\footnote{X}\\footnote{X}\\footnote{Y}",
                                   "\\footnote{Y}\\footnote{X}")
        self.assertEqual(velho, "\\TCCrodapeini{a}X\\TCCrodapefim{a}\\footnote{X}"
                                "\\TCCrodapeini{b}Y\\TCCrodapefim{b}")
        self.assertEqual(novo, "\\TCCrodapeini{b}Y\\TCCrodapefim{b}"
                               "\\TCCrodapeini{a}X\\TCCrodapefim{a}")

    def test_o_comentario_o_literal_a_opcao_e_o_protect_ficam(self):
        texto = ("% \\footnote{X}\n\\verb|\\footnote{X}| \\footnote[3]{X} \\footnotesize\n"
                 "\\caption{L\\protect\\footnote{X}} \\footnote {X}\n"
                 "\\caption{M\\protect% comentário\n  \\footnote{X}}\n")
        self.assertEqual(marcar_lados(texto, texto), (texto, texto))

    def test_o_espaco_inseparavel_e_outro_caractere(self):
        velho, novo = "\\footnote{a b}", "\\footnote{a\xa0b}"
        self.assertEqual(marcar_lados(velho, novo), (velho, novo))

    def test_o_comentario_mudado_muda_a_nota(self):
        velho, novo = "\\footnote{a% c\nb}", "\\footnote{a% d\nb}"
        self.assertEqual(marcar_lados(velho, novo), (velho, novo))

    def test_a_quebra_que_encerra_o_comentario_conta(self):
        velho, novo = "\\footnote{A%\nB\n}", "\\footnote{A% B\n}"
        self.assertEqual(marcar_lados(velho, novo), (velho, novo))
        velho, novo = "\\footnote{A%c\n\nB}", "\\footnote{A%c\n B}"
        self.assertEqual(marcar_lados(velho, novo), (velho, novo))
        velho, novo = "\\footnote{A\\\\%\nB\n}", "\\footnote{A\\\\% B\n}"
        self.assertEqual(marcar_lados(velho, novo), (velho, novo))

    def test_o_protect_num_comentario_nao_conta(self):
        texto = "Texto% \\protect\n\\footnote{N}"
        aberto = "Texto% \\protect\n" + INI + "N" + FIM
        self.assertEqual(marcar_lados(texto, texto), (aberto, aberto))

    def test_o_protect_do_paragrafo_de_antes_nao_conta(self):
        texto = "a\\protect\n\n\\footnote{N}"
        aberto = "a\\protect\n\n" + INI + "N" + FIM
        self.assertEqual(marcar_lados(texto, texto), (aberto, aberto))

    def test_a_linha_em_branco_com_crlf_conta(self):
        velho, novo = "\\footnote{a\r\n\r\nb}", "\\footnote{a b}"
        self.assertEqual(marcar_lados(velho, novo), (velho, novo))

    def test_a_nota_dentro_de_outra_aberta_fica(self):
        texto = "x\\footnote{A\\footnote{B} C}."
        aberto = "x" + INI + "A\\footnote{B} C" + FIM + "."
        self.assertEqual(marcar_lados(texto, texto), (aberto, aberto))


class Soltas(unittest.TestCase):
    def test_as_duas_pontas_fora_dos_blocos_casaram(self):
        tex = ("O \\DIFdelbegin \\DIFdel{x é o }\\DIFdelend mesmo" + INI
               + "N b." + FIM + " c\n")
        self.assertEqual(rd.soltas(tex), [])
        self.assertEqual(rd.devolver(tex),
                         "O \\DIFdelbegin \\DIFdel{x é o }\\DIFdelend mesmo\\footnote{N "
                         "b.} c\n")

    def test_a_marca_do_latexdiff_entre_as_pontas_e_solta(self):
        tex = ("mesmo" + INI + "N \\DIFaddbegin \\DIFadd{b}\\DIFaddend ." + FIM
               + " \\TCCrodapeini{b}M\n%DIFDELCMD < x\n\\TCCrodapefim{b}\n")
        self.assertEqual(rd.soltas(tex), ["a", "b"])

    def test_a_ponta_num_bloco_ou_num_comentario_e_solta(self):
        b, fim_b = "\\TCCrodapeini{b}", "\\TCCrodapefim{b}"
        tex = ("\\DIFdelbegin \\DIFdel{Um" + INI + "N." + FIM + "}\\DIFdelend x"
               + b + "M \\DIFaddbegin \\DIFadd{y" + fim_b + "}\\DIFaddend\n"
               "\\DIFdelbegin %DIFDELCMD < \\TCCrodapeini{c}P\\TCCrodapefim{c}%%%\n"
               "\\DIFdelend z\\TCCrodapeini{d}Q\\TCCrodapefim{d}\n")
        self.assertEqual(rd.soltas(tex), ["a", "b", "c"])

    def test_a_ponta_no_bloco_de_fora_de_um_aninhado_e_solta(self):
        tex = ("\\DIFdelbegin \\DIFdel{a}\\DIFdelbeginFL x\\DIFdelendFL \\DIFdel{"
               + INI + "N" + FIM + "}\\DIFdelend b\n")
        self.assertEqual(rd.soltas(tex), ["a"])

    def test_a_ponta_num_literal_e_solta(self):
        tex = "\\begin{minted}{latex}\n" + INI + "N" + FIM + "\n\\end{minted}\n"
        self.assertEqual(rd.soltas(tex), ["a"])

    def test_o_nome_repetido_e_solto(self):
        self.assertEqual(rd.soltas(INI + "N" + FIM + INI + "N" + FIM), ["a"])

    def test_depois_para_na_solta(self):
        with self.assertRaises(SystemExit) as saida:
            rd.devolver("\\DIFaddbegin \\DIFadd{a" + INI + "N b}\\DIFaddend\n")
        self.assertIn("não casou: a", str(saida.exception))


class Fechar(unittest.TestCase):
    def test_so_os_nomes_pedidos_voltam(self):
        tex = "x" + INI + "N" + FIM + " \\TCCrodapeini{b}M\\TCCrodapefim{b}\n"
        self.assertEqual(rd.fechar(tex, {"a"}),
                         "x\\footnote{N} \\TCCrodapeini{b}M\\TCCrodapefim{b}\n")


if __name__ == "__main__":
    unittest.main()
