#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Exercita os comandos registrados em .codex/hooks.json pelo JSON do Desktop."""
import json
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

import git_isolado  # noqa: F401

RAIZ = Path(__file__).resolve().parent.parent


def comandos(evento, ferramenta):
    grupos = json.loads((RAIZ / ".codex/hooks.json").read_text())["hooks"][evento]
    return [h["command"] for g in grupos if re.search(g.get("matcher", ""), ferramenta)
            for h in g["hooks"]]


def chamar(evento, nome, **dados):
    comando, = (c for c in comandos(evento, dados.get("tool_name", "")) if nome in c)
    return subprocess.run(comando, shell=True, cwd=RAIZ / "bin",
                          input=json.dumps({"hook_event_name": evento, **dados}),
                          capture_output=True, text=True, check=True).stdout


class HooksCodex(unittest.TestCase):
    def test_apenas_os_hooks_registrados_no_head_da_worktree_rodam(self):
        with tempfile.TemporaryDirectory() as pasta:
            principal = Path(pasta) / "principal"
            antiga = Path(pasta) / "ramo antigo"
            subprocess.run(["git", "init", "-q", str(principal)], check=True)
            git = ["git", "-C", str(principal), "-c", "user.name=Teste",
                   "-c", "user.email=teste@localhost", "-c", "core.hooksPath=/dev/null"]
            (principal / ".codex").mkdir()
            (principal / "bin").mkdir()
            registro = principal / ".codex/hooks.json"
            registro.write_text('{"hooks":{}}')
            # Este script já existia para o Claude antes da adoção no Codex.
            antigo = principal / "bin/conferir-commit.py"
            antigo.write_text("raise SystemExit(2)")
            subprocess.run([*git, "add", "."], check=True)
            subprocess.run([*git, "commit", "-qm", "Antes dos hooks do Codex"], check=True)
            subprocess.run([*git, "worktree", "add", "-q", "--detach", str(antiga)], check=True)
            registro.write_bytes((RAIZ / ".codex/hooks.json").read_bytes())
            subprocess.run([*git, "commit", "-qam", "Registra os hooks do Desktop"], check=True)
            for evento, ferramenta in (("UserPromptSubmit", ""), ("PreToolUse", "Bash"),
                                       ("PostToolUse", "apply_patch"), ("Stop", "")):
                for comando in comandos(evento, ferramenta):
                    with self.subTest(evento=evento, comando=comando):
                        p = subprocess.run(comando, shell=True, cwd=antiga / "bin", input="{}",
                                           capture_output=True, text=True)
                        self.assertEqual((p.returncode, p.stdout, p.stderr), (0, "", ""))
            # O checkout que registrou a conferência mantém o retorno do hook.
            conferir, = (c for c in comandos("PreToolUse", "Bash") if "conferir-commit" in c)
            p = subprocess.run(conferir, shell=True, cwd=principal / "bin")
            self.assertEqual(p.returncode, 2)

    def test_fechamento_ja_conferido_passa(self):
        self.assertEqual(chamar("Stop", "conferir-fechamento", stop_hook_active=True), "")

    def test_pos_edicao_aceita_patch_fora_dos_capitulos(self):
        self.assertEqual(comandos("PostToolUse", "Bash"), [])
        saida = chamar("PostToolUse", "preencher-apos-edicao", tool_name="apply_patch",
                       cwd=str(RAIZ), tool_input={"command": "*** Add File: nota.md"},
                       tool_response="Exit code: 0\nWall time: 0 seconds\nOutput:\n"
                                     "Success. Updated the following files:\nA nota.md")
        self.assertEqual(saida, "")

    def test_conferencia_antes_do_comando_do_codex(self):
        self.assertEqual(comandos("PreToolUse", "apply_patch"), [])

        def antes(comando):
            return chamar("PreToolUse", "conferir-commit", tool_name="Bash",
                          tool_input={"command": comando}, cwd=str(RAIZ), turn_id="t")

        self.assertEqual(antes("git status"), "")
        saida = json.loads(antes("git commit -m 'fix: teste'"))
        decisao = saida["hookSpecificOutput"]
        self.assertEqual(decisao["permissionDecision"], "deny")
        self.assertIn("Mensagem:", decisao["permissionDecisionReason"])

    def test_lembrete_no_checkout_da_mensagem(self):
        for prompt, espera_adrs in [("quais ADRs?", True), ("bom dia", False)]:
            with self.subTest(prompt=prompt):
                saida = chamar("UserPromptSubmit", "lembrete-do-chat", prompt=prompt)
                self.assertIn("Páginas:", saida)
                self.assertEqual("docs/adr/<nome>.md" in saida, espera_adrs)


if __name__ == "__main__":
    unittest.main()
