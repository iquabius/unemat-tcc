#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Testes do bin/git_isolado.py: o import em todo bin/test_*.py antes do
código do módulo e, num repositório de mentira com uma worktree ligada, o
efeito dele:

    python3 -m unittest discover -s bin -p 'test_*.py'
"""
import ast
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import git_isolado  # noqa: F401, tira do ambiente o repositório herdado

BIN = Path(__file__).resolve().parent

# Parte do que o setUp do bin/test_conferir_fechamento.py fazia quando
# quebrou o .git/config do TCC: o init e um dos config numa pasta temporária.
TESTE = """
import subprocess, sys
pasta = sys.argv[1]
subprocess.run(["git", "-C", pasta, "init", "-q"], check=True)
subprocess.run(["git", "-C", pasta, "config", "user.email", "t@t"], check=True)
"""


def importa_antes_do_codigo(texto):
    """Se o `import git_isolado` vem antes do primeiro comando do módulo que
    não é import nem o docstring: o código depois dele, como um
    exec_module, pode rodar o git."""
    for no in ast.parse(texto).body:
        if isinstance(no, ast.Import):
            if any(a.name == "git_isolado" for a in no.names):
                return True
        elif not isinstance(no, ast.ImportFrom) and not (
                isinstance(no, ast.Expr) and isinstance(no.value, ast.Constant)):
            return False
    return False


class TodoTesteImporta(unittest.TestCase):
    def test_todo_test_py_importa_antes_do_codigo(self):
        faltam = [arq.name for arq in sorted(BIN.glob("test_*.py"))
                  if not importa_antes_do_codigo(arq.read_text(encoding="utf-8"))]
        self.assertEqual(faltam, [])

    def test_import_depois_do_codigo_nao_conta(self):
        self.assertTrue(importa_antes_do_codigo('"""d"""\nimport os\nimport git_isolado\nx = 1\n'))
        self.assertFalse(importa_antes_do_codigo("import os\nx = 1\nimport git_isolado\n"))
        self.assertFalse(importa_antes_do_codigo("import os\n"))
        self.assertFalse(importa_antes_do_codigo("def f():\n    import git_isolado\n"))


class GitDirHerdado(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory()
        raiz = Path(self.pasta.name).resolve()
        self.env = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull,
                    "GIT_CONFIG_NOSYSTEM": "1"}
        self.principal = raiz / "principal"
        self.git(raiz, "init", "-q", "-b", "main", str(self.principal))
        self.git(self.principal, "-c", "user.name=x", "-c", "user.email=x@x",
                 "commit", "-q", "--allow-empty", "-m", "um")
        self.git(self.principal, "worktree", "add", "-q", "-b", "ramo", str(raiz / "wt"))
        # O GIT_DIR que o exec do rebase e os hooks passam na worktree ligada.
        self.git_dir = self.principal / ".git" / "worktrees" / "wt"
        self.temporaria = raiz / "temporaria"
        self.temporaria.mkdir()

    def tearDown(self):
        self.pasta.cleanup()

    def git(self, pasta, *args):
        return subprocess.run(["git", "-C", str(pasta), *args], env=self.env,
                              check=True, capture_output=True, text=True).stdout

    def rodar(self, codigo):
        env = {**self.env, "GIT_DIR": str(self.git_dir),
               "GIT_INDEX_FILE": str(self.git_dir / "index"),
               "PYTHONPATH": str(BIN)}
        subprocess.run([sys.executable, "-c", codigo, str(self.temporaria)],
                       env=env, check=True, capture_output=True)

    def config(self):
        return (self.principal / ".git" / "config").read_text()

    def test_sem_o_import_o_teste_grava_no_repositorio_herdado(self):
        # Confere o comportamento do próprio git, que dá sentido ao teste
        # seguinte: se um git novo deixar de reinicializar o repositório
        # como bare, a falha é dele, e não do git_isolado.py.
        self.rodar(TESTE)
        self.assertIn("bare = true", self.config())
        self.assertIn("t@t", self.config())
        self.assertFalse((self.temporaria / ".git").exists())

    def test_com_o_import_o_teste_fica_na_pasta_temporaria(self):
        antes = self.config()
        self.rodar("import git_isolado\n" + TESTE)
        self.assertEqual(self.config(), antes)
        self.assertIn("t@t", (self.temporaria / ".git" / "config").read_text())


if __name__ == "__main__":
    unittest.main()
