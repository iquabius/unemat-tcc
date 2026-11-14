# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Testes do scripts/buscar_literatura.py, sem rede.

O http_get é trocado por um servidor falso que devolve respostas prontas e
guarda cada URL pedida; os testes conferem a consulta que cada subcomando
monta e o que ele imprime da resposta. Só a biblioteca padrão:

    python3 -m unittest discover -s tests -v      # da raiz da skill
"""

import contextlib
import io
import json
import os
import sys
import unittest
import urllib.error
import urllib.parse
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import buscar_literatura as bl  # noqa: E402


def trabalho(n, citacoes=0, **extra):
    w = {"id": f"https://openalex.org/W{n}", "display_name": f"Trabalho {n}",
         "publication_year": 2020, "cited_by_count": citacoes, "type": "article",
         "doi": f"https://doi.org/10.1/{n}", "authorships": [], "primary_location": None}
    w.update(extra)
    return w


class Servidor:
    """Responde pela primeira regra cujo trecho aparece na URL; a regra pode
    ser uma lista de respostas, consumidas em ordem (paginação)."""

    def __init__(self, regras):
        self.regras, self.pedidos = regras, []

    def __call__(self, url, accept="application/json"):
        self.pedidos.append((url, accept))
        for trecho, resposta in self.regras.items():
            if trecho in url:
                if isinstance(resposta, list):
                    resposta = resposta.pop(0)
                return resposta if isinstance(resposta, str) else json.dumps(resposta)
        raise AssertionError(f"URL inesperada: {url}")

    def params(self, i=-1):
        """Parâmetros da consulta do pedido i, como dicionário de listas."""
        return urllib.parse.parse_qs(urllib.parse.urlsplit(self.pedidos[i][0]).query)


class Comando(unittest.TestCase):

    def setUp(self):
        amb = mock.patch.dict(os.environ)
        amb.start()
        self.addCleanup(amb.stop)
        os.environ.pop("OPENALEX_API_KEY", None)
        os.environ.pop("OPENALEX_MAILTO", None)

    def roda(self, regras, *args):
        self.servidor = Servidor(regras)
        saida = io.StringIO()
        with mock.patch.object(bl, "http_get", self.servidor), \
                mock.patch.object(sys, "argv", ["buscar_literatura.py", *map(str, args)]), \
                contextlib.redirect_stdout(saida):
            bl.main()
        return saida.getvalue()


class Funcoes(unittest.TestCase):

    def test_limpar_doi(self):
        for bruto in ("10.1145/Abc", " https://doi.org/10.1145/Abc ", "http://dx.doi.org/10.1145/Abc",
                      "DOI:10.1145/Abc"):
            self.assertEqual(bl.limpar_doi(bruto), "10.1145/Abc")

    def test_resumo_de_indice_invertido(self):
        self.assertEqual(bl.resumo_de_indice({"b": [1], "a": [0, 2]}), "a b a")
        self.assertEqual(bl.resumo_de_indice(None), "")

    def test_filtro_periodo(self):
        self.assertEqual(bl.filtro_periodo(2015, 2020),
                         ["from_publication_date:2015-01-01", "to_publication_date:2020-12-31"])
        self.assertEqual(bl.filtro_periodo(None, None), [])

    def test_imprimir_trabalhos(self):
        w = trabalho(1, citacoes=7,
                     authorships=[{"author": {"display_name": n}} for n in "ABCD"],
                     primary_location={"source": {"display_name": "Revista"}},
                     abstract_inverted_index={"x": list(range(400))})
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida):
            bl.imprimir_trabalhos([w, trabalho(2, doi=None)])
        s = saida.getvalue()
        self.assertIn("1. Trabalho 1 (2020)\n   A, B, C et al. — Revista [article]", s)
        self.assertIn("DOI: 10.1/1 | citações: 7 | https://openalex.org/W1", s)
        self.assertIn("Resumo: " + ("x " * 300)[:600] + "…", s)
        self.assertIn("2. Trabalho 2 (2020)\n   autoria não informada — — [article]", s)
        self.assertIn("DOI: sem DOI", s)

    def test_sem_resumo(self):
        w = trabalho(1, abstract_inverted_index={"x": [0]})
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida):
            bl.imprimir_trabalhos([w], com_resumo=False)
        self.assertNotIn("Resumo", saida.getvalue())


class Rede(unittest.TestCase):

    def test_erro_http_encerra_com_codigo_e_corpo(self):
        erro = urllib.error.HTTPError("https://x", 429, "Too Many", {}, io.BytesIO(b"limite diario"))
        self.addCleanup(erro.close)
        with mock.patch("urllib.request.urlopen", side_effect=erro), \
                self.assertRaises(SystemExit) as e:
            bl.http_get("https://x")
        self.assertIn("Erro HTTP 429", str(e.exception))
        self.assertIn("limite diario", str(e.exception))

    def test_falha_de_rede_encerra_com_motivo(self):
        with mock.patch("urllib.request.urlopen", side_effect=urllib.error.URLError("sem DNS")), \
                self.assertRaises(SystemExit) as e:
            bl.http_get("https://x")
        self.assertIn("Falha de rede", str(e.exception))
        self.assertIn("sem DNS", str(e.exception))

    def test_cabecalhos_do_pedido(self):
        resposta = mock.MagicMock()
        resposta.__enter__.return_value.read.return_value = "ok".encode()
        with mock.patch("urllib.request.urlopen", return_value=resposta) as abre:
            self.assertEqual(bl.http_get("https://x", accept="application/x-bibtex"), "ok")
        pedido = abre.call_args.args[0]
        self.assertEqual(pedido.get_header("Accept"), "application/x-bibtex")
        self.assertEqual(pedido.get_header("User-agent"), bl.UA)


class OpenAlex(Comando):

    def test_chave_e_mailto_so_com_as_variaveis(self):
        regras = {"/works": {"meta": {"count": 0}, "results": []}}
        self.roda(regras, "buscar", "x")
        self.assertNotIn("api_key", self.servidor.params())
        os.environ.update(OPENALEX_API_KEY="k123", OPENALEX_MAILTO="a@b.c")
        self.roda(regras, "buscar", "x")
        p = self.servidor.params()
        self.assertEqual((p["api_key"], p["mailto"]), (["k123"], ["a@b.c"]))


class Buscar(Comando):

    REGRAS = {"/works": {"meta": {"count": 42}, "results": [trabalho(1)]}}

    def test_filtros_e_ordem_padrao(self):
        s = self.roda(self.REGRAS, "buscar", "reactive programming", "--desde", 2015, "--ate", 2020)
        p = self.servidor.params()
        self.assertEqual(p["filter"], ["title_and_abstract.search:reactive programming,"
                                       "from_publication_date:2015-01-01,to_publication_date:2020-12-31"])
        self.assertNotIn("sort", p)
        self.assertEqual(p["per-page"], ["20"])
        self.assertIn("42 resultados no OpenAlex (mostrando 1, ordem: relevancia)", s)

    def test_sbc_e_ordem_por_citacoes(self):
        self.roda(self.REGRAS, "buscar", "x", "--sbc", "--ordem", "citacoes", "--n", 5)
        p = self.servidor.params()
        self.assertTrue(p["filter"][0].endswith(",doi_starts_with:10.5753"))
        self.assertEqual((p["sort"], p["per-page"]), (["cited_by_count:desc"], ["5"]))


class Citantes(Comando):

    ALVO = {"id": "https://openalex.org/W99", "display_name": "Alvo", "publication_year": 1989}

    def test_primeira_pagina_com_filtro(self):
        s = self.roda({"/works/doi:": self.ALVO,
                       "/works?": {"meta": {"count": 300}, "results": [trabalho(1)]}},
                      "citantes", "https://doi.org/10.1/alvo", "--filtro", "gui", "--desde", 2010)
        self.assertIn("/works/doi:10.1/alvo?", self.servidor.pedidos[0][0])
        p = self.servidor.params()
        self.assertEqual(p["filter"], ["cites:W99,from_publication_date:2010-01-01,"
                                       "title_and_abstract.search:gui"])
        self.assertEqual(p["sort"], ["cited_by_count:desc"])
        self.assertIn("# Trabalhos que citam: Alvo (1989)", s)
        self.assertIn("# Total: 300 (mostrando 1) | filtro: 'gui'", s)

    def test_todos_pagina_pelo_cursor_ate_esvaziar(self):
        paginas = [{"meta": {"count": 3, "next_cursor": "c2"}, "results": [trabalho(1), trabalho(2)]},
                   {"meta": {"count": 3, "next_cursor": "c3"}, "results": [trabalho(3)]},
                   {"meta": {"count": 3, "next_cursor": "c4"}, "results": []}]
        s = self.roda({"/works/doi:": self.ALVO, "/works?": paginas}, "citantes", "10.1/alvo", "--todos")
        cursores = [self.servidor.params(i)["cursor"][0] for i in (1, 2, 3)]
        self.assertEqual(cursores, ["*", "c2", "c3"])
        self.assertEqual(self.servidor.params(1)["per-page"], ["200"])
        self.assertIn("# Total: 3 (mostrando 3)", s)


class Referencias(Comando):

    def test_lotes_de_50_ate_n_e_ordem_por_citacoes(self):
        refs = [f"https://openalex.org/W{i}" for i in range(120)]
        alvo = {"id": "W0", "display_name": "Alvo", "publication_year": 2001, "referenced_works": refs}
        lotes = [{"results": [trabalho(1, citacoes=3)]}, {"results": [trabalho(2, citacoes=9)]}]
        s = self.roda({"/works/doi:": alvo, "filter=openalex_id": lotes}, "referencias", "10.1/x", "--n", 60)
        tamanhos = [len(self.servidor.params(i)["filter"][0].split(":", 1)[1].split("|")) for i in (1, 2)]
        self.assertEqual(tamanhos, [50, 10])
        self.assertIn("# 120 referências indexadas no OpenAlex", s)
        self.assertLess(s.index("Trabalho 2"), s.index("Trabalho 1"))


class Doi(Comando):

    def test_openalex_e_crossref(self):
        crossref = {"message": {"items": [
            {"DOI": "10.1/a", "title": ["Um título"], "author": [{"family": "Green"}, {"given": "X"}],
             "issued": {"date-parts": [[1989, 3]]}, "container-title": ["Revista"],
             "type": "journal-article", "score": 51.234},
            {"DOI": "10.1/b", "score": 2.0}]}}
        s = self.roda({"api.openalex.org/works": {"results": [trabalho(1)]},
                       "api.crossref.org/works": crossref},
                      "doi", "Cognitive dimensions: a framework (1989)", "--autor", "Green")
        self.assertEqual(self.servidor.params(0)["filter"],
                         ["title.search:Cognitive dimensions  a framework  1989 "])
        self.assertEqual(self.servidor.params(1)["query.bibliographic"],
                         ["Cognitive dimensions: a framework (1989) Green"])
        self.assertIn("1. Um título (1989) — Green,  — Revista [journal-article]\n"
                      "   DOI: 10.1/a | score: 51.2", s)
        self.assertIn("2. — (", s)   # item sem título, autor nem data não quebra
        self.assertIn("DOI: 10.1/b | score: 2.0", s)


class Bibtex(Comando):

    def test_bibtex_pelo_doi_org(self):
        s = self.roda({"doi.org/": "@article{x,\n title={T}}\n\n"}, "bibtex", "doi:10.1/a b")
        url, accept = self.servidor.pedidos[0]
        self.assertEqual(url, "https://doi.org/10.1/a%20b")
        self.assertEqual(accept, "application/x-bibtex")
        self.assertEqual(s, "@article{x,\n title={T}}\n\n")


class Bdtd(Comando):

    def test_consulta_e_tipos(self):
        dados = {"resultCount": 2, "records": [
            {"title": "Tese", "authors": {"primary": {"Silva, A.": {}, "Souza, B.": {}, "C": {}}},
             "publicationDates": ["2019"], "formats": ["doctoralThesis", "outro"],
             "institutions": ["UFMT"], "urls": [{"url": "https://bdtd/x"}], "summary": ["Resumo."]},
            {"title": "Vazia"}]}
        s = self.roda({"bdtd.ibict.br": dados}, "bdtd", "programação reativa", "--desde", 2015)
        p = self.servidor.params()
        self.assertEqual(p["lookfor"], ["programação reativa"])
        self.assertEqual(p["filter[]"], ['publishDate:"[2015 TO *]"'])
        self.assertIn("1. Tese (2019)\n   Silva, A.; Souza, B. — UFMT [tese, outro]\n   https://bdtd/x\n"
                      "   Resumo: Resumo.", s)
        self.assertIn("2. Vazia (s.d.)\n   autoria não informada — — []\n   —", s)


class Pdf(Comando):

    def test_copias_abertas_e_sem_copia(self):
        aberto = {"display_name": "Aberto", "publication_year": 2020, "open_access": {"oa_status": "green"},
                  "locations": [{"is_oa": True, "version": "acceptedVersion",
                                 "source": {"display_name": "arXiv"}, "pdf_url": "https://arxiv/x.pdf"},
                                {"is_oa": False, "landing_page_url": "https://editora"}]}
        fechado = {"display_name": "Fechado", "publication_year": 2001,
                   "open_access": {"oa_status": "closed"}, "locations": []}
        s = self.roda({"/works/doi:": [aberto, fechado]}, "pdf", "10.1/a", "https://doi.org/10.1/b")
        self.assertIn("  acceptedVersion em arXiv: https://arxiv/x.pdf", s)
        self.assertNotIn("https://editora", s)
        self.assertIn("  status: closed\n  nenhuma cópia aberta conhecida; página do editor: "
                      "https://doi.org/10.1/b", s)


if __name__ == "__main__":
    unittest.main()
