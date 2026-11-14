#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Preenche o capítulo que o agente acabou de editar (PostToolUse do Edit e do
Write, em .claude/settings.json), porque a ferramenta de edição não passa pelo
M-q. Quem sabe o que é capítulo é o formatador. Quando uma trava recusa, o
arquivo fica como estava, e a saída 2 leva o motivo ao agente; o aviso de quem
saiu com 0, como o da falta do Emacs, vai pelo additionalContext, porque o
stderr com saída 0 não chega a ele."""
import json
import subprocess
import sys
from pathlib import Path

FORMATADOR = Path(__file__).with_name("preencher-org.sh")


def main():
    caminho = json.load(sys.stdin).get("tool_input", {}).get("file_path", "")
    if not caminho.endswith(".org"):
        return 0
    r = subprocess.run([FORMATADOR, "--editado", caminho],
                       capture_output=True, text=True)
    if r.returncode:
        print(f"preencher-org saiu com {r.returncode}: {r.stderr}", file=sys.stderr)
        return 2
    if r.stderr:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PostToolUse", "additionalContext": r.stderr}}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
