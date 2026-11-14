#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Testes do bin/notas-antes-do-git.py, sem agente; cada teste cria um
repositório git num diretório temporário, que faz as vezes do do TCC:

    python3 -m unittest discover -s bin -p 'test_*.py'
"""
import importlib.util
import json
import subprocess
import tempfile
import unittest
import unittest.mock
from pathlib import Path

import git_isolado  # noqa: F401, tira do ambiente o repositório herdado

SCRIPT = Path(__file__).with_name("notas-antes-do-git.py")
spec = importlib.util.spec_from_file_location("notas_antes_do_git", SCRIPT)
na = importlib.util.module_from_spec(spec)
spec.loader.exec_module(na)

NOTAS = {"casos-raros-do-merge.md": "# Casos raros do merge\n",
         "versoes.md": "# Versões\n",
         "tarefas-no-beads.md": "# Beads\n"}


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.raiz = Path(self.tmp.name, "repo")
        (self.raiz / "docs" / "processo").mkdir(parents=True)
        for nome, texto in NOTAS.items():
            (self.raiz / "docs" / "processo" / nome).write_text(texto, encoding="utf-8")
        subprocess.run(["git", "init", "-q", str(self.raiz)], check=True)
        self.fora = Path(self.tmp.name, "fora")
        subprocess.run(["git", "init", "-q", str(self.fora)], check=True)
        self.antigos = na.REPOSITORIO, na.NOTAS
        na.REPOSITORIO = self.raiz
        na.NOTAS = self.raiz / "docs" / "processo"
        self.transcript = Path(self.tmp.name, "sessao.jsonl")
        self.transcript.write_text("", encoding="utf-8")

    def tearDown(self):
        na.REPOSITORIO, na.NOTAS = self.antigos
        self.tmp.cleanup()

    def claude(self, cmd, cwd=None, **extra):
        dados = {"hook_event_name": "PreToolUse", "tool_name": "Bash",
                 "tool_input": {"command": cmd}, "session_id": "s1",
                 "transcript_path": str(self.transcript), "cwd": str(cwd or self.raiz)}
        dados.update(extra)
        return na.conferir(dados)

    def compacta(self):
        with self.transcript.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"type": "system", "subtype": "compact_boundary"}) + "\n")


class Comandos(Base):
    def test_merge_recusado_com_a_nota_e_depois_passa(self):
        r = self.claude("git merge --ff-only ramo")
        self.assertIn("docs/processo/casos-raros-do-merge.md", r)
        self.assertIn("# Casos raros do merge", r)
        self.assertIsNone(self.claude("git merge --ff-only ramo"))
        self.assertIsNone(self.claude("git cherry-pick abc1234"))

    def test_rebase_e_cherry_pick_pedem_a_nota_do_merge(self):
        self.assertIn("casos-raros-do-merge.md", self.claude("git rebase -i main"))
        self.assertIn("casos-raros-do-merge.md",
                      self.claude("git cherry-pick x", session_id="s2"))

    def test_merge_base_e_outros_passam(self):
        for cmd in ("git merge-base main HEAD", "git log --oneline", "git status",
                    "echo git merge", "bd ready", "bd show tcc-x"):
            self.assertIsNone(self.claude(cmd), cmd)

    def test_tag_que_cria(self):
        self.assertIn("versoes.md", self.claude("git tag -a v0.3 -F msg.txt"))
        for sid, cmd in (("t2", "git tag v0.3"), ("t3", "git tag -f v0.3"),
                         ("t4", "git tag -am 'x' v0.3"),
                         ("t5", "git tag --sort=version:refname v0.3"),
                         ("t6", "git tag -mrelease v0.3"),
                         ("t7", "git tag -a v0.3 -m '-l'"),
                         ("t8", "git tag --message --delete v0.3"),
                         ("t9", "git tag --column v0.3"),
                         ("t10", "git tag -- v0.3"),
                         ("t11", "git tag -i v0.3")):
            self.assertIn("versoes.md", self.claude(cmd, session_id=sid), cmd)

    def test_tag_que_lista_ou_apaga_passa(self):
        for cmd in ("git tag", "git tag -l", "git tag --list 'v*'",
                    "git tag --contains HEAD", "git tag -n", "git tag -ln 'v*'",
                    "git tag --sort version:refname", "git tag -d v0.3",
                    "git tag --delete v0.3", "git tag -n5", "git tag -i -l",
                    "git tag --merged main", "git tag --column=always"):
            self.assertIsNone(self.claude(cmd), cmd)

    def test_pull_pede_a_nota_do_merge(self):
        self.assertIn("casos-raros", self.claude("git pull --rebase"))

    def test_desistir_passa(self):
        for cmd in ("git merge --abort", "git rebase --abort", "git rebase --quit",
                    "git cherry-pick --abort"):
            self.assertIsNone(self.claude(cmd), cmd)
        self.assertIn("casos-raros", self.claude("git rebase --continue"))
        self.assertIn("casos-raros", self.claude("git merge -m '--abort' x",
                                                 session_id="q2"))

    def test_bd_c_de_outro_repositorio_passa(self):
        self.assertIsNone(self.claude(f"bd -C {self.fora} dolt push"))
        self.assertIsNone(self.claude(f"bd --directory={self.fora} sync"))
        self.assertIn("tarefas-no-beads", self.claude(f"bd -C {self.raiz} sync",
                                                      cwd=self.fora))

    def test_env_c_muda_o_diretorio_so_do_comando(self):
        self.assertIn("casos-raros", self.claude(f"env -C {self.raiz} git merge x",
                                                 cwd=self.fora))
        self.assertIsNone(self.claude(f"env -C {self.fora} git merge x", session_id="e2"))
        self.assertIsNone(self.claude(f"env --chdir={self.fora} git merge x",
                                      session_id="e3"))
        self.assertIsNone(self.claude(f"env -C {self.raiz} true && git merge x",
                                      cwd=self.fora, session_id="e4"))

    def test_diretorio_que_nao_se_sabe_conta(self):
        self.assertIn("casos-raros", self.claude('git -C "$WT_DESCONHECIDA" merge x',
                                                 cwd=self.fora))
        self.assertIn("casos-raros", self.claude("cd - && git merge x", cwd=self.fora,
                                                 session_id="d2"))

    def test_bd_que_mexe_no_banco(self):
        self.assertIn("tarefas-no-beads.md", self.claude("bd dolt push"))
        for sid, cmd in (("b2", "bd sync"), ("b3", "bd init"),
                         ("b4", "bd --json import -i x.jsonl"),
                         ("b5", "bd -C . dolt push"),
                         ("b6", "bd --database x import"),
                         ("b7", "bd --dolt-auto-commit off sync")):
            self.assertIn("tarefas-no-beads.md", self.claude(cmd, session_id=sid), cmd)

    def test_duas_notas_num_comando(self):
        r = self.claude("git merge --ff-only x && git tag -a v0.4 -m 'v0.4'")
        self.assertIn("casos-raros-do-merge.md", r)
        self.assertIn("versoes.md", r)

    def test_dentro_de_bash_c_e_depois_de_cd(self):
        self.assertIn("casos-raros", self.claude("bash -c 'git merge x'"))
        self.assertIn("casos-raros", self.claude(f"cd {self.fora} && cd {self.raiz} && "
                                                 "git rebase main", session_id="s3"))

    def test_outro_repositorio_passa(self):
        self.assertIsNone(self.claude("git merge x", cwd=self.fora))
        self.assertIsNone(self.claude(f"cd {self.fora} && git merge x"))
        self.assertIsNone(self.claude(f"git -C {self.fora} merge x"))

    def test_atribuicao_antes_do_comando_vale_so_para_ele(self):
        self.assertIn("casos-raros", self.claude(
            f'D={self.raiz}; D={self.fora} true && git -C "$D" merge x', cwd=self.fora))

    def test_git_c_vazio_e_o_diretorio_corrente(self):
        self.assertIn("casos-raros", self.claude('git -C "" merge x'))

    def test_git_c_para_este_repositorio(self):
        self.assertIn("casos-raros", self.claude(f"git -C {self.raiz} merge x",
                                                 cwd=self.fora))

    def test_worktree_conta_como_este_repositorio(self):
        subprocess.run(["git", "-C", str(self.raiz), "-c", "user.name=t", "-c",
                        "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "x"],
                       check=True)
        wt = Path(self.tmp.name, "wt")
        subprocess.run(["git", "-C", str(self.raiz), "worktree", "add", "-q", "--detach",
                        str(wt)], check=True)
        self.assertIn("casos-raros", self.claude("git merge x", cwd=wt))


class Sessao(Base):
    def test_outra_sessao_e_subagente_pedem_de_novo(self):
        self.assertIsNotNone(self.claude("git merge x"))
        self.assertIsNotNone(self.claude("git merge x", session_id="outra"))
        self.assertIsNotNone(self.claude("git merge x", agent_id="a1"))
        self.assertIsNone(self.claude("git merge x", agent_id="a1"))

    def test_compactacao_pede_de_novo(self):
        self.assertIsNotNone(self.claude("git merge x"))
        self.assertIsNone(self.claude("git merge x"))
        self.compacta()
        self.assertIsNotNone(self.claude("git merge x"))
        self.assertIsNone(self.claude("git merge x"))

    def test_marca_que_nao_se_grava_desfaz_as_outras(self):
        escrever = Path.write_text

        def falha_na_segunda(caminho, *a, **k):
            if caminho.name == "versoes.md":
                raise OSError("disco cheio")
            return escrever(caminho, *a, **k)

        cmd = "git merge x && git tag -a v1 -m x"
        with unittest.mock.patch.object(Path, "write_text", falha_na_segunda):
            self.assertIsNone(self.claude(cmd))
        r = self.claude(cmd)
        self.assertIn("casos-raros-do-merge.md", r)
        self.assertIn("versoes.md", r)

    def test_sem_sessao_passa(self):
        self.assertIsNone(self.claude("git merge x", session_id=None))

    def test_nota_que_nao_se_le_passa(self):
        (self.raiz / "docs" / "processo" / "versoes.md").unlink()
        self.assertIsNone(self.claude("git tag -a v1 -m x"))

    def test_aspas_que_nao_fecham_passam(self):
        self.assertIsNone(self.claude("git merge 'x"))


class Agentes(Base):
    def rodar(self, dados):
        r = subprocess.run(["python3", str(SCRIPT)], input=json.dumps(dados),
                           capture_output=True, text=True, check=True)
        return json.loads(r.stdout) if r.stdout else None

    def test_saida_do_claude_e_do_codex(self):
        # o Codex manda a mesma entrada, com transcript_path null
        r = na.saida({"hook_event_name": "PreToolUse", "tool_name": "Bash",
                      "tool_input": {"command": "git merge x"},
                      "session_id": "codex-1", "transcript_path": None,
                      "cwd": str(self.raiz)})
        h = r["hookSpecificOutput"]
        self.assertEqual((h["hookEventName"], h["permissionDecision"]),
                         ("PreToolUse", "deny"))
        self.assertIn("casos-raros", h["permissionDecisionReason"])

    def test_comando_em_lista(self):
        r = na.conferir({"hook_event_name": "PreToolUse", "tool_name": "Bash",
                         "tool_input": {"command": ["bash", "-lc", "git merge x"]},
                         "session_id": "lista", "cwd": str(self.raiz)})
        self.assertIn("casos-raros", r)

    def test_terminal_do_app(self):
        r = na.conferir({"hook_event_name": "PreToolUse",
                         "tool_name": "mcp__terminal__run_in_terminal",
                         "tool_input": {"command": "git merge x", "cwd": str(self.raiz)},
                         "session_id": "term", "cwd": str(self.fora)})
        self.assertIn("casos-raros", r)

    def test_terminal_com_cwd_que_nao_se_le_passa(self):
        self.assertIsNone(na.conferir({"hook_event_name": "PreToolUse",
                                       "tool_name": "mcp__terminal__run_in_terminal",
                                       "tool_input": {"command": "git merge x",
                                                      "cwd": "$NAO_SE_SABE"},
                                       "session_id": "term2", "cwd": str(self.raiz)}))

    def test_cursor_pelo_settings_do_claude(self):
        r = na.conferir({"hook_event_name": "PreToolUse", "tool_name": "Shell",
                         "tool_input": {"command": "git merge x"},
                         "session_id": "c3", "cwd": str(self.raiz)})
        self.assertIn("casos-raros", r)

    def test_cursor(self):
        dados = {"hook_event_name": "beforeShellExecution", "command": "git merge x",
                 "cwd": str(self.raiz), "conversation_id": "c1",
                 "workspace_roots": [str(self.raiz)]}
        r = na.saida(dados)
        self.assertEqual(r["permission"], "deny")
        self.assertIn("casos-raros", r["agent_message"])
        self.assertIsNone(na.saida(dados))

    def test_cursor_sem_cwd_usa_a_raiz_do_workspace(self):
        dados = {"hook_event_name": "beforeShellExecution", "command": "git merge x",
                 "conversation_id": "c2", "workspace_roots": [str(self.raiz)]}
        self.assertIn("casos-raros", na.conferir(dados))

    def test_formato_da_saida(self):
        # o script de verdade lê o repositório dele, e não o temporário:
        # basta conferir a forma com um comando que passa
        self.assertIsNone(self.rodar({"tool_name": "Bash", "session_id": "x",
                                      "tool_input": {"command": "git status"},
                                      "cwd": str(self.raiz)}))
        r = subprocess.run(["python3", str(SCRIPT)], input="não é json",
                           capture_output=True, text=True)
        self.assertEqual((r.returncode, r.stdout), (0, ""))


if __name__ == "__main__":
    unittest.main()
