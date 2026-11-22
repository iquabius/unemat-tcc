#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Preenche os capítulos editados pelo Claude (Edit/Write) ou o Codex
(apply_patch), no PostToolUse, porque a ferramenta de edição não passa pelo
M-q. Quem sabe o que é capítulo é o formatador. Quando uma trava recusa, o
arquivo fica como estava, e a saída 2 leva o motivo ao agente; o aviso de quem
saiu com 0, como o da falta do Emacs, vai pelo additionalContext, porque o
stderr com saída 0 não chega a ele."""
import json
import subprocess
import sys
from pathlib import Path

FORMATADOR = Path(__file__).with_name("preencher-org.sh")


def editados(dados):
    entrada = dados.get("tool_input") if isinstance(dados, dict) else None
    if not isinstance(entrada, dict):
        return []
    if dados.get("tool_name") != "apply_patch":
        caminho = entrada.get("file_path")
        return [caminho] if isinstance(caminho, str) and caminho.endswith(".org") else []
    resposta = dados.get("tool_response")
    if not isinstance(resposta, str) or not resposta.startswith("Exit code: 0\n"):
        return []
    diretorio, comando = dados.get("cwd"), entrada.get("command")
    if not isinstance(diretorio, str) or not isinstance(comando, str):
        return []
    cwd = Path(diretorio)
    if not cwd.is_absolute():
        return []
    raiz = FORMATADOR.resolve().parent.parent
    capitulos = {raiz / nome for nome in
                 FORMATADOR.with_name("preencher-org-capitulos.txt").read_text().splitlines()}
    # Só os destinos escritos: um Move to substitui a origem do Update.
    linhas = comando.splitlines()
    caminhos = []
    for linha, proxima in zip(linhas, linhas[1:] + [""]):
        if linha.startswith("*** Update File: ") and proxima.startswith("*** Move to: "):
            continue
        if linha.startswith(("*** Add File: ", "*** Update File: ", "*** Move to: ")):
            alvo = cwd / linha.split(": ", 1)[1]
            candidato = alvo.parent.resolve() / alvo.name
            if (candidato in capitulos and not candidato.is_symlink()
                    and candidato.is_file() and candidato not in caminhos):
                caminhos.append(candidato)
    return caminhos


def main():
    avisos, erros = [], []
    for caminho in editados(json.load(sys.stdin)):
        r = subprocess.run([FORMATADOR, "--editado", caminho],
                           capture_output=True, text=True)
        if r.returncode:
            erros.append(f"preencher-org saiu com {r.returncode}: {r.stderr}")
        elif r.stderr:
            avisos.append(r.stderr)
    if erros:
        print("\n".join(erros + avisos), file=sys.stderr)
        return 2
    if avisos:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PostToolUse", "additionalContext": "\n".join(avisos)}}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
