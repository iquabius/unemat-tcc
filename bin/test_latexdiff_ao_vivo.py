#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Testes do bin/latexdiff-ao-vivo.sh: o que fica no Evince quando uma
cópia do compilar() falha.

As funções se leem do script e rodam numa pasta de teste, com um latexmk
de mentira no PATH, que faz o que o gancho e a compilação fariam: copia
para o Evince o PDF de uma passada, deixa o PDF em build/ e sai com o
código pedido.

    python3 -m unittest discover -s bin -p 'test_*.py'
"""
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

import git_isolado  # noqa: F401, tira do ambiente o repositório herdado

SCRIPT = Path(__file__).with_name("latexdiff-ao-vivo.sh")

# As variáveis que as funções leem, como o script as define a partir de
# REPO.
VARIAVEIS = """
OUT=$REPO/texto/pdf/ao-vivo
BUILD=$OUT/build
JOB=latexdiff-ao-vivo
MOTOR=lualatex
PDF=$OUT/$JOB.pdf
SALTOU=$OUT/saltou
BOM=$OUT/bom
AQUI=$REPO/bin
falhou=
export OUT BUILD JOB
"""

# O latexmk de mentira, no PATH: PASSADA copia um PDF de passada para o
# Evince, como o gancho; SEM_SYNCTEX deixa build/ sem o .synctex.gz;
# SAIDA é o código de saída.
LATEXMK = r"""#!/usr/bin/env bash
echo rodou >>"$OUT/latexmk.chamadas"
if [ -n "${PASSADA:-}" ]; then printf passada >"$AO_VIVO_PDF"; fi
printf final >"$BUILD/$JOB.pdf"
if [ -z "${SEM_SYNCTEX:-}" ]; then printf s >"$BUILD/$JOB.synctex.gz"; fi
exit "${SAIDA:-0}"
"""


def funcoes(*nomes):
    """As funções do script, a de uma linha só ou a que fecha com } no
    começo de uma linha. A que o script não tem fica de fora, para o
    teste rodar contra uma versão de antes dela e falhar pela asserção."""
    texto = SCRIPT.read_text()
    achadas = (re.search(r"^%s\(\) \{(?:[^\n]*\}$|.*?^\}$)" % n, texto, re.M | re.S)
               for n in nomes)
    return "\n".join(m.group(0) for m in achadas if m)


class Compilar(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        (self.repo / "texto/latex").mkdir(parents=True)
        self.out = self.repo / "texto/pdf/ao-vivo"
        (self.out / "build").mkdir(parents=True)
        self.pdf = self.out / "latexdiff-ao-vivo.pdf"
        self.pdf.write_text("antes")
        (self.out / "latexdiff-ao-vivo.synctex.gz").write_text("s-antes")
        # O PDF do Evince é mais velho que o que o latexmk deixa em build/.
        os.utime(self.pdf, (1, 1))
        self.falsos = self.repo / "falsos"
        self.falsos.mkdir()
        (self.falsos / "latexmk").write_text(LATEXMK)
        (self.falsos / "latexmk").chmod(0o755)

    def compilar(self, **env):
        env["PATH"] = f"{self.falsos}:{os.environ['PATH']}"
        codigo = ("set -euo pipefail\n" + VARIAVEIS
                  + funcoes("hora", "devolver_bom", "compilar")
                  + '\nif compilar ""; then echo "saída 0"; else echo "saída 1"; fi'
                  + '\necho "falhou=$falhou"')
        return subprocess.run(["bash", "-c", codigo], cwd=self.repo,
                              env=dict(os.environ, REPO=str(self.repo), **env),
                              capture_output=True, text=True, check=True).stdout

    def chamadas(self):
        arquivo = self.out / "latexmk.chamadas"
        return arquivo.read_text().count("rodou") if arquivo.exists() else 0

    def test_sem_guardar_o_pdf_de_antes_nao_compila(self):
        # ao-vivo/ sem escrita: a guarda do PDF de antes falha, e a compilação
        # que falhasse depois de uma passada tiraria do Evince o PDF não
        # guardado.
        self.out.chmod(0o555)
        self.addCleanup(self.out.chmod, 0o755)
        saida = self.compilar(PASSADA="1", SAIDA="1")
        self.assertIn("não guardei o PDF de antes", saida)
        self.assertIn("saída 1", saida)
        self.assertEqual(self.chamadas(), 0)
        self.assertEqual(self.pdf.read_text(), "antes")

    def test_copia_de_build_que_falha_nao_diz_pdf_atualizado(self):
        # build/ sem o .synctex.gz: a cópia para o Evince falha depois da
        # compilação sem erro.
        saida = self.compilar(SEM_SYNCTEX="1")
        self.assertNotIn("PDF atualizado", saida)
        self.assertIn("a cópia do PDF de", saida)
        self.assertIn("saída 1", saida)
        self.assertIn("falhou=\n", saida)  # build/ terminou: sem -g na próxima
        self.assertEqual(self.pdf.read_text(), "antes")
        self.assertEqual((self.out / "latexdiff-ao-vivo.synctex.gz").read_text(), "s-antes")

    def test_falha_depois_da_passada_devolve_o_pdf_de_antes(self):
        saida = self.compilar(PASSADA="1", SAIDA="1")
        self.assertIn("compilação falhou", saida)
        self.assertIn("falhou=1", saida)
        self.assertEqual(self.pdf.read_text(), "antes")

    def test_compilacao_sem_erro_copia_o_pdf(self):
        saida = self.compilar()
        self.assertIn("PDF atualizado", saida)
        self.assertIn("saída 0", saida)
        self.assertEqual(self.pdf.read_text(), "final")


if __name__ == "__main__":
    unittest.main()
