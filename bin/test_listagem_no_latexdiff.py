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
import saida_do_latexdiff as sd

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

    def test_quebra_nova_vai_do_fim_da_linha_ao_recuo_da_seguinte(self):
        # A chamada que se partiu em três linhas: a quebra depois do {,
        # a vírgula nova com a quebra depois dela, como no Cursor; a
        # quebra que já havia entre as duas linhas velhas casa com uma
        # das novas e não se marca. O recuo que vem da quebra começa nela,
        # no -1, que o pintar() leva à beira esquerda.
        velhas = ["  f(a, { b: c });", "  return g();"]
        novas = ["  f(a, {", "    b: c,", "  });", "  return g();"]
        linhas = ld.comparar(velhas, novas)
        self.assertEqual([(l[2], l[5]) for l in linhas], [
            ("-", []), ("+", [(8, 9)]),
            ("+", [(-1, 4), (8, 10)]), ("+", [(-1, 2)]),
            (" ", []),
        ])
        # A quebra sem recuo depois chega à linha seguinte no (-1, 0).
        linhas = ld.comparar(["f(a, b);"], ["f(a,", "b); // novo"])
        self.assertEqual([l[5] for l in linhas], [[], [(4, 5)], [(-1, 0), (4, 11)]])

    def test_quebra_apagada_so_na_linha_apagada(self):
        # As linhas que se juntaram numa: a quebra apagada vai da linha
        # velha ao recuo da seguinte; as palavras apagadas não se marcam.
        linhas = ld.comparar(["  x =", "    1 + 2;"], ["  x = 1 + 3;"])
        self.assertEqual([(l[2], l[5]) for l in linhas], [
            ("-", [(5, 6)]), ("-", [(-1, 4)]), ("+", [(10, 11)]),
        ])

    def test_linha_so_de_pontuacao_casa_no_fim_do_bloco_mudado(self):
        # As duas chamadas partidas: o "});" velho casa com o do fim, e
        # não com o primeiro "  });" novo, que deixaria o return num bloco
        # só acrescentado, sem as quebras.
        velhas = ["f(() => {", "  a(x, { b: c });", "  return g(() => h(x));", "});"]
        novas = ["f(() => {", "  a(x, {", "    b: c,", "  });",
                 "  return g(() =>", "    h(x),", "  );", "});"]
        self.assertEqual([(l[0], l[1], l[2]) for l in ld.comparar(velhas, novas)], [
            ("1", "1", " "), ("2", "", "-"), ("3", "", "-"),
            ("", "2", "+"), ("", "3", "+"), ("", "4", "+"),
            ("", "5", "+"), ("", "6", "+"), ("", "7", "+"),
            ("4", "8", " "),
        ])
        # Com o bloco que não termina igual, o "});" velho ainda casa com
        # o do fim, pelo miolo alinhado de trás para a frente.
        linhas = ld.comparar(velhas + ["antes();"], novas + ["depois();"])
        self.assertIn(("4", "8", " "), [(l[0], l[1], l[2]) for l in linhas])

    def test_linha_so_de_pontuacao_casa_com_a_da_chamada_que_fica(self):
        # O contrário: a chamada partida é a de baixo, e o "});" velho da
        # de cima casa com o primeiro novo, pelo miolo alinhado na ordem
        # de sempre, que deixa menos palavras mudadas.
        linhas = ld.comparar(["x(1, {", "});", "y(2);", "w"],
                             ["x(1, 9, {", "});", "y(2,", "  3", "});", "z"])
        self.assertIn(("2", "2", " "), [(l[0], l[1], l[2]) for l in linhas])

    def test_alinhar_tira_o_comeco_e_o_fim_iguais_do_bloco_mudado(self):
        # Sem âncora, o bloco inteiro sairia trocado; o "}" do começo e o
        # do fim, iguais nos dois lados, saem como linhas comuns.
        self.assertEqual(ld.alinhar(["}", "a", "}"], ["}", "b", "}"]), [
            ("equal", 0, 1, 0, 1), ("replace", 1, 2, 1, 2), ("equal", 2, 3, 2, 3)])

    def test_linha_vazia_entre_trechos_trocados_ainda_casa(self):
        # O carrinho-classe.ts que trocou itens por xs: a linha vazia do
        # meio continua comum, e as trocas ficam em dois blocos, e não
        # num só, com tudo apagado antes do acrescentado.
        velhas = ["class C {", "  itens = [];", "", "  add(p) {", "    this.itens.push(p);"]
        novas = ["class C {", "  xs = [];", "", "  add(x) {", "    this.xs.push(x);"]
        self.assertEqual([l[2] for l in ld.comparar(velhas, novas)],
                         [" ", "-", "+", " ", "-", "-", "+", "+"])

    def test_bloco_so_acrescentado_realca_as_linhas_sem_as_quebras(self):
        linhas = ld.comparar(["a;", "b;"], ["a;", "  x = 1;", "y;", "b;"])
        self.assertEqual([l[5] for l in linhas], [[], [(2, 8)], [(0, 2)], []])

    def test_pintar_poe_a_quebra_no_fim_e_o_vermelho_na_apagada(self):
        get_lexer_by_name, formatador = self.pygments
        tok = ld.sintaxe(get_lexer_by_name("js"), "f({", 1)[0]
        self.assertTrue(ld.pintar(formatador, tok, [(3, 4)]).endswith("\\DIFlstquebra{}"))
        apagada = ld.pintar(formatador, tok, [(2, 4)], apagada=True)
        self.assertIn("\\DIFlstrealcemenos{", apagada)
        self.assertTrue(apagada.endswith("\\DIFlstquebramenos{}"))
        self.assertNotIn("DIFlstquebra", ld.pintar(formatador, tok, [(2, 3)]))
        # O recuo que vem da quebra de cima pinta desde a beira esquerda:
        # ele sai sem cor, para o fvextra recuar a continuação da linha
        # longa, e a caixa da cor vem depois dele, com o recuo repetido,
        # que o TeX mede.
        recuo = ld.sintaxe(get_lexer_by_name("js"), "  x", 1)[0]
        vinda = ld.pintar(formatador, recuo, [(-1, 2)], apagada=True)
        brancos = ld.pintar(formatador, recuo[:2], [])
        self.assertEqual(vinda, brancos + "\\DIFlstdaquebramenos{" + brancos + "}"
                         + ld.pintar(formatador, recuo[2:], []))
        self.assertNotIn("DIFlstdaquebra", ld.pintar(formatador, recuo, [(0, 2)]))
        # A quebra sem recuo depois ainda pinta a folga da beira esquerda.
        self.assertTrue(ld.pintar(formatador, tok, [(-1, 0)]).startswith("\\DIFlstdaquebra{}"))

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
        # A coluna dos números cabe os algarismos do maior deles, o 9 de
        # antes: um algarismo, embora a listagem tenha dez linhas.
        self.assertIn("\\DIFlstinicio{DIFlst1}%\n\\csname DIFlst@medir\\endcsname{0}%",
                      corpo)
        # O let e o tick, com o recuo menor, saem uma vez, com a faixa; a
        # linha em branco é comum aos dois lados, sem faixa. As duas com a
        # faixa levam o sinal do recuo menor, e a em branco, nenhum.
        self.assertIn("{5}{4}{3}{\\DIFlstrecuomenos}{32}{-}%", corpo)
        self.assertIn("{6}{5}{4}{}{32}{}%", corpo)
        self.assertIn("{7}{6}{5}{\\DIFlstrecuomenos}{32}{-}%", corpo)
        self.assertIn("highlightlines={1-10}]", corpo)
        self.assertIn("\\DIFlstrealce{", corpo)
        # A fonte que vinha logo depois do \DIFaddend continua lá, sem a
        # folga da listagem sem par, que o fundo do Verbatim dispensa.
        self.assertIn("\\end{Verbatim}\n\\endgroup%\n{\\centering\\small Fonte", corpo)

    def test_listagem_so_acrescentada_sai_como_nova(self):
        nova = ("\\DIFaddbegin \\begin{minted}[]{html}\n<p></p>\n<br>\n"
                "\\end{minted}\n\\DIFaddend Texto.\n")
        corpo = ld.listagens(DOC % nova, self.pygments).split("\\begin{document}")[1]
        self.assertNotIn("minted", corpo)
        self.assertIn("\\DIFaddbegin \\begingroup\n\\DIFlstnova{DIFlst1}%", corpo)
        # Cada linha acrescentada, só com o número de depois.
        for k in (1, 2):
            self.assertIn(f"{{{k}}}{{}}{{{k}}}{{+}}{{43}}{{}}%", corpo)
        self.assertIn("\\endgroup%\n\\DIFaddend Texto.", corpo)

    def test_float_novo_inteiro_sai_como_nova(self):
        # A forma que o latexdiff 1.4.0 deu ao float novo inteiro em
        # 2026-11-15: a legenda e o resto do bloco ficam como vieram.
        novo = ("\\DIFaddbegin \n\\ifhmode\\DIFadd{\\P}\\fi\n\n"
                "\\begin{listing}[htbp]\n\\caption{\\DIFadd{O laço.}}\n"
                "\\def\\listagemalvo{code:laco}%DIF > \n"
                "\\begin{minted}[]{js}\nfor (;;) {\n  f();\n}\n\\end{minted}\n"
                "\\let\\listagemalvo\\undefined\n"
                "\\fonte{\\DIFadd{elaborado pelo autor.}}\n\\end{listing}\n"
                " \\DIFaddend")
        corpo = ld.listagens(DOC % novo, self.pygments).split("\\begin{document}")[1]
        self.assertIn("\\caption{\\DIFadd{O laço.}}\n"
                      "\\def\\listagemalvo{code:laco}%DIF > \n"
                      "\\begingroup\n\\DIFlstnova{DIFlst1}%", corpo)
        self.assertIn("highlightlines={1-3}]", corpo)
        self.assertIn("\\endgroup%\n\\let\\listagemalvo\\undefined\n\\fonte", corpo)

    def test_minted_fora_do_bloco_acrescentado_fica_como_veio(self):
        # O bloco acrescentado fecha antes do minted, que não mudou.
        igual = ("\\DIFaddbegin \\DIFadd{Novo.}\\DIFaddend\n"
                 "\\begin{minted}[]{js}\nlet a = 1;\n\\end{minted}\n")
        self.assertEqual(ld.listagens(DOC % igual, self.pygments), DOC % igual)

    def test_duas_listagens_no_mesmo_bloco_saem_como_novas(self):
        # A primeira, com opções, fica como veio; a segunda sai nova.
        bloco = ("\\DIFaddbeginFL \\begin{minted}[firstnumber=5]{js}\nlet a;\n"
                 "\\end{minted}\n\\DIFaddFL{Entre.}\n"
                 "\\begin{minted}[]{js}\nlet b;\n\\end{minted}\n"
                 "\\begin{minted}[]{js}\nlet c;\n\\end{minted}\n\\DIFaddendFL ")
        with contextlib.redirect_stderr(io.StringIO()):
            corpo = ld.listagens(DOC % bloco, self.pygments).split("\\begin{document}")[1]
        self.assertIn("\\begin{minted}[firstnumber=5]{js}\nlet a;", corpo)
        self.assertIn("\\DIFlstnova{DIFlst1}%", corpo)
        self.assertIn("\\DIFlstnova{DIFlst2}%", corpo)
        self.assertEqual(corpo.count("\\begin{minted}"), 1)

    def test_listagem_nova_colada_ao_texto_acrescentado(self):
        # A forma do latexdiff 1.4.0: a chave do \DIFadd cola no \begin.
        nova = ("\\DIFaddbegin \\DIFadd{Veja:\n}\\begin{minted}[]{js}\nlet a;\n"
                "\\end{minted}\n\\DIFaddend ")
        self.assertIn("}\\begingroup\n\\DIFlstnova{DIFlst1}%",
                      ld.listagens(DOC % nova, self.pygments))
        # Num comentário, mesmo dentro do bloco, fica como veio.
        comentado = ("\\DIFaddbegin \\DIFadd{Veja.}\n% x}\\begin{minted}[]{js}\n"
                     "let a;\n\\end{minted}\n\\DIFaddend ")
        self.assertEqual(ld.listagens(DOC % comentado, self.pygments),
                         DOC % comentado)

    def test_bloco_que_abre_sem_espaco_e_com_fl(self):
        for abre in ("\\DIFaddbegin\n", "\\DIFaddbeginFL "):
            nova = abre + "\\begin{minted}[]{js}\nlet a;\n\\end{minted}\n\\DIFaddend "
            self.assertIn("\\DIFlstnova{DIFlst1}%",
                          ld.listagens(DOC % nova, self.pygments), abre)

    def test_minted_de_exemplo_num_verbatim_novo_fica_como_veio(self):
        for abre in ("\\DIFaddbegin ", "\\DIFaddbeginFL "):
            exemplo = (abre + "\\begin{verbatim}\n"
                       "\\begin{minted}[]{js}\nlet a;\n\\end{minted}\n"
                       "\\end{verbatim}\n\\DIFaddend ")
            self.assertEqual(ld.listagens(DOC % exemplo, self.pygments),
                             DOC % exemplo, abre)

    def test_marca_comentada_ou_de_exemplo_nao_abre_nem_fecha_o_bloco(self):
        igual = "\\begin{minted}[]{js}\nlet a;\n\\end{minted}\n"
        # A marca no comentário e a do exemplo não abrem um bloco: o minted
        # que não mudou fica como veio.
        for antes in ("% \\DIFaddbegin\n", "O \\verb|\\DIFaddbegin| abre.\n",
                      "\\begin{verbatim}\n\\DIFaddbegin\n\\end{verbatim}\n"):
            tex = DOC % (antes + igual)
            self.assertEqual(ld.listagens(tex, self.pygments), tex, antes)
        # O \DIFaddend do exemplo ou do \verb, num bloco acrescentado, não
        # o fecha.
        for exemplo in ("\\begin{verbatim}\n\\DIFaddend\n\\end{verbatim}\n",
                        "\\DIFadd{O \\verb|\\DIFaddend| fecha.}\n"):
            novo = "\\DIFaddbegin " + exemplo + igual + "\\DIFaddend "
            self.assertIn("\\DIFlstnova{DIFlst1}%",
                          ld.listagens(DOC % novo, self.pygments), exemplo)

    def test_codigo_em_linha_e_texto_para_o_comentario_e_o_literal(self):
        igual = "\\begin{minted}[]{js}\nlet a;\n\\end{minted}\n"
        # O % do \verb não abre comentário: o bloco abre e fecha.
        abre = "Use \\verb|%| aqui. \\DIFaddbegin \\DIFadd{Veja:\n}" + igual + "\\DIFaddend "
        self.assertIn("\\DIFlstnova{DIFlst1}%", ld.listagens(DOC % abre, self.pygments))
        fecha = "\\DIFaddbegin \\DIFadd{O \\verb|%| marca.}\\DIFaddend \n" + igual
        self.assertEqual(ld.listagens(DOC % fecha, self.pygments), DOC % fecha)
        # O \begin de dentro do \verb não abre um literal que esconda o par.
        par = "O \\verb|}\\begin{minted}| abre.\n\n" + PAR
        self.assertIn("\\DIFlstinicio{DIFlst1}%", ld.listagens(DOC % par, self.pygments))
        # O \% escapado não abre comentário: o exemplo do verbatim fica como
        # veio, e a listagem depois do espaço sai nova.
        exemplo = ("\\DIFaddbegin \\DIFadd{a\\%}\\begin{verbatim}\n" + igual
                   + "\\end{verbatim}\n\\DIFaddend ")
        self.assertEqual(ld.listagens(DOC % exemplo, self.pygments), DOC % exemplo)
        espaco = "\\DIFaddbegin \\DIFadd{Veja:} " + igual + "\\DIFaddend "
        self.assertIn("\\DIFlstnova{DIFlst1}%", ld.listagens(DOC % espaco, self.pygments))
        # O código entre chaves acaba na chave que fecha a dele, em qualquer
        # profundidade: a marca do meio é texto, e a listagem igual fica.
        fundo = ("Use \\mintinline{latex}{\\a{\\b{\\c{\\d{x}}}}\\DIFaddbegin} "
                 "aqui.\n" + igual)
        self.assertEqual(ld.listagens(DOC % fundo, self.pygments), DOC % fundo)
        # O que o latexdiff 1.4.0 deixou como veio em 2026-11-15, num
        # trecho igual dos dois lados: a letra por delimitador depois do
        # espaço e o \mintinline que passa da linha. A marca de dentro deles
        # é texto, e a listagem igual depois fica.
        for exemplo in ("A \\verb x\\DIFaddbegin x igual.\n",
                        "A \\mintinline{tex}x\\DIFaddbegin x igual.\n",
                        "A \\mintinline{tex}{\\foo{\n\\DIFaddbegin\n}} igual.\n",
                        "Use \\mintinline{tex}\n|\\DIFaddbegin| aqui.\n",
                        "Exemplo \\mintinline{tex}[\\DIFaddbegin[.\n",
                        "\\mintinline[\nbreaklines\n]{tex}|\\DIFaddbegin|\n",
                        "Use \\Verb|\\DIFaddbegin| aqui.\n",
                        "\\lstinline[basicstyle={{{\\ttfamily}}}]|\\DIFaddbegin|\n\n"):
            tex = DOC % (exemplo + igual)
            self.assertEqual(ld.listagens(tex, self.pygments), tex, exemplo)

    def test_minted_comentado_nao_engole_a_listagem_nova_seguinte(self):
        # O casamento recusado não consome o texto: a busca segue do
        # caractere seguinte e acha o minted novo de verdade.
        nova = ("\\DIFaddbegin \\DIFadd{Veja.}\n% x}\\begin{minted}[]{js}\n"
                "\\begin{minted}[]{js}\nlet a;\n\\end{minted}\n\\DIFaddend ")
        self.assertIn("\\DIFlstnova{DIFlst1}%", ld.listagens(DOC % nova, self.pygments))

    def test_par_com_opcoes_num_lado_segue_como_listagens_sem_par(self):
        velha = PAR.replace("\\DIFdelbegin %DIFDELCMD < \\begin{minted}[]{html}",
                            "\\DIFdelbegin %DIFDELCMD < \\begin{minted}[firstnumber=5]{html}")
        nova = PAR.replace("%DIF >\n\\begin{minted}[]{html}",
                           "%DIF >\n\\begin{minted}[firstnumber=5]{html}")
        for tex, fica, sai in ((velha, "[firstnumber=5]{html}\n%DIFDELCMD < <html>",
                                "\\DIFlstnova{DIFlst1}%"),
                               (nova, "\\begin{minted}[firstnumber=5]{html}\n<html>",
                                "\\DIFlstapagada{DIFlst1}%")):
            erro = io.StringIO()
            with contextlib.redirect_stderr(erro):
                saida = ld.listagens(DOC % tex, self.pygments)
            self.assertIn(fica, saida)
            self.assertIn(sai, saida)
            self.assertIn("minted com opções", erro.getvalue())

    def test_so_o_minted_que_nao_mudou_nao_pede_o_pygments(self):
        # O main() só carrega o Pygments com uma listagem a trocar.
        igual = "\\begin{minted}[]{js}\nlet a;\n\\end{minted}\n"
        self.assertIsNone(next(ld.aceitos(igual), None))
        self.assertIsNotNone(next(ld.aceitos(PAR), None))

    def test_minted_de_exemplo_num_difverbatim_fica_como_veio(self):
        exemplo = ("\\DIFaddbegin \\begin{DIFverbatim}\n"
                   "\\begin{minted}[]{js}\nlet a;\n\\end{minted}\n"
                   "\\end{DIFverbatim}\n\\DIFaddend ")
        self.assertEqual(ld.listagens(DOC % exemplo, self.pygments), DOC % exemplo)

    def test_marca_no_comment_em_linha_ou_depois_de_quebra_e_texto(self):
        igual = "\\begin{minted}[]{js}\nlet a;\n\\end{minted}\n"
        # O comment é literal, como no latexdiff; o \\ antes das letras é
        # a quebra de linha, e não a barra de uma marca; o \mintinline
        # aceita espaço antes do código.
        for antes in ("\\begin{comment}\n\\DIFaddbegin\n\\end{comment}\n",
                      "Fim.\\\\DIFaddbegin\n",
                      "\\mintinline{tex} |\\DIFaddbegin|\n"):
            tex = DOC % (antes + igual)
            self.assertEqual(ld.listagens(tex, self.pygments), tex, antes)

    def test_end_recuado_nao_engole_a_listagem_nova_seguinte(self):
        # A NOVA acaba no \end recuado, como a varredura: as duas saem
        # novas, cada uma com a sua linha.
        nova = ("\\DIFaddbegin \\begin{minted}[]{js}\nlet a;\n  \\end{minted}\n"
                "\\begin{minted}[]{js}\nlet b;\n\\end{minted}\n\\DIFaddend ")
        saida = ld.listagens(DOC % nova, self.pygments)
        self.assertNotIn("minted", saida.split("\\begin{document}")[1])
        self.assertEqual(saida.count("\\DIFlstnova{DIFlst"), 2)
        self.assertEqual(saida.count("{1}{}{1}{+}{43}{}%"), 2)

    def test_bloco_acrescentado_sem_fim_nao_marca_a_listagem(self):
        # O bloco que a leitura deixasse sem o \DIFaddend não vale, com
        # o \DIFaddbegin antes da listagem e nenhuma marca depois.
        aberto = "\\DIFaddbegin " + "x" * 10
        self.assertFalse(sd.ler(aberto, desde=0).dentro(15, 15, "add"))
        self.assertTrue(sd.ler(aberto + "\\DIFaddend", desde=0).dentro(15, 15, "add"))
        # As formas que o latexdiff 1.4.0 deu em 2026-11-16 ao \mintinline
        # acrescentado com delimitador, cujo código ele põe no \DIFadd, e a
        # duas entradas iguais com \{ nas opções do \lstinline e uma marca
        # no código, sozinha ou com outra depois da listagem. A varredura
        # lê as três sem engolir nem inventar marca, e a listagem que não
        # mudou fica.
        minted = "\n\n\\begin{minted}[]{js}\nf(1);\n\\end{minted}\n"
        lst = "Use \\lstinline[basicstyle={\\ttfamily\\def\\foo{\\{}}]"
        for antes, depois in (
                ("Use a \\DIFaddbegin \\mintinline{js}\\DIFadd{|g(x)| }"
                 "\\DIFaddend chamada e mais.", ""),
                (lst + "|\\DIFaddbegin| aqui.", ""),
                (lst + "|\\DIFaddbegin| aqui.", "\n" + lst + "|\\DIFaddend| aqui.\n")):
            tex = DOC % (antes + minted + depois)
            self.assertEqual(ld.listagens(tex, self.pygments), tex, antes + depois)

    def test_mintinline_acrescentado_no_bloco_nao_tira_a_marca(self):
        # As formas que o latexdiff 1.4.0 deu em 2026-11-16 à listagem nova
        # com um \mintinline com delimitador acrescentado depois e antes
        # dela, no mesmo bloco: o código dele vai no \DIFadd, e a barra
        # invertida do \DIFadd não é delimitador.
        minted = "\\begin{minted}[]{js}\nf(1);\n\\end{minted}\n"
        for bloco in (
                "\\DIFaddbegin " + minted + "\\DIFadd{Use }\\mintinline{js}"
                "\\DIFadd{|h| aqui.\n}\n\n\\DIFaddend Texto dois.\n",
                "Texto um \\DIFaddbegin \\DIFadd{com }\\mintinline{js}"
                "\\DIFadd{|f(x)| aqui.\n}\n\n" + minted + "\\DIFaddend \n\nB.\n"):
            corpo = ld.listagens(DOC % bloco, self.pygments).split("\\begin{document}")[1]
            self.assertIn("\\DIFlstnova{DIFlst1}%", corpo, bloco)
            self.assertNotIn("\\begin{minted}", corpo, bloco)

    def test_minted_novo_sem_linha_ou_sem_lexer_fica_como_veio(self):
        vazia = "\\DIFaddbegin \\begin{minted}[]{js}\n\\end{minted}\n\\DIFaddend "
        self.assertEqual(ld.listagens(DOC % vazia, self.pygments), DOC % vazia)
        outra = vazia.replace("{js}\n", "{linguagem-que-nao-existe}\nx\n")
        erro = io.StringIO()
        with contextlib.redirect_stderr(erro):
            self.assertEqual(ld.listagens(DOC % outra, self.pygments), DOC % outra)
        self.assertIn("sem lexer", erro.getvalue())

    def test_listagem_nova_com_opcoes_fica_como_veio_e_avisa(self):
        nova = ("\\DIFaddbegin \\begin{minted}[firstnumber=5]{js}\n"
                "let a = 1;\n\\end{minted}\n\\DIFaddend ")
        erro = io.StringIO()
        with contextlib.redirect_stderr(erro):
            saida = ld.listagens(DOC % nova, self.pygments)
        self.assertEqual(saida, DOC % nova)
        self.assertIn("minted com opções; a listagem sai como o latexdiff a "
                      "deixou: let a = 1;", erro.getvalue())

    def test_recuo_que_aumentou_marca_mais(self):
        linhas = ld.comparar(["a {", "x;", "}"], ["a {", "  x;", "}"])
        self.assertEqual([l[6] for l in linhas], ["", "+", ""])
        # Na coluna do sinal, o do recuo maior, só na linha que mudou.
        get_lexer_by_name, formatador = self.pygments
        tok = ld.sintaxe(get_lexer_by_name("js"), "a {\n  x;\n}", 3)
        tex = ld.verbatim("DIFlst1", linhas, tok, tok, formatador)
        self.assertIn("{1}{1}{1}{}{32}{}%", tex)
        self.assertIn("{2}{2}{2}{\\DIFlstrecuomais}{32}{+}%", tex)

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

    def test_minted_sem_setminted_so_sem_a_lista_do_minted_3(self):
        with tempfile.TemporaryDirectory() as pasta:
            sty = Path(pasta) / "minted.sty"
            pedidos = mock.Mock(return_value=mock.Mock(stdout=f"{sty}\n"))
            with mock.patch.object(ld.shutil, "which", return_value="kpsewhich"), \
                    mock.patch.object(ld.subprocess, "run", pedidos):
                sty.write_text("\\csname minted@fvoptlist@global\\endcsname", encoding="utf-8")
                self.assertFalse(ld.minted_sem_setminted())
                sty.write_text("\\ProvidesPackage{minted}[2017/07/19 v2.5]", encoding="utf-8")
                self.assertTrue(ld.minted_sem_setminted())
            with mock.patch.object(ld.shutil, "which", return_value=None):
                self.assertFalse(ld.minted_sem_setminted())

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
        # A velha do primeiro par sai apagada, e a nova, nova; o par
        # seguinte se compara.
        self.assertIn("\\DIFlstapagada{DIFlst1}%", saida)
        self.assertIn("\\DIFaddbegin \\begingroup\n\\DIFlstnova{DIFlst2}%", saida)
        self.assertIn("\\endgroup%\n\\caption{Legenda nova}", saida)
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
        # A velha sai apagada, e a nova, nova, com o \listagemalvo de antes.
        outro = PAR.replace("\\begin{minted}[]{html}\n<html>",
                            "\\begin{minted}[]{xml}\n<html>")
        saida = ld.listagens(DOC % outro, self.pygments)
        self.assertIn("\\DIFlstapagada{DIFlst1}%", saida)
        self.assertIn("\\def\\listagemalvo{code:relogio}%DIF >\n"
                      "\\begingroup\n\\DIFlstnova{DIFlst2}%", saida)
        self.assertNotIn("\\begin{minted}", saida)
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
        # A folga abaixo da última linha, que a moldura desenha por
        # fora, a do fundo do minted mais a borda do pé, num \\kern que o
        # \\fonte não tira.
        self.assertIn("\\end{Verbatim}\n"
                      "\\kern\\csname DIFlst@folgav\\endcsname\n"
                      "\\endgroup%", corpo)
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

    def test_minted_de_exemplo_num_literal_do_fancyvrb_fica_como_veio(self):
        # A forma que o latexdiff 1.4.0 deu em 2026-11-15 ao BVerbatim
        # acrescentado com um minted de exemplo dentro.
        for ambiente in ("BVerbatim", "LVerbatim", "Verbatim*", "SaveVerbatim",
                         "SaveVerbatim*"):
            exemplo = ("A.\n\n\\DIFaddbegin \\begin{%s}\n\\begin{minted}{python}\n"
                       "x = 1\n\\end{minted}\n\\end{%s}\n\n\\DIFaddend B.\n"
                       % (ambiente, ambiente))
            tex = DOC % exemplo
            self.assertEqual(ld.listagens(tex, self.pygments), tex, ambiente)

    def test_espacos_depois_do_end_nao_tiram_a_marca(self):
        # As formas que o latexdiff 1.4.0 deu em 2026-11-15 à listagem nova
        # e ao par com espaços depois do \end{minted}, que ele mantém.
        nova = ("\\DIFaddbegin \\begin{minted}{js}\nx();\n\\end{minted}  \n"
                "\n\\DIFaddend B.\n")
        corpo = ld.listagens(DOC % nova, self.pygments).split("\\begin{document}")[1]
        self.assertIn("\\DIFlstnova{DIFlst1}%", corpo)
        self.assertNotIn("minted", corpo)
        par = ("\\DIFdelbegin %DIFDELCMD < \\begin{minted}{js}\n%DIFDELCMD < x();\n"
               "%DIFDELCMD < \\end{minted}  \n%DIFDELCMD < %%%\n"
               "\\DIFdelend \\DIFaddbegin \\begin{minted}{js}\ny();\n"
               "\\end{minted}  \n\\DIFaddend \n\nB.\n")
        corpo = ld.listagens(DOC % par, self.pygments).split("\\begin{document}")[1]
        self.assertIn("\\DIFlstinicio{DIFlst1}%", corpo)
        self.assertNotIn("minted", corpo)

    def test_end_recuado_nao_junta_as_duas_novas_do_par(self):
        # A forma que o latexdiff 1.4.0 deu em 2026-11-15 a uma listagem
        # trocada por duas, a primeira com o \end recuado: o par não engole
        # a segunda, e cada uma sai como listagem sem par.
        troca = (
            "\\DIFdelbegin %DIFDELCMD < \\begin{minted}{js}\n"
            "%DIFDELCMD < x();\n%DIFDELCMD < w();\n%DIFDELCMD < \\end{minted}\n"
            "%DIFDELCMD < %%%\n\\DIFdelend \\DIFaddbegin \\begin{minted}{js}\n"
            "x();\ny();\n  \\end{minted}\n\\begin{minted}{js}\nz();\n"
            "\\end{minted}\n\\DIFaddend \n\nB.\n")
        corpo = ld.listagens(DOC % troca, self.pygments).split("\\begin{document}")[1]
        self.assertNotIn("DIFlstinicio", corpo)
        self.assertNotIn("DIFPYZbs", corpo)
        self.assertNotIn("minted", corpo)
        self.assertIn("\\DIFlstapagada{DIFlst1}%", corpo)
        self.assertIn("\\DIFlstnova{DIFlst2}%", corpo)
        self.assertIn("\\DIFlstnova{DIFlst3}%", corpo)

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


# A forma que o latexdiff 1.4.0 deu em 2026-11-17 à listagem apagada com
# duas linhas vazias seguidas, que ele junta numa.
LACO = r"""\DIFdelbegin %DIFDELCMD < \begin{listing}[htbp]
%DIFDELCMD < %%%
%DIFDELCMD < \caption{%
{%DIFAUXCMD
%DIFDELCMD < \label{code:laco}%%%
\DIFdel{O laço.}}
%DIFAUXCMD
%DIFDELCMD < \begin{minted}[]{python}
%DIFDELCMD < x = 1
%DIFDELCMD <

%DIFDELCMD < y = 2
%DIFDELCMD < \end{minted}
%DIFDELCMD < \end{listing}
%DIFDELCMD < %%%
\DIFdelend Texto dois.
"""

LACO_VELHO = """\\begin{listing}[htbp]
\\caption{\\label{code:laco}O laço.}
\\begin{minted}[]{python}
x = 1


y = 2
\\end{minted}
\\end{listing}
"""


class DaFonte(unittest.TestCase):
    """As linhas velhas lidas no .tex velho, pelo \\label do float."""

    setUpClass = classmethod(Listagens.setUpClass.__func__)
    pygments = Listagens.pygments

    def velho(self, capitulo):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        Path(pasta.name, "tcc.tex").write_text(capitulo)
        return pasta.name

    def numeros(self, corpo, velho=None):
        saida = ld.listagens(DOC % corpo, self.pygments, velho)
        return [k for k in range(1, 6) if f"{{{k}}}{{{k}}}{{}}{{-}}" in saida]

    def test_linhas_vazias_seguidas_voltam(self):
        self.assertEqual(self.numeros(LACO, self.velho(LACO_VELHO)), [1, 2, 3, 4])

    def test_linhas_vazias_seguidas_voltam_na_listagem_corrida(self):
        # A listagemcorrida do texto/latex/src_code.sty, fora do float,
        # com o \captionof que o ox-latex escreve.
        def corrida(tex):
            return (tex.replace("\\begin{listing}[htbp]", "\\begin{listagemcorrida}")
                    .replace("\\end{listing}", "\\end{listagemcorrida}")
                    .replace("\\caption{", "\\captionof{listing}{"))
        self.assertEqual(self.numeros(corrida(LACO), self.velho(corrida(LACO_VELHO))),
                         [1, 2, 3, 4])

    def test_sem_o_velho_ficam_as_do_comentario(self):
        self.assertEqual(self.numeros(LACO), [1, 2, 3])

    def test_outras_linhas_ficam_com_o_comentario(self):
        for velho in (LACO_VELHO.replace("y = 2", "y = 3"),
                      LACO_VELHO.replace("{python}", "{ruby}"),
                      LACO_VELHO + LACO_VELHO):
            self.assertEqual(self.numeros(LACO, self.velho(velho)), [1, 2, 3], velho)

    def test_velha_do_par(self):
        par = PAR.replace("%DIFDELCMD <       let n = 0;\n%DIFDELCMD <\n",
                          "%DIFDELCMD <       let n = 0;\n%DIFDELCMD < \n\n")
        velho = self.velho(
            "\\begin{listing}[htbp]\n\\caption{\\label{code:relogio}O relógio.}\n"
            "\\begin{minted}[]{html}\n<html>\n  <script>\n"
            "    function loader() {\n      let n = 0;\n\n\n      tick(n);\n"
            "    }\n  </script>\n</html>\n\\end{minted}\n\\end{listing}\n")
        sem = ld.listagens(DOC % par, self.pygments)
        com = ld.listagens(DOC % par, self.pygments, velho)
        self.assertNotIn("DIFlst@linha\\endcsname{11}{", sem)
        self.assertIn("DIFlst@linha\\endcsname{11}{10}", com)

    def test_velha_da_coluna_de_um_par_lado_a_lado(self):
        # O float do ladoalado tem dois minted: a velha da coluna (b) é o
        # segundo do float velho.
        abre = ("\\begin{ladoalado}[2]\n\\colunadecodigo[code:a]{Antes}\n"
                "\\begin{minted}[]{html}\n<p>a</p>\n\\end{minted}\n"
                "\\colunadecodigo[code:b]{Depois}\n")
        legenda = "\\caption{\\label{code:relogio}O relógio.}\n"
        par = (PAR.replace("%DIFDELCMD <       let n = 0;\n%DIFDELCMD <\n",
                           "%DIFDELCMD <       let n = 0;\n%DIFDELCMD < \n\n")
                  .replace(legenda, legenda + abre)
                  .replace("\\DIFaddend {\\centering", "\\DIFaddend \\end{ladoalado}\n{\\centering"))
        velho = self.velho(
            "\\begin{listing}[htbp]\n" + legenda + abre
            + "\\begin{minted}[]{html}\n<html>\n  <script>\n"
            "    function loader() {\n      let n = 0;\n\n\n      tick(n);\n"
            "    }\n  </script>\n</html>\n\\end{minted}\n\\end{ladoalado}\n"
            "\\end{listing}\n")
        com = ld.listagens(DOC % par, self.pygments, velho)
        self.assertIn("\\colunadecodigo[code:b]{Depois}", com)
        self.assertIn("DIFlst@linha\\endcsname{11}{10}", com)
        # Com o título da coluna (a) mudado, o latexdiff escreve o
        # \colunadecodigo velho apagado e o novo: a coluna velha conta só o
        # apagado, e a (b) continua a segunda.
        mudado = par.replace(
            "\\colunadecodigo[code:a]{Antes}\n",
            "\\DIFdelbegin %DIFDELCMD < \\colunadecodigo[code:a]{Antes}\n"
            "%DIFDELCMD < %%%\n\\DIFdelend \\DIFaddbegin \\colunadecodigo[code:a]{Antes, novo}\n"
            "\\DIFaddend ", 1)
        self.assertNotEqual(mudado, par)
        com = ld.listagens(DOC % mudado, self.pygments, velho)
        self.assertIn("DIFlst@linha\\endcsname{11}{10}", com)


if __name__ == "__main__":
    unittest.main()
