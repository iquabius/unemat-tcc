#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Testes do bin/espaco-no-latexdiff.py, sem o latexdiff: os trechos são
a saída do latexdiff 1.4.0 com MAXCHANGESLETTER=0 (2026-11-28) para uma
letra a mais ou a menos numa palavra; os de comentário e de literal são
construídos. O
EspacosEmVoltaDasMarcas de bin/test_latexdiff_tcc.py confere o PDF.

    python3 -m unittest discover -s bin -p 'test_*.py'
"""
import importlib.util
import os
import unittest
from pathlib import Path

import git_isolado  # noqa: F401, tira do ambiente o repositório herdado

SCRIPT = Path(os.environ.get("ESPACO_NO_LATEXDIFF_SCRIPT",
                             Path(__file__).with_name("espaco-no-latexdiff.py")))
spec = importlib.util.spec_from_file_location("espaco_no_latexdiff", SCRIPT)
en = importlib.util.module_from_spec(spec)
spec.loader.exec_module(en)

DOC = "\\documentclass{article}\n\\begin{document}\n%s\n\\end{document}\n"


def consertar(corpo):
    tex = en.consertar(DOC % corpo)
    return tex.split("\\begin{document}\n", 1)[1].rsplit("\n\\end{document}", 1)[0]


def troca(velha, nova):
    return (f"\\DIFdelbegin \\DIFdel{{{velha}}}\\DIFdelend \\DIFaddbegin "
            f"\\DIFadd{{{nova}}}\\DIFaddend ")


class PorLetra(unittest.TestCase):
    def test_letra_no_fim_guarda_o_espaco(self):
        self.assertEqual(consertar("e " + troca("deixa ", "deixam ") + "a antiga"),
                         "e deixa\\DIFaddbegin \\DIFadd{m}\\DIFaddend{} a antiga")

    def test_letra_no_fim_antes_de_pontuacao_fica_colada(self):
        self.assertEqual(consertar("e " + troca("deixa", "deixam") + "."),
                         "e deixa\\DIFaddbegin \\DIFadd{m}\\DIFaddend .")

    def test_letra_apagada_no_fim_da_linha(self):
        self.assertEqual(consertar("os " + troca("gatos\n", "gato\n") + "pretos"),
                         "os gato\\DIFdelbegin \\DIFdel{s}\\DIFdelend{}\npretos")

    def test_letra_no_fim_do_documento(self):
        # Antes do \end{document}, o latexdiff não escreve o espaço depois
        # do \DIFaddend.
        texto = troca("gato", "gatos")[:-1]
        self.assertEqual(consertar("os " + texto),
                         "os gato\\DIFaddbegin \\DIFadd{s}\\DIFaddend ")

    def test_letra_no_meio(self):
        self.assertEqual(consertar("ele " + troca("canta ", "caanta ") + "bem"),
                         "ele ca\\DIFaddbegin \\DIFadd{a}\\DIFaddend nta bem")

    def test_troca_de_letra_fica_inteira(self):
        texto = "ele " + troca("cantou ", "cantor ") + "bem"
        self.assertEqual(consertar(texto), texto)

    def test_figura_fica_inteira(self):
        texto = ("x \\DIFdelbeginFL \\DIFdelFL{gato}\\DIFdelendFL "
                 "\\DIFaddbeginFL \\DIFaddFL{gatos}\\DIFaddendFL .")
        self.assertEqual(consertar(texto), texto)

    def test_marca_num_comentario_nao_conta(self):
        texto = "% " + troca("deixa ", "deixam ") + "a"
        self.assertEqual(consertar(texto), texto)

    def test_marca_num_literal_nao_conta(self):
        texto = "x \\verb|" + troca("gato ", "gatos ") + "a|"
        self.assertEqual(consertar(texto), texto)

    def test_acento_combinante_fica_com_a_letra(self):
        cafe = "cafe" + chr(0x301)  # o "é" decomposto
        self.assertEqual(consertar("um " + troca(cafe + " ", cafe + "s ") + "bom"),
                         "um " + cafe + "\\DIFaddbegin \\DIFadd{s}\\DIFaddend{} bom")

    def test_espaco_inseparavel_fica_depois_da_marca(self):
        # "deixa a" e "deixam a" com o U+00A0, e com o ~, que o latexdiff
        # já deixa fora da marca.
        nbsp = chr(0xA0)
        self.assertEqual(
            consertar("ele " + troca("deixa" + nbsp, "deixam" + nbsp) + "a"),
            "ele deixa\\DIFaddbegin \\DIFadd{m}\\DIFaddend{}" + nbsp + "a")
        # O estreito, U+202F: "gato preto" contra "gatos preto".
        estreito = chr(0x202F)
        self.assertEqual(
            consertar("o " + troca("gato" + estreito, "gatos" + estreito) + "preto"),
            "o gato\\DIFaddbegin \\DIFadd{s}\\DIFaddend{}" + estreito + "preto")
        self.assertEqual(consertar("ele " + troca("deixa", "deixam") + "~a"),
                         "ele deixa\\DIFaddbegin \\DIFadd{m}\\DIFaddend ~a")

    def test_combinante_fora_da_primeira_faixa_fica_com_a_letra(self):
        # U+1DC4, dos suplementos: "deixa" com ele contra o mesmo com "m".
        deixa = "deixa" + chr(0x1DC4)
        self.assertEqual(consertar("ele " + troca(deixa + " ", deixa + "m ") + "a"),
                         "ele " + deixa + "\\DIFaddbegin \\DIFadd{m}\\DIFaddend{} a")


if __name__ == "__main__":
    unittest.main()
