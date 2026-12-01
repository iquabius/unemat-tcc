#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Testes do bin/conferir-fontes.py, sem rede:

    python3 -m unittest discover -s bin -p 'test_*.py'
"""
import contextlib
import importlib.util
import io
import os
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

import git_isolado  # noqa: F401, tira do ambiente o repositório herdado

SCRIPT = Path(__file__).with_name("conferir-fontes.py")
spec = importlib.util.spec_from_file_location("conferir_fontes", SCRIPT)
cf = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cf)


def chaves(texto):
    return [chave for _, chave in cf.citacoes(texto)]


CAPITULO = textwrap.dedent("""\
    #+EXPORT_FILE_NAME: latex/intro

    Primeiro parágrafo, sem fonte.

    Para coordenar eventos é comum usar o /callback/ [[cite:blackheath2016][p. 7]].
    Para [[textcite:fischer2007][p. 134]], o /callback/ fragmenta o fluxo.
    “Callback Hell.” [[cite:edwards2009][p. 926; tradução nossa]].

    Três estudos medem o peso cite:edwards2009.
    Outros dois cite:w3techs2026,w3techs2026a; e textcite:roy2009: fim.
    """)

MATRIZ = {
    "blackheath2016": """\
        #+title: blackheath2016: Blackheath e Jones (2016), FRP

        * [[file:../intro.org::Para coordenar eventos é comum usar o][intro: Para coordenar]], p. 7
        - Trecho: “Listeners or callbacks.”
        """,
    "edwards2009": """\
        #+title: edwards2009: Edwards (2009), Coherent Reaction

        * [[file:../intro.org::Para coordenar eventos é comum usar o][intro: Para coordenar]], p. 926
        - Trecho: “Callback Hell.”
        * [[file:../intro.org::Três estudos medem][intro: Três estudos]], p. 926
        """,
    "fischer2007": """\
        * [[file:../intro.org::Para coordenar eventos é comum usar o][intro: Para coordenar]], p. 134
        """,
    "w3techs2026": "* [[file:../intro.org::Três estudos medem]]\n",
    "w3techs2026a": "* [[file:../intro.org::Três estudos medem]]\n",
    "roy2009": "* [[file:../intro.org::Três estudos medem]], p. 10\n",
}
MATRIZ = {chave: textwrap.dedent(texto) for chave, texto in MATRIZ.items()}


def afirmacoes(matriz):
    return [a for chave, texto in matriz.items()
            for a in cf.matriz(texto, chave, f"{chave}.org")]


def conferir(capitulo=CAPITULO, matriz=MATRIZ, anterior=None, todas=False):
    cap = cf.Capitulo("intro.org", capitulo, afirmacoes(matriz), anterior,
                      todas)
    return [(tipo, arquivo, linha) for tipo, arquivo, linha, _ in cap.problemas]


def sem(chave, matriz=MATRIZ):
    return {c: t for c, t in matriz.items() if c != chave}


class Citacoes(unittest.TestCase):
    def test_formas_do_org_ref(self):
        texto = ("cite:a. textcite:b, [[cite:c][p. 1]] [[textcite:d][p. 2]] "
                 "cite:e,f; cite:&g;&h Textcite:i: citeauthor:j")
        self.assertEqual(chaves(texto),
                         list("abcdefghij"))

    def test_forma_do_org_ref_3_com_pagina_de_cada_chave(self):
        texto = ("[[cites:&disch2025 p. 93;&oney2012 p. 229]], como no "
                 "jQuery cite:openjs2026; [[cite:&a;&b]] e [[cite:c,d]]")
        self.assertEqual(chaves(texto),
                         ["disch2025", "oney2012", "openjs2026", "a", "b",
                          "c", "d"])

    def test_forma_do_org_ref_3_so_le_as_chaves(self):
        texto = ("[[cites:veja R&D &a p. 3;&b p. 4]] [[excite:&x p. 1]] "
                 "[[cite:c,&d]] [[cites:&e p. 1;&f p. 2][descrição]]")
        self.assertEqual(chaves(texto), list("abcdef"))

    def test_nao_confunde_outros_links(self):
        texto = "ref:chap:results, [[gls:pr]], excite:x, file:a.org::cite"
        self.assertEqual(chaves(texto), [])

    def test_comentarios_ficam_de_fora(self):
        texto = textwrap.dedent("""\
            Texto cite:a.
            # comentário cite:b
            #+begin_comment
            cite:c

            cite:d
            #+end_comment
            Mais texto.
            """)
        partes = cf.trechos(texto)
        # o bloco separa parágrafos, como no Org
        self.assertEqual([t.numero for t in partes], [1, 2])
        self.assertEqual([set(t.citacoes) for t in partes], [{"a"}, set()])

    def test_citacao_que_quebra_de_linha(self):
        texto = "Texto [[cites:&a p. 93;\n&b p. 229]] fim.\n"
        partes = cf.trechos(texto)
        self.assertEqual(partes[0].citacoes, {"a": 1, "b": 2})

    def test_linha_da_chave_depois_de_um_comentario(self):
        texto = "Um\n# comentário\nlinha [[cites:&a p. 1;\n&b p. 2]] fim.\n"
        partes = cf.trechos(texto)
        self.assertEqual(partes[0].citacoes, {"a": 3, "b": 4})


class Paragrafos(unittest.TestCase):
    def test_numera_os_paragrafos(self):
        texto = "#+title: x\n\nUm\ndois.\n\n* Título cite:t\n\nTrês.\n"
        partes = cf.trechos(texto)
        self.assertEqual([(t.linha, t.numero) for t in partes],
                         [(3, 1), (6, None), (8, 2)])
        self.assertEqual(partes[1].citacoes, {"t": 6})

    def test_rotulo_e_o_paragrafo_que_o_pdf_numera(self):
        """O § do paragrafos.sty (paragrafos_org da skill escrita-academica):
        a lista e a nota inline ficam no parágrafo de antes, o enunciado
        conta, a lista de definição junta os itens que o PDF numera um a um,
        e a citação de um item leva o § dele."""
        texto = textwrap.dedent("""\
            Pergunta-se, então (QP1): {{{enun-p1}}}

            Especificamente:

            - implementar cinco interfaces cite:a;

            @@latex:\\notamudou[inline]{O objetivo sai.}@@

            A {{{p1}}} é exploratória.

            * Seção
            - Viscosidade: :: a resistência.
            - Visibilidade: :: ver cite:b.
            - Concisão: :: de novo cite:b.
            """)
        partes = [t for t in cf.trechos(texto) if t.numero]
        self.assertEqual([(t.linha, t.rotulo) for t in partes],
                         [(1, "§1"), (3, "§2"), (5, "§2, lista"),
                          (7, "§2, nota"), (9, "§3"), (12, "§1.1–1.3")])
        self.assertEqual(partes[-1].rotulo_na(partes[-1].citacoes["b"]),
                         "§1.2")
        cap = cf.Capitulo("intro.org", texto, [], todas=True)
        self.assertIn(("citacao", "intro.org", 13, "§1.2 b"), cap.problemas)
        self.assertIn(("citacao", "intro.org", 5, "§2, lista a"),
                      cap.problemas)
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida):
            cf.imprimir_paragrafos(cap)
        self.assertIn("intro.org:12: §1.1–1.3 «- Viscosidade:",
                      saida.getvalue())
        self.assertIn("  b (§1.2 ou §1.3): sem entrada", saida.getvalue())
        # o trecho de um § só
        self.assertIn("  a: sem entrada", saida.getvalue())

    def test_nota_inline_no_meio_da_linha_abre_outro_paragrafo(self):
        """O PDF abre um § depois da caixa da nota inline no meio da linha:
        o trecho sai com o intervalo, e a citação depois da caixa leva o §
        de depois."""
        texto = textwrap.dedent("""\
            * Seção
            Antes cite:a @@latex:\\notamudou[inline]{N}@@ depois cite:b,
            que continua cite:a.
            """)
        trecho, = [t for t in cf.trechos(texto) if t.numero]
        self.assertEqual(trecho.rotulo, "§1.1–1.2")
        self.assertTrue(trecho.varios)
        cap = cf.Capitulo("intro.org", texto, [], todas=True)
        self.assertIn(("citacao", "intro.org", 2, "§1.1 a"), cap.problemas)
        self.assertIn(("citacao", "intro.org", 2, "§1.2 b"), cap.problemas)
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida):
            cf.imprimir_paragrafos(cap)
        self.assertIn("intro.org:2: §1.1–1.2 «Antes", saida.getvalue())
        self.assertIn("  a (§1.1 ou §1.2): sem entrada", saida.getvalue())
        self.assertIn("  b (§1.2): sem entrada", saida.getvalue())

    def test_citacao_depois_da_quebra_para_o_sem_recuo(self):
        """O texto depois de \\par\\noindent no meio da linha fica sem §, e
        a citação dele não é do § de antes."""
        texto = ("Antes cite:a @@latex:\\par@@ @@latex:\\noindent@@"
                 " Texto cite:b.\n")
        cap = cf.Capitulo("intro.org", texto, [], todas=True)
        self.assertIn(("citacao", "intro.org", 1, "§1 a"), cap.problemas)
        self.assertIn(("citacao", "intro.org", 1, "§1, sem recuo b"),
                      cap.problemas)


class Matriz(unittest.TestCase):
    def test_le_o_titulo_e_o_corpo(self):
        a, b = cf.matriz(MATRIZ["edwards2009"], "edwards2009", "e.org")
        self.assertEqual((a.linha, a.chave, a.arquivo, a.resto),
                         (3, "edwards2009", "../intro.org", ", p. 926"))
        self.assertEqual(a.busca, "Para coordenar eventos é comum usar o")
        self.assertEqual(a.corpo, ["- Trecho: “Callback Hell.”"])
        self.assertEqual((b.linha, b.busca, b.corpo),
                         (5, "Três estudos medem", []))

    def test_busca_com_colchetes_escapados(self):
        a, = cf.matriz(r"* [[file:../comparacao.org::As \[\[glspl:dc\]\] de]"
                       r"[comparacao: As DCs]], p. 12" "\n", "k", "k.org")
        self.assertEqual((a.busca, a.resto), ("As [[glspl:dc]] de", ", p. 12"))

    def test_desfaz_os_escapes_como_o_org(self):
        # org-link-unescape: as barras antes de um colchete ou do fim ficam
        # com a metade, arredondada para baixo; as outras ficam todas
        casos = {r"a \[b\]": "a [b]", r"a \\\[b": r"a \[b", r"a\\": "a\\",
                 r"a\b": r"a\b", "a\\\n": "a\\\n"}
        for escapada, busca in casos.items():
            self.assertEqual(cf.desescapar(escapada), busca, escapada)

    def test_destino_a_partir_da_pasta_da_matriz(self):
        a, = cf.matriz("* [[file:../intro.org::x]]\n* sem link\n", "k",
                       "k.org", "/r/texto/fontes")[:1]
        self.assertEqual(a.destino, "/r/texto/intro.org")
        b = cf.matriz("* sem link\n", "k", "k.org", "/r")[0]
        self.assertEqual((b.busca, b.destino), (None, None))

    def test_matriz_em_dia(self):
        self.assertEqual(conferir(), [])

    def test_citacao_sem_entrada(self):
        self.assertEqual(conferir(matriz=sem("fischer2007")),
                         [("citacao", "intro.org", 6)])

    def test_paragrafo_sem_afirmacao_so_com_todas(self):
        capitulo = CAPITULO.replace("Primeiro parágrafo, sem fonte.",
                                    "Primeiro cite:nova2026.")
        self.assertEqual(conferir(capitulo), [])
        self.assertEqual(conferir(capitulo, todas=True),
                         [("citacao", "intro.org", 3)])

    def test_entrada_de_outro_paragrafo_nao_vale(self):
        capitulo = CAPITULO.replace("cite:edwards2009.", "cite:gallaba2015.")
        self.assertEqual(sorted(conferir(capitulo)),
                         [("citacao", "intro.org", 9),
                          ("entrada", "edwards2009.org", 5)])

    def test_entrada_sem_citacao(self):
        capitulo = CAPITULO.replace(" [[cite:blackheath2016][p. 7]]", "")
        self.assertEqual(conferir(capitulo),
                         [("entrada", "blackheath2016.org", 3)])

    def test_link_casa_com_quebra_de_linha_e_maiusculas(self):
        capitulo = CAPITULO.replace("é comum usar", "é COMUM\n usar")
        self.assertEqual(conferir(capitulo), [])

    def test_link_que_nao_casa(self):
        capitulo = CAPITULO.replace("Para coordenar eventos", "Para ligar eventos")
        self.assertEqual(sorted(conferir(capitulo)),
                         [("link", "blackheath2016.org", 3),
                          ("link", "edwards2009.org", 3),
                          ("link", "fischer2007.org", 1)])
        # sem afirmação, as citações do parágrafo só aparecem com --todas
        problemas = conferir(capitulo, todas=True)
        self.assertEqual(sum(t == "citacao" for t, _, _ in problemas), 3)

    def test_link_no_meio_do_paragrafo(self):
        capitulo = CAPITULO.replace(
            "\nTrês estudos", "\nOutra frase cite:edwards2009.\nTrês estudos")
        self.assertIn(("link", "roy2009.org", 1), conferir(capitulo))

    def test_link_no_item_de_lista(self):
        capitulo = CAPITULO.replace("Três estudos", "  - Três estudos")
        self.assertEqual(conferir(capitulo), [])

    def test_link_depois_da_citacao_que_abre_o_paragrafo(self):
        for abertura in ("[[textcite:edwards2009][p. 926]]", "textcite:edwards2009"):
            capitulo = CAPITULO.replace("Três estudos", abertura + " Três estudos")
            self.assertEqual(conferir(capitulo), [], abertura)

    def test_link_depois_do_latex_que_abre_o_paragrafo(self):
        for abertura in (r"@@latex:\alvotexto{intro:x}@@",
                         r"@@latex:\alvotexto{intro:x}@@ ",
                         r"- @@latex:\alvotexto{x}@@",
                         r"@@latex:\alvotexto{x}@@ textcite:edwards2009 ",
                         r"@@latex:\realce{@@",
                         "@@latex:\\notaproxima{Nota, com: sinais.}@@\n"):
            capitulo = CAPITULO.replace("Três estudos", abertura + "Três estudos")
            self.assertEqual(conferir(capitulo), [], abertura)
        # a busca que leva o comando também casa no começo, como no Org
        capitulo = CAPITULO.replace("Três estudos",
                                    r"@@latex:\alvotexto{x}@@Três estudos")
        matriz = {chave: texto.replace(
            "::Três estudos", r"::@@latex:\alvotexto{x}@@Três estudos")
            for chave, texto in MATRIZ.items()}
        self.assertEqual(conferir(capitulo, matriz), [])

    def test_latex_depois_da_citacao_que_abre_o_paragrafo(self):
        for citacao in ("textcite:edwards2009 ", "textcite:edwards2009",
                        "[[textcite:edwards2009][p. 926]]"):
            capitulo = CAPITULO.replace(
                "Três estudos",
                citacao + r"@@latex:\alvotexto{x}@@Três estudos")
            self.assertEqual(conferir(capitulo), [], citacao)

    def test_busca_dentro_da_abertura_cai_no_meio(self):
        for abertura, busca in (
                (r"@@latex:\alvotexto{x}@@", r"x}@@Três estudos medem"),
                ("@@latex:\\notaproxima{Três estudos medem}@@\n",
                 "Três estudos medem"),
                ("@@html:<b>@@", "Três estudos medem")):
            capitulo = CAPITULO.replace("Três estudos", abertura + "Três estudos")
            matriz = {chave: texto.replace("::Três estudos medem", "::" + busca)
                      for chave, texto in MATRIZ.items()}
            self.assertIn(("link", "roy2009.org", 1),
                          conferir(capitulo, matriz), abertura)

    def test_latex_no_meio_e_no_fim_do_paragrafo(self):
        capitulo = CAPITULO.replace(
            "o peso", r"o @@latex:\realce{@@peso@@latex:}\alvonota{x}@@"
        ).replace("fim.", r"fim.@@latex:\alvonota{y}@@")
        self.assertEqual(conferir(capitulo), [])
        self.assertEqual(conferir(capitulo, todas=True), [])

    def test_gaveta_do_titulo_fica_fora_do_paragrafo(self):
        capitulo = CAPITULO.replace(
            "\nTrês estudos",
            "\n* Seção\n  :PROPERTIES:\n  :CUSTOM_ID: sec:x\n  :END:\n"
            "  @@latex:\\notaproxima{N}@@\n  Três estudos")
        self.assertEqual(conferir(capitulo), [])
        paragrafo, = [t for t in cf.trechos(capitulo) if "três" in t.texto]
        self.assertEqual(paragrafo.linha, capitulo.splitlines().index(
            "  @@latex:\\notaproxima{N}@@") + 1)
        # a linha de planejamento antes da gaveta também sai
        capitulo = CAPITULO.replace(
            "\nTrês estudos",
            "\n* Seção\nSCHEDULED: <2026-11-20 Fri>\n:PROPERTIES:\n:END:\n"
            "Três estudos")
        self.assertEqual(conferir(capitulo), [])
        paragrafo, = [t for t in cf.trechos(capitulo) if t.numero
                      and "três" in t.texto]
        self.assertTrue(paragrafo.texto.startswith("três estudos"))
        # e a linha de planejamento sem gaveta
        capitulo = CAPITULO.replace(
            "\nTrês estudos",
            "\n* Seção\nDEADLINE: <2026-11-20 Fri>\nTrês estudos")
        self.assertEqual(conferir(capitulo), [])
        # a busca que casa antes numa propriedade, onde o Org abre o link,
        # cai no título
        capitulo = CAPITULO.replace(
            "\nTrês estudos",
            "\n* Seção\n:PROPERTIES:\n:DESCRIPTION: Três estudos medem\n"
            ":END:\nTrês estudos")
        self.assertIn(("link", "roy2009.org", 1), conferir(capitulo))

    def test_gaveta_mudada_nao_altera_o_titulo_no_desde(self):
        anterior = CAPITULO.replace(
            "\nTrês estudos",
            "\n* Seção cite:edwards2009\n:PROPERTIES:\n:CUSTOM_ID: sec:a\n"
            ":END:\nTrês estudos")
        capitulo = anterior.replace("sec:a", "sec:b")
        self.assertEqual(conferir(capitulo, anterior=anterior), [])

    def test_latex_no_meio_nao_abre_o_paragrafo(self):
        capitulo = CAPITULO.replace(
            "\nTrês estudos",
            "\nOutra frase cite:edwards2009. @@latex:\\alvotexto{x}@@Três estudos")
        self.assertIn(("link", "roy2009.org", 1), conferir(capitulo))

    def test_link_escapado_para_o_paragrafo_que_abre_com_sigla(self):
        for abertura, busca in (("As [[glspl:dc]] de", r"As \[\[glspl:dc\]\] de"),
                                ("O [[gls:pr]], que", r"O \[\[gls:pr\]\], que")):
            capitulo = CAPITULO.replace("Três estudos", abertura)
            matriz = {chave: texto.replace("::Três estudos medem", "::" + busca)
                      for chave, texto in MATRIZ.items()}
            self.assertEqual(conferir(capitulo, matriz), [], abertura)
        # sem o escape, o ]] da sigla fecha o link, e o título fica sem busca
        a, = cf.matriz("* [[file:../intro.org::As [[glspl:dc]] de]]\n",
                       "k", "k.org")
        self.assertIsNone(a.busca)


class Desde(unittest.TestCase):
    def test_so_os_paragrafos_alterados(self):
        vazia = {"x": "* [[file:../intro.org::Para coordenar eventos]]\n"}
        self.assertEqual(len(conferir(matriz=vazia, todas=True)), 8)
        self.assertEqual(len(conferir(matriz=vazia)), 4)  # o §2 e a entrada x
        # quebra de linha nova não conta como alteração
        anterior = CAPITULO.replace("é comum usar", "é comum\nusar")
        self.assertEqual(conferir(matriz=vazia, anterior=anterior),
                         [("entrada", "x.org", 1)])
        anterior = CAPITULO.replace("Três estudos", "Dois estudos")
        self.assertEqual(conferir(matriz=vazia, anterior=anterior),
                         [("entrada", "x.org", 1),
                          ("citacao", "intro.org", 9),
                          ("citacao", "intro.org", 10),
                          ("citacao", "intro.org", 10),
                          ("citacao", "intro.org", 10)])

    def test_entrada_sem_citacao_vale_no_capitulo_todo(self):
        capitulo = CAPITULO.replace(" [[cite:blackheath2016][p. 7]]", "")
        self.assertEqual(conferir(capitulo, anterior=capitulo),
                         [("entrada", "blackheath2016.org", 3)])


GLOSSARIO = textwrap.dedent("""\
    % Comentário com \\cite{comentada}.

    \\newglossaryentry{notacao}{name={notação}, sort={notacao},
      % outro \\cite{comentada}
      description={Uma definição \\cite[p.~108]{blackwell2003}.}}

    \\newglossaryentry{combinacao}{name={combinação},
      description={Outra \\cites[p.~67]{meijer2012}[p.~72]{edwards2009,kiss2014}.}}

    \\newglossaryentry{nucleo}{name={núcleo}, description={Sem fonte.}}
    """)


class Glossario(unittest.TestCase):
    def test_uma_entrada_por_comando_com_as_citacoes_do_latex(self):
        partes = cf.entradas_do_glossario(GLOSSARIO)
        self.assertEqual([p.numero for p in partes], [1, 2, 3])
        self.assertEqual([p.linha for p in partes], [3, 7, 10])
        self.assertEqual(partes[0].citacoes, {"blackwell2003": 5})
        self.assertEqual(list(partes[1].citacoes),
                         ["meijer2012", "edwards2009", "kiss2014"])
        self.assertEqual(partes[2].citacoes, {})

    def citadas(self, descricao):
        texto = "\\newglossaryentry{x}{name={x},\n" + descricao + "}\n"
        return list(cf.entradas_do_glossario(texto)[0].citacoes)

    def test_comentario_no_fim_da_linha_nao_cita(self):
        self.assertEqual(self.citadas("Texto. % \\cite{comentada}"), [])
        self.assertEqual(self.citadas("100\\% \\cite{real}"), ["real"])
        self.assertEqual(self.citadas("Fim\\\\% \\cite{comentada}"), [])
        self.assertEqual(self.citadas("Fim\\\\\\% \\cite{real}"), ["real"])

    def test_so_as_chaves_sao_citadas(self):
        self.assertEqual(
            self.citadas("\\cite[\\emph{passim}]{real} {\\emph{outro}}"),
            ["real"])

    def test_o_cite_le_um_argumento_so(self):
        for descricao in ("\\cite{real}{outro}",
                          "\\cite{real}{\\emph{outro}}",
                          "\\parencite[p.~1]{real}{outro}"):
            self.assertEqual(self.citadas(descricao), ["real"], descricao)

    def test_o_cites_le_todos_os_argumentos(self):
        self.assertEqual(self.citadas("\\cites{a}{b}[p.~3]{c,d}"),
                         ["a", "b", "c", "d"])

    def test_espaco_e_quebra_de_linha_entre_as_partes(self):
        self.assertEqual(self.citadas("\\cite {a}"), ["a"])
        self.assertEqual(self.citadas("\\cite\n  [p.~1]\n  {a}"), ["a"])
        self.assertEqual(self.citadas("\\cites[p.~1]{a}\n  [p.~2]{b}"),
                         ["a", "b"])
        self.assertEqual(self.citadas("\\cites {a} {b}"), ["a", "b"])

    def test_a_linha_e_a_de_cada_chave(self):
        partes = cf.entradas_do_glossario(
            "\\newglossaryentry{x}{\\cite{a,\n b}\n\\cite{c,\n\n d}}\n")
        self.assertEqual(partes[0].citacoes, {"a": 1, "b": 2, "c": 3, "d": 5})

    def test_chave_vazia_nao_conta(self):
        self.assertEqual(self.citadas("\\cite{a,}"), ["a"])
        self.assertEqual(self.citadas("\\cite{}"), [])
        self.assertEqual(self.citadas("\\cites{}{a}"), ["a"])

    def test_colchete_entre_chaves_no_opcional(self):
        self.assertEqual(self.citadas("\\cite[{a]b}]{k}"), ["k"])
        self.assertEqual(self.citadas("\\cites[{a]b}]{k}{l}"), ["k", "l"])

    def test_parenteses_do_cites(self):
        self.assertEqual(self.citadas("\\cites(pre)(pos)[p.~1]{a}[p.~2]{b}"),
                         ["a", "b"])
        self.assertEqual(self.citadas("\\cites(pre){a}{b}"), ["a", "b"])

    def test_partes_da_referencia_tambem_citam(self):
        for comando in ("citeauthor", "Citeauthor", "citeauthor*", "citetitle",
                        "citetitle*", "citeyear", "citeyear*", "citedate",
                        "citedate*", "citeurl", "citefield", "citename",
                        "citelist", "citelastname", "citeyearorsh",
                        "citeyearorsh*"):
            self.assertEqual(self.citadas("\\" + comando + "{a}{outro}"),
                             ["a"], comando)
        self.assertEqual(self.citadas("\\citeauthor{a,\n b} (\\citeyear[x]{c})"),
                         ["a", "b", "c"])

    def test_footcitetext_le_um_argumento_so(self):
        self.assertEqual(self.citadas("\\footcitetext[p.~1]{a}{outro}"), ["a"])
        self.assertEqual(self.citadas("\\Footcitetext{a}{outro}"), ["a"])
        self.assertEqual(self.citadas("\\footcitetexts(pre)[p.~1]{a}{b}"),
                         ["a", "b"])
        self.assertEqual(self.citadas("\\Footcitetexts{a}{b}"), ["a", "b"])

    def test_apud_le_todos_os_argumentos(self):
        self.assertEqual(self.citadas("\\apud[p.~1]{a}[p.~2]{b}"), ["a", "b"])
        self.assertEqual(self.citadas("\\apud(pre)(pos){a}"), ["a"])
        self.assertEqual(self.citadas("\\apud{a}"), ["a"])

    def test_volcite_tira_o_volume(self):
        for comando in ("volcite", "pvolcite", "ftvolcite", "Pvolcite",
                        "volcite*"):
            self.assertEqual(
                self.citadas("\\" + comando + "[pre]{2}[10]{a}{outro}"), ["a"],
                comando)
        self.assertEqual(self.citadas("\\volcite\n {2}\n {a,b}"), ["a", "b"])

    def test_volcites_tira_cada_volume(self):
        self.assertEqual(
            self.citadas("\\volcites(pre)(pos){2}[10]{a}[pre]{3}{b}"),
            ["a", "b"])
        self.assertEqual(self.citadas("\\pvolcites{2}{a}{3}{b}"), ["a", "b"])

    def test_volume_com_chaves_dentro(self):
        self.assertEqual(self.citadas("\\volcite{\\textbf{2}}{a}"), ["a"])
        self.assertEqual(self.citadas("\\volcite{\\textbf{2}{x}}{a}"), ["a"])
        self.assertEqual(
            self.citadas("\\volcites{1}{a}{\\textbf{2}}{b}{3}{c}"),
            ["a", "b", "c"])

    def test_volcite_entre_outras_citacoes_fica_na_ordem(self):
        self.assertEqual(self.citadas("\\cite{a} \\volcite{2}{b} \\cite{c}"),
                         ["a", "b", "c"])

    def test_a_linha_do_volcite_e_a_da_chave(self):
        partes = cf.entradas_do_glossario(
            "\\newglossaryentry{x}{\\volcite{2}\n{a}}\n")
        self.assertEqual(partes[0].citacoes, {"a": 2})

    def test_comando_que_nao_cita_fica_de_fora(self):
        for comando in ("AtEveryCitekey", "citereset", "citeauthors",
                        "citeurldate", "footcitetextfoo", "apudfoo",
                        "volcitefoo"):
            self.assertEqual(self.citadas("\\" + comando + "{a}"), [], comando)

    def test_capitulo_por_link_simbolico_usa_a_matriz_da_pasta_dele(self):
        with tempfile.TemporaryDirectory() as d:
            raiz = Path(d).resolve()
            (raiz / "texto").mkdir()
            (raiz / "outra").mkdir()
            (raiz / "outra/intro.org").write_text("")
            (raiz / "texto/intro.org").symlink_to(raiz / "outra/intro.org")
            self.assertEqual(cf.pasta_da_matriz(str(raiz / "texto/intro.org")),
                             str(raiz / "texto/fontes"))

    def test_entrada_recuada(self):
        partes = cf.entradas_do_glossario("  \\newglossaryentry{x}{\\cite{a}}\n")
        self.assertEqual([p.citacoes for p in partes], [{"a": 1}])

    def test_linha_em_branco_nao_corta_a_entrada(self):
        self.assertEqual(self.citadas("Texto.\n\n\\cite{real}"), ["real"])

    def conferir(self, matriz, todas=False, anterior=None):
        cap = cf.Capitulo("texto/latex/glossario.tex", GLOSSARIO, afirmacoes(matriz),
                          anterior, todas, cf.entradas_do_glossario)
        return [(tipo, arquivo) for tipo, arquivo, _, _ in cap.problemas]

    def link(self, rotulo):
        return ("* [[file:../latex/glossario.tex::newglossaryentry{"
                + rotulo + "}][glossario: x]], p. 1\n")

    def test_busca_pelo_rotulo(self):
        self.assertEqual(
            self.conferir({"blackwell2003": self.link("notacao")}), [])

    def test_entrada_que_nao_cita_a_chave(self):
        self.assertEqual(
            self.conferir({"blackwell2003": self.link("nucleo")}),
            [("entrada", "blackwell2003.org")])

    def test_rotulo_que_nao_existe(self):
        self.assertEqual(
            self.conferir({"blackwell2003": self.link("sumiu")}),
            [("link", "blackwell2003.org")])

    def test_citacao_sem_entrada_so_com_todas(self):
        self.assertEqual(self.conferir({}), [])
        self.assertEqual(
            [p[0] for p in self.conferir({}, todas=True)], ["citacao"] * 4)

    def test_desde_so_a_entrada_alterada(self):
        anterior = GLOSSARIO.replace("Outra", "Antes")
        self.assertEqual(
            [p[0] for p in self.conferir({}, anterior=anterior)],
            ["citacao"] * 3)


class Script(unittest.TestCase):
    """O script inteiro, num repositório git temporário."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.raiz = Path(self.tmp.name)
        (self.raiz / "texto/fontes").mkdir(parents=True)
        (self.raiz / "texto/intro.org").write_text(CAPITULO)
        for chave, texto in MATRIZ.items():
            self.escrever(chave, texto)
        (self.raiz / "texto/modelos.org").write_text("Sem matriz cite:x.\n")
        git = ["git", "-C", str(self.raiz), "-c", "user.name=t",
               "-c", "user.email=t@t", "-c", "core.hooksPath=/dev/null"]
        subprocess.run(git[:3] + ["init", "-q"], check=True)
        subprocess.run(git + ["add", "."], check=True)
        subprocess.run(git + ["commit", "-qm", "x", "--no-verify"], check=True)

    def tearDown(self):
        self.tmp.cleanup()

    def escrever(self, chave, texto):
        (self.raiz / f"texto/fontes/{chave}.org").write_text(texto)

    def rodar(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *args],
                              cwd=self.raiz, capture_output=True, text=True)

    def test_matriz_em_dia_sai_com_zero(self):
        r = self.rodar()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("texto/intro.org: 3 parágrafos, 7 afirmações; "
                      "matriz em dia", r.stdout)
        self.assertIn("texto/modelos.org: 1 parágrafos, 0 afirmações; "
                      "matriz em dia", r.stdout)

    def test_problema_sai_com_um_e_lista_por_tipo(self):
        (self.raiz / "texto/intro.org").write_text(
            CAPITULO.replace("Para coordenar", "Para ligar")
                    .replace(" textcite:roy2009:", "")
                    .replace("Três estudos medem o peso cite:edwards2009.",
                             "Três estudos medem o peso cite:nova2026."))
        r = self.rodar()
        self.assertEqual(r.returncode, 1)
        self.assertIn("Citações sem entrada na matriz (1):", r.stdout)
        self.assertIn("texto/intro.org:9: §3 nova2026", r.stdout)
        self.assertIn("Entradas da matriz sem citação no texto (2):", r.stdout)
        self.assertIn("texto/fontes/roy2009.org:1: §3 roy2009", r.stdout)
        self.assertIn("texto/fontes/edwards2009.org:5: §3 edwards2009",
                      r.stdout)
        self.assertIn("Links quebrados na matriz (3):", r.stdout)
        self.assertIn("texto/fontes/fischer2007.org:1:", r.stdout)

    def test_todas_aponta_os_paragrafos_sem_afirmacao(self):
        r = self.rodar("--todas")
        self.assertEqual(r.returncode, 1)
        self.assertIn("texto/modelos.org:1: §1 x", r.stdout)
        r = self.rodar("--todas", "--desde", "HEAD")
        self.assertEqual(r.returncode, 2)

    def test_desde_aponta_so_as_citacoes_alteradas(self):
        (self.raiz / "texto/fontes/fischer2007.org").unlink()
        (self.raiz / "texto/intro.org").write_text(
            CAPITULO.replace("Primeiro parágrafo, sem fonte.",
                             "Primeiro cite:nova2026."))
        r = self.rodar("--desde", "HEAD")
        self.assertEqual(r.returncode, 1)
        self.assertIn("3 parágrafos, 1 alterados desde HEAD", r.stdout)
        self.assertIn("texto/intro.org:3: §1 nova2026", r.stdout)
        self.assertNotIn("fischer2007", r.stdout)  # §2 não mudou
        r = self.rodar("texto/modelos.org", "--desde", "HEAD")
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_desde_com_capitulo_novo_em_outra_lingua(self):
        (self.raiz / "texto/novo.org").write_text("Novo cite:nova2026.\n")
        r = subprocess.run([sys.executable, str(SCRIPT), "--desde", "HEAD"],
                           cwd=self.raiz, capture_output=True, text=True,
                           env={**os.environ, "LC_ALL": "pt_BR.UTF-8",
                                "LANGUAGE": ""})
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("texto/novo.org:1: §1 nova2026", r.stdout)

    def test_afirmacao_fora_dos_capitulos(self):
        self.escrever("nada2020", "* [[file:../nada.org::Começo]], p. 1\n"
                                  "* Sem link, p. 2\n")
        r = self.rodar()
        self.assertEqual(r.returncode, 1)
        self.assertIn("texto/fontes/: 2 afirmações fora dos capítulos",
                      r.stdout)
        self.assertIn("texto/fontes/nada2020.org:1: aponta para ../nada.org",
                      r.stdout)
        self.assertIn("texto/fontes/nada2020.org:2: título sem link",
                      r.stdout)

    def escrever_glossario(self):
        (self.raiz / "texto/latex").mkdir(parents=True)
        (self.raiz / "texto/latex/glossario.tex").write_text(GLOSSARIO)
        self.escrever("blackwell2003", "* [[file:../latex/glossario.tex::"
                                       "newglossaryentry{notacao}]], p. 108\n")

    def test_glossario_entra_no_padrao(self):
        self.escrever_glossario()
        r = self.rodar()
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("texto/latex/glossario.tex: 3 parágrafos, 1 afirmações; "
                      "matriz em dia", r.stdout)

    def test_glossario_na_linha_de_comando_le_a_matriz_de_texto(self):
        self.escrever_glossario()
        r = self.rodar("texto/latex/glossario.tex")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("1 afirmações", r.stdout)
        self.assertNotIn("intro.org", r.stdout)

    def test_glossario_com_o_caminho_relativo_a_latex(self):
        self.escrever_glossario()
        r = subprocess.run([sys.executable, str(SCRIPT), "glossario.tex"],
                           cwd=self.raiz / "texto/latex", capture_output=True,
                           text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("1 afirmações", r.stdout)

    def test_outro_tex_nao_conta_como_glossario(self):
        (self.raiz / "texto/latex").mkdir(parents=True)
        (self.raiz / "texto/latex/siglas.tex").write_text(GLOSSARIO)
        self.assertEqual(self.rodar("--todas", "texto/latex/siglas.tex").returncode, 0)

    def test_entrada_do_glossario_sem_citacao(self):
        self.escrever_glossario()
        self.escrever("blackwell2003", "* [[file:../latex/glossario.tex::"
                                       "newglossaryentry{nucleo}]], p. 108\n")
        r = self.rodar()
        self.assertEqual(r.returncode, 1)
        self.assertIn("texto/fontes/blackwell2003.org:1: §3 blackwell2003",
                      r.stdout)

    def test_capitulo_na_linha_de_comando(self):
        r = self.rodar("texto/modelos.org")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertNotIn("intro.org", r.stdout)
        self.escrever("x", "* [[file:../modelos.org::Sem matriz]]\n")
        self.assertEqual(self.rodar("texto/intro.org").returncode, 0)

    def test_paragrafos_na_ordem_do_texto(self):
        (self.raiz / "texto/fontes/roy2009.org").unlink()
        r = self.rodar("--paragrafos", "texto/intro.org")
        self.assertEqual(r.returncode, 1)
        saida = r.stdout
        self.assertLess(saida.index("texto/intro.org:5: §2 «Para coordenar"),
                        saida.index("texto/intro.org:9: §3 «Três estudos"))
        # as afirmações na ordem das citações, com o corpo embaixo
        self.assertLess(saida.index("blackheath2016.org:3: blackheath2016, p. 7"),
                        saida.index("fischer2007.org:1: fischer2007, p. 134"))
        self.assertLess(saida.index("fischer2007, p. 134"),
                        saida.index("edwards2009.org:3: edwards2009, p. 926"))
        self.assertIn("    - Trecho: “Callback Hell.”", saida)
        self.assertIn("  roy2009: sem entrada", saida)
        self.assertNotIn("§1", saida.split("texto/intro.org: ")[0])
        # com --desde, só os parágrafos alterados
        r = self.rodar("--paragrafos", "--desde", "HEAD", "texto/intro.org")
        self.assertNotIn("«", r.stdout)


if __name__ == "__main__":
    unittest.main()
