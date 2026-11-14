# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Testes do scripts/chaves_citadas.py.

As formas de citação se testam pelo que o auditar_bib.py relata
(tests/test_auditar_bib.py); aqui fica o que é do módulo e não de quem o
usa. Só a biblioteca padrão, sem rede:

    python3 -m unittest discover -s tests -v      # da raiz da skill
"""

import sys
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import chaves_citadas as cc  # noqa: E402


class Chaves(unittest.TestCase):

    def test_espaco_e_pontuacao_das_pontas_saem_da_chave(self):
        texto = "Segundo textcite:a: e cite:b. Ver \\cite{c,& d} e \\cite{e, &f}.\n"
        self.assertEqual([k for _, k in cc.chaves(texto)], list("abcdef"))

    def test_chave_so_de_pontuacao_nao_sai(self):
        self.assertEqual(list(cc.chaves("\\cite{a,.}")), [(6, "a")])


class Citacoes(unittest.TestCase):

    def trechos(self, texto):
        return [(texto[ini:fim], comando) for ini, fim, comando in cc.citacoes(texto)]

    def test_trecho_e_comando_de_cada_forma(self):
        texto = ("Ver [[cite:a][p. 2]], [[cites:&b p. 1;\n&c p. 2]] e textcite:d. "
                 "Também \\Textcites[][p. 3]{e}{f} e [[Citeauthor:g]].")
        self.assertEqual(self.trechos(texto), [
            ("[[cite:a][p. 2]]", "cite"),
            ("[[cites:&b p. 1;\n&c p. 2]]", "cites"),
            ("textcite:d", "textcite"),
            ("\\Textcites[][p. 3]{e}{f}", "Textcites"),
            ("[[Citeauthor:g]]", "Citeauthor")])

    def test_descricao_sem_fechar_nao_entra_no_trecho(self):
        self.assertEqual(self.trechos("[[cite:a][p. 2] e o resto."), [("[[cite:a]", "cite")])


class Tempo(unittest.TestCase):

    def test_link_sem_fechar_longo_nao_trava(self):
        texto = "[[cite:&a " + "palavra &b\n" * 20000
        inicio = time.monotonic()
        self.assertEqual(list(cc.chaves(texto)), [])
        self.assertLess(time.monotonic() - inicio, 1)

    def test_muitos_links_sem_fechar_nao_travam(self):
        # 40.000 links: o tempo linear fica em centésimos de segundo, e o
        # quadrático, de cada link olhar até o fim do arquivo, passa de segundos
        for texto in ("[[cite:abc\n" * 40000, "[[cite:a b p\n\n" * 40000):
            inicio = time.monotonic()
            self.assertEqual(list(cc.chaves(texto)), [])
            self.assertLess(time.monotonic() - inicio, 1)

    def test_muitos_multicites_com_porcentagem_numa_linha_nao_travam(self):
        # no Org, o % é texto, e uma linha pode ter muitos depois de um \cites
        texto = "\\cites{a}% x " * 80000
        inicio = time.monotonic()
        self.assertEqual(len(list(cc.chaves(texto))), 80000)
        self.assertLess(time.monotonic() - inicio, 1)


if __name__ == "__main__":
    unittest.main()
