#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Exercita os comandos registrados em .codex/hooks.json pelo JSON do Desktop."""
import json
import subprocess
import unittest
from pathlib import Path

import git_isolado  # noqa: F401

RAIZ = Path(__file__).resolve().parent.parent


def chamar(evento, nome, **dados):
    grupos = json.loads((RAIZ / ".codex/hooks.json").read_text())["hooks"][evento]
    handler, = (h for g in grupos for h in g["hooks"] if nome in h["command"])
    return subprocess.run(handler["command"], shell=True, cwd=RAIZ / "bin",
                          input=json.dumps({"hook_event_name": evento, **dados}),
                          capture_output=True, text=True, check=True).stdout


class HooksCodex(unittest.TestCase):
    def test_lembrete_no_checkout_da_mensagem(self):
        for prompt, espera_adrs in [("quais ADRs?", True), ("bom dia", False)]:
            with self.subTest(prompt=prompt):
                saida = chamar("UserPromptSubmit", "lembrete-do-chat", prompt=prompt)
                self.assertIn("Páginas:", saida)
                self.assertEqual("docs/adr/<nome>.md" in saida, espera_adrs)


if __name__ == "__main__":
    unittest.main()
