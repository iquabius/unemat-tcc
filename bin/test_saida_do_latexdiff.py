#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Testes do bin/saida_do_latexdiff.py, sem o latexdiff: os trechos têm a
forma da saída do latexdiff 1.4.0 que os testes dos filtros fixam (o
%DIFDELCMD < do código apagado, os blocos com e sem o FL).

    python3 -m unittest discover -s bin -p 'test_*.py'
"""
import tempfile
import unittest
from pathlib import Path

import git_isolado  # noqa: F401, tira do ambiente o repositório herdado
import saida_do_latexdiff as saida


def tipos(leitura):
    return [(n.tipo, leitura.tex[n.inicio:n.fim]) for n in leitura.nos]


class Nos(unittest.TestCase):
    def test_cobrem_o_corpo_sem_buraco(self):
        tex = ("pre\n\\begin{document}\na \\emph{b} % c\n\n\n"
               "\\DIFdelbegin %DIFDELCMD < \\x %%%\n\\DIFdelend fim")
        leitura = saida.ler(tex)
        self.assertEqual(leitura.nos[0].inicio, tex.index("\\begin{document}"))
        for a, b in zip(leitura.nos, leitura.nos[1:]):
            self.assertEqual(a.fim, b.inicio)
        self.assertEqual(leitura.nos[-1].fim, len(tex))

    def test_sem_begin_document(self):
        self.assertIsNone(saida.ler("só preâmbulo\n"))

    def test_tipos(self):
        leitura = saida.ler("a \\x{y} % c\n\n \n\\% \\\\%d\n", desde=0)
        self.assertEqual(tipos(leitura), [
            ("texto", "a "), ("comando", "\\x"), ("texto", "{y} "),
            ("comentario", "% c"), ("texto", "\n"), ("branca", "\n \n"),
            ("comando", "\\%"), ("texto", " "), ("comando", "\\\\"),
            ("comentario", "%d"), ("texto", "\n")])

    def test_codigo_apagado_ate_o_fim_da_linha(self):
        tex = "\\DIFdelbegin %DIFDELCMD < \\begin{x} %c\n\\y"
        leitura = saida.ler(tex, desde=0)
        apagados = [(n.tipo, n.apagado) for n in leitura.nos]
        self.assertEqual(apagados, [
            ("marca", False), ("texto", False), ("prefixo", False),
            ("comando", True), ("texto", True), ("comentario", True),
            ("texto", True), ("comando", False)])
        self.assertTrue(leitura.codigo(tex.index("\\begin")))
        self.assertFalse(leitura.codigo(tex.index("\\begin"), apagado=False))
        self.assertFalse(leitura.codigo(tex.index("%c")))
        self.assertFalse(leitura.codigo(tex.index("%DIFDELCMD")))

    def test_auxiliar(self):
        leitura = saida.ler("{%DIFAUXCMD\n\\x%DIF > \n", desde=0)
        self.assertEqual([n.tipo for n in leitura.nos], [
            "texto", "auxiliar", "texto", "comando", "auxiliar", "texto"])

    def test_codigo_em_linha_e_literal(self):
        tex = ("\\verb|%\\DIFaddbegin| x\n\\begin{verbatim}\n\\DIFaddend %\n"
               "\\end{verbatim}\ny")
        leitura = saida.ler(tex, desde=0)
        self.assertEqual([(n.tipo, n.nome) for n in leitura.nos if n.tipo == "literal"],
                         [("literal", "verb"), ("literal", "verbatim")])
        self.assertEqual(leitura.marcas, [])
        self.assertTrue(leitura.literal_em(tex.index("\\DIFaddend")))
        self.assertTrue(leitura.comando(0))

    def test_literal_sem_end_no_comeco_da_linha_nao_abre(self):
        tex = "\\begin{verbatim} x \\end{verbatim}\n\\DIFaddbegin"
        leitura = saida.ler(tex, desde=0)
        self.assertIsNone(leitura.literal_em(0))
        self.assertEqual(len(leitura.marcas), 1)

    def test_literal_apagado_fecha_depois_do_prefixo(self):
        tex = ("\\DIFdelbegin %DIFDELCMD < \\begin{minted}{js}\n"
               "%DIFDELCMD < \n\n%DIFDELCMD < x %y\n"
               "%DIFDELCMD < \\end{minted}\n%DIFDELCMD < %%%\n\\DIFdelend ")
        leitura = saida.ler(tex, desde=0)
        literal = leitura.literal_em(tex.index("\\begin{minted}"))
        self.assertEqual((literal.nome, literal.apagado), ("minted", True))
        self.assertEqual(tex[literal.fim - 12:literal.fim], "\\end{minted}")
        self.assertEqual(len(leitura.blocos), 1)

    def test_comando_depois_do_string_e_texto(self):
        # O \string imprime o comando seguinte, também depois de espaços
        # e de uma quebra de linha, que o TeX pula: o \begin{minted}, o
        # \verb e a marca depois dele não abrem nada. Depois do \string
        # que imprime outro \string, o comando seguinte volta a contar.
        tex = ("\\string\\begin{minted}{js}\nx\n\\end{minted}\n"
               "\\string \n  \\verb|a| \\string\\DIFaddbegin\n"
               "\\string\\string\\emph{b}")
        leitura = saida.ler(tex, desde=0)
        self.assertEqual([n for n in leitura.nos if n.tipo == "literal"], [])
        self.assertEqual(leitura.marcas, [])
        self.assertEqual([tex[n.inicio:n.fim] for n in leitura.nos if n.tipo == "comando"],
                         ["\\string", "\\end", "\\string", "\\string", "\\string",
                          "\\emph"])
        self.assertEqual(leitura.ambientes("minted"), [])
        self.assertEqual(leitura.no_em(tex.index("\\begin")).tipo, "texto")

    def test_string_pula_o_comentario_e_para_na_linha_em_branco(self):
        # O TeX pula o comentário, com a quebra dele, e o \string imprime
        # o \DIFaddbegin; a linha em branco é o \par, que ele imprime, e o
        # verbatim depois dela abre.
        tex = ("\\string %c\n  \\DIFaddbegin\n"
               "\\string\n\n\\begin{verbatim}\nx\n\\end{verbatim}\n")
        leitura = saida.ler(tex, desde=0)
        self.assertEqual(leitura.marcas, [])
        self.assertEqual(leitura.no_em(tex.index("\\DIFaddbegin")).tipo, "texto")
        self.assertEqual([n.nome for n in leitura.nos if n.tipo == "literal"], ["verbatim"])

    def test_string_apagado_nao_imprime_o_codigo_de_depois(self):
        # O \string do código apagado imprime o comando apagado, também o
        # da linha apagada seguinte, e não o \begin{minted} do código, que
        # o latexdiff deixa depois da linha apagada; o \string do código
        # pula a linha apagada, que é um comentário.
        tex = ("%DIFDELCMD < \\string\n\\begin{minted}{js}\nx\n\\end{minted}\n"
               "%DIFDELCMD < \\string\n%DIFDELCMD < \\begin{verbatim}\n"
               "%DIFDELCMD < \\end{verbatim}\n"
               "\\string%DIFDELCMD < \\x\n\\begin{verbatim}\ny\n\\end{verbatim}\n")
        leitura = saida.ler(tex, desde=0)
        literais = [(n.nome, n.apagado) for n in leitura.nos if n.tipo == "literal"]
        self.assertEqual(literais, [("minted", False)])
        apagado = leitura.no_em(tex.index("\\begin{verbatim}"))
        self.assertEqual((apagado.tipo, apagado.apagado), ("texto", True))
        self.assertEqual(leitura.no_em(tex.rindex("\\begin{verbatim}")).tipo, "texto")

    def test_string_de_cada_lado_espera_o_comando_dele(self):
        # O \string apagado depois do \string do código não toma o lugar
        # dele: o \DIFaddbegin da linha seguinte é o comando que o \string
        # do código imprime. A linha apagada vazia é a linha em branco da
        # versão velha, o \par que o \string apagado imprime, e o verbatim
        # apagado depois dela abre.
        tex = ("\\string%DIFDELCMD < \\string\n\\DIFaddbegin\n\n"
               "%DIFDELCMD < \\string\n%DIFDELCMD <\n%DIFDELCMD < \\begin{verbatim}\n"
               "%DIFDELCMD < \\end{verbatim}\n")
        leitura = saida.ler(tex, desde=0)
        self.assertEqual(leitura.marcas, [])
        literais = [(n.nome, n.apagado) for n in leitura.nos if n.tipo == "literal"]
        self.assertEqual(literais, [("verbatim", True)])

    def test_string_apagado_segue_na_linha_apagada_recuada(self):
        # O prefixo da linha apagada seguinte depois de espaços: o
        # \string apagado ainda imprime o \begin{minted} dela.
        tex = ("%DIFDELCMD < \\string\n  %DIFDELCMD < \\begin{minted}{js}\n"
               "%DIFDELCMD < x\n%DIFDELCMD < \\end{minted}\n")
        leitura = saida.ler(tex, desde=0)
        self.assertEqual([n for n in leitura.nos if n.tipo == "literal"], [])
        impresso = leitura.no_em(tex.index("\\begin{minted}"))
        self.assertEqual((impresso.tipo, impresso.apagado), ("texto", True))

    def test_comentado_no_texto_e_no_apagado(self):
        tex = "a % \\DIFaddbegin\n\\DIFdelbegin %DIFDELCMD < \\DIFaddend\n\\DIFdelend"
        leitura = saida.ler(tex, desde=0)
        self.assertEqual([(m.lado, m.borda, m.apagado) for m in leitura.marcas],
                         [("del", "begin", False), ("add", "end", True),
                          ("del", "end", False)])
        self.assertEqual([(b.lado, b.inicio, b.fim) for b in leitura.blocos],
                         [("del", tex.index("\\DIFdelbegin"), len(tex))])


class Blocos(unittest.TestCase):
    TEX = ("x \\DIFdelbegin \\DIFdel{a}\\DIFdelend \\DIFaddbegin \\DIFadd{b}"
           "\\DIFaddend \\begin{figure}\\DIFaddbeginFL c\\DIFaddendFL "
           "\\end{figure}")

    def test_pares_e_fl(self):
        leitura = saida.ler(self.TEX, desde=0)
        self.assertEqual([(b.lado, b.fl, self.TEX[b.dentro:b.ate])
                          for b in leitura.blocos],
                         [("del", False, " \\DIFdel{a}"),
                          ("add", False, " \\DIFadd{b}"), ("add", True, " c")])

    def test_bloco_em_e_dentro(self):
        leitura = saida.ler(self.TEX, desde=0)
        k = self.TEX.index("\\DIFadd{b}")
        self.assertEqual(leitura.bloco_em(k).lado, "add")
        self.assertIsNone(leitura.bloco_em(0))
        self.assertTrue(leitura.dentro(k, k + 10, "add"))
        self.assertFalse(leitura.dentro(k, k + 10, "del"))
        fim = self.TEX.index("\\DIFaddend ")
        self.assertTrue(leitura.dentro(fim, fim, "add"))
        self.assertFalse(leitura.dentro(fim, fim + 1, "add"))
        inicio = self.TEX.index("\\DIFaddbegin ")
        self.assertFalse(leitura.dentro(inicio, inicio, "add"))

    def test_aninhado_vale_o_de_dentro(self):
        tex = "\\DIFaddbegin a\\DIFaddbeginFL b\\DIFaddendFL c\\DIFaddend"
        leitura = saida.ler(tex, desde=0)
        self.assertEqual([tex[b.dentro:b.ate] for b in leitura.blocos], [" b"])
        self.assertIsNone(leitura.bloco_em(tex.index("c")))


class VersaoNova(unittest.TestCase):
    TEX = ("a\n\\DIFdelbegin \\DIFdel{x}\n\n%DIFDELCMD < \\y\n\\DIFdelend b\n"
           "\n\\DIFaddbegin \\DIFadd{z}\\DIFaddend\n% c\n")

    def test_quebra_no_bloco_apagado_nao_separa(self):
        leitura = saida.ler(self.TEX, desde=0)
        linhas = [self.TEX[a:b] for a, b in leitura.linhas_novas(0, len(self.TEX))]
        self.assertEqual(linhas, [
            "a", "\\DIFdelbegin \\DIFdel{x}\n\n%DIFDELCMD < \\y\n\\DIFdelend b", "",
            "\\DIFaddbegin \\DIFadd{z}\\DIFaddend", "% c", ""])

    def test_tem_texto(self):
        leitura = saida.ler(self.TEX, desde=0)
        apagado = self.TEX.index("\\DIFdelbegin")
        fim = self.TEX.index(" b\n")
        self.assertTrue(leitura.tem_texto(apagado, fim))
        self.assertFalse(leitura.tem_texto(apagado, fim, pular=("del",)))
        self.assertTrue(leitura.tem_texto(apagado, fim + 2, pular=("del",)))
        comentario = self.TEX.index("% c")
        self.assertFalse(leitura.tem_texto(comentario, len(self.TEX)))
        novo = self.TEX.index("\\DIFaddbegin")
        self.assertTrue(leitura.tem_texto(novo, comentario))
        self.assertFalse(leitura.tem_texto(novo, comentario, pular=("add",)))

    def test_ignora_o_trecho_dado(self):
        tex = "\\ifhmode\\DIFadd{\\P}\\fi\n % x\n"
        leitura = saida.ler(tex, desde=0)
        self.assertTrue(leitura.tem_texto(0, len(tex)))
        self.assertFalse(leitura.tem_texto(0, len(tex), ignorar=[(0, tex.index("\n"))]))


class Ambientes(unittest.TestCase):
    def test_nivel_e_apagado(self):
        tex = ("\\begin{tabular}\\begin{tabular}\\end{tabular}\\end{tabular}\n"
               "\\DIFdelbegin %DIFDELCMD < \\begin{figure} %\\end{figure}\n"
               "%DIFDELCMD < \\end{figure}\n\\DIFdelend "
               "% \\begin{table}\n\\begin{table}")
        leitura = saida.ler(tex, desde=0)
        achados = [(a.nome, a.inicio, tex[a.fim - 5:a.fim], a.apagado)
                   for a in leitura.ambientes(r"tabular|figure|table")]
        self.assertEqual(achados, [
            ("tabular", 0, "ular}", False), ("tabular", 15, "ular}", False),
            ("figure", tex.index("\\begin{figure}"), "gure}", True)])
        self.assertEqual(leitura.ambientes(r"figure", apagado=False), [])

    def test_filtro(self):
        # O \begin aceito fecha no segundo \end, e não no primeiro, que o
        # filtro recusa.
        tex = "\\begin{figure}\\end{figure}\\end{figure}"
        leitura = saida.ler(tex, desde=0)
        segundo = tex.rindex("\\end")
        achados = leitura.ambientes(r"figure", filtro=lambda k: k in (0, segundo))
        self.assertEqual([(a.inicio, a.fim) for a in achados], [(0, len(tex))])


class Fonte(unittest.TestCase):
    """O rótulo do float na saída e o mesmo float num .tex de um lado."""

    APAGADO = ("\\DIFdelbegin %DIFDELCMD < \\begin{table}[htbp]\n"
               "%DIFDELCMD < \\label{tab:a}%%%\n"
               "%DIFDELCMD < \\begin{tabular}{l}\n%DIFDELCMD < \\end{tabular}\n"
               "%DIFDELCMD < \\end{table}\n%DIFDELCMD < %%%\n\\DIFdelend x\n")

    def pasta(self, **arquivos):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        for nome, texto in arquivos.items():
            caminho = Path(pasta.name, nome.replace("__", "/") + ".tex")
            caminho.parent.mkdir(parents=True, exist_ok=True)
            caminho.write_text(texto)
        return pasta.name

    def test_rotulo_do_float_apagado(self):
        leitura = saida.ler(self.APAGADO, desde=0)
        k = self.APAGADO.index("\\begin{tabular}")
        self.assertEqual(saida.rotulo_do_float(leitura, k), "tab:a")
        self.assertIsNone(saida.rotulo_do_float(leitura, self.APAGADO.index("x\n")))

    def test_dois_rotulos_ou_nenhum(self):
        for dentro in ("\\label{a}\\label{b}", "% \\label{a}", "\\verb|\\label{a}|"):
            tex = "\\begin{figure}\n%s\n\\end{figure}\n" % dentro
            leitura = saida.ler(tex, desde=0)
            self.assertIsNone(saida.rotulo_do_float(leitura, 1), dentro)

    def test_quebra_de_linha_seguida_de_label_nao_e_rotulo(self):
        tex = "\\begin{table}\n\\label{t}\nx\\\\label{falso}\n\\end{table}\n"
        leitura = saida.ler(tex, desde=0)
        self.assertEqual(saida.rotulo_do_float(leitura, 1), "t")

    def test_vale_o_float_de_dentro(self):
        tex = ("\\begin{figure}\\label{f}\\begin{table}\\label{t}x\\end{table}"
               "\\end{figure}")
        leitura = saida.ler(tex, desde=0)
        self.assertEqual(saida.rotulo_do_float(leitura, tex.index("x")), "t")

    def test_float_na_fonte_de_um_subdiretorio(self):
        pasta = self.pasta(tcc="\\input{cap/a}\n",
                           cap__a="a\n\\begin{table}\\label{tab:a}y\\end{table}\nb\n")
        achado = saida.float_na_fonte(pasta, "tab:a")
        self.assertEqual(achado.tex, "\\begin{table}\\label{tab:a}y\\end{table}")
        self.assertIsNone(saida.float_na_fonte(pasta, "tab:b"))

    def test_float_repetido_ou_na_compilacao_fica_de_fora(self):
        tabela = "\\begin{table}\\label{tab:a}y\\end{table}\n"
        self.assertIsNone(saida.float_na_fonte(self.pasta(a=tabela, b=tabela), "tab:a"))
        pasta = self.pasta(**{"a": tabela, "aux-x__b": tabela.replace("y", "z")})
        self.assertEqual(saida.float_na_fonte(pasta, "tab:a").tex, tabela.strip())


if __name__ == "__main__":
    unittest.main()
