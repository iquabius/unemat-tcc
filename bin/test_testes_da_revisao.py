#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Testes do bin/testes-da-revisao.py, sem rodar os testes que ele escolhe:

    python3 -m unittest discover -s bin -p 'test_*.py'
"""
import importlib.util
import io
import os
import re
import subprocess
import tempfile
import unittest
from unittest import mock
from pathlib import Path

import git_isolado  # noqa: F401, tira do ambiente o repositório herdado

SCRIPT = Path(__file__).with_name("testes-da-revisao.py")
spec = importlib.util.spec_from_file_location("testes_da_revisao", SCRIPT)
tr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tr)

SKILL = ".agents/skills/escrita-academica"
TESTES = ["bin", "docs/buscas", f"{SKILL}/tests"]
GUIS = ["dados-ao-vivo", "formulario"]


def rotulos(*arquivos, tudo=False):
    return [rotulo for rotulo, _, _ in tr.escolher(list(arquivos), TESTES, GUIS, tudo)]


class Escolha(unittest.TestCase):
    def test_bin_roda_a_unittest_de_bin(self):
        self.assertEqual(rotulos("bin/conferir-commit.py", "bin/tarefas"), ["unittest bin"])

    def test_dir_locals_roda_a_unittest_de_bin(self):
        self.assertEqual(rotulos(".dir-locals.el"), ["unittest bin"])

    def test_script_numa_pasta_com_testes_roda_a_unittest_dela(self):
        self.assertEqual(rotulos("docs/buscas/coleta.py"), ["unittest docs/buscas"])

    def test_script_com_tests_ao_lado_roda_a_unittest_de_tests(self):
        self.assertEqual(rotulos(f"{SKILL}/scripts/auditar_bib.py"),
                         [f"unittest {SKILL}/tests"])

    def test_modulo_que_bin_importa_roda_tambem_a_unittest_de_bin(self):
        self.assertEqual(rotulos(f"{SKILL}/scripts/paragrafos_org.py"),
                         [f"unittest {SKILL}/tests", "unittest bin"])

    def test_importado_por_segue_os_imports_da_skill_em_bin(self):
        """Os .py de bin/ que nomeiam entre aspas a pasta scripts de uma
        skill e têm uma linha que é só o `import x` de um x.py dela, com
        ou sem comentário depois: `import x as y`, `import x, a`,
        `from x import` e o import recuado ficam fora."""
        raiz = SCRIPT.parent.parent
        achados = {}
        for script in sorted(SCRIPT.parent.glob("*.py")):
            texto = script.read_text(encoding="utf-8")
            for pasta in re.findall(r'"(\.agents/skills/[^"]+/scripts)"', texto):
                for modulo in re.findall(r"^import (\w+)[ \t]*(?:#.*)?$",
                                         texto, re.M):
                    if (raiz / pasta / f"{modulo}.py").exists():
                        achados[f"{pasta}/{modulo}.py"] = "bin"
        self.assertTrue(achados)
        self.assertEqual(tr.IMPORTADO_POR, achados)

    def test_teste_da_skill_roda_a_unittest_de_tests(self):
        self.assertEqual(rotulos(f"{SKILL}/tests/test_auditar_bib.py"),
                         [f"unittest {SKILL}/tests"])

    def test_scripts_sem_tests_ao_lado_nao_roda_nada(self):
        self.assertEqual(rotulos(".agents/skills/outra/scripts/x.py"), [])

    def test_script_sem_testes_nao_roda_nada(self):
        self.assertEqual(rotulos("docs/jetbrains.py"), [])

    def test_interface_roda_o_teste_as_capturas_dela_a_especificacao_e_a_formatacao(self):
        self.assertEqual(
            rotulos("interfaces-graficas/formulario/nucleo/react/src/App.tsx",
                    "interfaces-graficas/dados-ao-vivo/dominio.ts",
                    "interfaces-graficas/dados-ao-vivo/entorno/solid/src/main.tsx"),
            ["especificação", "formatação", "lint", "termos nos comentários",
             "teste de conformidade de dados-ao-vivo, formulario",
             "capturas de dados-ao-vivo, formulario"])

    def test_especificacao_roda_so_a_conferencia_dela(self):
        self.assertEqual(rotulos("interfaces-graficas/openspec/specs/formulario/spec.md"),
                         ["especificação"])

    def test_o_resto_de_interfaces_graficas_roda_o_teste_e_as_capturas_de_todas(self):
        for arquivo in ("interfaces-graficas/package-lock.json",
                        "interfaces-graficas/capturar.mts",
                        "interfaces-graficas/.prettierignore"):
            with self.subTest(arquivo=arquivo):
                self.assertEqual(
                    rotulos(arquivo, "interfaces-graficas/formulario/cenas.mts"),
                    ["regras do ast-grep", "especificação", "formatação", "lint",
                     "termos nos comentários",
                     "teste de conformidade de todas as interfaces",
                     "capturas de todas as interfaces"])

    def test_regras_do_ast_grep_rodam_o_teste_delas_a_especificacao_a_formatacao_e_o_lint(self):
        for arquivo in ("interfaces-graficas/ast-grep/regras/cenario.yml",
                        "interfaces-graficas/ast-grep/testes/cenario-test.yml",
                        "interfaces-graficas/sgconfig.yml"):
            with self.subTest(arquivo=arquivo):
                self.assertEqual(rotulos(arquivo),
                                 ["regras do ast-grep", "especificação", "formatação",
                                  "lint", "termos nos comentários"])

    def test_autorais_nao_roda_nada(self):
        self.assertEqual(
            rotulos("interfaces-graficas/autorais/cronometro-com-rxjs-5/src/index.js"), [])

    def test_lista_de_codigo_e_versoes_rodam_tudo(self):
        tudo = [f"unittest {SKILL}/tests", "unittest bin", "unittest docs/buscas",
                "regras do ast-grep", "especificação", "formatação", "lint",
                "termos nos comentários",
                "teste de conformidade de todas as interfaces",
                "capturas de todas as interfaces"]
        self.assertEqual(rotulos(".config/revisao"), tudo)
        self.assertEqual(rotulos(".tool-versions"), tudo)
        self.assertEqual(rotulos(tudo=True), tudo)

    def test_o_teste_e_as_capturas_rodam_de_interfaces_graficas_e_a_unittest_da_raiz(self):
        plano = {r: (pasta, argv) for r, pasta, argv in
                 tr.escolher(["bin/x.py", "interfaces-graficas/formulario/a.ts"], TESTES, GUIS)}
        self.assertEqual(plano["capturas de formulario"],
                         ("interfaces-graficas",
                          ["npm", "run", "-s", "capturas", "--", "--conferir", "formulario"]))
        self.assertEqual(plano["lint"],
                         ("interfaces-graficas", ["npm", "run", "-s", "lint"]))
        self.assertEqual(plano["termos nos comentários"],
                         ("interfaces-graficas",
                          ["npm", "run", "-s", "conferir-termos"]))
        self.assertEqual(plano["teste de conformidade de formulario"],
                         ("interfaces-graficas",
                          ["npm", "run", "-s", "conformidade", "--", "formulario"]))
        pasta, argv = plano["unittest bin"]
        self.assertEqual(pasta, ".")
        self.assertEqual(argv[argv.index("-s") + 1], "bin")


class Mudados(unittest.TestCase):
    """O script num repositório git descartável com a forma do TCC: os
    arquivos que mudam, pelo `git diff` e, sem ponta, também os novos,
    pelo `git ls-files --others`; a especificação mudada fora do commit;
    e o que o main faz com isso: a recusa ou o aceite no pronto, o plano
    no --mostrar e a chamada da conferência das mensagens da série."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        raiz = Path(self.tmp.name)
        self.raiz_antiga, tr.RAIZ = tr.RAIZ, raiz
        self.addCleanup(setattr, tr, "RAIZ", self.raiz_antiga)
        self.git("init", "-q")
        self.escreve(".config/revisao",
                     "# código\nteste: x\nbin/\ninterfaces-graficas/\n:!*.md\n")
        for arquivo in ("bin/x.py", "interfaces-graficas/formulario/a.ts",
                        "interfaces-graficas/openspec/specs/formulario/spec.md",
                        "docs/n.md"):
            self.escreve(arquivo, "0\n")
        self.git("add", ".")
        self.git("commit", "-qm", "base")
        self.base = self.git("rev-parse", "HEAD").strip()

    def git(self, *args):
        # Sem a configuração global, e com ela os hooks da máquina.
        ambiente = dict(os.environ, GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1")
        return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *args],
                              cwd=tr.RAIZ, env=ambiente, check=True,
                              capture_output=True, text=True).stdout

    def escreve(self, arquivo, texto):
        caminho = tr.RAIZ / arquivo
        caminho.parent.mkdir(parents=True, exist_ok=True)
        caminho.write_text(texto)

    def commita(self, *arquivos):
        for arquivo in arquivos:
            self.escreve(arquivo, "1\n")
        self.git("add", *arquivos)
        self.git("commit", "-qm", "muda")

    def test_especificacao_entra_mesmo_sendo_md(self):
        self.commita("interfaces-graficas/openspec/specs/formulario/spec.md", "docs/n.md")
        self.assertEqual(tr.mudados(self.base, "HEAD"),
                         ["interfaces-graficas/openspec/specs/formulario/spec.md"])

    def test_codigo_entra_e_texto_fica_de_fora(self):
        self.commita("bin/x.py", "interfaces-graficas/formulario/a.ts", "docs/n.md")
        self.assertEqual(tr.mudados(self.base, "HEAD"),
                         ["bin/x.py", "interfaces-graficas/formulario/a.ts"])

    def test_exclusao_nova_nao_tira_o_que_a_lista_da_base_conta(self):
        lista = (tr.RAIZ / ".config/revisao").read_text()
        self.escreve(".config/revisao", lista + ":!bin/x.py\n")
        self.git("commit", "-qam", "exclui bin/x.py")
        self.commita("bin/x.py")
        self.assertEqual(tr.mudados(self.base, "HEAD"), ["bin/x.py"])
        self.escreve("bin/x.py", "2\n")
        self.assertEqual(tr.mudados(self.base), ["bin/x.py"])

    def test_lista_que_falta_e_falha_e_nao_lista_vazia(self):
        self.git("rm", "-q", ".config/revisao")
        self.git("commit", "-qm", "sem lista")
        with self.assertRaises(subprocess.CalledProcessError):
            tr.mudados(self.base, "HEAD")
        with self.assertRaises(FileNotFoundError):
            tr.mudados(self.base)

    def test_especificacao_solta_aparece_e_codigo_solto_nao(self):
        self.escreve("interfaces-graficas/openspec/specs/formulario/spec.md", "1\n")
        self.escreve("interfaces-graficas/openspec/changes/nova/proposal.md", "0\n")
        self.escreve("bin/x.py", "1\n")
        self.assertEqual(tr.especificacao_solta(),
                         [" M interfaces-graficas/openspec/specs/formulario/spec.md",
                          "?? interfaces-graficas/openspec/changes/nova/proposal.md"])

    def test_especificacao_renomeada_aparece_inteira(self):
        self.git("mv", "interfaces-graficas/openspec/specs/formulario/spec.md",
                 "interfaces-graficas/openspec/specs/formulario/spec antigo.md")
        self.assertEqual(tr.especificacao_solta(),
                         ["R  interfaces-graficas/openspec/specs/formulario/spec.md -> "
                          "interfaces-graficas/openspec/specs/formulario/spec antigo.md"])

    def roda(self, *opcoes, ponta="HEAD"):
        """(saída, stdout, stderr) do main, como o pronto o chama (ou à mão,
        sem ponta). Só o git roda de verdade; o resto se anota em
        self.rodados."""
        ambiente = {"GIT_REVISAO_BASE": self.base}
        if ponta:
            ambiente["GIT_REVISAO_PONTA"] = ponta
        self.rodados = []
        rodar = subprocess.run

        def falso(argv, **kw):
            if argv[0] == "git":
                return rodar(argv, **kw)
            self.rodados.append(argv)
            return subprocess.CompletedProcess(argv, 0)

        saida, erro = io.StringIO(), io.StringIO()
        with (mock.patch.dict(os.environ, ambiente),
              mock.patch.object(tr.subprocess, "run", falso),
              mock.patch.object(tr.sys, "argv", ["x", *opcoes]),
              mock.patch.object(tr.sys, "stdout", saida),
              mock.patch.object(tr.sys, "stderr", erro)):
            if not ponta:
                os.environ.pop("GIT_REVISAO_PONTA", None)
            return tr.main(), saida.getvalue(), erro.getvalue()

    def test_pronto_recusa_especificacao_solta_quando_a_confere(self):
        self.commita("interfaces-graficas/openspec/specs/formulario/spec.md")
        self.escreve("interfaces-graficas/openspec/specs/formulario/spec.md", "2\n")
        codigo, _, erro = self.roda()
        self.assertEqual(codigo, 1)
        self.assertIn("spec.md", erro)
        self.assertEqual(self.rodados, [])

    def test_pronto_aceita_especificacao_solta_quando_nao_a_confere(self):
        self.commita("bin/x.py", "bin/test_x.py")
        self.escreve("interfaces-graficas/openspec/specs/formulario/spec.md", "2\n")
        codigo, _, erro = self.roda()
        self.assertEqual(codigo, 0)
        self.assertNotIn("spec.md", erro)
        self.assertEqual([argv[argv.index("-s") + 1] for argv in self.rodados if "-s" in argv],
                         ["bin"])

    def test_com_base_confere_as_mensagens_da_serie_antes_do_resto(self):
        # mesmo no ramo que não muda código, e antes da unittest
        self.commita("docs/n.md")
        codigo, _, erro = self.roda()
        self.assertEqual(codigo, 0)
        self.assertNotIn("nenhum teste", erro)
        self.assertEqual(self.rodados, [[tr.sys.executable, "bin/conferir-commit.py",
                                         "--serie", f"{self.base}..HEAD"]])
        self.commita("bin/x.py", "bin/test_x.py")
        self.roda()
        self.assertEqual([argv[1] for argv in self.rodados],
                         ["bin/conferir-commit.py", "-B"])
        codigo, saida, _ = self.roda("--mostrar")
        self.assertIn(f"mensagens da série: (cd . && {tr.sys.executable} "
                      f"bin/conferir-commit.py --serie {self.base}..HEAD)", saida)

    def test_sem_base_nao_confere_mensagens(self):
        self.base = ""
        self.roda()
        self.assertFalse([argv for argv in self.rodados if "--serie" in argv])
        self.assertTrue(self.rodados)

    def test_mostrar_da_o_plano_e_avisa_da_especificacao_solta(self):
        self.commita("interfaces-graficas/openspec/specs/formulario/spec.md")
        self.escreve("interfaces-graficas/openspec/specs/formulario/spec.md", "2\n")
        codigo, saida, erro = self.roda("--mostrar")
        self.assertEqual(codigo, 0)
        self.assertIn("especificação:", saida)
        self.assertIn("spec.md", erro)

    def test_a_mao_sem_ponta_nao_recusa_a_especificacao_solta(self):
        self.escreve("interfaces-graficas/openspec/specs/formulario/spec.md", "2\n")
        codigo, saida, erro = self.roda("--mostrar", ponta=None)
        self.assertEqual(codigo, 0)
        self.assertIn("especificação:", saida)
        self.assertNotIn("fora do commit", erro)

    def test_sem_ponta_ve_a_arvore_de_trabalho_e_os_arquivos_novos(self):
        self.escreve("bin/x.py", "1\n")
        self.escreve("bin/novo.py", "0\n")
        self.assertEqual(tr.mudados(self.base, "HEAD"), [])
        self.assertEqual(tr.mudados(self.base), ["bin/novo.py", "bin/x.py"])


class Preparar(unittest.TestCase):
    """O que a worktree ganha antes dos comandos de interfaces-graficas/, sem rodar
    o npm."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        raiz = Path(self.tmp.name)
        (raiz / "interfaces-graficas" / "node_modules").mkdir(parents=True)
        self.chamadas = []
        for alvo in (mock.patch.object(tr, "RAIZ", raiz),
                     mock.patch.object(tr.subprocess, "run",
                                       lambda argv, **kw: self.chamadas.append(argv)),
                     mock.patch.object(tr.sys, "stderr", io.StringIO())):
            alvo.start()
            self.addCleanup(alvo.stop)

    def test_lock_mudado_reinstala_mesmo_com_node_modules(self):
        tr.preparar(["interfaces-graficas/package-lock.json"])
        self.assertEqual(self.chamadas, [["npm", "ci", "--no-audit", "--no-fund"]])

    def test_node_modules_presente_e_lock_igual_nao_reinstala(self):
        tr.preparar(["interfaces-graficas/formulario/a.ts"])
        self.assertEqual(self.chamadas, [])

    def test_sem_node_modules_instala(self):
        (tr.RAIZ / "interfaces-graficas" / "node_modules").rmdir()
        tr.preparar([])
        self.assertEqual(self.chamadas, [["npm", "ci", "--no-audit", "--no-fund"]])


class CaminhosDeCodigo(unittest.TestCase):
    def test_a_linha_do_teste_e_os_comentarios_nao_sao_caminhos(self):
        caminhos = tr.caminhos_de_codigo()
        self.assertIn("bin/", caminhos)
        self.assertFalse([c for c in caminhos if c.startswith(("#", "teste:"))])


if __name__ == "__main__":
    unittest.main()
