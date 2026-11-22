# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Testes do bin/testes-paralelos.py, sobre suítes de mentira numa pasta
temporária, comparadas com o `python3 -m unittest discover` da mesma pasta.

    python3 -m unittest discover -s bin -p 'test_testes_paralelos.py'
"""

import concurrent.futures
import importlib.util
import json
import os
import re
import signal
import subprocess
import sys
import tempfile
import textwrap
import time
import unittest
from pathlib import Path

import git_isolado  # noqa: F401  (tira do ambiente o GIT_DIR herdado)

SCRIPT = Path(__file__).resolve().parent / "testes-paralelos.py"

PASSA = """
    import unittest

    class Passa(unittest.TestCase):
        def test_um(self):
            pass

        def test_dois(self):
            pass

        @unittest.skip("pulado")
        def test_pulado(self):
            pass
"""

FALHA = """
    import unittest

    class Falha(unittest.TestCase):
        def test_falha(self):
            self.assertEqual(1, 2, "MARCA-DA-FALHA")

        @unittest.expectedFailure
        def test_passa_sem_esperar(self):
            pass

        def test_erro(self):
            raise RuntimeError("MARCA-DO-ERRO")
"""

SETUP_UMA_VEZ = """
    import os
    import unittest

    class UmaVez(unittest.TestCase):
        @classmethod
        def setUpClass(cls):
            with open(os.environ["CONTADOR"], "a") as f:
                f.write("x")

        def test_a(self):
            pass

        def test_b(self):
            pass

        def test_c(self):
            pass
"""

IMPORTA_OUTRO = """
    from test_passa import Passa  # roda de novo aqui, como no discover
"""

NAO_IMPORTA = """
    import modulo_que_nao_existe
"""

PULADO_AO_IMPORTAR = """
    import unittest
    raise unittest.SkipTest("sem a ferramenta")
"""

PULADO_NO_SETUPCLASS = """
    import unittest

    class Pulada(unittest.TestCase):
        @classmethod
        def setUpClass(cls):
            raise unittest.SkipTest("sem a ferramenta")

        def test_a(self):
            pass
"""

# O estado que o módulo monta ao importar (um TemporaryDirectory, um
# contador) é do processo que roda o teste, e não do principal.
ESTADO_DO_PROCESSO = """
    import os
    import unittest

    IMPORTADO_EM = os.getpid()

    class Aqui(unittest.TestCase):
        def test_importado_neste_processo(self):
            self.assertEqual(IMPORTADO_EM, os.getpid())
"""

# Uma classe que demora: o teste avisa no arquivo que começou e dorme.
DEMORA = """
    import os
    import time
    import unittest

    class Demora(unittest.TestCase):
        def test_dorme(self):
            open(os.environ["COMECOU"], "w").close()
            time.sleep(60)
"""

# Duas classes que dividem o estado do módulo: o tearDownModule roda uma
# vez, depois das duas, como na série.
COM_FIXTURE_DE_MODULO = """
    import os
    import unittest

    ESTADO = []

    def setUpModule():
        ESTADO.append("pronto")

    def tearDownModule():
        with open(os.environ["CONTADOR"], "a") as f:
            f.write("m")

    class A(unittest.TestCase):
        def test_a(self):
            self.assertEqual(ESTADO, ["pronto"])

    class B(unittest.TestCase):
        def test_b(self):
            self.assertEqual(ESTADO, ["pronto"])
"""

# Dois módulos seguidos que descobrem a mesma classe: na série, o
# setUpClass dela roda uma vez.
REIMPORTA_UMA_VEZ = """
    from test_uma_vez import UmaVez
"""


def suite(pasta, **arquivos):
    for nome, codigo in arquivos.items():
        (pasta / f"test_{nome}.py").write_text(textwrap.dedent(codigo), encoding="utf-8")


def rodar(argv, pasta, env=None):
    return subprocess.run(argv, cwd=pasta, capture_output=True, text=True,
                          env=env, timeout=120)


def ran(saida):
    return int(re.search(r"^Ran (\d+) tests?", saida, re.M)[1])


class Resultado(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.pasta = Path(tmp.name)

    def paralelo(self, *args, env=None):
        return rodar([sys.executable, str(SCRIPT), "-s", ".", "-j", "3", *args], self.pasta, env)

    def serie(self):
        return rodar([sys.executable, "-m", "unittest", "discover", "-s", ".",
                      "-p", "test_*.py"], self.pasta)

    def test_tudo_passa_com_a_mesma_contagem_da_serie(self):
        suite(self.pasta, passa=PASSA, importa=IMPORTA_OUTRO)
        paralelo, serie = self.paralelo(), self.serie()
        self.assertEqual(paralelo.returncode, 0, paralelo.stderr)
        self.assertEqual(ran(paralelo.stderr), ran(serie.stderr))
        self.assertEqual(ran(paralelo.stderr), 6)
        self.assertIn("OK (skipped=2)", paralelo.stderr)

    def test_falha_erro_e_modulo_que_nao_importa_saem_com_1(self):
        suite(self.pasta, passa=PASSA, falha=FALHA, quebrado=NAO_IMPORTA)
        paralelo, serie = self.paralelo(), self.serie()
        self.assertEqual(paralelo.returncode, 1)
        self.assertEqual(ran(paralelo.stderr), ran(serie.stderr))
        for marca in ("MARCA-DA-FALHA", "MARCA-DO-ERRO", "modulo_que_nao_existe",
                      "FAIL: test_falha", "ERROR: test_erro", "ERROR: test_quebrado",
                      "UNEXPECTED SUCCESS: test_passa_sem_esperar"):
            self.assertIn(marca, paralelo.stderr)
        self.assertIn("FAILED (failures=1, errors=2, skipped=1, unexpected successes=1)", paralelo.stderr)

    def test_setupclass_roda_uma_vez_por_classe(self):
        suite(self.pasta, uma_vez=SETUP_UMA_VEZ)
        contador = self.pasta / "contador"
        feito = self.paralelo(env={**os.environ, "CONTADOR": str(contador)})
        self.assertEqual(feito.returncode, 0, feito.stderr)
        self.assertEqual(contador.read_text(), "x")

    def test_setupclass_da_classe_em_dois_modulos_seguidos_roda_uma_vez(self):
        suite(self.pasta, uma_vez=SETUP_UMA_VEZ, uma_vez_de_novo=REIMPORTA_UMA_VEZ)
        contador = self.pasta / "contador"
        env = {**os.environ, "CONTADOR": str(contador)}
        feito = self.paralelo(env=env)
        self.assertEqual(feito.returncode, 0, feito.stderr)
        self.assertEqual(ran(feito.stderr), 6)
        serie = self.pasta / "contador-serie"
        rodar([sys.executable, "-m", "unittest", "discover", "-s", ".", "-p", "test_*.py"],
              self.pasta, {**os.environ, "CONTADOR": str(serie)})
        self.assertEqual(contador.read_text(), serie.read_text())

    def test_modulo_com_setupmodule_roda_inteiro_num_processo(self):
        suite(self.pasta, fixture=COM_FIXTURE_DE_MODULO)
        contador = self.pasta / "contador"
        feito = self.paralelo(env={**os.environ, "CONTADOR": str(contador)})
        self.assertEqual(feito.returncode, 0, feito.stderr)
        self.assertEqual(ran(feito.stderr), 2)
        self.assertEqual(contador.read_text(), "m")

    def test_pulados_ao_importar_e_no_setupclass_saem_com_0_como_na_serie(self):
        suite(self.pasta, ao_importar=PULADO_AO_IMPORTAR, no_setup=PULADO_NO_SETUPCLASS)
        paralelo, serie = self.paralelo(), self.serie()
        self.assertEqual(serie.returncode, 0, serie.stderr)
        self.assertEqual(paralelo.returncode, 0, paralelo.stderr)
        self.assertIn("OK (skipped=2)", paralelo.stderr)

    def test_so_o_setupclass_pulado_sai_com_0_e_nao_com_5(self):
        # Nenhum teste roda (o Ran diz 0), mas um foi pulado: a série sai com 0.
        suite(self.pasta, no_setup=PULADO_NO_SETUPCLASS)
        paralelo, serie = self.paralelo(), self.serie()
        self.assertEqual(serie.returncode, 0, serie.stderr)
        self.assertEqual(paralelo.returncode, 0, paralelo.stderr)
        self.assertEqual(ran(paralelo.stderr), 0)

    def test_modulo_importado_no_processo_que_roda_o_teste(self):
        suite(self.pasta, estado=ESTADO_DO_PROCESSO)
        feito = self.paralelo()
        self.assertEqual(feito.returncode, 0, feito.stderr)

    @unittest.skipUnless(hasattr(concurrent.futures.ProcessPoolExecutor, "terminate_workers"),
                         "o terminate_workers é do Python 3.14")
    def test_ctrl_c_no_principal_para_o_processo_que_roda(self):
        # O SIGINT só no principal, como o que outro programa manda ao
        # executor: sem matar o processo do pool, o fim esperaria o teste.
        suite(self.pasta, demora=DEMORA)
        comecou = self.pasta / "comecou"
        proc = subprocess.Popen([sys.executable, str(SCRIPT), "-s", ".", "-j", "1"],
                                cwd=self.pasta, stderr=subprocess.DEVNULL,
                                env={**os.environ, "COMECOU": str(comecou)})
        self.addCleanup(proc.kill)
        prazo = time.monotonic() + 30
        while not comecou.exists() and time.monotonic() < prazo:
            time.sleep(0.05)
        self.assertTrue(comecou.exists(), "o teste da suíte não começou")
        inicio = time.monotonic()
        proc.send_signal(signal.SIGINT)
        proc.wait(timeout=30)
        self.assertLess(time.monotonic() - inicio, 10)

    def test_sem_testes_sai_com_5(self):
        feito = self.paralelo()
        self.assertEqual(feito.returncode, 5, feito.stderr)
        self.assertIn("NO TESTS RAN", feito.stderr)


class Duracoes(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.pasta = Path(tmp.name)
        subprocess.run(["git", "init", "-q", str(self.pasta)], check=True)
        suite(self.pasta, passa=PASSA, falha=FALHA)
        self.arquivo = self.pasta / ".git" / "testes-paralelos.json"

    def test_grava_a_duracao_de_cada_classe_tambem_com_erro(self):
        rodar([sys.executable, str(SCRIPT), "-s", ".", "-j", "2"], self.pasta)
        duracoes = json.loads(self.arquivo.read_text())
        # Também a classe com erro: a chave leva a pasta, relativa à raiz
        # do repositório.
        self.assertEqual(sorted(duracoes), [".:test_falha.Falha", ".:test_passa.Passa"])

    def test_json_estragado_ou_que_nao_e_objeto_nao_para_a_suite(self):
        for conteudo in ("{ não é json", "[]", '{".:test_passa.Passa": null}'):
            with self.subTest(conteudo=conteudo):
                self.arquivo.write_text(conteudo)
                feito = rodar([sys.executable, str(SCRIPT), "-s", ".", "-j", "2"], self.pasta)
                self.assertEqual(ran(feito.stderr), 6, feito.stderr)
                self.assertIn(".:test_passa.Passa", json.loads(self.arquivo.read_text()))

    def test_classe_que_nao_terminou_mantem_a_duracao_que_tinha(self):
        suite(self.pasta, morre="""
            import os, unittest

            class Morre(unittest.TestCase):
                def test_mata_o_processo(self):
                    os._exit(1)
        """)
        antes = {".:test_morre.Morre": 50.0, ".:test_passa.Passa": 40.0,
                 ".:test_falha.Falha": 30.0}
        self.arquivo.write_text(json.dumps(antes))
        feito = rodar([sys.executable, str(SCRIPT), "-s", ".", "-j", "1"], self.pasta)
        self.assertEqual(feito.returncode, 1, feito.stderr)
        self.assertIn("a unidade não terminou", feito.stderr)
        # A Morre vai primeiro e mata o processo; o pool quebra e leva as
        # outras duas, que nem começaram. Nenhuma perde a duração que tinha.
        self.assertEqual(json.loads(self.arquivo.read_text()), antes)

    def test_mantem_o_que_outra_rodada_gravou(self):
        self.arquivo.write_text(json.dumps({"outra:test_x.X": 3.0}))
        rodar([sys.executable, str(SCRIPT), "-s", ".", "-j", "2"], self.pasta)
        self.assertEqual(sorted(json.loads(self.arquivo.read_text())),
                         [".:test_falha.Falha", ".:test_passa.Passa", "outra:test_x.X"])


class Ordem(unittest.TestCase):
    def test_sem_duracao_primeiro_depois_a_mais_demorada(self):
        spec = importlib.util.spec_from_file_location("testes_paralelos", SCRIPT)
        modulo = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(modulo)
        chaves = ["a", "b", "nova", "c"]
        ordem = modulo.ordenar(range(4), chaves, {"a": 1, "b": 30, "c": 5})
        self.assertEqual([chaves[i] for i in ordem], ["nova", "b", "c", "a"])


if __name__ == "__main__":
    unittest.main()
