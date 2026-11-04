#!/usr/bin/env python3
"""Testes do formatador dos capítulos (bin/preencher-org.el, bin/preencher-org.sh
e bin/preencher-apos-edicao.py), com o Emacs de verdade; sem Emacs, saem pulados.
Cada um trabalha num repositório próprio, num diretório temporário.

    python3 -m unittest discover -s bin -p 'test_preencher_org.py'
"""
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

BIN = Path(__file__).resolve().parent
SH = BIN / "preencher-org.sh"
EL = BIN / "preencher-org.el"
LISTA = BIN / "preencher-org-capitulos.txt"
HOOK = BIN / "preencher-apos-edicao.py"

if shutil.which("emacs"):
    EMACS = ["emacs"]
elif shutil.which("distrobox-host-exec") and subprocess.run(
        ["distrobox-host-exec", "bash", "-lc", "command -v emacs"],
        capture_output=True).returncode == 0:
    EMACS = ["distrobox-host-exec", "emacs"]
else:
    EMACS = None

CURTO = ("* Título\n\n"
         "  Uma frase quebrada\n  cedo demais. Outra frase na mesma linha.\n")
PRONTO = ("* Título\n\n"
          "  Uma frase quebrada cedo demais.\n  Outra frase na mesma linha.\n")
# O fim de frase depois de "3." deixaria "2. Outro" como item de lista.
RECUSADO = "  Veja o item 3. 2. Outro caso.\n"


def elisp(*args):
    return subprocess.run([*EMACS, "-Q", "--batch", "-l", str(EL), *args],
                          capture_output=True, text=True)


@unittest.skipUnless(EMACS, "sem Emacs")
class Base(unittest.TestCase):
    def setUp(self):
        # Na pasta de usuário, que o host e o container enxergam igual.
        cache = Path.home() / ".cache"
        cache.mkdir(exist_ok=True)
        tmp = tempfile.TemporaryDirectory(dir=cache, prefix="preencher-")
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.env = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull,
                    "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
                    "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}
        self.git("init", "-q")

    def git(self, *args, **kw):
        return subprocess.run(["git", *args], cwd=self.tmp, env=kw.pop("env", self.env),
                              check=True, capture_output=True, text=True, **kw)

    def arquivo(self, texto, nome="texto/intro.org"):
        f = self.tmp / nome
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(texto)
        return f

    def sh(self, *args, **kw):
        return subprocess.run([SH, *map(str, args)], capture_output=True,
                              text=True, **kw)


class Preenchimento(Base):
    def test_escreve_e_fica_estavel(self):
        f = self.arquivo(CURTO)
        self.assertEqual(self.sh("--check", f).returncode, 1)
        self.assertEqual(f.read_text(), CURTO, "--check não escreve")
        self.assertEqual(self.sh(f).returncode, 0)
        self.assertEqual(f.read_text(), PRONTO)
        self.assertEqual(self.sh("--check", f).returncode, 0)

    def test_espaco_repetido_na_prosa_sai(self):
        f = self.arquivo("Uma  frase com =a b= aqui.\n")
        self.assertEqual(self.sh(f).returncode, 0)
        self.assertEqual(f.read_text(), "Uma frase com =a b= aqui.\n")

    def test_so_os_capitulos(self):
        for nome in ("texto/fontes/x.org", "tmp/copias/texto/intro.org"):
            f = self.arquivo(CURTO, nome)
            for args in ((f,), ("--check", f)):
                self.assertEqual(self.sh(*args).returncode, 64, args)
            self.assertEqual(f.read_text(), CURTO, nome)

    def test_uso_errado(self):
        f = self.arquivo(CURTO)
        self.assertEqual(self.sh("--check").returncode, 64)
        self.assertEqual(self.sh(f, "--check").returncode, 64)
        self.assertEqual(f.read_text(), CURTO)

    def test_nao_parte_abreviatura_link_nem_snippet(self):
        texto = ("  Como diz a fonte, p. 8, isto se mantém.\n"
                 "  Palavras [[cite:a][p. 8 e 15]] seguem.\n"
                 "  Antes @@latex:\\nota{Uma frase. Outra frase.}@@\n"
                 "  O snippet também fecha a frase.\n")
        f = self.arquivo(texto)
        self.assertEqual(self.sh(f).returncode, 0)
        self.assertEqual(f.read_text(), texto)

    def test_tabela_bloco_e_diretiva_ficam(self):
        longa = "palavra " * 15
        texto = (f"#+CAPTION: {longa}\n| {longa} |\n\n"
                 f"#+begin_export latex\n{longa}\n#+end_export\n")
        f = self.arquivo(texto)
        self.assertEqual(self.sh(f).returncode, 0)
        self.assertEqual(f.read_text(), texto)

    def test_item_de_lista_conta_o_marcador(self):
        f = self.arquivo("  - Termo: :: " + "palavra " * 15 + "fim.\n")
        self.assertEqual(self.sh(f).returncode, 0)
        linhas = f.read_text().splitlines()
        self.assertGreater(len(linhas), 1)
        self.assertLessEqual(max(map(len, linhas)), 80)
        self.assertTrue(linhas[1].startswith("    palavra"), linhas[1])

    def test_gravacao_nao_deixa_temporario_e_mantem_o_modo(self):
        f = self.arquivo(CURTO)
        f.chmod(0o640)
        self.assertEqual(self.sh(f).returncode, 0)
        self.assertEqual(f.stat().st_mode & 0o777, 0o640)
        self.assertEqual([p.name for p in f.parent.iterdir()], ["intro.org"])


class Travas(Base):
    def conferir(self, antes, depois):
        return elisp("--eval",
                     f"(preencher-org--conferir {json.dumps(antes)} "
                     f"{json.dumps(depois)})")

    def test_palavra_mudada(self):
        r = self.conferir("Uma frase.\n", "Outra frase.\n")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("as palavras mudaram", r.stderr)

    def test_quebra_que_faz_item_de_lista(self):
        r = self.conferir("Antes - depois.\n", "Antes\n- depois.\n")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("a estrutura do Org mudou em plain-list", r.stderr)

    def test_espaco_dentro_de_verbatim(self):
        r = self.conferir("Veja =a  b= aqui.\n", "Veja =a b= aqui.\n")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("a estrutura do Org mudou", r.stderr)

    def test_espaco_dentro_de_snippet(self):
        r = self.conferir("Veja @@latex:\\verb|a  b|@@ aqui.\n",
                          "Veja @@latex:\\verb|a b|@@ aqui.\n")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("a estrutura do Org mudou", r.stderr)

    def test_espaco_no_destino_do_link(self):
        r = self.conferir("Veja [[file:meu  arquivo.pdf]] aqui.\n",
                          "Veja [[file:meu arquivo.pdf]] aqui.\n")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("a estrutura do Org mudou", r.stderr)

    def test_linhas_do_snippet_unidas(self):
        r = self.conferir("Veja @@latex:% nota\n\\cmd{x}@@ aqui.\n",
                          "Veja @@latex:% nota \\cmd{x}@@ aqui.\n")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("a estrutura do Org mudou", r.stderr)

    def test_recusa_diz_o_trecho(self):
        r = self.conferir("Veja =a  b= aqui.\n", "Veja =a b= aqui.\n")
        self.assertIn("a  b", r.stderr)

    def test_espaco_repetido_em_negrito_sai(self):
        f = self.arquivo("Veja *a  b* aqui.\n")
        self.assertEqual(self.sh(f).returncode, 0, "o valor do negrito é prosa")
        self.assertEqual(f.read_text(), "Veja *a b* aqui.\n")

    def test_verbatim_em_duas_linhas_passa_da_estrutura(self):
        r = self.conferir("Veja =a b= aqui.\n", "Veja =a\nb= aqui.\n")
        self.assertNotIn("a estrutura do Org mudou", r.stderr)

    def test_resultado_instavel(self):
        r = self.conferir("Uma frase. Outra frase.\n", "Uma frase. Outra frase.\n")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("segunda passada", r.stderr)

    def test_trava_que_recusa_deixa_o_arquivo(self):
        f = self.arquivo(RECUSADO)
        r = self.sh(f)
        self.assertEqual(r.returncode, 2)
        self.assertIn("recusado", r.stderr)
        self.assertEqual(f.read_text(), RECUSADO)

    def test_preenchimento_sabotado(self):
        f = self.arquivo(CURTO)
        r = elisp("--eval",
                  '(defun preencher-org--preencher (x) (concat x " palavra"))',
                  "-f", "preencher-org-lote", str(f))
        self.assertEqual(r.returncode, 2)
        self.assertIn("as palavras mudaram", r.stderr)
        self.assertEqual(f.read_text(), CURTO)

    def test_arquivo_que_muda_durante_o_preenchimento(self):
        f = self.arquivo(CURTO)
        r = elisp("--eval", f"""(progn
          (advice-add 'preencher-org-formatar :filter-return
            (lambda (novo)
              (write-region "mudou\\n" nil {json.dumps(str(f))} nil 'silent)
              novo)))""", "-f", "preencher-org-lote", str(f))
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertEqual(f.read_text(), "mudou\n")
        self.assertEqual([p.name for p in f.parent.iterdir()], ["intro.org"])


class AposEdicao(Base):
    def hook(self, caminho):
        return subprocess.run([HOOK], input=json.dumps(
            {"tool_input": {"file_path": str(caminho)}}),
            capture_output=True, text=True)

    def test_capitulo(self):
        f = self.arquivo(CURTO, "texto/modelos.org")
        r = self.hook(f)
        self.assertEqual(r.returncode, 0)
        self.assertEqual(r.stdout, "", "sem aviso, nada vai ao agente")
        self.assertEqual(f.read_text(), PRONTO)

    def test_outro_arquivo(self):
        for nome in ("texto/fontes/x.org", "tmp/copias/texto/intro.org"):
            f = self.arquivo(CURTO, nome)
            self.assertEqual(self.hook(f).returncode, 0)
            self.assertEqual(f.read_text(), CURTO)

    @unittest.skipIf(shutil.which("emacs"), "o Emacs está neste PATH")
    def test_host_sem_emacs_avisa_e_deixa_passar(self):
        falso = self.tmp / "falso"
        falso.mkdir()
        exe = falso / "distrobox-host-exec"
        exe.write_text("#!/bin/sh\nexit 127\n")
        exe.chmod(0o755)
        f = self.arquivo(CURTO)
        r = subprocess.run([HOOK], input=json.dumps(
            {"tool_input": {"file_path": str(f)}}),
            capture_output=True, text=True,
            env={**os.environ, "PATH": f"{falso}:{os.environ['PATH']}"})
        self.assertEqual(r.returncode, 0, r.stderr)
        aviso = json.loads(r.stdout)["hookSpecificOutput"]
        self.assertEqual(aviso["hookEventName"], "PostToolUse")
        self.assertIn("sem Emacs", aviso["additionalContext"])
        self.assertEqual(f.read_text(), CURTO)

    def test_recusa_leva_o_motivo_ao_agente(self):
        f = self.arquivo(RECUSADO)
        r = self.hook(f)
        self.assertEqual(r.returncode, 2)
        self.assertIn("recusado", r.stderr)
        self.assertEqual(f.read_text(), RECUSADO)


class Staged(Base):
    def setUp(self):
        super().setUp()
        self.cap = self.arquivo(PRONTO)
        self.git("add", ".")
        self.git("commit", "-qm", "base")

    def staged(self, env=None):
        return self.sh("--staged", cwd=self.tmp, env=env or self.env)

    def test_recusa_o_indice_e_da_o_comando(self):
        self.cap.write_text(CURTO)
        self.git("add", ".")
        self.cap.write_text(PRONTO)
        r = self.staged()
        self.assertEqual(r.returncode, 1)
        self.assertIn("por preencher: texto/intro.org", r.stderr)
        self.assertIn("bin/preencher-org.sh texto/intro.org", r.stderr)
        self.assertIn("bin/exportar-org.sh texto/intro.org", r.stderr)
        self.assertIn("ponha nele o .org e o .tex", r.stderr)
        self.assertEqual(self.cap.read_text(), PRONTO, "não escreve na árvore")

    def test_trava_que_recusa_diz_o_que_fazer(self):
        self.cap.write_text(RECUSADO)
        self.git("add", ".")
        r = self.staged()
        self.assertEqual(r.returncode, 2)
        self.assertIn("recusado: texto/intro.org", r.stderr)
        self.assertIn("reescreva a frase", r.stderr)

    def test_de_uma_subpasta(self):
        self.cap.write_text(CURTO)
        self.git("add", ".")
        r = self.sh("--staged", cwd=self.tmp / "texto", env=self.env)
        self.assertEqual(r.returncode, 1, r.stderr)

    def test_arvore_por_preencher_nao_importa(self):
        self.cap.write_text(PRONTO + "\n  Mais uma.\n")
        self.git("add", ".")
        self.cap.write_text(CURTO)
        self.assertEqual(self.staged().returncode, 0)

    def test_outro_arquivo_passa(self):
        self.arquivo(CURTO, "texto/fontes/x.org")
        self.git("add", ".")
        self.assertEqual(self.staged().returncode, 0)

    def test_indice_temporario_como_o_do_commit_por_caminho(self):
        indice = self.tmp / ".git" / "outro-indice"
        env = {**self.env, "GIT_INDEX_FILE": str(indice)}
        self.git("read-tree", "HEAD", env=env)
        blob = self.git("hash-object", "-w", "--stdin", input=CURTO).stdout.strip()
        self.git("update-index", "--cacheinfo", f"100644,{blob},texto/intro.org", env=env)
        self.assertEqual(self.staged(env=env).returncode, 1)
        self.assertEqual(self.staged().returncode, 0)

    def test_merge_passa(self):
        self.cap.write_text(CURTO)
        self.git("add", ".")
        cabeca = self.git("rev-parse", "HEAD").stdout.strip()
        (self.tmp / ".git" / "MERGE_HEAD").write_text(cabeca + "\n")
        self.assertEqual(self.staged().returncode, 0)

    @unittest.skipIf(shutil.which("emacs"), "o Emacs está neste PATH")
    def test_host_sem_emacs_avisa_e_deixa_passar(self):
        falso = self.tmp / "falso"
        falso.mkdir()
        exe = falso / "distrobox-host-exec"
        exe.write_text("#!/bin/sh\nexit 127\n")
        exe.chmod(0o755)
        self.cap.write_text(CURTO)
        self.git("add", ".")
        env = {**self.env, "PATH": f"{falso}:{os.environ['PATH']}"}
        r = self.staged(env=env)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("sem Emacs", r.stderr)

    def test_no_commit_de_verdade(self):
        self.git("config", "hook.preencher.event", "pre-commit")
        self.git("config", "hook.preencher.command", f"{SH} --staged")
        self.cap.write_text(CURTO)
        with self.assertRaises(subprocess.CalledProcessError) as caso:
            self.git("commit", "-m", "por caminho", "--", "texto/intro.org")
        self.assertIn("por preencher", caso.exception.stderr)
        self.cap.write_text(PRONTO + "\n  Mais uma.\n")
        self.git("commit", "-m", "por caminho", "--", "texto/intro.org")


def lista_do_el(el=EL):
    r = subprocess.run([*EMACS, "-Q", "--batch", "-l", str(el), "--eval",
                        '(princ (string-join preencher-org-capitulos "\\n"))'],
                       capture_output=True, text=True)
    return r.stdout.splitlines()


def lista_do_sh(sh=SH):
    # O --editado de outro arquivo sai sem fazer nada, e o trap lê a lista do script.
    r = subprocess.run(["bash", "-c", 'trap \'printf "%s\\n" "${CAPITULOS[@]}"\' EXIT; '
                        '. "$0" --editado /dev/null', str(sh)],
                       capture_output=True, text=True)
    return r.stdout.splitlines()


class Capitulos(Base):
    def test_o_sh_e_o_el_dao_a_mesma_lista(self):
        self.assertTrue(lista_do_sh())
        self.assertEqual(lista_do_sh(), lista_do_el())

    def test_os_dois_leem_o_arquivo(self):
        pasta = self.tmp / "bin"
        pasta.mkdir()
        for origem in (SH, EL):
            shutil.copy2(origem, pasta)
        (pasta / LISTA.name).write_text("texto/novo.org\n")
        self.assertEqual(lista_do_sh(pasta / SH.name), ["texto/novo.org"])
        self.assertEqual(lista_do_el(pasta / EL.name), ["texto/novo.org"])

    def test_o_el_se_avalia_aberto(self):
        r = subprocess.run([*EMACS, "-Q", "--batch", "--eval", f"""(progn
          (with-current-buffer (find-file-noselect {json.dumps(str(EL))})
            (eval-buffer))
          (princ (car preencher-org-capitulos)))"""],
                           capture_output=True, text=True)
        self.assertEqual(r.stdout, LISTA.read_text().splitlines()[0], r.stderr)


class AoSalvar(Base):
    def salvar(self, f, *depois_de_abrir):
        return elisp("--eval", f"""(progn
          (preencher-org-instalar)
          (find-file {json.dumps(str(f))})
          {' '.join(depois_de_abrir)}
          (goto-char (point-max))
          (set-buffer-modified-p t)
          (save-buffer)
          (princ (format "ponto=%d" (point))))""")

    def test_capitulo_preenche_ao_salvar(self):
        f = self.arquivo(CURTO)
        r = self.salvar(f)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(f.read_text(), PRONTO)
        self.assertIn(f"ponto={len(PRONTO) + 1}", r.stdout)

    def test_outro_org_nao_preenche(self):
        for nome in ("texto/fontes/x.org", "tmp/copias/texto/intro.org"):
            f = self.arquivo(CURTO, nome)
            self.assertEqual(self.salvar(f).returncode, 0)
            self.assertEqual(f.read_text(), CURTO)

    def test_trava_nao_impede_o_salvamento(self):
        f = self.arquivo(CURTO)
        r = self.salvar(
            f, '(defun preencher-org--preencher (x) (concat x " palavra"))')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("salvo sem preencher", r.stderr)
        self.assertEqual(f.read_text(), CURTO)

    def test_paragrafo_e_o_lote_dao_o_mesmo(self):
        f = self.arquivo("palavra " * 15 + "fim. Outra frase.\n")
        r = elisp("--eval", f"""(progn
          (preencher-org-instalar)
          (find-file {json.dumps(str(f))})
          (let ((lote (preencher-org-formatar (buffer-string))))
            (preencher-org-paragrafo)
            (princ (format "%s %s" (equal (buffer-string) lote) fill-column))))""")
        self.assertIn("t 80", r.stdout, r.stderr)


if __name__ == "__main__":
    unittest.main()
