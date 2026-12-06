#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Testes do bin/bibliografia-no-latexdiff.py, sem o TeX Live: a chave
citada só no VELHO.tex sai na lista das referências que saíram, a citada
só no NOVO.tex na das que entraram, e a citada nos dois em nenhuma. Contam
as citações dos arquivos do \\input, do \\include e do \\loadglsentries,
todas as chaves de um \\cite com vírgulas e de um \\cites, e as do
\\nocite; o comentário não conta. Com o \\nocite{*} num dos lados, nenhuma
referência se marca, com um aviso. Sem chave que entrou ou saiu, a saída é
a entrada. A compilação com o biblatex está no test_latexdiff_tcc.py.

    python3 -m unittest discover -s bin -p 'test_bibliografia_no_latexdiff.py'
"""
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import git_isolado  # noqa: F401, tira do ambiente o repositório herdado

SCRIPT = Path(__file__).with_name("bibliografia-no-latexdiff.py")

# O que sai do latexdiff, reduzido: o preâmbulo e o corpo.
SAIDA = ("\\documentclass{article}\n\\usepackage{biblatex}\n"
         "\\begin{document}\nTexto.\n\\end{document}\n")


def documento(corpo, preambulo=""):
    return ("\\documentclass{article}\n" + preambulo + "\\begin{document}\n"
            + corpo + "\n\\end{document}\n")


class Filtro(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)

    def lado(self, nome, arquivos):
        """Escreve os arquivos de um lado e devolve o caminho do tcc.tex."""
        pasta = self.dir / nome
        for caminho, texto in arquivos.items():
            (pasta / caminho).parent.mkdir(parents=True, exist_ok=True)
            (pasta / caminho).write_text(texto, encoding="utf-8")
        return pasta / "tcc.tex"

    def filtra(self, velho, novo, entrada=SAIDA):
        """Roda o filtro com os dois lados (cada um, um tcc.tex ou um
        dicionário de arquivos) e devolve a saída e o stderr."""
        if isinstance(velho, str):
            velho = {"tcc.tex": velho}
        if isinstance(novo, str):
            novo = {"tcc.tex": novo}
        feito = subprocess.run(
            [sys.executable, str(SCRIPT), str(self.lado("velho", velho)),
             str(self.lado("novo", novo))],
            input=entrada, capture_output=True, text=True)
        self.assertEqual(feito.returncode, 0, feito.stderr)
        return feito.stdout, feito.stderr

    def marcas(self, velho, novo):
        """As chaves das referências que saíram e das que entraram."""
        saida, _ = self.filtra(velho, novo)
        return tuple(sorted(re.findall(r"\\csdef\{DIFbib@%s@([^}]*)\}" % tipo, saida))
                     for tipo in ("saiu", "entrou"))


class ChavesQueEntramESaem(Filtro):
    def test_citada_so_no_velho_sai_e_so_no_novo_entra(self):
        self.assertEqual(
            self.marcas(documento("\\textcite[p. 506]{ammerlaan2015} e \\cite{fica}."),
                        documento("\\cite{fica} e \\parencite{nova2024}.")),
            (["ammerlaan2015"], ["nova2024"]))

    def test_citada_nos_dois_lados_em_outro_lugar_nao_se_marca(self):
        self.assertEqual(
            self.marcas(documento("Antes \\cite{a}."),
                        documento("Outra frase.\n\nDepois \\textcite{a}.")),
            ([], []))

    def test_todas_as_chaves_de_um_cite_com_virgulas(self):
        self.assertEqual(
            self.marcas(documento("\\cite{a, b,c}."), documento("\\cite{b}.")),
            (["a", "c"], []))

    def test_todas_as_chaves_de_um_cites(self):
        self.assertEqual(
            self.marcas(documento("Texto."),
                        documento("\\cites[p. 93]{disch2025}[p. 229]{oney2012}.")),
            ([], ["disch2025", "oney2012"]))

    def test_cites_com_notas_gerais_entre_parenteses(self):
        self.assertEqual(
            self.marcas(documento("Texto."),
                        documento("\\textcites(veja)(e mais)[p. 1]{a}{b}.")),
            ([], ["a", "b"]))

    def test_nocite_conta(self):
        self.assertEqual(
            self.marcas(documento("\\nocite{lida}Texto."), documento("Texto.")),
            (["lida"], []))

    def test_comentario_nao_conta(self):
        self.assertEqual(
            self.marcas(documento("Texto % \\cite{comentada}\n\\cite{a}."),
                        documento("Texto 50\\% \\cite{a}.")),
            ([], []))

    def test_citacao_num_arquivo_do_input_conta(self):
        self.assertEqual(
            self.marcas({"tcc.tex": documento("\\input{intro}\n\\include{cap/b}"),
                         "intro.tex": "Como diz \\textcite{ammerlaan2015}.",
                         "cap/b.tex": "E \\cite{fica}."},
                        # A chave do \include do velho, citada fora dele
                        # no novo: sem ler o \include, ela entraria.
                        {"tcc.tex": documento("\\input{intro.tex}\nE \\cite{fica}."),
                         "intro.tex": "Sem a fonte.",
                         "cap/b.tex": "E \\cite{fica}."}),
            (["ammerlaan2015"], []))

    def test_input_comentado_nao_conta(self):
        self.assertEqual(
            self.marcas({"tcc.tex": documento("%\\input{intro}\nTexto."),
                         "intro.tex": "\\cite{a}."},
                        documento("Texto.")),
            ([], []))

    def test_citacao_no_glossario_conta(self):
        verbete = ("\\newglossaryentry{fluxo}{name={fluxo},\n"
                   "  description={Como numa coleção \\cites[p. 1]{g}[p. 2]{h}.}}\n")
        self.assertEqual(
            self.marcas({"tcc.tex": documento("Texto.", "\\loadglsentries{glossario}\n"),
                         "glossario.tex": verbete},
                        {"tcc.tex": documento("Texto.", "\\loadglsentries{glossario}\n"),
                         "glossario.tex": verbete.replace("{g}", "{nova}")}),
            (["g"], ["nova"]))


class Marca(Filtro):
    def test_bloco_antes_do_begin_document(self):
        saida, _ = self.filtra(documento("\\cite{a}."), documento("Texto."))
        preambulo, corpo = saida.split("\\begin{document}\n")
        self.assertIn("\\csdef{DIFbib@saiu@a}{}", preambulo)
        self.assertIn("\\AtEveryBibitem", preambulo)
        self.assertEqual(corpo, "Texto.\n\\end{document}\n")

    def test_chave_que_saiu_entra_na_lista_pelo_nocite(self):
        # A citação apagada que o latexdiff põe num comentário %DIFDELCMD
        # não chega ao biblatex, e a referência sumiria da lista sem marca.
        saida, _ = self.filtra(documento("\\cite{a} e \\cite{b}."),
                               documento("Texto."))
        preambulo = saida.split("\\begin{document}\n")[0]
        self.assertIn("\\AtBeginDocument{\\nocite{a,b}}", preambulo)

    def test_sem_chave_que_entra_ou_sai_a_saida_e_a_entrada(self):
        saida, _ = self.filtra(documento("\\cite{a}."), documento("De novo \\cite{a}."))
        self.assertEqual(saida, SAIDA)

    def test_nocite_estrela_nao_marca_nada_e_avisa(self):
        saida, erros = self.filtra(documento("\\nocite{*}\\cite{a}."),
                                   documento("Texto."))
        self.assertEqual(saida, SAIDA)
        self.assertIn("\\nocite{*}", erros)


if __name__ == "__main__":
    unittest.main()
