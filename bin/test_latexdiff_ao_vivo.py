#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Testes do bin/latexdiff-ao-vivo.sh: o que fica no Evince quando uma
cópia do compilar() falha e quando a compilação para no meio, e o que
se vigia e o que se reexporta.

Na classe Compilar, as funções se leem do script e rodam numa pasta de
teste, com um latexmk de mentira no PATH, que faz o que o gancho e a
compilação fariam: copia para o Evince o PDF de uma passada, deixa o
PDF em build/ e sai com o código pedido. Na classe Parada, o
script roda inteiro num repositório de teste, com um latexmk de mentira
no PATH e os scripts que ele chama de REPO/bin/ trocados por outros que
não fazem nada.

As classes que derivam de Pasta testam as funções que decidem o que se
vigia e o que se reexporta, sem o Emacs nem o TeX Live: cada teste copia
as funções do script para um bash numa pasta temporária com a forma de
texto/.

O caso das subpastas vem de 2026-11-19, quando a descontoDe saiu para o
texto/codigo/modulo/carrinho.ts, que o modelos.org puxa por
"codigo/modulo/carrinho.ts": o estado() via só o primeiro nível de
texto/codigo/, e o capitulos_de() procurava "codigo/carrinho.ts", sem a
subpasta. Mudar o arquivo não reexportava o capítulo.

    python3 -m unittest discover -s bin -p 'test_*.py'
"""
import os
import re
import signal
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

import git_isolado  # noqa: F401, tira do ambiente o repositório herdado

SCRIPT = Path(os.environ.get("LATEXDIFF_AO_VIVO_SCRIPT",
                             Path(__file__).with_name("latexdiff-ao-vivo.sh"))).resolve()
FUNCOES = ["tex_de", "latex_sem_org", "codigo", "estado", "capitulos_de",
           "mudados_entre", "capitulos_dos_mudados", "sem_repetir",
           "mais_novo", "novo_da_arvore"]

# As variáveis que as funções leem, como o script as define a partir de
# REPO.
VARIAVEIS = """
OUT=$REPO/texto/pdf/ao-vivo
BUILD=$OUT/build
JOB=latexdiff-ao-vivo
MOTOR=lualatex
PDF=$OUT/$JOB.pdf
SALTOU=$OUT/saltou
BOM=$OUT/bom-guardado
AQUI=$REPO/bin
falhou=
export OUT BUILD JOB
"""

# O latexmk de mentira, no PATH, porque o compilar() o chama por exec:
# guarda em viu o PDF que o Evince tinha quando ele começou; PASSADA
# copia um PDF de passada para o Evince, como o gancho; SEM_SYNCTEX deixa
# build/ sem o .synctex.gz; SAIDA é o código de saída.
LATEXMK = r"""#!/usr/bin/env bash
echo rodou >>"$OUT/latexmk.chamadas"
cat "$AO_VIVO_PDF" >"$OUT/viu"
if [ -n "${PASSADA:-}" ]; then printf passada >"$AO_VIVO_PDF"; fi
printf final >"$BUILD/$JOB.pdf"
if [ -z "${SEM_SYNCTEX:-}" ]; then printf s >"$BUILD/$JOB.synctex.gz"; fi
exit "${SAIDA:-0}"
"""


def funcoes(*nomes):
    """As funções do script, a de uma linha só ou a que fecha com } no
    começo de uma linha. A que o script não tem fica de fora, para o
    teste rodar contra uma versão de antes dela e falhar pela asserção.
    Sem nomes, as FUNCOES."""
    texto = SCRIPT.read_text()
    achadas = (re.search(r"^%s\(\) \{(?:[^\n]*\}$|.*?^\}$)" % n, texto, re.M | re.S)
               for n in nomes or FUNCOES)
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

    def compilar(self, antes="", **env):
        """Roda o compilar(); antes é código do bash que vem antes das
        funções do script, para trocar um comando que elas chamam."""
        env["PATH"] = f"{self.falsos}:{os.environ['PATH']}"
        codigo = ("set -euo pipefail\n" + VARIAVEIS + antes
                  + funcoes("hora", "inicio_de", "tirar_bom", "devolver_bom", "devolver_se_parou",
                            "compilar")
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

    def guardar_antes(self):
        # A volta pendente de uma compilação que parou: o PDF de antes
        # dela em bom-guardado/, e o da passada no Evince.
        bom = self.out / "bom-guardado"
        bom.mkdir()
        (bom / "latexdiff-ao-vivo.pdf").write_text("antes")
        (bom / "latexdiff-ao-vivo.synctex.gz").write_text("s-antes")
        self.pdf.write_text("passada")
        os.utime(self.pdf, (1, 1))
        return bom

    def test_volta_pendente_sai_antes_de_compilar(self):
        bom = self.guardar_antes()
        saida = self.compilar()
        self.assertIn("a compilação anterior não terminou", saida)
        self.assertEqual((self.out / "viu").read_text(), "antes")
        self.assertEqual(self.pdf.read_text(), "final")
        self.assertFalse(bom.exists())

    def test_volta_que_falha_fica_pendente_e_nao_compila(self):
        bom = self.guardar_antes()
        self.out.chmod(0o555)  # a cópia para o Evince falha
        self.addCleanup(self.out.chmod, 0o755)
        saida = self.compilar()
        self.assertIn("não devolvi o PDF de antes", saida)
        self.assertIn("não compilo", saida)
        self.assertIn("saída 1", saida)
        self.assertEqual(self.chamadas(), 0)
        self.assertEqual(self.pdf.read_text(), "passada")
        self.assertEqual((bom / "latexdiff-ao-vivo.pdf").read_text(), "antes")

    def test_guarda_que_nao_sai_nao_diz_pdf_atualizado(self):
        # O mv que tira bom-guardado/ falha: a compilação seguinte
        # devolveria o PDF de antes desta, e o seguir() não pode guardar o
        # .tex dela.
        saida = self.compilar(
            antes='mv() { [ "$2" != "$BOM.velho" ] || return 1; command mv "$@"; }\n')
        self.assertNotIn("PDF atualizado", saida)
        self.assertIn("não tirei", saida)
        self.assertIn("saída 1", saida)
        self.assertTrue((self.out / "bom-guardado").exists())

    def test_compilacao_sem_erro_copia_o_pdf(self):
        saida = self.compilar()
        self.assertIn("PDF atualizado", saida)
        self.assertIn("saída 0", saida)
        self.assertEqual(self.pdf.read_text(), "final")


# O latexmk de mentira da classe Parada: a chamada N guarda em viu-N o PDF
# que o Evince tinha quando ela começou e deixa no Evince e em build/ o
# PDF final-N, como o gancho e a compilação sem erro. A chamada PARAR_NA
# copia antes para o Evince o PDF de uma passada, com o .synctex.gz dela,
# marca que parou e espera.
LATEXMK_FALSO = r"""#!/usr/bin/env bash
for a in "$@"; do case $a in -outdir=*) build=${a#-outdir=} ;; esac; done
out=$build/..
job=$(basename "${!#}" .tex)
n=$(( $(cat "$out/chamadas" 2>/dev/null || echo 0) + 1 ))
echo "$n" >"$out/chamadas"
cat "$AO_VIVO_PDF" >"$out/viu-$n" 2>/dev/null || echo "sem PDF" >"$out/viu-$n"
if [ "$n" = "${PARAR_NA:-0}" ]; then
  printf passada >"$AO_VIVO_PDF"
  printf s-passada >"${AO_VIVO_PDF%.pdf}.synctex.gz"
  : >"$out/parado"
  sleep "${PAUSA:-30}"
fi
printf "final-$n" >"$build/$job.pdf"
printf s >"$build/$job.synctex.gz"
cp "$build/$job.synctex.gz" "${AO_VIVO_PDF%.pdf}.synctex.gz"
cp "$build/$job.pdf" "$AO_VIVO_PDF"
: >"$out/terminou-$n"
"""

GIT_DE_TESTE = {"GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1",
                "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
                "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}


class Parada(unittest.TestCase):
    """O PDF que fica no Evince quando a compilação para no meio: pelo
    Ctrl-C, ou por um kill -9, que a partida seguinte acha."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        raiz = Path(tmp.name)
        self.repo = raiz / "repo"
        (self.repo / "texto/latex").mkdir(parents=True)
        (self.repo / "texto/latex/tcc.tex").write_text("x\n")
        (self.repo / "bin").mkdir()
        for nome, corpo in (("exportar-org.sh", ""), ("evince-na-linha.sh", ""),
                            ("latexdiff-tcc.sh", "echo diff\n")):
            arquivo = self.repo / "bin" / nome
            arquivo.write_text("#!/bin/sh\n" + corpo)
            arquivo.chmod(0o755)
        self.env = dict(os.environ, **GIT_DE_TESTE)
        for args in (["init", "-q"], ["add", "."], ["commit", "-q", "-m", "base"]):
            subprocess.run(["git", *args], cwd=self.repo, env=self.env, check=True)
        falsos = raiz / "falsos"
        falsos.mkdir()
        (falsos / "latexmk").write_text(LATEXMK_FALSO)
        (falsos / "latexmk").chmod(0o755)
        self.env.update(PATH=f"{falsos}:{os.environ['PATH']}", VIEW="none", SEGUIR="none")
        self.out = self.repo / "texto/pdf/ao-vivo"
        self.pdf = self.out / "latexdiff-ao-vivo.pdf"
        self.log = raiz / "saida.log"

    def rodar(self, **env):
        with open(self.log, "w") as log:
            processo = subprocess.Popen(["bash", str(SCRIPT), str(self.repo)], cwd=self.repo,
                                        env=dict(self.env, **env), stdout=log,
                                        stderr=subprocess.STDOUT, start_new_session=True)
        self.addCleanup(self.matar, processo)
        return processo

    @staticmethod
    def matar(processo):
        try:
            os.killpg(processo.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        processo.wait()

    def esperar(self, condicao):
        limite = time.monotonic() + 10
        while not condicao():
            if time.monotonic() > limite:
                self.fail("o script não chegou lá; saída:\n" + self.log.read_text())
            time.sleep(0.05)

    def vigiando(self):
        return "vigiando" in self.log.read_text()

    def test_ctrl_c_no_meio_devolve_o_pdf_de_antes(self):
        processo = self.rodar(PARAR_NA="2")
        self.esperar(self.vigiando)
        self.assertEqual(self.pdf.read_text(), "final-1")
        tcc = self.repo / "texto/latex/tcc.tex"
        os.utime(tcc, (time.time() + 5, time.time() + 5))  # a segunda compilação
        self.esperar((self.out / "parado").exists)
        self.assertEqual(self.pdf.read_text(), "passada")
        os.killpg(processo.pid, signal.SIGINT)
        processo.wait(timeout=10)
        self.assertEqual(self.pdf.read_text(), "final-1")
        self.assertEqual((self.out / "latexdiff-ao-vivo.synctex.gz").read_text(), "s")
        self.assertFalse((self.out / "bom-guardado").exists())

    def test_term_na_primeira_compilacao_devolve_o_pdf_de_antes(self):
        # O TERM só ao bash do script, como o pkill -f do cabeçalho, com o
        # latexmk da partida no meio: o latexmk termina e publica o PDF
        # dele, e a saída do script devolve o de antes.
        self.out.mkdir(parents=True)
        self.pdf.write_text("antes")
        processo = self.rodar(PARAR_NA="1", PAUSA="1")
        self.esperar((self.out / "parado").exists)
        processo.send_signal(signal.SIGTERM)
        processo.wait(timeout=10)
        self.esperar((self.out / "terminou-1").exists)
        self.assertEqual(self.pdf.read_text(), "antes")
        self.assertFalse((self.out / "bom-guardado").exists())

    def preparar_partida(self, pasta):
        # O que uma execução de antes deixou: o PDF no Evince e o de antes
        # em pasta/, sem build/ (o autor o apagou, ou ele nunca existiu).
        (self.out / pasta).mkdir(parents=True)
        self.pdf.write_text("passada")
        (self.out / pasta / "latexdiff-ao-vivo.pdf").write_text("antes")

    def test_partida_depois_do_kill_devolve_o_pdf_de_antes(self):
        self.preparar_partida("bom-guardado")
        self.rodar()
        self.esperar(self.vigiando)
        self.assertEqual((self.out / "viu-1").read_text(), "antes")

    def velha_com_a_volta(self, inicio=None):
        # Um processo vivo como dono da volta pendente, com o início dele
        # ou outro (o PID reaproveitado por outro processo, que pode ser
        # outro latexdiff ao vivo: o nome não basta).
        self.preparar_partida("bom-guardado")
        velha = subprocess.Popen(["bash", "-c", "sleep 30; :", "latexdiff-ao-vivo.sh"])
        self.addCleanup(self.matar_velha, velha)
        if inicio is None:
            stat = Path(f"/proc/{velha.pid}/stat").read_text()
            inicio = stat.rsplit(") ", 1)[1].split()[19]
        (self.out / "bom-guardado/dono").write_text(f"{velha.pid} {inicio}\n")
        return velha

    @staticmethod
    def matar_velha(processo):
        processo.kill()
        processo.wait()

    def test_partida_com_o_dono_vivo_nao_mexe_na_volta(self):
        # A instância velha ainda espera o latexmk, depois do pkill: a nova
        # sai com 1, sem mexer na volta pendente nem no que a velha usa.
        velha = self.velha_com_a_volta()
        (self.out / "novo").mkdir()
        (self.out / "latexdiff-ao-vivo.tex.anterior").write_text("da velha")
        self.assertEqual(self.rodar().wait(timeout=10), 1)
        self.assertIn(f"a instância {velha.pid} ainda vive", self.log.read_text())
        self.assertEqual(self.pdf.read_text(), "passada")
        self.assertTrue((self.out / "bom-guardado/latexdiff-ao-vivo.pdf").exists())
        self.assertTrue((self.out / "novo").exists())
        self.assertTrue((self.out / "latexdiff-ao-vivo.tex.anterior").exists())

    def test_partida_com_o_pid_do_dono_reaproveitado_devolve_o_pdf_de_antes(self):
        self.velha_com_a_volta(inicio="0")
        self.rodar()
        self.esperar(self.vigiando)
        self.assertEqual((self.out / "viu-1").read_text(), "antes")

    def test_partida_com_o_bom_das_versoes_de_antes_fica_com_o_pdf(self):
        # O bom/ que as versões de antes do script deixavam depois de toda
        # compilação não volta, e sai.
        self.preparar_partida("bom")
        self.rodar()
        self.esperar(self.vigiando)
        self.assertEqual((self.out / "viu-1").read_text(), "passada")
        self.assertFalse((self.out / "bom").exists())


class Pasta(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.raiz = Path(self.tmp.name)
        self.escrever("texto/modelos.org",
                      '#+INCLUDE: "codigo/modulo/carrinho.ts" src typescript\n'
                      '#+INCLUDE: "codigo/precos-for.ts" src typescript\n')
        self.escrever("texto/intro.org",
                      '#+INCLUDE: "codigo/carrinho.ts" src typescript\n')
        self.escrever("texto/codigo/precos-for.ts", "1\n")
        self.escrever("texto/codigo/carrinho.ts", "2\n")
        self.escrever("texto/codigo/modulo/carrinho.ts", "3\n")
        self.escrever("texto/latex/modelos.tex", "")
        self.escrever("texto/latex/intro.tex", "")
        self.escrever("texto/latex/tcc.tex", "")
        self.escrever("texto/refs.bib", "")
        # O .org e o código mais velhos que o .tex: nada se reexporta até
        # o teste mudar uma data.
        self.datar("texto/modelos.org", 1000)
        self.datar("texto/intro.org", 1000)
        self.datar("texto/latex/modelos.tex", 2000)
        self.datar("texto/latex/intro.tex", 2000)
        for f in ("precos-for.ts", "carrinho.ts", "modulo/carrinho.ts"):
            self.datar(f"texto/codigo/{f}", 1500)

    def tearDown(self):
        self.tmp.cleanup()

    def escrever(self, caminho, conteudo):
        p = self.raiz / caminho
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(conteudo)

    def datar(self, caminho, segundos):
        os.utime(self.raiz / caminho, (segundos, segundos))

    def rodar(self, comandos, **variaveis):
        r = subprocess.run(
            ["bash", "-c", "set -euo pipefail\n" + funcoes() + "\n" + comandos],
            cwd=self.raiz, capture_output=True, text=True,
            env={**os.environ, "REPO": str(self.raiz),
                 "OUT": str(self.raiz / "texto/pdf/ao-vivo"), **variaveis})
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.splitlines()


class Estado(Pasta):
    def nomes(self):
        return [linha.rsplit(" ", 1)[0] for linha in self.rodar("estado")]

    def do_link(self):
        return [linha for linha in self.rodar("estado")
                if linha.startswith("texto/codigo/link.ts ")]

    def test_ve_o_arquivo_da_subpasta(self):
        nomes = self.nomes()
        self.assertIn("texto/codigo/modulo/carrinho.ts", nomes)
        self.assertNotIn("texto/codigo/modulo", nomes)

    def test_deixa_de_fora_o_nome_com_ponto_e_ve_o_vendor(self):
        self.escrever("texto/codigo/.prettierrc.yaml", "overrides: []\n")
        self.escrever("texto/codigo/modulo/.carrinho.ts.swp", "")
        self.escrever("texto/codigo/vendor/flapjax.js", "")
        nomes = self.nomes()
        self.assertNotIn("texto/codigo/.prettierrc.yaml", nomes)
        self.assertNotIn("texto/codigo/modulo/.carrinho.ts.swp", nomes)
        self.assertIn("texto/codigo/vendor/flapjax.js", nomes)

    def test_ve_o_arquivo_da_subpasta_com_ponto(self):
        self.escrever("texto/codigo/.oculta/carrinho.ts", "")
        self.assertIn("texto/codigo/.oculta/carrinho.ts", self.nomes())

    def test_ve_os_arquivos_quando_a_pasta_e_um_link(self):
        # O glob texto/codigo/* atravessava a pasta que é um link para
        # outra; o find, sem o -H, não a percorre.
        (self.raiz / "texto/codigo").rename(self.raiz / "texto/listagens")
        (self.raiz / "texto/codigo").symlink_to("listagens")
        nomes = self.nomes()
        self.assertIn("texto/codigo/precos-for.ts", nomes)
        self.assertIn("texto/codigo/modulo/carrinho.ts", nomes)
        # Sem o -mindepth 1, o find dos links pendentes, com o -H, também
        # testava a própria pasta e a dava por pendente.
        self.assertNotIn("texto/codigo", nomes)

    def test_ve_o_link_pendente_da_subpasta(self):
        (self.raiz / "texto/codigo/modulo/pendente.ts").symlink_to("ausente.ts")
        self.assertIn("texto/codigo/modulo/pendente.ts", self.nomes())

    def test_ve_o_link_para_um_arquivo(self):
        (self.raiz / "texto/codigo/link.ts").symlink_to("precos-for.ts")
        self.assertIn("texto/codigo/link.ts", self.nomes())

    def test_o_link_muda_com_o_alvo(self):
        (self.raiz / "texto/codigo/link.ts").symlink_to("precos-for.ts")
        antes = self.do_link()
        self.datar("texto/codigo/precos-for.ts", 3000)  # o alvo, e não o link
        self.assertNotEqual(antes, self.do_link())

    def test_o_link_muda_quando_passa_a_outro_alvo_com_a_mesma_data(self):
        link = self.raiz / "texto/codigo/link.ts"
        link.symlink_to("precos-for.ts")
        antes = self.do_link()
        link.unlink()
        link.symlink_to("carrinho.ts")  # também datado de 1500
        self.assertNotEqual(antes, self.do_link())

    def test_guarda_o_nome_com_espaco_e_apostrofo(self):
        # Sem o -d do xargs, o espaço parte o nome, e o apóstrofo para o
        # xargs, que deixa de fora tudo o que vem depois dele.
        self.escrever("texto/codigo/modulo/com espaco.ts", "")
        self.escrever("texto/codigo/modulo/d'aspas.ts", "")
        nomes = self.nomes()
        self.assertIn("texto/codigo/modulo/com espaco.ts", nomes)
        self.assertIn("texto/codigo/modulo/d'aspas.ts", nomes)
        self.assertIn("texto/codigo/precos-for.ts", nomes)

    def test_muda_quando_muda_o_arquivo_da_subpasta(self):
        antes = self.rodar("estado")
        self.datar("texto/codigo/modulo/carrinho.ts", 3000)
        self.assertNotEqual(antes, self.rodar("estado"))


class CapitulosDe(Pasta):
    def test_acha_o_capitulo_pelo_caminho_com_a_subpasta(self):
        self.assertEqual(
            self.rodar("capitulos_de texto/codigo/modulo/carrinho.ts"),
            ["texto/modelos.org"])

    def test_o_mesmo_nome_no_primeiro_nivel_e_outro_arquivo(self):
        self.assertEqual(self.rodar("capitulos_de texto/codigo/carrinho.ts"),
                         ["texto/intro.org"])

    def test_acha_o_capitulo_pelo_caminho_normalizado(self):
        # O Org resolve como o "codigo/modulo/carrinho.ts" o caminho de a,
        # b, c, d, g e h, e também o que sai da raiz e volta a ela (l), o
        # absoluto (k), o do HOME (m) e o da primeira linha depois do BOM
        # (j); a menção na prosa pela grafia exata entre aspas (e)
        # conta, como no grep, o nome vizinho e o caminho absoluto de outra
        # pasta não puxam o arquivo, e o .org que não abre (0.org, um link
        # quebrado) não tira da busca os que vêm depois.
        (self.raiz / "texto/0.org").symlink_to("nao-existe.org")
        modulo = self.raiz / "texto/codigo/modulo/carrinho.ts"
        for org, linha in [
                ("a", '#+INCLUDE: "./codigo/modulo/carrinho.ts" src ts'),
                ("b", '#+include: "codigo/./modulo/carrinho.ts" src ts'),
                ("c", '#+INCLUDE: codigo//modulo/carrinho.ts src ts'),
                ("d", '#+INCLUDE: "codigo/outra/../modulo/carrinho.ts"'),
                ("e", 'Ver "codigo/modulo/carrinho.ts".'),
                ("f", '#+INCLUDE: "codigo/modulo/carrinho.tsx" src tsx'),
                ("g", '#+INCLUDE:"codigo/modulo/carrinho.ts" src ts'),
                ("h", '#+INCLUDE: "codigo/modulo/carrinho.ts::#id" src ts'),
                ("i", '#+INCLUDE: "/codigo/modulo/carrinho.ts" src ts'),
                ("j", chr(0xFEFF) + '#+INCLUDE: "./codigo/modulo/carrinho.ts"'),
                ("k", f'#+INCLUDE: "{modulo}" src ts'),
                ("l", f'#+INCLUDE: "../../{self.raiz.name}/texto/codigo/'
                      'modulo/carrinho.ts" src ts'),
                ("m", '#+INCLUDE: "~/codigo/modulo/carrinho.ts" src ts')]:
            (self.raiz / f"texto/{org}.org").write_bytes(
                (linha + "\n").encode("utf-8"))
        # sorted(): o glob texto/*.org segue a colação do locale, que pode
        # pôr o modelos.org antes do m.org.
        self.assertEqual(
            sorted(self.rodar("capitulos_de texto/codigo/modulo/carrinho.ts",
                              HOME=str(self.raiz / "texto"))),
            ["texto/a.org", "texto/b.org", "texto/c.org", "texto/d.org",
             "texto/e.org", "texto/g.org", "texto/h.org", "texto/j.org",
             "texto/k.org", "texto/l.org", "texto/m.org", "texto/modelos.org"])

    def test_le_o_seletor_e_o_espaco_inseparavel_como_o_org(self):
        # O Org lê o espaço inseparável como espaço, tira o seletor que vem
        # depois da aspa final e as aspas em volta do que sobra, e lê a aspa
        # colada ao "src" como parte do caminho (y), que não é o arquivo. Uma
        # amostra dos outros espaços em que o Org 9.8.7 separa o caminho
        # também o separa, entre aspas e sem elas (z), e o U+1680 e o
        # U+200C, em que ele não separa, ficam no caminho (n).
        nbsp = chr(0xA0)
        linhas = [
            ("v", '#+INCLUDE: "./codigo/modulo/carrinho.ts"::#id src ts'),
            ("w", f'#+INCLUDE: "./codigo/modulo/carrinho.ts"{nbsp}src ts'),
            ("x", f"#+INCLUDE: ./codigo/modulo/carrinho.ts{nbsp}src ts"),
            ("y", '#+INCLUDE: "./codigo/modulo/carrinho.ts"src ts')]
        for c in (0x0C, 0x2000, 0x2003, 0x200B, 0x202F, 0x205F, 0x3000):
            linhas += [(f"z{c:04x}a", f'#+INCLUDE: "./codigo/modulo/'
                                      f'carrinho.ts"{chr(c)}src ts'),
                       (f"z{c:04x}b", f"#+INCLUDE: ./codigo/modulo/"
                                      f"carrinho.ts{chr(c)}src ts")]
        for c in (0x1680, 0x200C):
            linhas += [(f"n{c:04x}a", f'#+INCLUDE: "./codigo/modulo/'
                                      f'carrinho.ts"{chr(c)}src ts'),
                       (f"n{c:04x}b", f"#+INCLUDE: ./codigo/modulo/"
                                      f"carrinho.ts{chr(c)}src ts")]
        for org, linha in linhas:
            (self.raiz / f"texto/{org}.org").write_bytes(
                (linha + "\n").encode("utf-8"))
        self.assertEqual(
            sorted(self.rodar("capitulos_de texto/codigo/modulo/carrinho.ts")),
            sorted(["texto/modelos.org"] +
                   [f"texto/{org}.org" for org, _ in linhas
                    if org in "vwx" or org.startswith("z")]))

    def test_le_o_caminho_entre_aspas_como_o_org(self):
        # O Org fecha o caminho na aspa que vem antes de um espaço ou do fim
        # da linha, e não na primeira aspa.
        self.escrever('texto/codigo/a"b.ts', "")
        self.escrever("texto/o.org", '#+INCLUDE: "./codigo/a"b.ts" src ts\n')
        self.escrever("texto/p.org", '#+INCLUDE: "./codigo/a"b.ts"\n')
        self.assertEqual(self.rodar("capitulos_de 'texto/codigo/a\"b.ts'"),
                         ["texto/o.org", "texto/p.org"])

    def test_le_o_org_com_fim_de_linha_crlf_ou_cr(self):
        # O Emacs 31.1 lê com LF ou com CRLF o .org que tem um LF, e com
        # CR o que tem CR e nenhum LF, e o CR que fica na linha o Org 9.8.7
        # lê como espaço. O caminho se acha com o CRLF (r, s), com o CR só,
        # depois de um título (u), e com o CR solto depois dos dois pontos
        # (c1, c2 e o .org de uma linha c5), antes do "src" (c3), no fim
        # (c4) e numa linha anterior à do #+INCLUDE (c6); antes da
        # palavra-chave (n1, n2), a linha não é #+INCLUDE.
        caminho = '"./codigo/modulo/carrinho.ts"'
        for org, texto in [("r", f"#+INCLUDE: {caminho}\r\n"),
                           ("s", "#+INCLUDE: codigo/modulo/carrinho.ts\r\n"),
                           ("u", f"* Título\r#+INCLUDE: {caminho}\r"),
                           ("c1", f"* T\n#+INCLUDE:\r{caminho}\n"),
                           ("c2", f"#+INCLUDE: \r{caminho} src ts\n"),
                           ("c3", "#+INCLUDE: ./codigo/modulo/carrinho.ts\rsrc ts\n"),
                           ("c4", f"#+INCLUDE: {caminho}\r\n\n"),
                           ("c5", f"#+INCLUDE:\r{caminho}\n"),
                           ("c6", f"x\ry\n#+INCLUDE: {caminho}\r\n"),
                           ("n1", f"prosa\r#+INCLUDE: {caminho}\n"),
                           ("n2", f"a\r\nprosa\r#+INCLUDE: {caminho}\r\n")]:
            (self.raiz / f"texto/{org}.org").write_bytes(texto.encode("utf-8"))
        self.assertEqual(
            sorted(self.rodar("capitulos_de texto/codigo/modulo/carrinho.ts")),
            ["texto/c1.org", "texto/c2.org", "texto/c3.org", "texto/c4.org",
             "texto/c5.org", "texto/c6.org", "texto/modelos.org",
             "texto/r.org", "texto/s.org", "texto/u.org"])

    def test_resolve_o_relativo_desde_a_pasta_real_do_capitulo(self):
        # O bin/exportar-org.sh abre o realpath do capítulo, e o Org resolve
        # o caminho relativo desde a pasta dele.
        self.escrever("texto/rascunhos/t.org",
                      '#+INCLUDE: "../codigo/modulo/carrinho.ts" src ts\n')
        (self.raiz / "texto/t.org").symlink_to("rascunhos/t.org")
        self.assertEqual(
            sorted(self.rodar("capitulos_de texto/codigo/modulo/carrinho.ts")),
            ["texto/modelos.org", "texto/t.org"])

    def test_acha_o_capitulo_pelo_caminho_do_alvo_do_link(self):
        # Com o texto/codigo apontando para texto/listagens, o caminho
        # absoluto pelo alvo é o mesmo arquivo no disco, mas não a mesma
        # grafia.
        (self.raiz / "texto/codigo").rename(self.raiz / "texto/listagens")
        (self.raiz / "texto/codigo").symlink_to("listagens")
        alvo = self.raiz / "texto/listagens/modulo/carrinho.ts"
        self.escrever("texto/q.org", f'#+INCLUDE: "{alvo}" src ts\n')
        self.assertEqual(
            sorted(self.rodar("capitulos_de texto/codigo/modulo/carrinho.ts")),
            ["texto/modelos.org", "texto/q.org"])


class Laco(Pasta):
    """O que o laço principal reexporta entre dois estados: o
    mudados_entre() e o capitulos_dos_mudados()."""

    def reexportados(self, mudar):
        # O código que muda sai nos dois sentidos, na linha nova e na velha,
        # e o sort -u faz aqui o que o sem_repetir() faz no laço.
        antes = "\n".join(self.rodar("estado"))
        mudar()
        depois = "\n".join(self.rodar("estado"))
        return self.rodar(
            'mudados_entre "$ANTES" "$DEPOIS" | capitulos_dos_mudados | sort -u',
            ANTES=antes, DEPOIS=depois)

    def test_o_codigo_que_muda(self):
        self.assertEqual(
            self.reexportados(lambda: self.datar("texto/codigo/precos-for.ts", 3000)),
            ["texto/modelos.org"])

    def test_o_codigo_apagado(self):
        self.assertEqual(
            self.reexportados((self.raiz / "texto/codigo/carrinho.ts").unlink),
            ["texto/intro.org"])

    def test_o_arquivo_da_subpasta_que_muda(self):
        self.assertEqual(
            self.reexportados(lambda: self.datar("texto/codigo/modulo/carrinho.ts", 3000)),
            ["texto/modelos.org"])

    def test_o_arquivo_da_subpasta_apagado(self):
        self.assertEqual(
            self.reexportados((self.raiz / "texto/codigo/modulo/carrinho.ts").unlink),
            ["texto/modelos.org"])

    def test_o_arquivo_apagado_puxado_por_outra_grafia(self):
        # O arquivo apagado não tem com quem o -ef o compare; o capítulo
        # que o puxa por "./codigo/..." sai pelo caminho desde a raiz.
        self.escrever("texto/intro.org",
                      '#+INCLUDE: "./codigo/modulo/carrinho.ts" src ts\n')
        self.assertEqual(
            self.reexportados((self.raiz / "texto/codigo/modulo/carrinho.ts").unlink),
            ["texto/intro.org", "texto/modelos.org"])

    def test_o_nome_com_espaco(self):
        # O cut -d' ' de antes tirava da linha do estado só "texto/codigo/com",
        # e o capitulos_de() não achava quem puxa o arquivo.
        self.escrever("texto/intro.org",
                      '#+INCLUDE: "codigo/com espaco.ts" src typescript\n')
        self.escrever("texto/codigo/com espaco.ts", "")
        self.assertEqual(
            self.reexportados(lambda: self.datar("texto/codigo/com espaco.ts", 3000)),
            ["texto/intro.org"])

    def test_o_nome_fora_do_utf8(self):
        # Num locale UTF-8, o GNU grep lê como binária a linha com o byte
        # 0xFF, tira-a da saída e só avisa no stderr, e o caminho do código
        # mudado ou apagado se perdia. Sem o C.UTF-8, o bash cairia no
        # locale C, e o teste passaria também sem o conserto.
        nome = b"texto/codigo/\xff.ts"
        ambiente = {**os.environ, "LC_ALL": "C.UTF-8",
                    "ANTES": os.fsdecode(nome + b" 1500:1:2\n"
                                         b"texto/codigo/apagado\xff.ts 1500:1:3"),
                    "DEPOIS": os.fsdecode(nome + b" 3000:1:2")}
        charmap = subprocess.run(["locale", "charmap"], env=ambiente,
                                 capture_output=True, text=True).stdout.strip()
        if charmap != "UTF-8":
            self.skipTest("sem o locale C.UTF-8")
        r = subprocess.run(
            ["bash", "-c", "set -euo pipefail\n" + funcoes("mudados_entre") +
             '\nmudados_entre "$ANTES" "$DEPOIS"'],
            cwd=self.raiz, capture_output=True, env=ambiente)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.splitlines(),
                         [nome, nome, b"texto/codigo/apagado\xff.ts"])

    def test_o_org_que_muda(self):
        self.assertEqual(
            self.reexportados(lambda: self.datar("texto/intro.org", 3000)),
            ["texto/intro.org"])

    def test_a_falha_num_caminho_nao_tira_os_outros(self):
        # O .org que não abre (um link quebrado) faz o awk do .setup sair
        # com erro; sem o || true, o set -e parava ali o
        # capitulos_dos_mudados(), sem o capítulo do código que vem depois.
        self.escrever("texto/x.setup", "")
        (self.raiz / "texto/zz.org").symlink_to("nao-existe.org")
        self.assertEqual(
            self.rodar('printf "%s\\n" texto/x.setup texto/codigo/precos-for.ts'
                       ' | capitulos_dos_mudados'),
            ["texto/modelos.org"])

    def test_o_link_pendente_que_passa_a_outro_alvo_ausente(self):
        # O stat -L não lê o link cujo alvo não existe; sem a data do
        # próprio link, a troca entre dois alvos ausentes não reexportava
        # o capítulo, e o erro da exportação ficava com o alvo de antes.
        self.escrever("texto/intro.org", '#+INCLUDE: "codigo/link.ts" src ts\n')
        link = self.raiz / "texto/codigo/link.ts"
        link.symlink_to("ausente.ts")
        os.utime(link, (1000, 1000), follow_symlinks=False)

        def trocar():
            link.unlink()
            link.symlink_to("outro-ausente.ts")
            os.utime(link, (2000, 2000), follow_symlinks=False)
        self.assertEqual(self.reexportados(trocar), ["texto/intro.org"])


class NovoDaArvore(Pasta):
    def test_reexporta_o_capitulo_com_espaco_no_nome(self):
        # O for f in $(capitulos_de "$c") de antes partia "texto/dois
        # nomes.org" em "texto/dois" e "nomes.org", que não existem.
        (self.raiz / "texto/pdf/ao-vivo/novo").mkdir(parents=True)
        self.escrever("texto/dois nomes.org",
                      '#+INCLUDE: "codigo/carrinho.ts" src typescript\n')
        self.escrever("texto/latex/dois nomes.tex", "")
        self.datar("texto/dois nomes.org", 1000)
        self.datar("texto/latex/dois nomes.tex", 1200)
        self.assertEqual(
            self.rodar('novo_da_arvore; printf "%s\\n" "${orgs[@]}"'),
            ["texto/dois nomes.org"])

    def test_reexporta_quem_puxa_o_link_que_passou_a_outro_alvo(self):
        # O laço já reexportou o capítulo pela linha nova do link no
        # estado(); na troca da BASE, a cópia do texto/latex/ traz de volta
        # o .tex de antes, e o -nt, que olha só a data do alvo, mais velho
        # que o .tex, não reexportava o capítulo de novo.
        (self.raiz / "texto/pdf/ao-vivo/novo").mkdir(parents=True)
        self.escrever("texto/l.org", '#+INCLUDE: "codigo/link.ts" src ts\n')
        self.escrever("texto/latex/l.tex", "")
        self.datar("texto/l.org", 1000)
        self.datar("texto/latex/l.tex", 2000)
        self.escrever("texto/codigo/outro.ts", "")
        self.datar("texto/codigo/outro.ts", 1500)
        link = self.raiz / "texto/codigo/link.ts"
        link.symlink_to("outro.ts")  # mais velho que o .tex
        os.utime(link, (3000, 3000), follow_symlinks=False)
        self.assertEqual(
            self.rodar('novo_da_arvore; printf "%s\\n" "${orgs[@]}"'),
            ["texto/l.org"])

    def test_compara_o_link_com_a_data_do_alvo_do_tex_que_e_link(self):
        # O link do código passou a outro alvo depois de o .tex ser gravado,
        # e o link para o .tex veio depois; o -newer, sem o -H, comparava
        # com a data do link do .tex, mais nova que a do link do código.
        (self.raiz / "texto/pdf/ao-vivo/novo").mkdir(parents=True)
        self.escrever("texto/l.org", '#+INCLUDE: "codigo/link.ts" src ts\n')
        self.datar("texto/l.org", 1000)
        self.escrever("texto/latex/exportado/l.tex", "")
        self.datar("texto/latex/exportado/l.tex", 2000)
        tex = self.raiz / "texto/latex/l.tex"
        tex.symlink_to("exportado/l.tex")
        os.utime(tex, (4000, 4000), follow_symlinks=False)
        self.escrever("texto/codigo/outro.ts", "")
        self.datar("texto/codigo/outro.ts", 1500)
        link = self.raiz / "texto/codigo/link.ts"
        link.symlink_to("outro.ts")
        os.utime(link, (3000, 3000), follow_symlinks=False)
        self.assertEqual(
            self.rodar('novo_da_arvore; printf "%s\\n" "${orgs[@]}"'),
            ["texto/l.org"])

    def test_reexporta_quem_puxa_o_codigo_da_pasta_link_que_passou_a_outra(self):
        # O texto/codigo que passa a apontar para outra pasta, com o código
        # mais velho que o .tex: o -nt do arquivo não basta, e a data que
        # muda é a do link texto/codigo, uma pasta acima.
        (self.raiz / "texto/pdf/ao-vivo/novo").mkdir(parents=True)
        (self.raiz / "texto/codigo").rename(self.raiz / "texto/listagens")
        (self.raiz / "texto/codigo").symlink_to("listagens")
        os.utime(self.raiz / "texto/codigo", (3000, 3000), follow_symlinks=False)
        self.assertEqual(
            self.rodar('novo_da_arvore; printf "%s\\n" "${orgs[@]}"'),
            ["texto/intro.org", "texto/modelos.org"])

    def test_reexporta_quem_puxa_o_codigo_da_subpasta(self):
        (self.raiz / "texto/pdf/ao-vivo/novo").mkdir(parents=True)
        self.datar("texto/codigo/modulo/carrinho.ts", 3000)
        self.assertEqual(
            self.rodar('novo_da_arvore; printf "%s\\n" "${orgs[@]}"'),
            ["texto/modelos.org"])

    def test_reexporta_quem_puxa_o_nome_com_espaco(self):
        (self.raiz / "texto/pdf/ao-vivo/novo").mkdir(parents=True)
        self.escrever("texto/intro.org",
                      '#+INCLUDE: "codigo/modulo/com espaco.ts" src typescript\n')
        self.datar("texto/intro.org", 1000)
        self.escrever("texto/codigo/modulo/com espaco.ts", "")
        self.datar("texto/codigo/modulo/com espaco.ts", 3000)
        self.assertEqual(
            self.rodar('novo_da_arvore; printf "%s\\n" "${orgs[@]}"'),
            ["texto/intro.org"])


if __name__ == "__main__":
    unittest.main()
