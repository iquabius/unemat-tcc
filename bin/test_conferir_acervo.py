#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Testes do bin/conferir-acervo.py, com um acervo num diretório temporário:

    python3 -m unittest discover -s bin -p 'test_*.py'
"""
import contextlib
import importlib.util
import io
import tempfile
import unittest
from pathlib import Path

import git_isolado  # noqa: F401, tira do ambiente o repositório herdado

SCRIPT = Path(__file__).with_name("conferir-acervo.py")
spec = importlib.util.spec_from_file_location("conferir_acervo", SCRIPT)
ca = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ca)

CABECALHO = "arquivo\tlink\tdata\tobservacao\n"


class Nome(unittest.TestCase):
    def test_na_forma(self):
        for nome in ["salvaneschi2014-comprehension.pdf",
                     "salvaneschi2014a-oo-applications.pdf",
                     "abnt2024-iso9241-210.pdf",
                     "kiss2026-7guis-tasks.html",
                     "w3techs2026-uso.html",
                     "bainomugisha2013-survey-reactive.publicada.pdf",
                     "czaplicki2012-elm.47p.pdf",
                     "codigofonte2026-salarios.area-frontend.html",
                     "bainomugisha2013-survey-reactive.raw.txt"]:
            with self.subTest(nome=nome):
                self.assertTrue(ca.nome_na_forma(nome))

    def test_fora_da_forma(self):
        for nome in ["3546155.3546665.pdf",
                     "s10664-023-10312-0.pdf",
                     "s11920-023-1.pdf",
                     "document2024-1.pdf",
                     "ssrn2019-3456.pdf",
                     "paper-final.pdf",
                     "Salvaneschi2014-comprehension.pdf",
                     "salvaneschi2014-compreensão.pdf",
                     "salvaneschi2014.pdf",
                     "salvaneschi2014-quatro-palavras-no-nome.pdf",
                     "salvaneschi2014-comprehension"]:
            with self.subTest(nome=nome):
                self.assertFalse(ca.nome_na_forma(nome))

    def test_chave_sem_ano_so_com_entrada(self):
        self.assertFalse(ca.nome_na_forma("mogk-reactive.pdf"))
        self.assertTrue(ca.nome_na_forma("mogk-reactive.pdf", frozenset({"mogk"})))


class Acervo(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.raiz = Path(d.name)
        self.acervo = self.raiz / "acervo"
        self.acervo.mkdir()

    def copia(self, arquivo):
        p = self.acervo / arquivo
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(b"x")

    def tabela(self, *arquivos, nome="procedencia.tsv"):
        (self.acervo / nome).write_text(
            CABECALHO + "".join(f"{a}\thttp://x\t2026-11-06\t\n" for a in arquivos),
            encoding="utf-8")


class LinhasNovas(Acervo):
    def novas(self, depois, antes=(), chaves=frozenset()):
        def texto(arquivos):
            return CABECALHO + "".join(f"{a}\tl\t2026-11-06\t\n" for a in arquivos)
        return ca.problemas_das_linhas_novas(texto(antes), texto(depois), self.acervo, chaves)

    def test_linha_nova_boa(self):
        self.copia("candidatas/2026-11-06-busca/silva2020-estado.pdf")
        self.assertEqual(self.novas(["candidatas/2026-11-06-busca/silva2020-estado.pdf"]), [])

    def test_sem_a_copia(self):
        achados = self.novas(["silva2020-estado.pdf"])
        self.assertEqual(len(achados), 1)
        self.assertIn("sem a cópia", achados[0])

    def test_nome_fora_da_forma(self):
        self.copia("candidatas/2026-11-06-busca/paper-final.pdf")
        achados = self.novas(["candidatas/2026-11-06-busca/paper-final.pdf"])
        self.assertEqual(len(achados), 1)
        self.assertIn("nome fora", achados[0])

    def test_pasta_fora_da_forma(self):
        self.copia("candidatas/2026-11-06/silva2020-estado.pdf")
        achados = self.novas(["candidatas/2026-11-06/silva2020-estado.pdf"])
        self.assertEqual(len(achados), 1)
        self.assertIn("pasta fora", achados[0])

    def test_linha_que_ja_estava_nao_se_confere(self):
        self.assertEqual(self.novas(["normas/nome antigo.pdf"], antes=["normas/nome antigo.pdf"]),
                         [])

    def test_renomear_confere_o_nome_novo(self):
        self.copia("silva2020-estado.pdf")
        self.copia("paper-final.pdf")
        self.assertEqual(self.novas(["silva2020-estado.pdf"], antes=["paper.pdf"]), [])
        self.assertIn("nome fora", self.novas(["paper-final.pdf"], antes=["paper.pdf"])[0])

    def test_solta_em_candidatas(self):
        self.copia("candidatas/silva2020-estado.pdf")
        self.assertIn("pasta fora", self.novas(["candidatas/silva2020-estado.pdf"])[0])

    def test_chave_sem_ano_vem_das_chaves(self):
        self.copia("mogk-reactive.pdf")
        self.assertIn("nome fora", self.novas(["mogk-reactive.pdf"])[0])
        self.assertEqual(self.novas(["mogk-reactive.pdf"], chaves=frozenset({"mogk"})), [])

    def test_caminho_vazio_ou_fora_do_acervo(self):
        (self.raiz / "silva2020-estado.pdf").write_bytes(b"x")
        for arquivo in ["", "../silva2020-estado.pdf", f"{self.raiz}/silva2020-estado.pdf"]:
            with self.subTest(arquivo=arquivo):
                self.assertTrue(any("fora de acervo/" in p for p in self.novas([arquivo])))

    def test_mover_copia_antiga_pede_o_nome(self):
        self.copia("artigos/nome antigo.pdf")
        achados = self.novas(["artigos/nome antigo.pdf"], antes=["normas/nome antigo.pdf"])
        self.assertIn("nome fora", achados[0])


class Candidatas(Acervo):
    def test_candidata_com_linha_passa(self):
        self.copia("candidatas/2026-11-06-busca/silva2020-estado.pdf")
        self.tabela("candidatas/2026-11-06-busca/silva2020-estado.pdf")
        self.assertEqual(ca.problemas_das_candidatas(self.acervo), [])

    def test_sem_linha(self):
        self.copia("candidatas/2026-11-06-busca/silva2020-estado.pdf")
        self.tabela()
        achados = ca.problemas_das_candidatas(self.acervo)
        self.assertEqual(len(achados), 1)
        self.assertIn("sem linha", achados[0])

    def test_linha_em_outra_tabela_da_maquina_conta(self):
        self.copia("candidatas/2026-11-06-busca/silva2020-estado.pdf")
        self.tabela()
        self.tabela("candidatas/2026-11-06-busca/silva2020-estado.pdf",
                    nome="procedencia-outra.tsv")
        self.assertEqual(ca.problemas_das_candidatas(self.acervo), [])

    def test_texto_extraido_segue_a_linha_da_copia(self):
        pasta = "candidatas/2026-11-06-busca/"
        for a in ["silva2020-estado.pdf", "silva2020-estado.txt", "silva2020-estado.raw.txt",
                  "silva2020-estado.notes.md"]:
            self.copia(pasta + a)
        self.tabela(pasta + "silva2020-estado.pdf")
        self.assertEqual(ca.problemas_das_candidatas(self.acervo), [])

    def test_notas_de_um_texto_de_fora_seguem_a_linha_dele(self):
        pasta = "candidatas/2026-11-06-busca/"
        self.copia(pasta + "silva2020-estado.txt")
        self.copia(pasta + "silva2020-estado.notes.md")
        self.tabela()
        achados = ca.problemas_das_candidatas(self.acervo)
        self.assertEqual(len(achados), 2)
        self.tabela(pasta + "silva2020-estado.txt")
        self.assertEqual(ca.problemas_das_candidatas(self.acervo), [])

    def test_variante_com_linha_nao_dispensa_o_texto_sem_linha(self):
        pasta = "candidatas/2026-11-06-busca/"
        self.copia(pasta + "silva2020-estado.txt")
        self.copia(pasta + "silva2020-estado.license.txt")
        self.tabela(pasta + "silva2020-estado.license.txt")
        achados = ca.problemas_das_candidatas(self.acervo)
        self.assertEqual(len(achados), 1)
        self.assertIn("silva2020-estado.txt: sem linha", achados[0])

    def test_texto_extraido_nao_repete_o_problema_da_copia(self):
        pasta = "candidatas/2026-11-06-busca/"
        self.copia(pasta + "paper-final.pdf")
        self.copia(pasta + "paper-final.raw.txt")
        self.tabela(pasta + "paper-final.pdf")
        achados = ca.problemas_das_candidatas(self.acervo)
        self.assertEqual(len(achados), 1)
        self.assertIn("paper-final.pdf: nome fora", achados[0])

    def test_pasta_com_o_nome_da_copia_nao_conta_como_copia(self):
        pasta = "candidatas/2026-11-06-busca/"
        self.copia(pasta + "silva2020-estado.txt")
        (self.acervo / pasta / "silva2020-estado.pdf").mkdir()
        self.tabela()
        achados = ca.problemas_das_candidatas(self.acervo)
        self.assertEqual(len(achados), 1)
        self.assertIn("silva2020-estado.txt: sem linha", achados[0])

    def test_texto_de_fora_pede_linha(self):
        pasta = "candidatas/2026-11-06-busca/"
        self.copia(pasta + "silva2020-estado.pdf")
        self.copia(pasta + "silva2020-estado.license.txt")
        self.copia(pasta + "souza2021-sozinho.txt")
        self.tabela(pasta + "silva2020-estado.pdf")
        achados = ca.problemas_das_candidatas(self.acervo)
        self.assertEqual(len(achados), 2)
        self.assertIn("license.txt", achados[0])
        self.assertIn("souza2021", achados[1])

    def test_subpasta_confere_o_primeiro_nivel_e_o_nome(self):
        arquivo = "candidatas/2026-11-06-busca/outra/silva2020-estado.pdf"
        self.copia(arquivo)
        self.tabela(arquivo)
        self.assertEqual(ca.problemas_das_candidatas(self.acervo), [])

    def test_fora_de_candidatas_nao_se_lista(self):
        self.copia("normas/nome antigo.pdf")
        self.copia("sem-linha.pdf")
        self.tabela()
        self.assertEqual(ca.problemas_das_candidatas(self.acervo), [])

    def test_chave_sem_ano_vem_do_refs_ao_lado(self):
        (self.raiz / "texto").mkdir()
        (self.raiz / "texto/refs.bib").write_text("@article{mogk,\n}\n", encoding="utf-8")
        self.copia("candidatas/2026-11-06-busca/mogk-reactive.pdf")
        self.tabela("candidatas/2026-11-06-busca/mogk-reactive.pdf")
        self.assertEqual(ca.problemas_das_candidatas(self.acervo), [])

    def test_acervo_padrao_fica_no_checkout_principal(self):
        acervo = ca.acervo_do_checkout_principal()
        self.assertEqual(acervo.name, "acervo")
        self.assertTrue(acervo.parent.joinpath(".git").is_dir())

    def test_acervo_sem_candidatas_e_erro(self):
        # a pasta que não existe e o acervo/ de uma worktree, que só tem a tabela
        self.tabela()
        for pasta in (self.raiz / "nao-ha", self.acervo):
            with self.subTest(pasta=pasta), contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit) as saida:
                    ca.main(["--acervo", str(pasta)])
                self.assertEqual(saida.exception.code, 2)

    def test_saida_do_programa(self):
        self.tabela()
        self.acervo.joinpath("candidatas").mkdir()
        with contextlib.redirect_stdout(io.StringIO()) as saida:
            self.assertEqual(ca.main(["--acervo", str(self.acervo)]), 0)
        self.assertEqual(saida.getvalue(), "")
        self.copia("candidatas/2026-11-06-busca/paper.pdf")
        with contextlib.redirect_stdout(io.StringIO()) as saida:
            self.assertEqual(ca.main(["--acervo", str(self.acervo)]), 1)
        self.assertIn("paper.pdf: nome fora", saida.getvalue())
        self.assertIn("paper.pdf: sem linha", saida.getvalue())


if __name__ == "__main__":
    unittest.main()
