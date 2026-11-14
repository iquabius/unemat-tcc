#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Testes do .dir-locals.el da raiz, aberto num Emacs de verdade; sem Emacs,
saem pulados.

    python3 -m unittest discover -s bin -p 'test_dir_locals.py'

A cópia que o bin/dividir-texto.py exporta tem só o .dir-locals.el e
texto/, sem bin/. Um eval do .dir-locals.el que falha ali não fica num
aviso: o Emacs para de aplicar as variáveis locais, e as que vêm depois
dele, como a gambi/org-document-files, de que sai o rótulo de cada seção
(ADR 0045), não chegam ao buffer. Foi assim que a exportação de
modelos.org pelo dividir-texto saiu com os rótulos sorteados do Org.
"""
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import git_isolado  # noqa: F401, tira do ambiente o repositório herdado

RAIZ = Path(__file__).resolve().parent.parent

if shutil.which("emacs"):
    EMACS = ["emacs"]
elif shutil.which("distrobox-host-exec") and subprocess.run(
        ["distrobox-host-exec", "bash", "-lc", "command -v emacs"],
        capture_output=True).returncode == 0:
    EMACS = ["distrobox-host-exec", "emacs"]
else:
    EMACS = None

# A variável vem do init do autor; aqui, só declarada e segura, para o
# teste rodar com -Q.
ABRIR = """(progn
  (setq enable-local-variables :all)
  (defvar-local gambi/org-document-files nil)
  (find-file "texto/modelos.org")
  (princ (format "lista: %S\\n" gambi/org-document-files)))"""


@unittest.skipUnless(EMACS, "sem Emacs")
class ListaDoDocumento(unittest.TestCase):
    def abrir(self, com_bin):
        # Na pasta de usuário, que o host e o container enxergam igual.
        cache = Path.home() / ".cache"
        cache.mkdir(exist_ok=True)
        tmp = tempfile.TemporaryDirectory(dir=cache, prefix="dir-locals-")
        self.addCleanup(tmp.cleanup)
        pasta = Path(tmp.name)
        shutil.copy(RAIZ / ".dir-locals.el", pasta)
        (pasta / "texto").mkdir()
        (pasta / "texto" / "modelos.org").write_text("* Título\n\nTexto.\n")
        if com_bin:
            shutil.copytree(RAIZ / "bin", pasta / "bin",
                            ignore=shutil.ignore_patterns("__pycache__"))
        p = subprocess.run([*EMACS, "-Q", "--batch", "--chdir", str(pasta),
                            "--eval", ABRIR],
                           capture_output=True, text=True, timeout=120)
        self.assertEqual(p.returncode, 0, p.stderr)
        return p

    def test_sem_bin_aplica_a_lista_do_documento(self):
        p = self.abrir(com_bin=False)
        self.assertNotIn("local-variables error", p.stderr)
        self.assertIn('"modelos.org"', p.stdout)

    def test_com_bin_aplica_a_lista_do_documento(self):
        p = self.abrir(com_bin=True)
        self.assertNotIn("local-variables error", p.stderr)
        self.assertIn('"modelos.org"', p.stdout)


if __name__ == "__main__":
    unittest.main()
