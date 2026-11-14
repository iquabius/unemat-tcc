# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Testes do scripts/metricas_texto.py.

Cada teste grava um texto pequeno num diretório temporário e confere o que o
script mede nele: as palavras que conta, os parágrafos que separa, as siglas
que expande e os avisos que dá. Só a biblioteca padrão, sem rede:

    python3 -m unittest discover -s tests -v      # da raiz da skill
"""

import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))

import metricas_texto as mt  # noqa: E402

GLOSSARIO = r"""
% Comentário com \newglossaryentry{falsa}{text={FALSA}}
\newglossaryentry{pr}{type=\acronymtype, name={PR}, sort={PR},
  text={PR}, first={\emph{programação reativa} (PR)},
  description={Programação reativa}}

\newglossaryentry{dc}{type=\acronymtype, name={DC},
  text={DC}, plural={DCs},
  first={\emph{Dimensão Cognitiva} (DC), do inglês \emph{Cognitive Dimension}},
  firstplural={\emph{Dimensões Cognitivas} (DCs), do inglês \emph{Cognitive Dimensions}},
  description={Dimensões Cognitivas, com vírgula, dentro das chaves}}

\newglossaryentry{html}{name={HTML}, text={HTML}, first={HTML},
  description={HyperText Markup Language}}

\newglossaryentry{api}{name={API}, text={API},
  first={API (\emph{Application Programming Interface})},
  description={Application Programming Interface}}

\newacronym{ui}{UI}{interface de usuário}
"""


class Projeto(unittest.TestCase):
    """Um projeto de brinquedo: pasta com .git, mestre em latex/ e textos."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.raiz = Path(self._tmp.name)
        (self.raiz / ".git").mkdir()
        mt.GLOSSARIO_OPCAO.clear()
        mt._glossarios.clear()

    def tearDown(self):
        mt.GLOSSARIO_OPCAO.clear()
        mt._glossarios.clear()
        self._tmp.cleanup()

    def grava(self, nome, texto):
        p = self.raiz / nome
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(textwrap.dedent(texto).lstrip("\n"), encoding="utf-8")
        return p

    def com_glossario(self):
        self.grava("latex/siglas.tex", GLOSSARIO)
        self.grava("latex/tcc.tex", r"""
            \usepackage{glossaries}
            \loadglsentries{siglas}
            """)

    def texto(self, arquivo):
        """Texto medido, um parágrafo por item."""
        return [" ".join(t for _, t in par) for par in mt.paragrafos(arquivo)]

    def palavras(self, arquivo):
        return sum(len(mt.palavras(p)) for p in self.texto(arquivo))

    def avisos(self, arquivo):
        return {titulo: itens for titulo, itens, _ in mt.siglas(arquivo) if itens}


class LimpezaDoOrg(Projeto):

    def test_porcentagem_no_org_e_texto_e_nao_comentario(self):
        f = self.grava("a.org", "O jQuery está em 65,5% dos sites, e o React em 6,0% deles.\n")
        self.assertEqual(self.texto(f), ["O jQuery está em 65,5 dos sites, e o React em 6,0 deles."])

    def test_nota_todo_com_enquote_sai_inteira(self):
        f = self.grava("a.org", r"""
            Antes da nota. @@latex:\todo[inline]{Termos: \enquote{comparar} e \enquote{avaliar} ficam.}@@ Depois.
            """)
        self.assertEqual(self.texto(f), ["Antes da nota. Depois."])

    def test_trecho_latex_nao_conta_a_palavra_latex(self):
        f = self.grava("a.org", "Um @@latex:\\emph{dois}@@ três.\n")
        self.assertEqual(self.texto(f), ["Um dois três."])

    def test_trecho_de_outro_formato_de_exportacao_sai(self):
        f = self.grava("a.org", "Um @@html:<b>dois</b>@@ três.\n")
        self.assertEqual(self.palavras(f), 2)

    def test_linha_so_com_nota_nao_quebra_o_paragrafo(self):
        f = self.grava("a.org", """
            Primeira linha.
            @@latex:\\todo{Nota na margem.}@@
            Segunda linha.

            Outro parágrafo.
            """)
        self.assertEqual(self.texto(f), ["Primeira linha. Segunda linha.", "Outro parágrafo."])

    def test_citacao_narrativa_vira_autor_e_parentetica_sai(self):
        f = self.grava("a.org", "textcite:green1989 propõe as dimensões [[cite:green1996][p. 3]].\n")
        self.assertEqual(self.texto(f), ["Autor propõe as dimensões ."])

    def test_citacao_do_org_ref_3_sai_inteira(self):
        f = self.grava("a.org", """
            Um cite:&a;&b, Parencite:c e [[cites:&d p. 93;&e p. 229][ver]] fim.
            Segundo Textcite:f, e [[textcite:&g;&h]] concordam.
            """)
        self.assertEqual(self.texto(f), ["Um , e fim. Segundo Autor, e Autor concordam."])

    def test_citacao_no_markdown_tambem_sai(self):
        f = self.grava("a.md", "Texto com \\cite{a} e cite:b aqui, como diz \\textcite{c}.\n")
        self.assertEqual(self.texto(f), ["Texto com e aqui, como diz Autor."])

    def test_citeauthor_com_maiuscula_vira_autor(self):
        f = self.grava("a.org", "Citeauthor:a propõe, e [[Citeauthor:b][p. 2]] também, como [[Cite:c]].\n")
        self.assertEqual(self.texto(f), ["Autor propõe, e Autor também, como ."])

    def test_tipo_com_asterisco_sai_do_texto(self):
        f = self.grava("a.org", "Para citeauthor*:a, a ideia [[citep*:b][p. 2]] vale, como citep*:c.\n")
        self.assertEqual(self.texto(f), ["Para Autor, a ideia vale, como ."])

    def test_palavra_terminada_em_cite_fica_no_texto(self):
        f = self.grava("a.org", "Explicite:o objetivo, como cite:a.\n")
        self.assertEqual(self.texto(f), ["Explicite:o objetivo, como ."])

    def test_pontuacao_colada_a_citacao_fica_no_texto(self):
        f = self.grava("a.org", "Uma frase cite:a. Outra frase cite:b,c. Segundo textcite:d: três.\n")
        self.assertEqual(self.texto(f), ["Uma frase . Outra frase . Segundo Autor: três."])
        self.assertEqual(len(mt.frases(mt.paragrafos(f)[0])), 3)

    def test_citacao_quebrada_de_linha_sai_sem_mudar_as_linhas(self):
        f = self.grava("a.org", "Antes [[cites:&a p. 93;\n&b p. 229]] depois.\nOutra linha.\n")
        self.assertEqual(mt.paragrafos(f), [[(1, "Antes"), (2, "depois."), (3, "Outra linha.")]])

    def test_multicite_quebrado_de_linha_sai_inteiro(self):
        f = self.grava("a.tex", "Antes \\cites[][p. 93]{a}\n  [][p. 229]{b} depois.\nOutra linha.\n")
        self.assertEqual(mt.paragrafos(f), [[(1, "Antes"), (2, "depois."), (3, "Outra linha.")]])

    def test_multicite_com_comentario_no_fim_da_linha_sai_inteiro(self):
        f = self.grava("a.tex", "Antes \\cites{a}%\n  [][p. 229]{b} depois.\n")
        self.assertEqual(mt.paragrafos(f), [[(1, "Antes"), (2, "depois.")]])

    def test_linha_so_com_citacao_nao_quebra_o_paragrafo(self):
        org = self.grava("a.org", """
            Uma frase que segue
            [[cite:a][p. 2]]
            e continua. Antes [[cites:&b p. 1;
            &c p. 2;
            &d p. 3]] depois.

            Outro parágrafo.
            """)
        tex = self.grava("a.tex", "Uma frase que segue\n\\cite[p. 2]{a}\ne continua.\n")
        self.assertEqual(self.texto(org), ["Uma frase que segue e continua. Antes depois.", "Outro parágrafo."])
        self.assertEqual(self.texto(tex), ["Uma frase que segue e continua."])
        rel = mt.orcamento([str(org)], 0)
        self.assertIn("Total: 10 palavras em 2 parágrafos; 4 fontes distintas.", rel)

    def test_titulos_comentarios_e_blocos_ficam_fora(self):
        f = self.grava("a.org", """
            * Um título
            # um comentário
            #+begin_src js
            const x = 1;
            #+end_src
            Só esta frase conta.
            """)
        self.assertEqual(self.texto(f), ["Só esta frase conta."])


class LimpezaDoLatex(Projeto):

    def test_nota_de_rodape_e_paragrafo_a_parte(self):
        f = self.grava("a.tex", "Texto corrido.\\footnote{Nota com \\emph{ênfase}.} Continua.\n")
        self.assertEqual(self.texto(f), ["Texto corrido. Continua.", "Nota com ênfase."])

    def test_comentario_e_figura_ficam_fora(self):
        f = self.grava("a.tex", r"""
            Frase. % comentário que não conta
            \begin{figure}
            \caption{Legenda}
            \end{figure}
            """)
        self.assertEqual(self.texto(f), ["Frase."])

    def test_apud_sai_inteiro_e_o_narrativo_vira_autor(self):
        f = self.grava("a.tex", "Como \\apud[p. 3]{a}{b}, \\textapud{c}{d} diz, e \\apudonline{e}{f} também.\n")
        self.assertEqual(self.texto(f), ["Como , Autor diz, e Autor também."])

    def test_narrativas_do_natbib_e_do_abntex2_viram_autor(self):
        tex = self.grava("a.tex", "\\citet{a} e \\Citet*{b} propõem, \\citeonline{c} diz, \\citetitle{d} sai.\n")
        org = self.grava("a.org", "citet:a e [[Citet*:b]] propõem, citeonline:c diz, citetitle:d sai.\n")
        for f in (tex, org):
            self.assertEqual(self.texto(f), ["Autor e Autor propõem, Autor diz, sai."])

    def test_citeauthoronline_do_abntex2_vira_autor(self):
        tex = self.grava("a.tex", "\\citeauthoronline{a} diz.\n")
        org = self.grava("a.org", "citeauthoronline:a diz.\n")
        for f in (tex, org):
            self.assertEqual(self.texto(f), ["Autor diz."])

    def test_citealt_do_natbib_vira_autor_e_o_citealp_nao(self):
        tex = self.grava("a.tex", "\\citealt{a} mostra, e \\Citealt*{b} também (\\citealp{c}).\n")
        org = self.grava("a.org", "citealt:a mostra, e [[Citealt*:b]] também (citealp:c).\n")
        for f in (tex, org):
            self.assertEqual(self.texto(f), ["Autor mostra, e Autor também ( )."])

    def test_volcite_sai_inteiro_e_o_narrativo_vira_autor(self):
        f = self.grava("a.tex", "\\tvolcite{2}[p. 3]{a} diz, como \\pvolcite{1}{b} e \\Tvolcites{1}{c}{2}{d}.\n")
        self.assertEqual(self.texto(f), ["Autor diz, como e Autor."])

    def test_comando_de_dois_grupos_deixa_o_grupo_seguinte_no_texto(self):
        f = self.grava("a.tex", "Como \\textapud{a}{b} {\\em diz} e \\volcite{2}{c} {\\em mostra}.\n")
        self.assertEqual(self.texto(f), ["Como Autor diz e mostra."])

    def test_citacoes_saem_e_a_narrativa_vira_autor(self):
        f = self.grava("a.tex", r"""
            Um \cites[][p. 93]{a}[][p. 229]{b} e \cite[p. 2]{c} fim.
            \Textcites{d}{e} propõem, como \textcite[p. 3]{f} e \citeauthor{g}.
            """)
        self.assertEqual(self.texto(f), ["Um e fim. Autor propõem, como Autor e Autor."])

    def test_citacao_dentro_da_nota_de_rodape_sai(self):
        f = self.grava("a.tex", "Texto.\\footnote{Ver \\cites{a}{b} e \\textcite{c}.}\n")
        self.assertEqual(self.texto(f), ["Texto.", "Ver e Autor."])


class LeituraDoGlossario(Projeto):

    def setUp(self):
        super().setUp()
        self.entradas = mt.ler_glossario(self.grava("siglas.tex", GLOSSARIO))

    def test_campos_perdem_a_marcacao_latex(self):
        self.assertEqual(self.entradas["pr"]["first"], "programação reativa (PR)")
        self.assertEqual(self.entradas["dc"]["firstplural"],
                         "Dimensões Cognitivas (DCs), do inglês Cognitive Dimensions")

    def test_citacao_no_campo_sai_como_no_texto(self):
        e = mt.ler_glossario(self.grava("outras.tex", r"""
            \newglossaryentry{dc}{name={DC}, text={DC},
              first={Dimensão Cognitiva (DC), de \textcite[p. 2]{green1989}},
              firstplural={Dimensões Cognitivas (DCs) \cites[][p. 1]{a}[][p. 2]{b}}}
            """))["dc"]
        self.assertEqual((e["first"], e["firstplural"]),
                         ("Dimensão Cognitiva (DC), de Autor", "Dimensões Cognitivas (DCs)"))

    def test_padroes_do_glossaries_para_campos_que_faltam(self):
        # plural = text + s; firstplural = first + s quando há first
        self.assertEqual(self.entradas["api"]["plural"], "APIs")
        self.assertEqual(self.entradas["api"]["firstplural"],
                         "API (Application Programming Interface)s")
        self.assertEqual(self.entradas["html"]["firstplural"], "HTMLs")

    def test_newacronym_no_estilo_padrao(self):
        self.assertEqual(self.entradas["ui"], {
            "text": "UI", "plural": "UIs",
            "first": "interface de usuário (UI)",
            "firstplural": "interface de usuários (UIs)"})

    def test_entrada_comentada_nao_entra(self):
        self.assertNotIn("falsa", self.entradas)
        self.assertEqual(set(self.entradas), {"pr", "dc", "html", "api", "ui"})

    def test_virgula_dentro_de_chaves_nao_separa_campos(self):
        c = mt.campos_chave_valor("a={x, y}, b=z, c={{w}, v}")
        self.assertEqual(c, {"a": "x, y", "b": "z", "c": "{w}, v"})


class DescobertaDoGlossario(Projeto):

    def test_loadglsentries_do_mestre_relativo_a_pasta_dele(self):
        self.com_glossario()
        f = self.grava("texto/a.org", "x\n")
        self.assertEqual(mt.achar_glossarios(f), [self.raiz / "latex/siglas.tex"])

    def test_loadglsentries_comentado_e_ignorado(self):
        self.grava("latex/siglas.tex", GLOSSARIO)
        self.grava("latex/tcc.tex", "% \\loadglsentries{siglas}\n")
        f = self.grava("texto/a.org", "x\n")
        self.assertEqual(mt.achar_glossarios(f), [])

    def test_loadglsentries_em_cabecalho_de_org(self):
        self.grava("doc/siglas.tex", GLOSSARIO)
        self.grava("doc/mestre.org", "#+LATEX_HEADER: \\loadglsentries{siglas.tex}\n")
        f = self.grava("doc/cap.org", "x\n")
        self.assertEqual(mt.achar_glossarios(f), [self.raiz / "doc/siglas.tex"])

    def test_node_modules_fica_fora_da_busca(self):
        self.grava("node_modules/pacote/siglas.tex", GLOSSARIO)
        self.grava("node_modules/pacote/mestre.tex", "\\loadglsentries{siglas}\n")
        f = self.grava("a.org", "x\n")
        self.assertEqual(mt.achar_glossarios(f), [])

    def test_copia_da_compilacao_mais_funda_nao_vence_o_mestre(self):
        # A compilação copia o mestre e o glossário de antes para uma pasta do
        # projeto; a cópia velha não pode trocar a forma impressa da sigla.
        self.com_glossario()
        self.grava("pdf/ao-vivo/base/latex/siglas.tex",
                   "\\newglossaryentry{dc}{text={DC}, first={DC velha com mais palavras}}\n")
        self.grava("pdf/ao-vivo/base/latex/tcc.tex", "\\loadglsentries{siglas}\n")
        f = self.grava("texto/a.org", "[[gls:dc]].\n")
        self.assertEqual(mt.achar_glossarios(f), [self.raiz / "latex/siglas.tex"])
        self.assertEqual(self.texto(f), ["Dimensão Cognitiva (DC), do inglês Cognitive Dimension."])

    def test_copia_mais_perto_que_o_mestre_vence(self):
        # A distância é heurística: a cópia na pasta do texto fica mais perto que o
        # mestre em latex/ e toma o lugar dele.
        self.com_glossario()
        self.grava("texto/siglas.tex", "\\newglossaryentry{pr}{text={PR}, first={PR da cópia}}\n")
        self.grava("texto/tcc.tex", "\\loadglsentries{siglas}\n")
        f = self.grava("texto/a.org", "[[gls:pr]].\n")
        self.assertEqual(mt.achar_glossarios(f), [self.raiz / "texto/siglas.tex"])
        self.assertEqual(self.texto(f), ["PR da cópia."])

    def test_cada_documento_usa_o_mestre_mais_perto(self):
        # Dois documentos no mesmo projeto não juntam os glossários.
        self.grava("tese/siglas.tex", "\\newglossaryentry{x}{text={X da tese}}\n")
        self.grava("tese/tese.tex", "\\loadglsentries{siglas}\n")
        self.grava("artigo/latex/siglas.tex", "\\newglossaryentry{x}{text={X do artigo}}\n")
        self.grava("artigo/latex/artigo.tex", "\\loadglsentries{siglas}\n")
        tese = self.grava("tese/cap.org", "[[gls:x]].\n")
        artigo = self.grava("artigo/cap.org", "[[gls:x]].\n")
        self.assertEqual(mt.achar_glossarios(tese), [self.raiz / "tese/siglas.tex"])
        self.assertEqual(mt.achar_glossarios(artigo), [self.raiz / "artigo/latex/siglas.tex"])
        self.assertEqual(self.texto(artigo), ["X do artigo."])

    def test_mestres_a_mesma_distancia_juntam_os_glossarios(self):
        self.com_glossario()
        self.grava("termos/termos.tex", "\\newglossaryentry{t}{text={termo}}\n")
        self.grava("termos/mestre.tex", "\\loadglsentries{termos}\n")
        f = self.grava("texto/a.org", "[[gls:t]] e [[gls:pr]].\n")
        self.assertEqual(mt.achar_glossarios(f), [self.raiz / "latex/siglas.tex",
                                                  self.raiz / "termos/termos.tex"])
        self.assertEqual(self.texto(f), ["termo e programação reativa (PR)."])

    def test_rotulo_com_formas_diferentes_nos_empatados_gera_aviso(self):
        # Os três mestres empatam e se leem pelo nome da pasta; o glossário do meio
        # (termos/) muda a forma de pr, e vale o último lido (zeta/), que o aviso diz.
        self.com_glossario()
        termos = GLOSSARIO.replace(r"first={\emph{programação reativa} (PR)}", "first={PR de termos}")
        self.assertNotEqual(termos, GLOSSARIO)
        self.grava("termos/termos.tex", termos)
        self.grava("termos/mestre.tex", "\\loadglsentries{termos}\n")
        self.grava("zeta/termos.tex", GLOSSARIO)
        self.grava("zeta/mestre.tex", "\\loadglsentries{termos}\n")
        f = self.grava("texto/a.org", "[[gls:pr]].\n")
        self.assertEqual(self.texto(f), ["programação reativa (PR)."])   # zeta é o último lido
        b = self.grava("texto/b.org", "[[gls:pr]].\n")
        rel = mt.analisar([str(f), str(b)], 35, 8)
        avisos = [l for l in rel.splitlines() if l.startswith("- pr: ")]
        # um aviso só, com os dois arquivos medidos; as outras entradas têm as mesmas formas
        self.assertEqual(len(avisos), 1, rel)
        self.assertNotIn("- dc: ", rel)
        self.assertRegex(avisos[0], r"^- pr: \S*latex/siglas\.tex, \S*termos/termos\.tex, "
                                    r"\S*zeta/termos\.tex; vale a de \S*zeta/termos\.tex$")

    def test_opcao_glossario_tem_precedencia(self):
        self.com_glossario()
        outro = self.grava("outro.tex", "\\newglossaryentry{x}{text={X}}\n")
        mt.GLOSSARIO_OPCAO.append(str(outro))
        f = self.grava("texto/a.org", "[[gls:x]] e [[gls:pr]].\n")
        self.assertEqual(self.texto(f), ["X e pr."])


class ExpansaoDasSiglas(Projeto):

    def setUp(self):
        super().setUp()
        self.com_glossario()

    def test_forma_longa_na_primeira_e_curta_depois(self):
        f = self.grava("texto/a.org", "A [[gls:pr]] e a [[gls:pr]] de novo.\n")
        self.assertEqual(self.texto(f), ["A programação reativa (PR) e a PR de novo."])

    def test_plural_usa_firstplural_e_plural(self):
        f = self.grava("texto/a.org", "As [[glspl:dc]] e as [[glspl:dc]].\n")
        self.assertEqual(self.texto(f), [
            "As Dimensões Cognitivas (DCs), do inglês Cognitive Dimensions e as DCs."])

    def test_singular_depois_do_plural_ja_e_curto(self):
        f = self.grava("texto/a.org", "As [[glspl:dc]]; cada [[gls:dc]].\n")
        self.assertTrue(self.texto(f)[0].endswith("cada DC."))

    def test_maiuscula_no_comeco_de_frase_e_caixa_alta(self):
        f = self.grava("texto/a.org", "[[Gls:pr]] vem. [[GLS:pr]] grita.\n")
        self.assertEqual(self.texto(f), ["Programação reativa (PR) vem. PR grita."])

    def test_link_simples_sem_colchetes(self):
        f = self.grava("texto/a.org", "Com gls:pr no meio.\n")
        self.assertEqual(self.texto(f), ["Com programação reativa (PR) no meio."])

    def test_a_palavra_conta_como_o_pdf_imprime(self):
        f = self.grava("texto/a.org", "As [[glspl:dc]] e a [[gls:pr]].\n")
        # "As", a forma longa ("Dimensões Cognitivas DCs do inglês Cognitive Dimensions"),
        # "e a" e "programação reativa PR"
        self.assertEqual(self.palavras(f), 1 + 7 + 2 + 3)

    def test_cada_arquivo_tem_a_sua_primeira_ocorrencia(self):
        a = self.grava("texto/a.org", "A [[gls:pr]].\n")
        b = self.grava("texto/b.org", "A [[gls:pr]].\n")
        self.assertEqual(self.texto(a), self.texto(b))
        self.assertEqual(self.texto(b), ["A programação reativa (PR)."])

    def test_titulo_consome_a_primeira_ocorrencia(self):
        f = self.grava("texto/a.org", """
            * Sobre a [[gls:pr]]
            A [[gls:pr]] aqui já é curta.
            """)
        self.assertEqual(self.texto(f), ["A PR aqui já é curta."])

    def test_comentario_e_bloco_de_codigo_nao_consomem(self):
        f = self.grava("texto/a.org", """
            # [[gls:pr]] num comentário
            #+begin_src org
            [[gls:pr]]
            #+end_src
            A [[gls:pr]] é longa aqui.
            """)
        self.assertEqual(self.texto(f), ["A programação reativa (PR) é longa aqui."])

    def test_gls_em_bloco_de_exportacao_latex_consome(self):
        f = self.grava("texto/a.org", """
            #+begin_export latex
            \\gls{pr}
            #+end_export
            A [[gls:pr]] é curta.
            """)
        self.assertEqual(self.texto(f), ["A PR é curta."])

    def test_comandos_no_latex_e_comentario_que_nao_consome(self):
        f = self.grava("latex/cap.tex", r"""
            \Gls{pr} primeiro. % \gls{dc} comentado
            Depois \glspl{dc} e \gls{pr}.
            """)
        self.assertEqual(self.texto(f), [
            "Programação reativa (PR) primeiro. Depois Dimensões Cognitivas (DCs), "
            "do inglês Cognitive Dimensions e PR."])

    def test_newacronym_expande(self):
        f = self.grava("texto/a.org", "A [[gls:ui]] e as [[glspl:ui]].\n")
        self.assertEqual(self.texto(f), ["A interface de usuário (UI) e as UIs."])

    def test_link_sem_entrada_conta_o_rotulo(self):
        f = self.grava("texto/a.org", "Uma [[gls:xyz]] solta.\n")
        self.assertEqual(self.texto(f), ["Uma xyz solta."])


class VerificacaoDasSiglas(Projeto):

    SEM_LINK = "Siglas escritas sem link, mas com entrada no glossário"
    SEM_ENTRADA_LINK = "Links de sigla sem entrada no glossário"
    SEM_ENTRADA = "Siglas sem entrada no glossário"

    def setUp(self):
        super().setUp()
        self.com_glossario()

    def test_texto_todo_com_link_nao_gera_aviso(self):
        f = self.grava("texto/a.org", "A [[gls:pr]] e as [[glspl:dc]] e a [[gls:pr]].\n")
        self.assertEqual(self.avisos(f), {})

    def test_sigla_com_entrada_escrita_sem_link(self):
        f = self.grava("texto/a.org", """
            A [[gls:pr]] vem antes.
            Depois PR e as DCs, sem link.
            """)
        self.assertEqual(self.avisos(f), {self.SEM_LINK: [
            "a.org:2: PR (rótulo pr)", "a.org:2: DCs (rótulo dc)"]})

    def test_sigla_em_titulo_e_nota_todo_nao_pede_link(self):
        f = self.grava("texto/a.org", """
            * O que é PR
            A [[gls:pr]]. @@latex:\\todo{Rever a PR aqui.}@@
            """)
        self.assertEqual(self.avisos(f), {})

    def test_link_sem_entrada(self):
        f = self.grava("texto/a.org", "Uma [[gls:xyz]] e outra [[Gls:xyz]].\n")
        self.assertEqual(self.avisos(f), {self.SEM_ENTRADA_LINK: ["a.org:1: xyz"]})

    def test_sigla_sem_entrada_e_romano_que_nao_e_sigla(self):
        f = self.grava("texto/a.org", "A ABNT, no capítulo II, e a [[gls:pr]].\n")
        self.assertEqual(self.avisos(f), {self.SEM_ENTRADA: ["ABNT (a.org:1)"]})


class VerificacaoSemGlossario(Projeto):

    def test_vale_a_definicao_entre_parenteses(self):
        f = self.grava("a.org", """
            Usa a PR aqui.
            Depois define a programação reativa (PR).
            E fala do TCC.
            """)
        self.assertEqual(self.avisos(f), {
            "Siglas usadas antes da definição entre parênteses": ["a.org:1: PR, definida só na linha 2"],
            "Siglas sem definição entre parênteses no arquivo": ["TCC (a.org:3)"]})

    def test_link_sem_glossario_conta_o_rotulo_e_vale_a_definicao_entre_parenteses(self):
        f = self.grava("a.org", "Uma [[gls:pr]] e a PR.\n")
        self.assertEqual(self.texto(f), ["Uma pr e a PR."])
        self.assertEqual(self.avisos(f), {
            "Siglas sem definição entre parênteses no arquivo": ["PR (a.org:1)"]})


class Relatorios(Projeto):

    def test_orcamento_soma_as_siglas_expandidas(self):
        self.com_glossario()
        f = self.grava("texto/a.org", "Uma frase sobre a [[gls:pr]].\n\nOutra com a [[gls:pr]].\n")
        rel = mt.orcamento([str(f)], 5)
        self.assertIn("Total: 11 palavras em 2 parágrafos", rel)
        self.assertIn("faltam cortar 6", rel)

    def paragrafos_de(self, *tamanhos):
        """Um .org com um parágrafo por tamanho, uma linha cada, separados por linha vazia."""
        corpo = "\n\n".join(("palavra " * n).strip() + "." for n in tamanhos) + "\n"
        return self.grava("texto/a.org", corpo)

    def test_orcamento_marca_o_paragrafo_curto_ao_lado_de_um_longo(self):
        f = self.paragrafos_de(130, 40, 80, 40, 80)
        rel = mt.orcamento([str(f)], 0)
        self.assertIn("| 1 | a.org:1 | 130 |", rel)
        self.assertIn("| 2 | a.org:3 | 40 ⚖ |", rel)
        self.assertIn("| 4 | a.org:7 | 40 |", rel)
        self.assertIn("⚖ = menos de 50 palavras ao lado de um parágrafo de 120 ou mais", rel)

    def test_orcamento_marca_o_curto_que_vem_antes_do_longo(self):
        rel = mt.orcamento([str(self.paragrafos_de(40, 130))], 0)
        self.assertIn("| 1 | a.org:1 | 40 ⚖ |", rel)
        self.assertIn("| 2 | a.org:3 | 130 |", rel)

    def test_orcamento_nao_marca_nos_limiares(self):
        rel = mt.orcamento([str(self.paragrafos_de(50, 120, 49, 119))], 0)
        self.assertIn("| 1 | a.org:1 | 50 |", rel)
        self.assertIn("| 3 | a.org:5 | 49 ⚖ |", rel)
        self.assertIn("| 4 | a.org:7 | 119 |", rel)
        rel = mt.orcamento([str(self.paragrafos_de(49, 119))], 0)
        self.assertIn("| 1 | a.org:1 | 49 |", rel)
        self.assertNotIn("⚖ |", rel)

    def test_orcamento_so_compara_vizinhos_do_mesmo_arquivo(self):
        a = self.paragrafos_de(130)
        b = self.grava("texto/b.org", ("palavra " * 40).strip() + ".\n")
        rel = mt.orcamento([str(a), str(b)], 0)
        self.assertIn("| 2 | b.org:1 | 40 |", rel)

    def test_orcamento_lista_as_fontes_em_mais_de_um_paragrafo(self):
        f = self.grava("texto/a.org", "Um cite:a e cite:b.\n\nDois cite:b.\n\nTrês cite:a cite:c.\n")
        rel = mt.orcamento([str(f)], 0)
        self.assertIn("Fontes em mais de um parágrafo (2): a (§1, §3), b (§1, §2)", rel)
        self.assertIn("Fontes de um parágrafo só, que saem do texto se ele sair (1): c", rel)

    def fontes_por_paragrafo(self, rel):
        """A coluna de fontes da tabela do orçamento, achada pelo cabeçalho, sem
        as marcas."""
        linhas = [[c.strip() for c in l.split("|")[1:-1]] for l in rel.splitlines() if l.startswith("| ")]
        coluna = linhas[0].index("fontes")
        return [int(l[coluna].split()[0]) for l in linhas[1:]]

    def test_orcamento_le_o_org_ref_3_com_pagina_de_cada_chave(self):
        f = self.grava("texto/a.org", """
            Um [[cites:&a p. 93;&b p. 229]] e cite:&c;&d.

            Dois [[cites:&e p. 1;
            &a p. 2]] e [[cite:&f;&g]].
            """)
        rel = mt.orcamento([str(f)], 0)
        self.assertEqual(self.fontes_por_paragrafo(rel), [4, 4])
        self.assertIn("Fontes em mais de um parágrafo (1): a (§1, §2)", rel)
        self.assertIn("saem do texto se ele sair (6): b, c, d, e, f, g", rel)

    def test_orcamento_le_as_formas_com_maiuscula(self):
        f = self.grava("texto/a.org", "Textcite:a e Parencite:b; \\Textcite{c}.\n")
        rel = mt.orcamento([str(f)], 0)
        self.assertIn("saem do texto se ele sair (3): a, b, c", rel)

    def test_orcamento_tira_a_pontuacao_do_fim_da_chave(self):
        f = self.grava("texto/a.org", "Segundo textcite:a:\n\nVer cite:a.\n\nE cite:a,b.\n")
        rel = mt.orcamento([str(f)], 0)
        self.assertIn("Fontes em mais de um parágrafo (1): a (§1, §2, §3)", rel)
        self.assertIn("saem do texto se ele sair (1): b", rel)

    def test_orcamento_le_o_multicite_do_latex(self):
        f = self.grava("latex/a.tex", "Um \\cites[][p. 93]{a}[][p. 229]{b}.\n\nDois \\cites{c}{a}.\n")
        rel = mt.orcamento([str(f)], 0)
        self.assertEqual(self.fontes_por_paragrafo(rel), [2, 2])
        self.assertIn("Fontes em mais de um parágrafo (1): a (§1, §2)", rel)

    def test_orcamento_le_as_chaves_como_o_auditar_bib(self):
        f = self.grava("texto/a.org", "Um [[cite:b;c]], cite:d;veja e \\apud{e}.\n")
        rel = mt.orcamento([str(f)], 0)
        self.assertEqual(self.fontes_por_paragrafo(rel), [3])
        self.assertIn("saem do texto se ele sair (3): b;c, d, e", rel)

    def test_orcamento_sem_fonte_repetida_nao_imprime_a_lista(self):
        f = self.grava("texto/a.org", "Um cite:a.\n\nDois cite:b.\n")
        rel = mt.orcamento([str(f)], 0)
        self.assertNotIn("Fontes em mais de um parágrafo", rel)

    def test_relatorio_de_metricas_traz_os_avisos_de_siglas(self):
        self.com_glossario()
        f = self.grava("texto/a.org", "A [[gls:pr]] e depois a PR sem link.\n")
        rel = mt.analisar([str(f)], 35, 8)
        self.assertIn("## Siglas escritas sem link, mas com entrada no glossário", rel)
        self.assertIn("- a.org:1: PR (rótulo pr)", rel)

    def test_linha_de_comando_com_glossario(self):
        g = self.grava("g.tex", "\\newglossaryentry{pr}{text={PR}, first={programação reativa (PR)}}\n")
        f = self.grava("a.org", "A [[gls:pr]].\n")
        r = subprocess.run([sys.executable, str(SCRIPTS / "metricas_texto.py"), str(f),
                            "--orcamento", "--glossario", str(g)],
                           capture_output=True, text=True, check=True)
        self.assertIn("Total: 4 palavras em 1 parágrafos", r.stdout)

    def test_glossario_inexistente_encerra_com_mensagem(self):
        f = self.grava("a.org", "x\n")
        r = subprocess.run([sys.executable, str(SCRIPTS / "metricas_texto.py"), str(f),
                            "--glossario", str(self.raiz / "nao.tex")],
                           capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("Glossário não encontrado", r.stderr)


class MarcasDeIA(Projeto):

    def rel(self, texto):
        return mt.analisar([str(self.grava("m.org", texto))], 35, 8)

    def test_nao_x_mas_y_e_variantes(self):
        rel = self.rel("O problema não está só nos callbacks, mas no estado.\n\n"
                       "Não se trata de velocidade, e sim de clareza.\n\n"
                       "O Elm não é um framework, mas uma linguagem.\n\n"
                       "A avaliação é analítica, e não um experimento.\n")
        self.assertIn("“não X, mas Y”", rel)
        for linha in ("m.org:1", "m.org:3", "m.org:5"):
            self.assertIn(f"- {linha}:", rel)
        self.assertNotIn("- m.org:7:", rel)

    def test_travessoes_a_partir_de_dois_no_paragrafo(self):
        rel = self.rel("O Elm --- ao contrário do React --- impõe a arquitetura.\n\n"
                       "Um travessão só — e nada mais.\n")
        self.assertIn("- m.org:1: 2 travessões", rel)
        self.assertNotIn("m.org:3: ", rel)

    def test_trinca_so_conta_acompanhada(self):
        rel = self.rel("O código fica simples, previsível e testável — dizem.\n\n"
                       "Compara tempo, memória e energia.\n\n"
                       "Usa React, Solid e Angular — e mais.\n")
        self.assertIn("- m.org:1: “simples, previsível e testável”", rel)
        self.assertNotIn("tempo, memória e energia", rel)
        self.assertNotIn("React, Solid", rel)


class RegrasPorParte(Projeto):

    def regras(self, arquivo, parte, linhas=None):
        return mt.regras_parte([str(arquivo)], parte, linhas)

    def test_resumo_no_formato(self):
        corpo = " ".join(["palavra"] * 160)
        f = self.grava("r.org", f"""
            Este trabalho compara notações. {corpo}.

            Palavras-chave: programação reativa; interface gráfica; Angular.
            """)
        rel = self.regras(f, "resumo")
        self.assertIn("✓ 164 palavras", rel)
        self.assertIn("✓ r.org:3: 3 palavras-chave no formato", rel)
        self.assertIn("⚠ r.org:3: com inicial maiúscula, Angular", rel)
        self.assertNotIn("✗", rel)

    def test_resumo_fora_da_norma(self):
        f = self.grava("r.org", """
            Nós comparamos notações.

            Segundo parágrafo.

            Palavras-chave: um, dois
            """)
        rel = self.regras(f, "resumo")
        self.assertIn("✗ 2 parágrafos antes das palavras-chave", rel)
        self.assertIn("⚠ 5 palavras: convém de 150 a 500", rel)
        self.assertIn("não termina em ponto, separadas por vírgula", rel)
        self.assertIn("⚠ r.org:1: primeira pessoa", rel)

    def test_resumo_so_acha_a_primeira_pessoa_pelo_pronome(self):
        # O verbo sem o pronome passa: a terceira pessoa se confere lendo.
        f = self.grava("r.org", "Comparamos notações. Nós medimos.\n\nPalavras-chave: um; dois.\n")
        rel = self.regras(f, "resumo")
        self.assertIn("primeira pessoa, \"Nós medimos.\"", rel)
        self.assertEqual(rel.count("primeira pessoa"), 1)

    def test_resumo_sem_palavras_chave_e_com_lista(self):
        f = self.grava("r.org", "O resumo:\n- um item\n- outro item\n")
        rel = self.regras(f, "resumo")
        self.assertIn("✗ lista no resumo", rel)
        self.assertIn("✗ sem a linha \"Palavras-chave:\"", rel)

    def test_problema_lista_as_perguntas_e_avisa_a_fechada(self):
        f = self.grava("p.org", """
            Pergunta-se: como as notações diferem? Existe uma notação melhor?
            """)
        rel = self.regras(f, "problema")
        self.assertIn("✓ 2 pergunta(s)", rel)
        self.assertIn("⚠ p.org:1: pergunta de sim ou não", rel)

    def test_problema_sem_pergunta(self):
        f = self.grava("p.org", "O trabalho trata de notações.\n")
        self.assertIn("⚠ nenhuma frase com ponto de interrogação", self.regras(f, "problema"))

    def test_objetivos_em_lista_e_verbo_sem_criterio(self):
        f = self.grava("o.org", """
            O objetivo geral é comparar as notações segundo as DCs. Especificamente:

            - demonstrar os conceitos com listas;
            - avaliar as implementações por oito DCs;
            - estudar as bibliotecas.
            """)
        rel = self.regras(f, "objetivos")
        self.assertIn("⚠ o.org:3: \"demonstrar\" sem dizer em relação a quê", rel)
        self.assertNotIn("o.org:4", rel)
        self.assertIn("⚠ o.org:5: \"estudar\" não é verificável", rel)
        self.assertNotIn("objetivos específicos\" não aparece", rel)

    def test_objetivo_com_citacao_le_o_item_inteiro(self):
        f = self.grava("o.org", """
            Especificamente:

            - avaliar o desempenho cite:&a;&b
              [[cite:c][p. 2]]
              segundo o tempo de resposta;
            - demonstrar textcite:d.
            """)
        self.assertEqual(list(mt._itens_infinitivo([str(f)], None)),
                         [("o.org:3", "avaliar o desempenho segundo o tempo de resposta;"),
                          ("o.org:6", "demonstrar Autor.")])
        self.assertNotIn("o.org:3", self.regras(f, "objetivos"))

    def test_metodologia_e_justificativa_por_palavra(self):
        f = self.grava("m.org", """
            A pesquisa é qualitativa e exploratória, um estudo de caso com critérios definidos.

            Não há trabalho que compare as notações, mais usadas na indústria.
            """)
        met = self.regras(f, "metodologia")
        self.assertIn("✓ classificação, abordagem: m.org:1", met)
        self.assertIn("⚠ classificação, natureza: nenhum termo", met)
        self.assertIn("⚠ limitações: nenhum termo", met)
        jus = self.regras(f, "justificativa")
        self.assertIn("✓ lacuna: 1 frase(s), em m.org:3", jus)
        self.assertIn("✓ relevância", jus)
        self.assertIn("⚠ originalidade: nenhum marcador", jus)
        self.assertNotIn("de 3 razões", jus)

    def test_metodologia_ignora_termo_de_outro_trabalho(self):
        f = self.grava("m.org", """
            Num experimento controlado com 127 estudantes, o grupo errou menos.

            O trabalho de Kiss é um estudo de caso. Por ser analítica, e não um
            experimento, a avaliação dispensa programadores.

            Quanto aos meios, o trabalho é uma revisão sistemática.
            """)
        met = self.regras(f, "metodologia")
        self.assertIn("✓ classificação, procedimentos: m.org:6", met)
        for outro in ("m.org:1", "m.org:3", "m.org:4"):
            self.assertNotIn(outro, met)
        sem_deste = self.grava("n.org", "Num experimento controlado, o grupo errou menos.\n")
        self.assertIn("⚠ classificação, procedimentos: o termo só aparece em frase que não fala "
                      "deste trabalho (n.org:1", self.regras(sem_deste, "metodologia"))

    def test_linhas_restringem_o_trecho(self):
        f = self.grava("p.org", "Como diferem?\n\nOutro parágrafo.\n")
        self.assertIn("⚠ nenhuma frase com ponto", self.regras(f, "problema", (3, 3)))

    def test_linhas_tomam_o_paragrafo_inteiro_pela_linha_inicial(self):
        f = self.grava("p.org", "Como diferem?\nE ainda?\n")
        rel = self.regras(f, "problema", (1, 1))
        self.assertIn("p.org:1: Como diferem?", rel)
        self.assertIn("p.org:2: E ainda?", rel)
        self.assertIn("⚠ nenhuma frase com ponto", self.regras(f, "problema", (2, 2)))

    def test_linhas_na_lista_do_resumo_e_nos_itens_de_objetivo_valem_por_linha(self):
        r = self.grava("r.org", "O resumo:\n- um item\n\nPalavras-chave: um; dois.\n")
        self.assertNotIn("✗ lista no resumo", self.regras(r, "resumo", (1, 1)))
        self.assertIn("✗ lista no resumo", self.regras(r, "resumo", (2, 2)))
        o = self.grava("o.org", "Os passos:\n- estudar o tema\n")   # sem "objetivo": só o item conta
        self.assertNotIn("\"estudar\"", self.regras(o, "objetivos", (1, 1)))
        self.assertIn("\"estudar\"", self.regras(o, "objetivos", (2, 2)))

    def test_linha_de_comando_com_partes(self):
        f = self.grava("p.org", "Como diferem?\n")
        r = subprocess.run([sys.executable, str(SCRIPTS / "metricas_texto.py"), str(f),
                            "--parte", "problema", "--parte", "objetivos", "--linhas", "1-1"],
                           capture_output=True, text=True, check=True)
        self.assertIn("# Regras da parte: problema, linhas 1-1", r.stdout)
        self.assertIn("# Regras da parte: objetivos", r.stdout)
        self.assertNotIn("Frases longas", r.stdout)
        self.assertEqual(r.stdout.count("✗ = regra da norma"), 1)


if __name__ == "__main__":
    unittest.main()
