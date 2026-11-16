#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Testes do bin/listagem-no-latexdiff.py, sem o latexdiff nem o LaTeX:
o par vem da forma que o latexdiff 1.4.0 deu ao cronômetro sequencial em
2026-11-14 (o minted no PICTUREENV do bin/latexdiff-tcc.sh, com o
\\listagemalvo do bin/listagens-org.el), encurtado. Precisam do Pygments
que o filtro carrega (o do latexminted ou, sem ele, o que se importar,
como o do .venv quando o tem: a receita do setup.org, com --no-deps, não
o instala) e do estilo; sem eles, os testes que os pedem pulam.

    python3 -m unittest discover -s bin -p 'test_*.py'
"""
import contextlib
import importlib.util
import io
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path

import git_isolado  # noqa: F401, tira do ambiente o repositório herdado

SCRIPT = Path(__file__).with_name("listagem-no-latexdiff.py")
spec = importlib.util.spec_from_file_location("listagem_no_latexdiff", SCRIPT)
ld = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ld)


PAR = r"""\begin{listing}[htbp]
\caption{\label{code:relogio}O relógio.}
\DIFdelbegin %DIFDELCMD < \begin{minted}[]{html}
%DIFDELCMD < <html>
%DIFDELCMD <   <script>
%DIFDELCMD <     function loader() {
%DIFDELCMD <       let n = 0;
%DIFDELCMD <
%DIFDELCMD <       tick(n);
%DIFDELCMD <     }
%DIFDELCMD <   </script>
%DIFDELCMD < </html>
%DIFDELCMD < \end{minted}
%DIFDELCMD < %%%
\DIFdelend \DIFaddbegin \def\listagemalvo{code:relogio}%DIF >
\begin{minted}[]{html}
<html>
  <script type="module">
    let n = 0;

    tick(n);
  </script>
</html>
\end{minted}
\let\listagemalvo\undefined
\DIFaddend {\centering\small Fonte: autoria própria.\par}
\end{listing}
"""

DOC = "\\documentclass{article}\n\\begin{document}\n%s\\end{document}\n"


class Listagens(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # O caminho que o filtro muda volta ao fim da classe; o aviso dele
        # não sai na saída dos testes.
        caminho = list(sys.path)
        cls.addClassCleanup(lambda: sys.path.__setitem__(slice(None), caminho))
        with contextlib.redirect_stderr(io.StringIO()):
            cls.carregado = ld.carregar_pygments()

    @property
    def pygments(self):
        """O Pygments do filtro; sem ele, só o teste que o pede pula."""
        if self.carregado is None:
            self.skipTest("sem o Pygments ou o estilo do minted")
        return self.carregado

    def test_comparar_alinha_pelo_conteudo_e_marca_o_recuo(self):
        velhas = ["<a>", "  <s>", "    f() {", "      x;", "    }", "</a>"]
        novas = ["<a>", "  <s t>", "    x;", "</a>"]
        linhas = [(a, d, s, r) for a, d, s, _, _, _, r in ld.comparar(velhas, novas)]
        self.assertEqual(linhas, [
            ("1", "1", " ", ""),
            ("2", "", "-", ""), ("3", "", "-", ""),
            ("", "2", "+", ""),
            ("4", "3", " ", "-"),
            ("5", "", "-", ""),
            ("6", "4", " ", ""),
        ])

    def test_realce_so_nas_palavras_novas_da_linha_acrescentada(self):
        trechos = ld.comparar(["  <script>"], ['  <script type="module">'])
        acrescentada = [l for l in trechos if l[2] == "+"][0]
        self.assertEqual(acrescentada[5], [(10, 23)])

    def test_troca_o_par_por_uma_listagem_e_poe_o_preambulo(self):
        saida = ld.listagens(DOC % PAR, self.pygments)
        self.assertNotIn("%DIFDELCMD", saida)
        self.assertNotIn("minted", saida.split("\\begin{document}")[1])
        self.assertEqual(saida.count("%DIF LISTAGENS ALTERADAS"), 1)
        self.assertLess(saida.index("%DIF FIM DAS LISTAGENS"),
                        saida.index("\\begin{document}"))
        corpo = saida.split("\\begin{document}")[1]
        self.assertIn("\\def\\listagemalvo{code:relogio}%", corpo)
        self.assertIn("\\DIFlstinicio{DIFlst1}%", corpo)
        # O let e o tick, com o recuo menor, saem uma vez, com a faixa; a
        # linha em branco é comum aos dois lados, sem faixa.
        self.assertIn("{5}{4}{3}{}{32}{-}%", corpo)
        self.assertIn("{6}{5}{4}{}{32}{}%", corpo)
        self.assertIn("{7}{6}{5}{}{32}{-}%", corpo)
        self.assertIn("highlightlines={1-10}]", corpo)
        self.assertIn("\\DIFlstrealce{", corpo)
        # A fonte que vinha logo depois do \DIFaddend continua lá.
        self.assertIn("\\endgroup%\n{\\centering\\small Fonte", corpo)

    def test_listagem_so_acrescentada_fica_como_veio(self):
        nova = ("\\DIFaddbegin \\begin{minted}[]{html}\n<p></p>\n"
                "\\end{minted}\n\\DIFaddend ")
        self.assertEqual(ld.listagens(DOC % nova, self.pygments), DOC % nova)

    def test_recuo_que_aumentou_marca_mais(self):
        linhas = ld.comparar(["a {", "x;", "}"], ["a {", "  x;", "}"])
        self.assertEqual([l[6] for l in linhas], ["", "+", ""])

    def test_linha_em_branco_que_ganhou_espacos_fica_sem_faixa(self):
        linhas = ld.comparar(["a", "", "b"], ["a", "    ", "b"])
        self.assertEqual([l[6] for l in linhas], ["", "", ""])

    def test_wheel_do_minted_e_o_de_versao_maior(self):
        with tempfile.TemporaryDirectory() as pasta:
            minted = Path(pasta) / "latexminted.py"
            minted.touch()
            for nome in ("pygments-2.9.0", "pygments-2.19.1"):
                (Path(pasta) / f"{nome}-py3-none-any.whl").touch()
            with mock.patch.object(ld.shutil, "which", return_value=str(minted)):
                self.assertTrue(ld.wheel_do_minted().endswith("pygments-2.19.1-py3-none-any.whl"))
            with mock.patch.object(ld.shutil, "which", return_value=None):
                self.assertIsNone(ld.wheel_do_minted())

    def test_linha_que_abre_o_bloco_reindentado_fica_sem_faixa(self):
        # A regra do protótipo que estendia a faixa à linha que causou o
        # recuo ficou de fora: a faixa é só das linhas comuns.
        linhas = ld.comparar(["x;", "y;"], ["if (c) {", "  x;", "  y;", "}"])
        self.assertEqual([(l[2], l[6]) for l in linhas],
                         [("+", ""), (" ", "+"), (" ", "+"), ("+", "")])

    def test_espaco_do_fim_que_mudou_sai_apagado_e_acrescentado(self):
        linhas = ld.comparar(["a", "x;", "b"], ["a", "x;  ", "b"])
        self.assertEqual([l[2] for l in linhas], [" ", "-", "+", " "])

    def test_minted_com_opcoes_fica_como_veio_e_avisa(self):
        com_opcoes = PAR.replace("\\begin{minted}[]{html}",
                                 "\\begin{minted}[firstnumber=5]{html}")
        erro = io.StringIO()
        with contextlib.redirect_stderr(erro):
            saida = ld.listagens(DOC % com_opcoes, self.pygments)
        self.assertEqual(saida, DOC % com_opcoes)
        self.assertIn("minted com opções", erro.getvalue())

    def test_linguagem_sem_lexer_fica_como_veio_e_avisa(self):
        outra = PAR.replace("{html}", "{linguagem-que-nao-existe}")
        erro = io.StringIO()
        with contextlib.redirect_stderr(erro):
            saida = ld.listagens(DOC % outra, self.pygments)
        self.assertEqual(saida, DOC % outra)
        self.assertIn("sem lexer", erro.getvalue())

    def test_par_com_legenda_no_bloco_nao_engole_o_par_seguinte(self):
        com_legenda = (
            "\\DIFdelbegin %DIFDELCMD < \\begin{minted}[]{js}\n"
            "%DIFDELCMD < let a = 1;\n%DIFDELCMD < \\end{minted}\n"
            "%DIFDELCMD < %%%\n\\DIFdelend \\DIFaddbegin \\begin{minted}[]{js}\n"
            "let a = 2;\n\\end{minted}\n\\caption{Legenda nova}\n"
            "\\DIFaddend Texto entre as duas.\n")
        saida = ld.listagens(DOC % (com_legenda + PAR), self.pygments)
        self.assertIn("\\caption{Legenda nova}", saida)
        self.assertIn("Texto entre as duas.", saida)
        # A velha do primeiro par sai apagada, e a nova, como veio.
        self.assertIn("\\DIFlstapagada{DIFlst1}%", saida)
        self.assertIn("\\begin{minted}[]{js}\nlet a = 2;", saida)
        self.assertEqual(saida.count("\\DIFlstinicio{DIFlst"), 1)

    def test_espaco_do_fim_na_linha_velha_chega_a_comparacao(self):
        # O espaço do fim do %DIFDELCMD < fica na linha velha: ela sai
        # apagada, e a nova, acrescentada.
        par = (
            "\\DIFdelbegin %DIFDELCMD < \\begin{minted}[]{js}\n"
            "%DIFDELCMD < let a = 1; \n%DIFDELCMD < \\end{minted}\n"
            "%DIFDELCMD < %%%\n\\DIFdelend \\DIFaddbegin \\begin{minted}[]{js}\n"
            "let a = 1;\n\\end{minted}\n\\DIFaddend\n")
        saida = ld.listagens(DOC % par, self.pygments)
        self.assertIn("{1}{}{-}{45}{}%", saida)
        self.assertIn("{}{1}{+}{43}{}%", saida)

    def test_linguagens_diferentes_nao_formam_par(self):
        # A velha sai apagada, e a nova, como veio.
        outro = PAR.replace("\\begin{minted}[]{html}\n<html>",
                            "\\begin{minted}[]{xml}\n<html>")
        saida = ld.listagens(DOC % outro, self.pygments)
        self.assertIn("\\DIFlstapagada{DIFlst1}%", saida)
        self.assertIn("\\begin{minted}[]{xml}\n<html>", saida)
        self.assertNotIn("\\DIFlstinicio{DIFlst", saida)

    def test_listagem_apagada_inteira_sai_do_comentario(self):
        # A forma do float apagado inteiro que o latexdiff 1.4.0 deu à
        # listagem do laço for em 2026-11-15, encurtada.
        apagado = (
            "\\DIFdelbegin %DIFDELCMD < \n"
            "%DIFDELCMD < \\begin{listing}[htbp]\n"
            "%DIFDELCMD < \\caption{%\n{%DIFAUXCMD\n"
            "\\DIFdel{O laço.}}\n%DIFAUXCMD\n"
            "%DIFDELCMD < \\def\\listagemalvo{code:laco}%%%\n%DIF < \n"
            "%DIFDELCMD < \\begin{minted}[]{typescript}\n"
            "%DIFDELCMD < for (let i = 0; i < n; i++) {\n"
            "%DIFDELCMD < \n"
            "%DIFDELCMD <   f(i);\n"
            "%DIFDELCMD < }\n"
            "%DIFDELCMD < \\end{minted}\n"
            "%DIFDELCMD < \\let\\listagemalvo\\undefined\n"
            "%DIFDELCMD < %%%\n\\fonte{\\DIFdel{elaborado pelo autor.}}\n"
            "%DIFAUXCMD\n%DIFDELCMD < \\end{listing}\n%DIFDELCMD < %%%\n"
            "\\DIFdelend Texto.\n")
        saida = ld.listagens(DOC % apagado, self.pygments)
        corpo = saida.split("\\begin{document}")[1]
        self.assertNotIn("%DIFDELCMD < \\begin{minted}", corpo)
        self.assertNotIn("\\listagemalvo{", corpo.split("%DIF < ")[1])
        self.assertIn("\\DIFlstapagada{DIFlst1}%", corpo)
        # Cada linha apagada, só com o número de antes; a linha em branco
        # também.
        for k in range(1, 5):
            self.assertIn(f"{{{k}}}{{{k}}}{{}}{{-}}{{45}}{{}}%", corpo)
        self.assertIn("frame=none,", corpo)
        self.assertIn("highlightlines={1-4}]", corpo)
        # O resto do bloco continua no comentário, como veio.
        self.assertIn("\\endgroup%\n%DIFDELCMD < \\let\\listagemalvo\\undefined",
                      corpo)
        self.assertIn("listagem apagada", saida)

    def test_par_com_linha_vazia_se_compara(self):
        # A forma que o latexdiff 1.4.0 deu em 2026-11-15 ao par com uma
        # linha vazia e uma só de espaços: cada uma vira "%DIFDELCMD < ",
        # com os espaços, mais uma linha vazia de verdade, e a nova perde
        # os espaços.
        par = (
            "\\begin{listing}[htbp]\n"
            "\\DIFdelbegin %DIFDELCMD < \\begin{minted}{python}\n"
            "%DIFDELCMD < def f():\n%DIFDELCMD <     a = 1\n"
            "%DIFDELCMD <     \n\n%DIFDELCMD <     b = 2\n"
            "%DIFDELCMD < \n\n%DIFDELCMD < c = 0\n"
            "%DIFDELCMD < \\end{minted}\n%DIFDELCMD < %%%\n"
            "\\DIFdelend \\DIFaddbegin \\begin{minted}{python}\n"
            "def f():\n    a = 1\n\n    b = 3\n\nc = 0\n\\end{minted}\n"
            "\\DIFaddend \\caption{Uma listagem.}\n\\end{listing}\n")
        corpo = ld.listagens(DOC % par, self.pygments).split("\\begin{document}")[1]
        self.assertIn("\\DIFlstinicio{DIFlst1}%", corpo)
        self.assertNotIn("DIFlstnova", corpo)
        self.assertNotIn("%DIFDELCMD", corpo)
        # As duas vazias e o c são comuns; só o b muda.
        self.assertIn("{3}{3}{3}{}{32}{}%", corpo)
        self.assertIn("{4}{4}{}{-}{45}{}%", corpo)
        self.assertIn("{5}{}{4}{+}{43}{}%", corpo)
        self.assertIn("{6}{5}{5}{}{32}{}%", corpo)
        self.assertIn("{7}{6}{6}{}{32}{}%", corpo)
        self.assertIn("highlightlines={1-7}]", corpo)

    def test_listagem_apagada_com_linha_vazia_sai_inteira(self):
        # A forma que o latexdiff 1.4.0 deu em 2026-11-15 ao float apagado
        # com uma linha vazia no código.
        apagado = (
            "\\DIFdelbegin %DIFDELCMD < \\begin{listing}[htbp]\n"
            "%DIFDELCMD < \\begin{minted}{python}\n"
            "%DIFDELCMD < x = 1\n%DIFDELCMD < \n\n%DIFDELCMD < y = 2\n"
            "%DIFDELCMD < \\end{minted}\n%DIFDELCMD < %%%\n"
            "%DIFDELCMD < \\caption{%\n{%DIFAUXCMD\n"
            "\\DIFdel{Uma listagem.}}\n%DIFAUXCMD\n"
            "%DIFDELCMD < \\end{listing}\n%DIFDELCMD < \n\n"
            "%DIFDELCMD < %%%\n\\DIFdelend B.\n")
        corpo = ld.listagens(DOC % apagado, self.pygments).split("\\begin{document}")[1]
        self.assertIn("\\DIFlstapagada{DIFlst1}%", corpo)
        self.assertNotIn("%DIFDELCMD < \\begin{minted}", corpo)
        for k in range(1, 4):
            self.assertIn(f"{{{k}}}{{{k}}}{{}}{{-}}{{45}}{{}}%", corpo)
        self.assertNotIn("{4}{4}{}{-}", corpo)

    def test_listagem_apagada_com_opcoes_fica_como_veio_e_avisa(self):
        apagado = ("\\DIFdelbegin %DIFDELCMD < \n"
                   "%DIFDELCMD < \\begin{minted}[firstnumber=5]{js}\n"
                   "%DIFDELCMD < let a = 1;\n%DIFDELCMD < \\end{minted}\n"
                   "\\DIFdelend Texto.\n")
        erro = io.StringIO()
        with contextlib.redirect_stderr(erro):
            saida = ld.listagens(DOC % apagado, self.pygments)
        self.assertEqual(saida, DOC % apagado)
        self.assertIn("minted com opções; a listagem sai como o latexdiff a "
                      "deixou: let a = 1;", erro.getvalue())

    def test_minted_literal_dentro_de_uma_listagem_fica_como_veio(self):
        # A listagem que continua e mostra a saída do latexdiff é texto.
        literal = ("\\begin{minted}{text}\n"
                   "%DIFDELCMD < \\begin{minted}{js}\n"
                   "%DIFDELCMD < let a = 1;\n%DIFDELCMD < \\end{minted}\n"
                   "\\end{minted}\n")
        self.assertEqual(ld.listagens(DOC % literal, self.pygments),
                         DOC % literal)

    def test_begin_num_verb_nao_esconde_a_listagem_apagada(self):
        apagado = ("O \\verb|\\begin{minted}| abre a listagem.\n"
                   "\\DIFdelbegin %DIFDELCMD < \n"
                   "%DIFDELCMD < \\begin{minted}{js}\n"
                   "%DIFDELCMD < let a = 1;\n%DIFDELCMD < \\end{minted}\n"
                   "\\DIFdelend \\begin{minted}{text}\nfim\n\\end{minted}\n")
        self.assertIn("\\DIFlstapagada{DIFlst1}%",
                      ld.listagens(DOC % apagado, self.pygments))


if __name__ == "__main__":
    unittest.main()
