# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Testes do scripts/auditar_bib.py.

Cada teste grava um .bib e textos pequenos num diretório temporário e confere
o que o script lê deles e o que o relatório acusa. Só a biblioteca padrão, sem
rede:

    python3 -m unittest discover -s tests -v      # da raiz da skill
"""

import contextlib
import io
import sys
import tempfile
import textwrap
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import auditar_bib as ab  # noqa: E402


class Pasta(unittest.TestCase):

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.raiz = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def grava(self, nome, texto):
        p = self.raiz / nome
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(textwrap.dedent(texto).lstrip("\n"), encoding="utf-8")
        return p

    def relatorio(self, *args):
        saida = io.StringIO()
        with mock.patch.object(sys, "argv", ["auditar_bib.py", *map(str, args)]), \
                contextlib.redirect_stdout(saida):
            ab.main()
        return saida.getvalue()


class LeituraDoBib(Pasta):

    def test_tipo_chave_e_campos_em_minusculas(self):
        bib = ab.ler_bib(self.grava("r.bib", """
            @Article{green1989,
              AUTHOR = {Green, T. R. G.},
              Title = {Cognitive dimensions of notations},
              year = 1989,
            }
            """))
        e = bib["green1989"]
        self.assertEqual((e["tipo"], e["ano"], e["author"], e["title"]),
                         ("article", 1989, "Green, T. R. G.", "Cognitive dimensions of notations"))

    def test_comment_string_e_preamble_nao_sao_entradas(self):
        bib = ab.ler_bib(self.grava("r.bib", """
            @comment{nada, aqui}
            @string{acm = {ACM}}
            @preamble{"\\newcommand{\\x}{y}"}
            @book{livro, title = {Um livro}, year = {2001}}
            """))
        self.assertEqual(list(bib), ["livro"])

    def test_chaves_aninhadas_e_aspas(self):
        bib = ab.ler_bib(self.grava("r.bib", """
            @misc{x,
              title = {O {JavaScript} e o {DOM}},
              note = "entre aspas",
            }
            """))
        self.assertEqual(bib["x"]["title"], "O {JavaScript} e o {DOM}")
        self.assertEqual(bib["x"]["note"], "entre aspas")

    def test_parametros_de_url_nao_viram_campos(self):
        bib = ab.ler_bib(self.grava("r.bib", """
            @online{u,
              url = {https://books.google.com/books?id=1&hl=en&lr=x},
              title = {Livro},
            }
            """))
        self.assertNotIn("hl", bib["u"])
        self.assertNotIn("lr", bib["u"])
        self.assertEqual(bib["u"]["title"], "Livro")

    def test_date_vale_antes_de_year(self):
        bib = ab.ler_bib(self.grava("r.bib", """
            @article{a, date = {2014-05-02}, year = {1999}}
            @article{b, year = {circa 2003}}
            @article{c, title = {Sem ano}}
            """))
        self.assertEqual((bib["a"]["ano"], bib["b"]["ano"], bib["c"]["ano"]), (2014, 2003, None))

    def test_campo_repetido_fica_com_o_primeiro(self):
        bib = ab.ler_bib(self.grava("r.bib", "@misc{r, title = {Primeiro}, title = {Segundo}}\n"))
        self.assertEqual(bib["r"]["title"], "Primeiro")


class CitacoesNoTexto(Pasta):

    def usos(self, *arquivos):
        usos, onde, lidos = ab.citacoes([str(a) for a in arquivos])
        return dict(usos), onde, [p.name for p in lidos]

    def test_comandos_do_latex(self):
        f = self.grava("cap.tex", r"""
            \cite{a,b} e \textcite[p. 2]{c}; \parencite*[ver][p. 3]{d}.
            \citeonline{e}, \apud{f} e \autocite{g}.
            """)
        usos, _, _ = self.usos(f)
        self.assertEqual(usos, {k: 1 for k in "abcdefg"})

    def test_apud_le_a_obra_citada_e_a_que_cita(self):
        f = self.grava("cap.tex", r"""
            Do abntex2cite, \apud[p. 3]{a}{b} e \apudonline{c}{d}; do biblatex-abnt,
            \apud(ver)()[][p. 2]{e}[][p. 5]{f} e \textapud[p. 1]{g}[p. 2]{h}.
            """)
        usos, _, _ = self.usos(f)
        self.assertEqual(usos, {k: 1 for k in "abcdefgh"})

    def test_multicite_do_biblatex_com_pagina_de_cada_chave(self):
        f = self.grava("cap.tex", r"""
            \cites[][p. 93]{a}[][p. 229]{b} e \textcites(ver)(p. 2)[cf.][p. 3]{c}{d, e}.
            \Parencites[ver \emph{x}][p. 1]{f}[][]{g}; \footcitetexts{h}{i}.
            """)
        usos, onde, _ = self.usos(f)
        self.assertEqual(usos, {k: 1 for k in "abcdefghi"})
        self.assertEqual((onde["b"], onde["i"]), ("cap.tex:1", "cap.tex:2"))

    def test_comandos_do_latex_com_maiuscula(self):
        f = self.grava("cap.tex", "\\Cite{a}, \\Citeauthor{b} e \\Cites[][p. 1]{c}{d}.\n")
        usos, _, _ = self.usos(f)
        self.assertEqual(usos, {k: 1 for k in "abcd"})

    def test_macro_com_cite_maiusculo_no_meio_nao_e_citacao(self):
        f = self.grava("cap.tex", r"""
            \DeclareCiteCommand{\textcite}{x}
            \DeclareMultiCiteCommand{\cites}{\cite}{}
            \AtNextCite{\defcounter{maxnames}{3}}\cite{a}
            \AtEveryCitekey{\clearfield{url}}
            """)
        usos, _, _ = self.usos(f)
        self.assertEqual(usos, {"a": 1})

    def test_so_o_multicite_le_mais_de_um_grupo_de_chaves(self):
        f = self.grava("cap.tex", "\\cite{a}{texto} e \\textcite[p. 2]{b}{c}\n")
        usos, _, _ = self.usos(f)
        self.assertEqual(usos, {"a": 1, "b": 1})

    def test_multicite_com_espaco_ou_quebra_entre_os_grupos(self):
        f = self.grava("cap.tex", r"""
            \cites {a} {b} e \textcites (ver)[][p. 1]{c}
              [][p. 2]{d}, mas \cites{e} [sic] e \cites{f}

            {g} no parágrafo seguinte.
            """)
        usos, onde, _ = self.usos(f)
        self.assertEqual(usos, {k: 1 for k in "abcdef"})
        self.assertEqual((onde["c"], onde["d"]), ("cap.tex:1", "cap.tex:2"))

    def test_multicite_com_comentario_no_fim_da_linha(self):
        f = self.grava("cap.tex", r"""
            \cites{a}%
              {b} e \cites[][p. 1]{c}% a página da segunda
            [][p. 2]{d}, mas \cites{e}% {f} comentado
            """)
        usos, onde, _ = self.usos(f)
        self.assertEqual(usos, {k: 1 for k in "abcde"})
        self.assertEqual((onde["b"], onde["d"]), ("cap.tex:2", "cap.tex:3"))

    def test_grupo_comentado_antes_de_outro_grupo_nao_e_chave(self):
        f = self.grava("cap.tex", r"""
            \cites[][p. 2]{a}% [][p. 3]{velho}
            [][p. 4]{b} e \textapud{c}% {antigo}
            {d}.
            """)
        usos, _, _ = self.usos(f)
        self.assertEqual(usos, {k: 1 for k in "abcd"})

    def test_volcite_le_a_chave_e_nao_o_volume(self):
        f = self.grava("cap.tex", r"""
            \volcite[ver]{2}[p. 3]{a}, \pvolcite{1}{b}, \Tvolcite{3}[p. 9]{c} e
            \volcites(ver)(){1}{d}[]{2}[p. 4]{e}.
            """)
        usos, _, _ = self.usos(f)
        self.assertEqual(usos, {k: 1 for k in "abcde"})

    def test_comando_de_dois_grupos_nao_le_o_grupo_seguinte(self):
        f = self.grava("cap.tex", r"""
            \textapud{a}{b} {\em x}, \apudonline[ver]{c}{d}{e} e \volcite{2}{f} {\em y}.
            """)
        usos, _, _ = self.usos(f)
        self.assertEqual(usos, {k: 1 for k in "abcdf"})

    def test_links_do_org_ref(self):
        f = self.grava("cap.org", """
            Segundo textcite:green1989, e [[cite:blackwell2001][p. 328]] também.
            Ver cite:a,b. E parencite:c:
            """)
        usos, _, _ = self.usos(f)
        self.assertEqual(usos, {"green1989": 1, "blackwell2001": 1, "a": 1, "b": 1, "c": 1})

    def test_org_ref_3_com_pagina_de_cada_chave(self):
        f = self.grava("cap.org", """
            Como [[cites:&disch2025 p. 93;&oney2012 p. 229]], e cite:x.
            [[cites:veja R&D &a p. 3;&b p. 4][descrição]] e [[cite:c, d]].
            """)
        usos, _, _ = self.usos(f)
        self.assertEqual(usos, {k: 1 for k in ("disch2025", "oney2012", "x", "a", "b", "c", "d")})

    def test_org_ref_3_que_quebra_de_linha(self):
        f = self.grava("cap.org", """
            Texto [[cites:&a p. 93;
            &b p. 229]] fim, e cite:c.
            """)
        usos, onde, _ = self.usos(f)
        self.assertEqual(usos, {"a": 1, "b": 1, "c": 1})
        self.assertEqual((onde["a"], onde["b"], onde["c"]), ("cap.org:1", "cap.org:2", "cap.org:2"))

    def test_link_com_virgula_que_quebra_de_linha(self):
        f = self.grava("cap.org", """
            Texto [[cite:a,
              b][p. 2]] e [[cite:c, d]].
            """)
        usos, onde, _ = self.usos(f)
        self.assertEqual(usos, {k: 1 for k in "abcd"})
        self.assertEqual((onde["a"], onde["b"]), ("cap.org:1", "cap.org:2"))

    def test_link_sem_fechar_nao_engole_as_citacoes_seguintes(self):
        f = self.grava("cap.org", """
            Texto [[cite:a sem fechar, ver &x e
            \\cite{b} e [[cite:c][p. 1]].

            [[cite:d ver &y

            Outro cite:e ]]
            """)
        usos, _, _ = self.usos(f)
        self.assertEqual(usos, {k: 1 for k in "bce"})

    def test_colchete_solto_nao_fecha_o_link(self):
        f = self.grava("cap.org", """
            Texto [[cite:a sem
            \\cite{b} cite:c (nota].
            Outro [[cites:&d sem fechar e
            \\cite{e} e (nota]).
            """)
        usos, _, _ = self.usos(f)
        self.assertEqual(usos, {k: 1 for k in "bce"})

    def test_descricao_do_link_do_org_ref_3_tambem_se_le(self):
        f = self.grava("cap.org", "[[cites:&a p. 1][ver cite:b]] e [[cite:c][ver cite:d]]\n")
        usos, _, _ = self.usos(f)
        self.assertEqual(usos, {k: 1 for k in "abcd"})

    def test_linha_de_cada_chave_num_arquivo_grande(self):
        f = self.grava("cap.org", "".join(f"Linha {i} com texto cite:k{i}.\n" for i in range(1, 30001)))
        inicio = time.monotonic()
        usos, onde, _ = self.usos(f)
        self.assertLess(time.monotonic() - inicio, 1)
        self.assertEqual((len(usos), onde["k1"], onde["k30000"]), (30000, "cap.org:1", "cap.org:30000"))

    def test_org_ref_3_sem_espaco(self):
        f = self.grava("cap.org", """
            Em cite:&a;&b, [[cite:&c;&d]] e [[textcite:e,&f][p. 2]]; cite:g; e cite:h.
            """)
        usos, _, _ = self.usos(f)
        self.assertEqual(usos, {k: 1 for k in "abcdefgh"})

    def test_formas_com_maiuscula_do_org_ref_3(self):
        f = self.grava("cap.org", "Textcite:a, [[Parencite:b][p. 2]] e Autocite:&c;&d.\n")
        usos, _, _ = self.usos(f)
        self.assertEqual(usos, {k: 1 for k in "abcd"})

    def test_cite_com_maiuscula_no_comeco_do_tipo(self):
        f = self.grava("cap.org", "Citeauthor:a, [[Cite:b][p. 2]] e Cites:&c;&d, mas não AtNextCite:e.\n")
        usos, _, _ = self.usos(f)
        self.assertEqual(usos, {k: 1 for k in "abcd"})

    def test_tipo_com_asterisco_do_natbib(self):
        f = self.grava("cap.org", "Em citeauthor*:a, [[citet*:b][p. 2]] e citep*:c,d.\n")
        usos, _, _ = self.usos(f)
        self.assertEqual(usos, {k: 1 for k in "abcd"})

    # Os tipos de citação na forma sem colchetes: os do org-ref-cite-types do
    # org-ref 20260915 (natbib, biblatex e multicite), menos o bibentry, que não
    # é citação na frase; os dos estilos ABNT (biblatex-abnt e abntex2cite); os
    # de volume e as variantes com maiúscula do biblatex; e os outros do natbib.
    TIPOS_DO_ORG_REF = """
        cite nocite citet citet* citep citep* citealt citealt* citealp citealp*
        citenum citetext citeauthor citeauthor* citeyear citeyearpar Citet Citep
        Citealt Citealp Citeauthor Citet* Citep* Citealt* Citealp* Citeauthor*
        Cite parencite Parencite footcite footcitetext textcite Textcite smartcite
        Smartcite cite* parencite* supercite autocite Autocite autocite* Autocite*
        citetitle citetitle* citeyear* citedate citedate* citeurl fullcite
        footfullcite notecite Notecite pnotecite Pnotecite fnotecite cites Cites
        parencites Parencites footcites footcitetexts smartcites Smartcites
        textcites Textcites supercites autocites Autocites
        citeonline citeauthoronline citelastname citeyearorsh plaincite cfcite
        citeifnotcited citeonlineifnotcited
        volcite Volcite pvolcite Pvolcite fvolcite ftvolcite svolcite Svolcite
        tvolcite Tvolcite avolcite Avolcite
        Footcite Footcitetext Footcites Footcitetexts Fnotecite Ftvolcite Ftvolcites
        citefullauthor citetalias citepalias
        """.split()

    def test_sem_colchetes_le_todos_os_tipos_do_org_ref(self):
        texto = " ".join(f"{t}:k{i}" for i, t in enumerate(self.TIPOS_DO_ORG_REF)) + "\n"
        usos, _, _ = self.usos(self.grava("cap.org", texto))
        self.assertEqual(set(usos), {f"k{i}" for i in range(len(self.TIPOS_DO_ORG_REF))})

    def test_palavra_terminada_em_cite_nao_e_tipo(self):
        f = self.grava("cap.org", "Explicite:o objetivo, excite:x, cited:y e Recite:z; cite:a.\n")
        usos, _, _ = self.usos(f)
        self.assertEqual(usos, {"a": 1})

    def test_chave_quebrada_de_linha_sai_numa_linha_so(self):
        f = self.grava("cap.org", "Texto [[cite:a\n  b, c]].\n")
        usos, onde, _ = self.usos(f)
        self.assertEqual((usos, onde["a b"]), ({"a b": 1, "c": 1}, "cap.org:1"))

    def test_ponto_e_virgula_so_separa_antes_do_e_comercial(self):
        org = self.grava("cap.org", "cite:a;veja, [[cite:b;c]], cite:&d;&e e [[cite:&f; &g]].\n")
        tex = self.grava("outro.tex", "\\cite{h;i} e \\cite{j,k}\n")
        usos, _, _ = self.usos(org, tex)
        self.assertEqual(usos, {k: 1 for k in ("a", "b;c", "d", "e", "f", "g", "h;i", "j", "k")})

    def test_linha_comentada_no_latex_nao_conta(self):
        f = self.grava("cap.tex", "% \\cite{fantasma}\n\\cite{real}\n")
        usos, _, _ = self.usos(f)
        self.assertEqual(usos, {"real": 1})

    def test_onde_guarda_a_primeira_ocorrencia(self):
        f = self.grava("cap.org", "Linha um.\nE cite:x.\nDe novo cite:x.\n")
        usos, onde, _ = self.usos(f)
        self.assertEqual((usos["x"], onde["x"]), (2, "cap.org:2"))

    def test_tex_exportado_do_org_nao_conta_em_dobro(self):
        self.grava("texto/intro.org", "cite:a\n")
        self.grava("texto/intro.tex", "\\cite{a}\n")
        self.grava("texto/outro.tex", "\\cite{b}\n")
        usos, _, lidos = self.usos(self.raiz / "texto")
        self.assertEqual(usos, {"a": 1, "b": 1})
        self.assertEqual(lidos, ["intro.org", "outro.tex"])

    def test_diretorio_le_tex_org_e_md(self):
        self.grava("d/a.md", "cite:m\n")
        self.grava("d/sub/b.tex", "\\cite{t}\n")
        self.grava("d/c.txt", "cite:ignorado\n")
        usos, _, _ = self.usos(self.raiz / "d")
        self.assertEqual(usos, {"m": 1, "t": 1})


class Relatorio(Pasta):

    def test_idade_das_referencias(self):
        bib = self.grava("r.bib", """
            @book{a, year = {2000}, publisher = {X}, author = {A}}
            @book{b, year = {2018}, publisher = {X}, author = {B}}
            @book{c, year = {2024}, publisher = {X}, author = {C}}
            """)
        rel = self.relatorio(bib, "--ano-ref", 2026)
        self.assertIn("Mais antiga: 2000 | mais recente: 2024 | mediana: 2018 (idade mediana: 8 anos)", rel)
        self.assertIn("Publicadas nos últimos 5 anos: 1 (33%)", rel)
        self.assertIn("Publicadas nos últimos 10 anos: 2 (67%)", rel)

    def test_sem_escape_fora_dos_campos_literais(self):
        bib = self.grava("r.bib", r"""
            @misc{ruim, author = {A}, title = {Ganho de 40% em C# & Java}}
            @misc{bom, author = {A}, title = {Ganho de 40\% em C\# \& Java},
              url = {https://x.org/?a=1&b=2#topo}, doi = {10.1/x%y}}
            """)
        rel = self.relatorio(bib)
        self.assertIn("%, # ou & sem escape", rel)
        self.assertIn("ruim.title", rel)
        self.assertNotIn("bom.", rel)

    def test_metadados_que_faltam(self):
        bib = self.grava("r.bib", """
            @article{art, author = {A}, title = {T1}, journal = {J}}
            @article{semperiodico, author = {A}, title = {T2}, doi = {10.1/x}}
            @book{semeditora, author = {A}, title = {T3}}
            @inproceedings{sembooktitle, author = {A}, title = {T4}, doi = {10.1/y}}
            @article{semautor, title = {T5}, journal = {J}, doi = {10.1/z}}
            @misc{miscsemautor, title = {T7}}
            @online{site, title = {T6}, url = {https://books.google.com/books?id=x}}
            """)
        rel = self.relatorio(bib)
        self.assertIn("Artigos/trabalhos em evento sem DOI (1): art", rel)
        self.assertIn("URLs instáveis (busca/Google Books com parâmetros): site", rel)
        for falta in ("semperiodico (periódico)", "semeditora (editora)",
                      "sembooktitle (booktitle)", "semautor (autor)"):
            self.assertIn(falta, rel)
        self.assertNotIn("site (autor)", rel)   # online e misc dispensam autor
        self.assertNotIn("miscsemautor (autor)", rel)

    def test_duplicata_pelo_titulo(self):
        bib = self.grava("r.bib", """
            @misc{a, author = {A}, title = {Cognitive Dimensions of {Notations}}}
            @misc{b, author = {B}, title = {Cognitive dimensions of notations.}}
            """)
        self.assertIn("Possíveis duplicatas (mesmo título): a = b", self.relatorio(bib))

    def test_uso_no_texto(self):
        bib = self.grava("r.bib", """
            @misc{citada, author = {A}, title = {Um}, year = {2020}}
            @misc{esquecida, author = {A}, title = {Dois}, year = {2021}}
            """)
        self.grava("texto/a.org", "cite:citada e cite:citada de novo, e cite:ausente.\n")
        rel = self.relatorio(bib, self.raiz / "texto")
        self.assertIn("Chaves citadas: 2 | entradas nunca citadas: 1", rel)
        self.assertIn("  - ausente (primeira vez em a.org:1)", rel)
        self.assertIn("Nunca citadas: esquecida", rel)
        self.assertIn("  - citada (2020): 2", rel)

    def test_bib_inexistente_encerra_com_mensagem(self):
        with self.assertRaises(SystemExit) as e:
            self.relatorio(self.raiz / "nao.bib")
        self.assertIn("Arquivo não encontrado", str(e.exception))


if __name__ == "__main__":
    unittest.main()
