#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Testes da listagemcorrida do texto/latex/src_code.sty, a listagem que
atravessa páginas fora do float, compilando um documento com o pdflatex
e o minted do TeX Live (o do PATH ou, num distrobox, o do host); sem
eles, saem pulados.

    python3 -m unittest discover -s bin -p 'test_listagem_corrida.py'

O documento é um article com o \\fonte e o \\listagem@semlista lidos da
texto/latex/unemat-comp.cls e a listagemcorrida lida do src_code.sty,
como estão hoje, e não uma cópia deles.
"""
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import git_isolado  # noqa: F401, tira do ambiente o repositório herdado

LATEX = Path(__file__).resolve().parent.parent / "texto" / "latex"


def _host():
    if all(shutil.which(c)
           for c in ("pdflatex", "latexminted", "pdftotext")):
        return []
    if shutil.which("distrobox-host-exec") and subprocess.run(
            ["distrobox-host-exec", "sh", "-c",
             "for c in pdflatex latexminted pdftotext; do"
             ' command -v "$c" >/dev/null || exit 1; done'],
            capture_output=True).returncode == 0:
        return ["distrobox-host-exec"]
    return None


HOST = _host()


def trecho(padrao, arquivo):
    return re.search(padrao, (LATEX / arquivo).read_text(encoding="utf-8"),
                     re.M | re.S)[0]


def documento(tentativas, linhas):
    """Cada tentativa numa página nova, com a listagem de LINHAS linhas
    descida 1 pt a mais que a anterior, para o fim dela cair em todas as
    alturas do pé da página."""
    fonte = trecho(r"^\\newlength\{\\fonteskip\}\n.*?Fonte: #1\\par\}\}\n",
                   "unemat-comp.cls")
    semlista = trecho(r"^\\newcommand\{\\listagem@semlista\}.*?\}\}\}\}\n",
                      "unemat-comp.cls")
    corrida = trecho(r"^\\RequirePackage\{needspace\}\n.*?"
                     r"^  \\par\\addvspace\{\\intextsep\}\}\n", "src_code.sty")
    codigo = "\n".join(f"linha{i:02d} = {i}" for i in range(1, linhas + 1))
    corpo = "".join(f"""\
\\clearpage
Tentativa {k}.\\par
\\vspace*{{\\dimexpr\\textheight-{linhas * 12 + 48 - k}pt\\relax}}
\\begin{{listagemcorrida}}
\\captionof{{listing}}{{Ensaio {k}.}}
\\begin{{minted}}{{python}}
{codigo}
\\end{{minted}}
\\fonte{{ensaio {k}.}}
\\end{{listagemcorrida}}
""" for k in range(tentativas))
    return ("\\documentclass{article}\n\\usepackage[newfloat]{minted}\n"
            "\\usepackage{caption}\n\\makeatletter\n" + fonte + semlista
            + corrida + "\\makeatother\n\\begin{document}\n" + corpo
            + "\\end{document}\n")


@unittest.skipIf(HOST is None, "sem pdflatex, latexminted ou pdftotext")
class FonteNoPeDaPagina(unittest.TestCase):
    def setUp(self):
        # Fora do /tmp, que o host do distrobox pode não ver.
        tmp = tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent)
        self.addCleanup(tmp.cleanup)
        self.pasta = Path(tmp.name)

    def paginas(self, tex):
        (self.pasta / "e.tex").write_text(tex, encoding="utf-8")
        # O minted 3 escreve o código na primeira passada e o põe no PDF
        # na segunda.
        for _ in range(2):
            r = subprocess.run(
                HOST + ["pdflatex", "-shell-escape",
                        "-interaction=nonstopmode", "e.tex"],
                cwd=self.pasta, capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout[-2000:])
        r = subprocess.run(HOST + ["pdftotext", "-layout", "e.pdf", "-"],
                           cwd=self.pasta, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.split("\f")

    def test_fonte_nao_fica_sozinha_no_alto_da_pagina(self):
        paginas = self.paginas(documento(40, 20))
        # Sem as 40 fontes no PDF, a lista das sozinhas sairia vazia à toa.
        self.assertEqual(sum(p.count("Fonte: ensaio") for p in paginas), 40)
        sozinhas = [p.strip().splitlines()[0] for p in paginas
                    if "Fonte:" in p and "linha" not in p]
        self.assertEqual(sozinhas, [])


if __name__ == "__main__":
    unittest.main()
