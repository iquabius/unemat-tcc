#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Testes do bin/movida-no-latexdiff.py, sem o latexdiff nem o LaTeX: os
floats vêm da forma que o bin/latexdiff-tcc.sh lhes deu em 2026-11-16,
antes deste filtro, num article com uma figura, uma listagem e uma tabela
que passaram do começo do texto ao fim, reduzidos ao que o filtro lê. A
aba compilada, com as páginas e o link, e a legenda do lugar velho
estão no Movidas e no MovidasComCaption do bin/test_latexdiff_tcc.py.

    python3 -m unittest discover -s bin -p 'test_*.py'
"""
import importlib.util
import unittest
from pathlib import Path

import git_isolado  # noqa: F401, tira do ambiente o repositório herdado

SCRIPT = Path(__file__).with_name("movida-no-latexdiff.py")
spec = importlib.util.spec_from_file_location("movida_no_latexdiff", SCRIPT)
md = importlib.util.module_from_spec(spec)
spec.loader.exec_module(md)
# O PICTUREENV do bin/latexdiff-tcc.sh, sem o PICTUREENV= da frente.
PICT = r"(?:picture|DIFnomarkup|minted|tikzpicture)[\w\d*@]*"


def figura_apagada(rotulo="fig:a"):
    return (r"""\DIFdelbegin %DIFDELCMD < \begin{figure}[htbp]
%DIFDELCMD < %%%
%DIFDELCMD < \caption{%
{%DIFAUXCMD
%DIFDELCMD < \label{""" + rotulo + r"""}%%%
\DIFdelFL{A figura A.}}
%DIFAUXCMD
%DIFDELCMD < \centering
{\ifmmode\else\endgraf\centering\fi
\begin{tikzpicture}[DIFdelfigura=figura apagada]
\node[draw] {Estado A};
\end{tikzpicture}\ifmmode\else\endgraf\fi}
%DIFDELCMD < \end{figure}
""")


def figura_nova(rotulo="fig:a"):
    return (r"""\begin{figure}[htbp]
\caption{\label{""" + rotulo + r"""}\DIFaddFL{A figura A.}}
\centering
\begin{tikzpicture}[DIFaddfigura=figura nova]
\node[draw] {Estado A};
\end{tikzpicture}
\end{figure}
""")


LISTAGEM_APAGADA = r"""%DIFDELCMD < \begin{listing}[htbp]
%DIFDELCMD < %%%
%DIFDELCMD < \caption{%
{%DIFAUXCMD
%DIFDELCMD < \label{code:a}%%%
\DIFdel{A listagem A.}}
%DIFAUXCMD
\begingroup
\DIFlstapagada{DIFlst1}%
\begin{Verbatim}[commandchars=\\\{\}]
\DIFPY{k+kd}{const}
\end{Verbatim}
\endgroup%
%DIFDELCMD < \end{listing}
"""

LISTAGEM_NOVA = r"""\begin{listing}[htbp]
\caption{\label{code:a}\DIFadd{A listagem A.}}
\begingroup
\DIFlstnova{DIFlst2}%
\begin{Verbatim}[commandchars=\\\{\}]
\DIFPY{k+kd}{const}
\end{Verbatim}
\endgroup%
\end{listing}
"""

TABELA_APAGADA = r"""%DIFDELCMD < \begin{table}[htbp]
%DIFDELCMD < %%%
%DIFDELCMD < \caption{%
{%DIFAUXCMD
%DIFDELCMD < \label{tab:a}%%%
\DIFdelFL{A tabela A.}}
%DIFAUXCMD
%DIFDELCMD < \centering
{\DIFmolduraflutuafalse\DIFmolduradatabela{DIFmolduraapagada}{tabela apagada}{%
\begin{tabular}{ll}
\DIFdelFL{a }& \DIFdelFL{b }\\
\end{tabular}}}%
%DIFDELCMD < \end{table}
"""

TABELA_NOVA = r"""\begin{table}[htbp]
\caption{\label{tab:a}\DIFaddFL{A tabela A.}}
\centering
\DIFmolduradatabela{DIFmolduranova}{tabela nova}{%
\begin{tabular}{ll}
\DIFaddFL{a }& \DIFaddFL{b }\\
\end{tabular}}%
\end{table}
"""


def documento(apagado, acrescentado):
    return ("\\documentclass{article}\n\\begin{document}\nTexto um.\n\n"
            + apagado + "\\DIFdelend Texto dois.\n\n\\clearpage\nTexto tres.\n\n"
            "\\DIFaddbegin " + acrescentado + "\\DIFaddend\\end{document}\n")


class Movidas(unittest.TestCase):
    def test_as_tres_nos_dois_lugares(self):
        saida = md.movidas(documento(
            figura_apagada() + LISTAGEM_APAGADA + TABELA_APAGADA,
            figura_nova() + LISTAGEM_NOVA + TABELA_NOVA), PICT)
        for antes, lado, tipo, rotulo in (
                ("\\begin{tikzpicture}[DIFdelfigura", "velha", "figura", "fig:a"),
                ("\\DIFlstapagada{", "velha", "listagem", "code:a"),
                ("\\DIFmolduradatabela{DIFmolduraapagada}", "velha", "tabela", "tab:a"),
                ("\\begin{tikzpicture}[DIFaddfigura", "nova", "figura", "fig:a"),
                ("\\DIFlstnova{", "nova", "listagem", "code:a"),
                ("\\DIFmolduradatabela{DIFmolduranova}", "nova", "tabela", "tab:a")):
            with self.subTest(marca=antes):
                self.assertIn("\\DIFmovida{%s}{%s}{%s}%s" % (lado, tipo, rotulo, antes),
                              saida)
        self.assertEqual(saida.count("\\DIFmovida{"), 6)

    def test_legenda_no_lugar_velho(self):
        saida = md.movidas(documento(
            figura_apagada() + LISTAGEM_APAGADA + TABELA_APAGADA,
            figura_nova() + LISTAGEM_NOVA + TABELA_NOVA), PICT)
        for tipo, rotulo in (("figure", "fig:a"), ("listing", "code:a"),
                             ("table", "tab:a")):
            with self.subTest(tipo=tipo):
                self.assertIn("\\caption{%%\n\\DIFmovidalegenda{%s}{%s}{%%DIFAUXCMD\n"
                              "%%DIFDELCMD < \\label{%s}" % (tipo, rotulo, rotulo), saida)
        self.assertEqual(saida.count("\\DIFmovidalegenda"), 3)

    def test_fim_depois_do_float_velho(self):
        saida = md.movidas(documento(
            figura_apagada() + LISTAGEM_APAGADA + TABELA_APAGADA,
            figura_nova() + LISTAGEM_NOVA + TABELA_NOVA), PICT)
        for tipo in ("figure", "listing", "table"):
            with self.subTest(tipo=tipo):
                # O "Texto um." e a linha em branco antes do bloco: na
                # versão nova, o "Texto dois." abre outro parágrafo. O fim
                # fica depois do \end, só com comentários no meio, e antes
                # do float seguinte.
                self.assertRegex(saida, r"%%DIFDELCMD < \\end\{%s\}\n(?:%%[^\n]*\n)*"
                                 r"\\DIFmovidafim\\par\n(?:%%[^\n]*\n)*"
                                 r"(?:%%DIFDELCMD < \\begin|\\DIFdelend)" % tipo)
        self.assertEqual(saida.count("\\DIFmovidafim"), 3)

    def lugar_velho(self, antes, depois):
        """O .tex com a listagem apagada num bloco, entre o texto de
        antes e o de depois, e a nova no fim."""
        return ("\\documentclass{article}\n\\begin{document}\n" + antes
                + "\\DIFdelbegin " + LISTAGEM_APAGADA + depois
                + "\n\n\\clearpage\nTexto tres.\n\n\\DIFaddbegin " + LISTAGEM_NOVA
                + "\\DIFaddend\\end{document}\n")

    def test_fim_com_paragrafo_novo_fecha_o_paragrafo(self):
        # A linha em branco fora do bloco apagado, antes ou depois dele,
        # é da versão nova: o parágrafo novo leva o \par, que desfaz o
        # \@doendpe.
        for antes, depois in (
                ("Texto um.\n\n", "%DIFDELCMD < \n\\ifhmode\\DIFdel{\\P}\\ \\fi\n"
                                  "%\n%DIFDELCMD < %%%\n\\DIFdelend Texto dois."),
                ("Texto um.\n", "%DIFDELCMD < %%%\n\\DIFdelend \n\nTexto dois.")):
            with self.subTest(antes=antes, depois=depois):
                saida = md.movidas(self.lugar_velho(antes, depois), PICT)
                self.assertIn("\\DIFmovidafim\\par\n", saida)

    def test_par_na_linha_em_branco_depois_do_texto_apagado(self):
        # O texto apagado depois da ilustração continua, na versão
        # velha, o parágrafo dela: sai sem recuo, e o \par do parágrafo
        # novo vai na linha em branco depois do \DIFdelend. Com a linha
        # em branco antes do \DIFdelbegin, o parágrafo novo começa antes
        # da ilustração, e o \par vai junto do \DIFmovidafim.
        depois = "%DIFDELCMD < %%%\n\\DIFdel{Velho.}\n\\DIFdelend \n\nTexto dois."
        saida = md.movidas(self.lugar_velho("Texto um.\n", depois), PICT)
        self.assertIn("%DIFDELCMD < %%%\n\\DIFmovidafim\n\\DIFdel{Velho.}\n"
                      "\\DIFdelend \n\\par\n\nTexto dois.", saida)
        saida = md.movidas(self.lugar_velho("Texto um.\n\n", depois), PICT)
        self.assertIn("%DIFDELCMD < %%%\n\\DIFmovidafim\\par\n\\DIFdel{Velho.}\n"
                      "\\DIFdelend \n\nTexto dois.", saida)
        self.assertNotIn("\\par\n\n", saida)
        # Outro bloco apagado entre o \DIFdelend e a linha em branco é da
        # versão velha: o \par vai na linha em branco depois dele.
        depois = ("%DIFDELCMD < %%%\n\\DIFdel{Velho.}\n\\DIFdelend \n"
                  "\\DIFdelbegin \\DIFdel{velho}\\DIFdelend\n\nTexto dois.")
        saida = md.movidas(self.lugar_velho("Texto um.\n", depois), PICT)
        self.assertIn("\\DIFmovidafim\n\\DIFdel{Velho.}\n\\DIFdelend \n\\DIFdelbegin "
                      "\\DIFdel{velho}\\DIFdelend\n\\par\n\nTexto dois.", saida)

    def test_fim_sem_linha_em_branco_continua_o_paragrafo(self):
        # A linha em branco de dentro do bloco é da versão velha: a nova
        # continua o parágrafo, sem o \par.
        for depois in ("%DIFDELCMD < \n\\ifhmode\\DIFdel{\\P}\\ \\fi\n"
                       "%\n%DIFDELCMD < %%%\n\\DIFdelend Texto dois.",
                       "%DIFDELCMD < %%%\n\\DIFdelend Texto dois."):
            with self.subTest(depois=depois):
                saida = md.movidas(self.lugar_velho("Texto um.\n", depois), PICT)
                self.assertIn("\\DIFmovidafim\n", saida)
                self.assertNotIn("\\DIFmovidafim\\par", saida)

    def test_fim_antes_do_texto_seguinte(self):
        # O ¶ do bin/marcar-quebras.py só sai em modo horizontal: depois
        # do \par do \DIFmovidafim, ele sumiria. O fim vai antes do
        # texto seguinte, da linha em branco ou do float seguinte,
        # depois das linhas sem texto: os comentários, o ¶ da quebra
        # removida ou acrescentada e as marcas de bloco.
        removida = "\\ifhmode\\DIFdel{\\P}\\ \\fi\n"
        acrescentada = "\\DIFdelend \\DIFaddbegin \\ifhmode\\DIFadd{\\P}\\fi\n"
        for antes, depois, esperado in (
                ("Texto um.\n\n", "%DIFDELCMD < \n" + removida
                 + "%\n%DIFDELCMD < %%%\n\\DIFdelend Texto dois.",
                 removida + "%\n%DIFDELCMD < %%%\n\\DIFmovidafim\\par\n\\DIFdelend Texto"),
                ("Texto um.\n", "%DIFDELCMD < \n" + removida
                 + "%\n%DIFDELCMD < %%%\n\\DIFdelend Texto dois.",
                 removida + "%\n%DIFDELCMD < %%%\n\\DIFmovidafim\n\\DIFdelend Texto"),
                ("Texto um.\n", "%DIFDELCMD < %%%\n" + acrescentada
                 + "\n\\DIFaddend Texto dois.",
                 acrescentada + "\\DIFmovidafim\\par\n\n\\DIFaddend Texto"),
                ("Texto um.\n", "%DIFDELCMD < % nota\n%DIFDELCMD < \n" + removida
                 + "%\n\\DIFdelend Texto dois.",
                 removida + "%\n\\DIFmovidafim\n\\DIFdelend Texto")):
            with self.subTest(depois=depois):
                saida = md.movidas(self.lugar_velho(antes, depois), PICT)
                self.assertIn(esperado, saida)
                self.assertEqual(saida.count("\\DIFmovidafim"), 1)

    def test_fim_com_outro_bloco_apagado_entre_eles(self):
        # O texto de outro bloco apagado é da versão velha: entre ele e o
        # da ilustração, a linha em branco de fora é da nova, e a de
        # dentro dele não conta.
        apagado = "\\DIFdelbegin \\DIFdel{velho}\\DIFdelend\n"
        depois = "%DIFDELCMD < %%%\n\\DIFdelend Texto dois."
        for antes, par in (
                ("Texto um.\n\n" + apagado, True),
                ("Texto um.\n" + apagado + "\n", True),
                ("Texto um.\n" + apagado, False),
                ("Texto um.\n\\DIFdelbegin \\DIFdel{velho}\n\n%DIFDELCMD < %%%\n"
                 "\\DIFdelend\n", False)):
            with self.subTest(antes=antes):
                saida = md.movidas(self.lugar_velho(antes, depois), PICT)
                self.assertIn("\\DIFmovidafim\\par\n" if par else "\\DIFmovidafim\n",
                              saida)
                if not par:
                    self.assertNotIn("\\DIFmovidafim\\par", saida)

    def test_fim_sem_par_fica_de_fora(self):
        saida = md.movidas(documento(LISTAGEM_APAGADA, TABELA_NOVA), PICT)
        self.assertNotIn("\\DIFmovidafim", saida)

    def test_legenda_depois_do_conteudo(self):
        legenda = ("%DIFDELCMD < \\caption{%\n{%DIFAUXCMD\n"
                   "%DIFDELCMD < \\label{code:a}%%%\n\\DIFdel{A listagem A.}}\n%DIFAUXCMD\n")
        apagada = LISTAGEM_APAGADA.replace(legenda, "").replace(
            "%DIFDELCMD < \\end{listing}", legenda + "%DIFDELCMD < \\end{listing}")
        saida = md.movidas(documento(apagada, LISTAGEM_NOVA), PICT)
        self.assertIn("\\DIFmovidalegenda{listing}{code:a}{%DIFAUXCMD", saida)

    def test_legenda_sem_par_fica_como_esta(self):
        saida = md.movidas(documento(LISTAGEM_APAGADA, TABELA_NOVA), PICT)
        self.assertNotIn("\\DIFmovidalegenda", saida)

    def test_legenda_com_o_rotulo_fora_dela(self):
        # O \label fora da legenda: o número sai do rótulo do par.
        apagada = LISTAGEM_APAGADA.replace("%DIFDELCMD < \\label{code:a}%%%\n", "")
        apagada = apagada.replace("\\begingroup\n", "\\label{code:a}\\begingroup\n")
        saida = md.movidas(documento(apagada, LISTAGEM_NOVA), PICT)
        self.assertIn("\\DIFmovidalegenda{listing}{code:a}{%DIFAUXCMD\n\\DIFdel{", saida)

    def test_legenda_em_outra_forma_fica_como_esta(self):
        # O \caption com o título curto, que o latexdiff escreve de outro
        # jeito, fica como ele o deixou.
        apagada = LISTAGEM_APAGADA.replace("\\caption{%\n{%DIFAUXCMD",
                                           "\\caption[A.]{%\n{%DIFAUXCMD")
        saida = md.movidas(documento(apagada, LISTAGEM_NOVA), PICT)
        self.assertIn("\\DIFmovida{velha}{listagem}{code:a}", saida)
        self.assertNotIn("\\DIFmovidalegenda", saida)

    def test_tipos_diferentes_nao_formam_par(self):
        nova = TABELA_NOVA.replace("tab:a", "fig:a")
        tex = documento(figura_apagada(), nova)
        self.assertEqual(md.movidas(tex, PICT), tex)

    def test_rotulos_diferentes_nao_formam_par(self):
        tex = documento(figura_apagada("fig:a"), figura_nova("fig:b"))
        self.assertEqual(md.movidas(tex, PICT), tex)

    def test_so_apagada_ou_so_nova_fica_como_esta(self):
        for tex in (documento(figura_apagada(), ""), documento("", figura_nova())):
            with self.subTest():
                self.assertEqual(md.movidas(tex, PICT), tex)

    def test_rotulo_repetido_num_lado_nao_forma_par(self):
        tex = documento(figura_apagada() + figura_apagada(), figura_nova())
        self.assertEqual(md.movidas(tex, PICT), tex)

    def test_float_com_duas_marcas_fica_de_fora(self):
        dupla = figura_nova().replace(
            "\\end{figure}",
            "\\begin{tikzpicture}[DIFaddfigura=figura nova]\n\\end{tikzpicture}\n"
            "\\end{figure}")
        tex = documento(figura_apagada(), dupla)
        self.assertEqual(md.movidas(tex, PICT), tex)

    def test_marca_comentada_nao_conta(self):
        comentada = figura_apagada().replace(
            "\\begin{tikzpicture}[DIFdelfigura", "% \\begin{tikzpicture}[DIFdelfigura")
        tex = documento(comentada, figura_nova())
        self.assertEqual(md.movidas(tex, PICT), tex)

    def test_marca_fora_de_float_fica_de_fora(self):
        solta = ("{\\ifmmode\\else\\endgraf\\centering\\fi\n"
                 "\\begin{tikzpicture}[DIFdelfigura=figura apagada]\n"
                 "\\end{tikzpicture}\\ifmmode\\else\\endgraf\\fi}\n")
        tex = documento(solta, figura_nova())
        self.assertEqual(md.movidas(tex, PICT), tex)

    def test_end_num_comentario_nao_fecha_o_float(self):
        nova = figura_nova().replace(
            "\\centering\n", "\\centering\n% exemplo: \\end{figure}\n")
        saida = md.movidas(documento(figura_apagada(), nova), PICT)
        self.assertEqual(saida.count("\\DIFmovida{"), 2)

    def test_exemplo_literal_fica_como_esta(self):
        tex = documento("", "\\begin{verbatim}\n" + figura_apagada()
                        + figura_nova() + "\\end{verbatim}\n")
        self.assertEqual(md.movidas(tex, PICT), tex)

    def test_apagada_e_nova_no_mesmo_lugar_nao_sao_movidas(self):
        tex = ("\\documentclass{article}\n\\begin{document}\nTexto.\n\n"
               + LISTAGEM_APAGADA.replace("%DIFDELCMD < \\begin{listing}",
                                          "\\DIFdelbegin %DIFDELCMD < \\begin{listing}")
               + "\\DIFdelend \\DIFaddbegin " + LISTAGEM_NOVA
               + "\\ifhmode\\DIFadd{\\P}\\fi\n\\DIFaddend Fim.\n\\end{document}\n")
        self.assertEqual(md.movidas(tex, PICT), tex)

    def test_quebra_levada_pelo_marcar_quebras_nao_as_torna_movidas(self):
        # Entre a figura apagada e a nova, um parágrafo apagado inteiro,
        # cuja linha em branco mantida o bin/marcar-quebras.py troca pelo
        # ANTES e cuja última quebra apagada, pelo FIM: o ANTES fica fora
        # dos blocos, mas é marca do filtro, e não o texto de antes; o FIM
        # fica dentro do bloco apagado.
        quebras = md.sd.script("marcar-quebras")
        tex = ("\\documentclass{article}\n\\begin{document}\nTexto.\n\n"
               "\\DIFdelbegin " + figura_apagada()
               + "\\DIFdelend \\DIFaddbegin \\DIFadd{Novo.}\\DIFaddend\n"
               + quebras.ANTES + "%\n\\DIFdelbegin \\DIFdel{Velho.}\n%DIFDELCMD < \n"
               + quebras.FIM + "%DIFDELCMD < %%%\n\\DIFdelend \\DIFaddbegin "
               + figura_nova() + "\\DIFaddend Fim.\n\\end{document}\n")
        self.assertEqual(md.movidas(tex, PICT).count("\\DIFmovida{"), 0)

    def test_frase_reescrita_entre_as_duas_nao_as_torna_movidas(self):
        # A frase ao lado da listagem mudou no mesmo bloco do latexdiff,
        # com a casca do \emph e do \section fora do \DIFdel, como o
        # latexdiff 1.4.0 a escreve: nada do texto de antes separa os dois
        # floats.
        tex = ("\\documentclass{article}\n\\begin{document}\nTexto.\n\n"
               "\\DIFdelbegin " + LISTAGEM_APAGADA
               + "\\DIFdel{Frase }\\emph{\\DIFdel{velha}} %DIFAUXCMD\n"
               "\\section{\\DIFdel{Velha}}\\addtocounter{section}{-1}"
               " %DIFAUXCMD\n\\DIFdelend \\DIFaddbegin "
               + LISTAGEM_NOVA + "\\DIFadd{Frase nova.}\n"
               "\\ifhmode\\DIFadd{\\P}\\fi\n\\DIFaddend Fim.\n\\end{document}\n")
        self.assertEqual(md.movidas(tex, PICT), tex)

    def test_duas_trocadas_em_sequencia_nao_sao_movidas(self):
        # As tabelas A e B trocadas inteiras, na mesma ordem e no mesmo
        # lugar: entre a velha e a nova de cada uma há a outra, mas tudo
        # dentro dos blocos mudados.
        def b(t):
            return t.replace("tab:a", "tab:b").replace("tabela A", "tabela B")
        tex = ("\\documentclass{article}\n\\begin{document}\nTexto.\n\n"
               "\\DIFdelbegin " + TABELA_APAGADA + b(TABELA_APAGADA)
               + "\\DIFdelend \\DIFaddbegin " + TABELA_NOVA + b(TABELA_NOVA)
               + "\\DIFaddend Fim.\n\\end{document}\n")
        self.assertEqual(md.movidas(tex, PICT), tex)

    def test_marca_de_bloco_num_literal_nao_abre_bloco(self):
        # O \DIFaddbegin num \verb do texto apagado não é marca do
        # latexdiff e não troca o começo do bloco apagado.
        tex = ("\\documentclass{article}\n\\begin{document}\nTexto.\n\n"
               "\\DIFdelbegin " + LISTAGEM_APAGADA
               + "\\DIFdel{Use }\\verb|\\DIFaddbegin| %DIFAUXCMD\n"
               "\\DIFdelend \\DIFaddbegin " + LISTAGEM_NOVA
               + "\\DIFaddend Fim.\n\\end{document}\n")
        self.assertEqual(md.movidas(tex, PICT), tex)

    def test_texto_que_ficou_entre_as_duas_as_torna_movidas(self):
        tex = ("\\documentclass{article}\n\\begin{document}\n"
               "\\DIFdelbegin " + LISTAGEM_APAGADA
               + "\\DIFdel{Frase velha.}\\DIFdelend Texto que ficou.\n\n"
               "\\DIFaddbegin " + LISTAGEM_NOVA
               + "\\DIFaddend Fim.\n\\end{document}\n")
        self.assertEqual(md.movidas(tex, PICT).count("\\DIFmovida{"), 2)

    def test_float_que_continua_so_troca_as_abas(self):
        # No float que continua, a figura fig:x sai para longe e a fig:y
        # vem de longe: as duas saem movidas, mas a legenda e o fim do
        # float vivo não são de nenhuma delas. Só o float apagado inteiro
        # da fig:y, longe dali, ganha a legenda e o fim.
        lugar = r"""\begin{figure}[htbp]
\caption{\DIFdelbeginFL %DIFDELCMD < \label{fig:x}%%%
\DIFdelendFL \DIFaddbeginFL \label{fig:y}\DIFaddendFL A.}
\DIFdelbeginFL
\begin{tikzpicture}[DIFdelfigura=figura apagada]
\node {X};
\end{tikzpicture}
\DIFdelendFL \DIFaddbeginFL
\begin{tikzpicture}[DIFaddfigura=figura nova]
\node {Y};
\end{tikzpicture}
\DIFaddendFL
\end{figure}
"""
        tex = ("\\documentclass{article}\n\\begin{document}\nTexto um.\n\n" + lugar
               + "Texto dois.\n\n\\DIFdelbegin " + figura_apagada("fig:y")
               + "\\DIFdelend Texto tres.\n\n\\DIFaddbegin " + figura_nova("fig:x")
               + "\\DIFaddend\\end{document}\n")
        saida = md.movidas(tex, PICT)
        for lado, rotulo, figura in (("velha", "fig:x", "del"), ("nova", "fig:y", "add"),
                                     ("velha", "fig:y", "del"), ("nova", "fig:x", "add")):
            with self.subTest(lado=lado, rotulo=rotulo):
                self.assertIn("\\DIFmovida{%s}{figura}{%s}\\begin{tikzpicture}[DIF%sfigura"
                              % (lado, rotulo, figura), saida)
        vivo, longe = saida.split("Texto dois.")
        self.assertNotIn("\\DIFmovidalegenda", vivo)
        self.assertNotIn("\\DIFmovidafim", vivo)
        self.assertEqual(saida.count("\\DIFmovidalegenda{figure}{fig:y}"), 1)
        self.assertEqual(saida.count("\\DIFmovidalegenda"), 1)
        self.assertRegex(longe, r"%DIFDELCMD < \\end\{figure\}\n(?:%[^\n]*\n)*\\DIFmovidafim")
        self.assertEqual(saida.count("\\DIFmovidafim"), 1)

    def test_float_apagado_sob_um_vivo_so_troca_as_abas(self):
        # A listagem code:y sai para longe, e no lugar dela fica outro
        # float: o listing* que vira listing, com o \begin e o \end
        # apagados e outros acrescentados, ou o \begin apagado com o \end
        # que fica. O float velho não sai inteiro, e a legenda e o fim
        # não são da listagem movida: só as abas mudam.
        comum = r"""\caption{\DIFdelbegin %DIFDELCMD < \label{code:y}%%%
\DIFdelend \DIFaddbegin \label{code:w}\DIFaddend A.}
\DIFdelbegin \begingroup
\DIFlstapagada{DIFlst1}%
\endgroup%
\DIFdelend \DIFaddbegin \begingroup
\DIFlstnova{DIFlst2}%
\endgroup%
\DIFaddend \fonte{Autor}
"""
        estrela = (r"""\DIFdelbegin %DIFDELCMD < \begin{listing*}[htbp]
%DIFDELCMD < %%%
\DIFdelend \DIFaddbegin \begin{listing}[h]
\DIFaddend """ + comum + r"""\DIFdelbegin %DIFDELCMD < \end{listing*}
%DIFDELCMD < %%%
\DIFdelend \DIFaddbegin \end{listing}
\DIFaddend
""")
        fim_que_fica = (r"""\DIFdelbegin %DIFDELCMD < \begin{listing}[htbp]
%DIFDELCMD < %%%
\DIFdelend """ + comum + "\\end{listing}\n")
        for nome, lugar in (("listing*", estrela), ("fim que fica", fim_que_fica)):
            with self.subTest(lugar=nome):
                tex = ("\\documentclass{article}\n\\begin{document}\nTexto um.\n\n" + lugar
                       + "Texto dois.\n\n\\DIFaddbegin "
                       + LISTAGEM_NOVA.replace("code:a", "code:y").replace("DIFlst2", "DIFlst4")
                       + "\\DIFaddend\\end{document}\n")
                saida = md.movidas(tex, PICT)
                self.assertIn("\\DIFmovida{velha}{listagem}{code:y}\\DIFlstapagada{DIFlst1}",
                              saida)
                self.assertIn("\\DIFmovida{nova}{listagem}{code:y}\\DIFlstnova{DIFlst4}",
                              saida)
                self.assertNotIn("\\DIFmovidalegenda", saida)
                self.assertNotIn("\\DIFmovidafim", saida)

    def test_texto_label_depois_de_uma_quebra_nao_e_rotulo(self):
        # O float vivo perdeu o \label, e a legenda ficou com a quebra \\
        # seguida da palavra label: não é o \label que casaria a listagem
        # nova com a apagada code:b, longe dali.
        vivo = r"""\begin{listing}[htbp]
\caption{\DIFdelbegin %DIFDELCMD < \label{code:a}%%%
\DIFdelend A\\label{code:b} O.}
\begingroup
\DIFlstnova{DIFlst2}%
\endgroup%
\end{listing}
"""
        tex = ("\\documentclass{article}\n\\begin{document}\nTexto um.\n\n" + vivo
               + "Texto dois.\n\n\\clearpage\n\\DIFdelbegin "
               + LISTAGEM_APAGADA.replace("code:a", "code:b")
               + "\\DIFdelend Texto tres.\n\\end{document}\n")
        self.assertEqual(md.movidas(tex, PICT), tex)

    def test_texto_da_marca_depois_de_uma_quebra_nao_e_marca(self):
        # A legenda com a quebra \\ seguida da palavra DIFlstnova não tem a
        # marca de uma listagem nova: o float vivo code:a, sem listagem
        # mudada, não casa com a apagada code:a, longe dali.
        vivo = r"""\begin{listing}[htbp]
\caption{\label{code:a}A\\DIFlstnova{x} O.}
\end{listing}
"""
        tex = ("\\documentclass{article}\n\\begin{document}\nTexto um.\n\n" + vivo
               + "Texto dois.\n\n\\clearpage\n\\DIFdelbegin " + LISTAGEM_APAGADA
               + "\\DIFdelend Texto tres.\n\\end{document}\n")
        self.assertEqual(md.movidas(tex, PICT), tex)

    def test_texto_da_marca_no_float_com_uma_marca_do_outro_lado(self):
        # O float que continua perdeu a listagem code:a, que foi para longe,
        # e ganhou o rótulo code:b; a legenda tem, nas duas versões, a quebra
        # \\ seguida da palavra DIFlstnova. A apagada casa com a code:a nova;
        # o texto da legenda não casa com a apagada code:b.
        vivo = r"""\begin{listing}[htbp]
\caption{\DIFdelbegin %DIFDELCMD < \label{code:a}%%%
\DIFdelend \DIFaddbegin \label{code:b}\DIFaddend A\\DIFlstnova{x} O.}
\DIFdelbegin
\begingroup
\DIFlstapagada{DIFlst1}%
\endgroup%
\DIFdelend
\end{listing}
"""
        tex = ("\\documentclass{article}\n\\begin{document}\nTexto um.\n\n" + vivo
               + "Texto dois.\n\n\\clearpage\n\\DIFdelbegin "
               + LISTAGEM_APAGADA.replace("code:a", "code:b")
               + "\\DIFdelend Texto tres.\n\n\\DIFaddbegin " + LISTAGEM_NOVA
               + "\\DIFaddend\\end{document}\n")
        saida = md.movidas(tex, PICT)
        self.assertIn("\\DIFmovida{velha}{listagem}{code:a}\\DIFlstapagada{DIFlst1}", saida)
        self.assertIn("\\DIFmovida{nova}{listagem}{code:a}\\DIFlstnova{DIFlst2}", saida)
        self.assertEqual(saida.count("\\DIFmovida{"), 2)
        self.assertNotIn("\\DIFmovidalegenda", saida)
        self.assertIn("A\\\\DIFlstnova{x} O.", saida)

    def test_rotulo_com_caractere_ativo_fica_de_fora(self):
        tex = documento(figura_apagada("fig:a~b"), figura_nova("fig:a~b"))
        self.assertEqual(md.movidas(tex, PICT), tex)

    def test_sem_documento_fica_como_esta(self):
        self.assertEqual(md.movidas("\\DIFlstnova{x}", PICT), "\\DIFlstnova{x}")


def coluna_nova(rotulo, n):
    """A coluna de um par cuja listagem é nova, como o
    bin/listagem-no-latexdiff.py a deixa; rotulo None tira o argumento
    opcional do \\colunadecodigo."""
    opcional = "" if rotulo is None else "[%s]" % rotulo
    alvo = "" if rotulo is None else "\\def\\listagemalvo{%s}%%DIF >\n" % rotulo
    return (r"\colunadecodigo" + opcional + r"""{\DIFadd{A}}
""" + alvo + r"""\begingroup
\DIFlstnova{DIFlst""" + str(n) + r"""}%
\begin{Verbatim}[commandchars=\\\{\}]
\DIFPY{k+kd}{const}
\end{Verbatim}
\endgroup%
""")


def par_novo(*colunas, rotulo="code:par"):
    """O float do par lado a lado da versão nova, com a coluna (a) que
    não mudou e as colunas dadas."""
    return (r"""\begin{listing}[htbp]
\caption{\label{""" + rotulo + r"""}\DIFadd{O par.}}
\begin{ladoalado}
\colunadecodigo[code:x]{X}
\def\listagemalvo{code:x}%
\begin{minted}{js}
const x = 1;
\end{minted}
\let\listagemalvo\undefined
""" + "".join(colunas) + r"""\end{ladoalado}
\end{listing}
""")


def longe_do_lugar(lugar, apagada, nova):
    """O .tex com o lugar no começo e, numa página adiante, a listagem
    apagada e a nova, cada uma no bloco dela ("" para nenhuma)."""
    return ("\\documentclass{article}\n\\begin{document}\nTexto um.\n\n" + lugar
            + "Texto dois.\n\n\\clearpage\nTexto tres.\n\n\\DIFdelbegin "
            + apagada + "\\DIFdelend Texto quatro.\n\n\\DIFaddbegin "
            + nova + "\\DIFaddend\\end{document}\n")


# O par da versão velha, desfeito: a coluna code:a apagada, que o
# filtro das listagens pintou, entre o \begin e o \end do ladoalado
# comentados.
PAR_APAGADO = r"""%DIFDELCMD < \begin{listing}[htbp]
%DIFDELCMD < %%%
%DIFDELCMD < \caption{%
{%DIFAUXCMD
%DIFDELCMD < \label{code:par}%%%
\DIFdel{O par.}}
%DIFAUXCMD
%DIFDELCMD < \begin{ladoalado}
%DIFDELCMD < \colunadecodigo[code:a]{A}
%DIFDELCMD < \def\listagemalvo{code:a}%%%
\begingroup
\DIFlstapagada{DIFlst1}%
\begin{Verbatim}[commandchars=\\\{\}]
\DIFPY{k+kd}{const}
\end{Verbatim}
\endgroup%
%DIFDELCMD < \end{ladoalado}
%DIFDELCMD < \end{listing}
"""


class ColunaDeUmPar(unittest.TestCase):
    """A listagem que sai de um float próprio e entra como coluna de um
    par, longe dali, ou que sai de uma coluna para um float próprio: a
    coluna casa pelo rótulo do \\colunadecodigo, e não pelo \\label do
    float do par."""

    def test_float_que_vira_coluna(self):
        saida = md.movidas(documento(
            LISTAGEM_APAGADA, par_novo(coluna_nova("code:a", 2))), PICT)
        self.assertIn("\\DIFmovida{velha}{listagem}{code:a}\\DIFlstapagada{", saida)
        self.assertIn("\\DIFmovida{nova}{listagem}{code:a}\\DIFlstnova{", saida)
        self.assertIn("\\DIFmovidalegenda{listing}{code:a}", saida)
        self.assertEqual(saida.count("\\DIFmovidafim"), 1)

    def test_comando_com_o_mesmo_comeco_nao_e_coluna(self):
        # Um \colunadecodigo@ajuste, sob o \makeatletter, entre a coluna
        # e a listagem não abre outra coluna, sem rótulo.
        coluna = coluna_nova("code:a", 2).replace(
            "\\begingroup", "\\colunadecodigo@ajuste\n\\begingroup")
        saida = md.movidas(documento(LISTAGEM_APAGADA, par_novo(coluna)), PICT)
        self.assertIn("\\DIFmovida{velha}{listagem}{code:a}\\DIFlstapagada{", saida)
        self.assertIn("\\DIFmovida{nova}{listagem}{code:a}\\DIFlstnova{", saida)

    def test_coluna_que_vira_float(self):
        # O lugar velho é uma coluna do par: a legenda e o fim do float
        # são do par, e só a aba muda.
        saida = md.movidas(documento(PAR_APAGADO, LISTAGEM_NOVA), PICT)
        self.assertIn("\\DIFmovida{velha}{listagem}{code:a}\\DIFlstapagada{", saida)
        self.assertIn("\\DIFmovida{nova}{listagem}{code:a}\\DIFlstnova{", saida)
        self.assertNotIn("\\DIFmovidalegenda", saida)
        self.assertNotIn("\\DIFmovidafim", saida)

    def test_duas_colunas_de_dois_lugares(self):
        apagada_b = LISTAGEM_APAGADA.replace("code:a", "code:b").replace(
            "DIFlst1", "DIFlst3")
        saida = md.movidas(documento(
            LISTAGEM_APAGADA + apagada_b,
            par_novo(coluna_nova("code:a", 2), coluna_nova("code:b", 4))), PICT)
        for lado, rotulo in (("velha", "code:a"), ("velha", "code:b"),
                             ("nova", "code:a"), ("nova", "code:b")):
            with self.subTest(lado=lado, rotulo=rotulo):
                self.assertIn("\\DIFmovida{%s}{listagem}{%s}" % (lado, rotulo), saida)
        self.assertEqual(saida.count("\\DIFmovida{"), 4)

    def test_rotulo_do_par_nao_casa_a_coluna(self):
        # A listagem apagada com o \label do par não é a coluna dele.
        apagada = LISTAGEM_APAGADA.replace("code:a", "code:par")
        tex = documento(apagada, par_novo(coluna_nova("code:a", 2)))
        self.assertEqual(md.movidas(tex, PICT), tex)

    def test_coluna_sem_rotulo_fica_de_fora(self):
        apagada = LISTAGEM_APAGADA.replace("code:a", "code:par")
        tex = documento(apagada, par_novo(coluna_nova(None, 2)))
        self.assertEqual(md.movidas(tex, PICT), tex)

    def assertMovidas(self, saida, esperadas):
        """Cada (lado, rótulo, marca) de esperadas sai com o \\DIFmovida
        logo antes da marca, e nenhum outro."""
        for lado, rotulo, marca in esperadas:
            with self.subTest(lado=lado, rotulo=rotulo):
                self.assertIn("\\DIFmovida{%s}{listagem}{%s}\\%s" % (lado, rotulo, marca),
                              saida)
        self.assertEqual(saida.count("\\DIFmovida{"), len(esperadas))

    def test_coluna_de_um_lado_nao_da_rotulo_ao_outro(self):
        # No lugar de um par desfeito, cuja coluna code:y apagada vai
        # para longe, entra a listagem code:w, vinda de longe: a marca
        # nova casa pelo \label novo do float, e não pelo rótulo da
        # coluna apagada antes dela, e a apagada, pelo da coluna. O \end
        # apagado do par vem antes da marca nova ou depois dela.
        apagada = r"""\DIFdelbegin %DIFDELCMD < \begin{ladoalado}
%DIFDELCMD < \colunadecodigo[code:y]{Y}
%DIFDELCMD < \def\listagemalvo{code:y}%%%
\begingroup
\DIFlstapagada{DIFlst1}%
\endgroup%
"""
        nova = r"""\DIFaddbegin \def\listagemalvo{code:w}
\begingroup
\DIFlstnova{DIFlst2}%
\endgroup%
\DIFaddend """
        fim = "%DIFDELCMD < \\end{ladoalado}\n"
        for nome, meio in (("antes", apagada + fim + "\\DIFdelend " + nova),
                           ("depois", apagada + "\\DIFdelend " + nova
                            + "\\DIFdelbegin " + fim + "\\DIFdelend ")):
            with self.subTest(fim=nome):
                lugar = (r"""\begin{listing}[htbp]
\caption{\DIFdelbegin %DIFDELCMD < \label{code:par}%%%
\DIFdelend \DIFaddbegin \label{code:w}\DIFaddend O.}
""" + meio + "\\end{listing}\n")
                saida = md.movidas(longe_do_lugar(
                    lugar,
                    LISTAGEM_APAGADA.replace("code:a", "code:w").replace("DIFlst1", "DIFlst3"),
                    LISTAGEM_NOVA.replace("code:a", "code:y").replace("DIFlst2", "DIFlst4")),
                    PICT)
                self.assertMovidas(saida, (("velha", "code:y", "DIFlstapagada{DIFlst1}"),
                                           ("nova", "code:w", "DIFlstnova{DIFlst2}"),
                                           ("velha", "code:w", "DIFlstapagada{DIFlst3}"),
                                           ("nova", "code:y", "DIFlstnova{DIFlst4}")))

    def test_coluna_trocada_no_lugar_leva_o_rotulo_do_lado(self):
        # No par que continua, a coluna code:a dá lugar à code:c: o
        # \colunadecodigo apagado e o acrescentado vêm antes das duas
        # marcas. A apagada casa pelo rótulo velho, code:a, que entra
        # longe dali, e a nova, pelo novo, code:c, que sai de longe.
        lugar = r"""\begin{listing}[htbp]
\caption{\label{code:par}O par.}
\begin{ladoalado}
\colunadecodigo[code:x]{X}
\begin{minted}{js}
x
\end{minted}
\DIFdelbegin %DIFDELCMD < \colunadecodigo[code:a]{A}
%DIFDELCMD < \def\listagemalvo{code:a}%%%
\DIFdelend \DIFaddbegin \colunadecodigo[code:c]{\DIFadd{C}}
\def\listagemalvo{code:c}%DIF >
\DIFaddend \begingroup
\DIFlstapagada{DIFlst1}%
\endgroup%
\begingroup
\DIFlstnova{DIFlst2}%
\endgroup%
\end{ladoalado}
\end{listing}
"""
        saida = md.movidas(longe_do_lugar(
            lugar,
            LISTAGEM_APAGADA.replace("code:a", "code:c").replace("DIFlst1", "DIFlst3"),
            LISTAGEM_NOVA.replace("DIFlst2", "DIFlst4")), PICT)
        self.assertMovidas(saida, (("velha", "code:a", "DIFlstapagada{DIFlst1}"),
                                   ("nova", "code:a", "DIFlstnova{DIFlst4}"),
                                   ("velha", "code:c", "DIFlstapagada{DIFlst3}"),
                                   ("nova", "code:c", "DIFlstnova{DIFlst2}")))

    def test_end_apagado_e_outro_acrescentado_adiante(self):
        # O par continua, e o latexdiff alinha o \end dele com o texto
        # que vem depois: o \end sai num bloco apagado e entra noutro,
        # mais adiante, depois da coluna code:c, vinda de longe. Do lado
        # novo, o \begin fecha no \end acrescentado, e a coluna fica
        # dentro do par.
        lugar = r"""\begin{listing}[htbp]
\caption{\label{code:par}O par.}
\begin{ladoalado}
\colunadecodigo[code:x]{X}
\DIFdelbegin %DIFDELCMD < \end{ladoalado}
%DIFDELCMD < Z
\DIFdelend Z\DIFaddbegin
""" + coluna_nova("code:c", 2) + r"""\end{ladoalado}
\DIFaddend
\end{listing}
"""
        saida = md.movidas(longe_do_lugar(
            lugar,
            LISTAGEM_APAGADA.replace("code:a", "code:c").replace("DIFlst1", "DIFlst3"),
            ""), PICT)
        self.assertMovidas(saida, (("velha", "code:c", "DIFlstapagada{DIFlst3}"),
                                   ("nova", "code:c", "DIFlstnova{DIFlst2}")))

    def test_begin_trocado_pela_exportacao(self):
        # A coluna (a), code:a, sai para longe, e a code:c, mais longa,
        # entra no lugar: a exportação troca o \begin{ladoalado}[1] pelo
        # [2], e o \end fica o mesmo. Cada \begin fecha no \end comum, e
        # cada marca casa pela coluna do lado dela.
        lugar = r"""\begin{listing}[htbp]
\caption{\label{code:par}O par.}
\DIFdelbegin %DIFDELCMD < \begin{ladoalado}[1]
%DIFDELCMD < \colunadecodigo[code:a]{A}
%DIFDELCMD < \def\listagemalvo{code:a}%%%
\begingroup
\DIFlstapagada{DIFlst1}%
\endgroup%
\DIFdelend \DIFaddbegin \begin{ladoalado}[2]
""" + coluna_nova("code:c", 2) + r"""\DIFaddend \colunadecodigo[code:b]{B}
\begin{minted}{js}
b
\end{minted}
\end{ladoalado}
\end{listing}
"""
        saida = md.movidas(longe_do_lugar(
            lugar,
            LISTAGEM_APAGADA.replace("code:a", "code:c").replace("DIFlst1", "DIFlst3"),
            LISTAGEM_NOVA.replace("DIFlst2", "DIFlst4")), PICT)
        self.assertMovidas(saida, (("velha", "code:a", "DIFlstapagada{DIFlst1}"),
                                   ("nova", "code:a", "DIFlstnova{DIFlst4}"),
                                   ("velha", "code:c", "DIFlstapagada{DIFlst3}"),
                                   ("nova", "code:c", "DIFlstnova{DIFlst2}")))

    def test_texto_colunadecodigo_numa_legenda_nao_e_coluna(self):
        # O texto de uma legenda, fora de um Código lado a lado, não abre
        # coluna: nem a quebra \\ seguida da palavra colunadecodigo, nem o
        # comando citado num \detokenize. A listagem casa pelo \label.
        for texto in ("\\\\colunadecodigo[code:x]", "\\detokenize{\\colunadecodigo[code:x]}"):
            with self.subTest(texto=texto):
                apagada = LISTAGEM_APAGADA.replace(
                    "\\DIFdel{A listagem A.}", "\\DIFdel{A listagem %s A.}" % texto)
                nova = LISTAGEM_NOVA.replace(
                    "\\DIFadd{A listagem A.}", "\\DIFadd{A listagem %s A.}" % texto)
                saida = md.movidas(documento(apagada, nova), PICT)
                self.assertEqual(saida.count("\\DIFmovida{"), 2)
                self.assertIn("\\DIFmovida{nova}{listagem}{code:a}", saida)

    def test_coluna_apagada_e_nova_no_mesmo_par_nao_e_movida(self):
        # A coluna cujo código o filtro das listagens não compara sai
        # apagada e nova no mesmo float: não mudou de lugar.
        apagada = PAR_APAGADO.split("%DIFDELCMD < \\colunadecodigo")[1]
        apagada = "%DIFDELCMD < \\colunadecodigo" + apagada.split(
            "%DIFDELCMD < \\end{ladoalado}")[0]
        tex = documento("", par_novo(apagada, coluna_nova("code:a", 2)))
        self.assertEqual(md.movidas(tex, PICT), tex)

    def test_figura_num_par_casa_pelo_label(self):
        # A figura que sai de um float e entra, longe dali, num Código
        # lado a lado, depois do \colunadecodigo[code:x]: não é coluna, e
        # casa pelo \label do float, como fora de um Código lado a lado.
        nova = figura_nova().replace(
            "\\centering\n", "\\begin{ladoalado}\n\\colunadecodigo[code:x]{X}\n").replace(
            "\\end{figure}", "\\end{ladoalado}\n\\end{figure}")
        saida = md.movidas(documento(figura_apagada(), nova), PICT)
        self.assertIn("\\DIFmovida{velha}{figura}{fig:a}\\begin{tikzpicture}", saida)
        self.assertIn("\\DIFmovida{nova}{figura}{fig:a}\\begin{tikzpicture}", saida)
        self.assertIn("\\DIFmovidalegenda{figure}{fig:a}", saida)
        self.assertEqual(saida.count("\\DIFmovidafim"), 1)

    def test_tabela_num_par_casa_pelo_label(self):
        # A tabela, como a figura, não é coluna.
        nova = TABELA_NOVA.replace(
            "\\centering\n", "\\begin{ladoalado}\n\\colunadecodigo[code:x]{X}\n").replace(
            "\\end{table}", "\\end{ladoalado}\n\\end{table}")
        saida = md.movidas(documento(TABELA_APAGADA, nova), PICT)
        self.assertIn("\\DIFmovida{velha}{tabela}{tab:a}\\DIFmolduradatabela{", saida)
        self.assertIn("\\DIFmovida{nova}{tabela}{tab:a}\\DIFmolduradatabela{", saida)
        self.assertIn("\\DIFmovidalegenda{table}{tab:a}", saida)
        self.assertEqual(saida.count("\\DIFmovidafim"), 1)

    def test_listagem_antes_da_primeira_coluna_casa_pelo_label(self):
        # A listagem num Código lado a lado, antes de qualquer
        # \colunadecodigo, não é coluna: casa pelo \label do float.
        nova = LISTAGEM_NOVA.replace(
            "\\begingroup", "\\begin{ladoalado}\n\\begingroup").replace(
            "\\end{listing}", "\\colunadecodigo[code:x]{X}\n\\end{ladoalado}\n\\end{listing}")
        saida = md.movidas(documento(LISTAGEM_APAGADA, nova), PICT)
        self.assertIn("\\DIFmovida{velha}{listagem}{code:a}\\DIFlstapagada{", saida)
        self.assertIn("\\DIFmovida{nova}{listagem}{code:a}\\DIFlstnova{", saida)
        self.assertIn("\\DIFmovidalegenda{listing}{code:a}", saida)
        self.assertEqual(saida.count("\\DIFmovidafim"), 1)


if __name__ == "__main__":
    unittest.main()
