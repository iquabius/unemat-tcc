# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Tira do ambiente dos testes as variáveis que o git dá como locais ao
repositório, entre elas as que o apontam para um.

Todo bin/test_*.py importa este módulo antes de rodar o git, e o import
basta. O exec do rebase, os hooks e os alias de shell que rodam numa
worktree ligada passam adiante o GIT_DIR dela, às vezes também o
GIT_INDEX_FILE. Com o GIT_DIR herdado, o `git -C <pasta temporária>` de
um teste muda de pasta, mas não de repositório: o `git init` reinicializa
o repositório real como bare, e os `git config` gravam no config comum.
Assim, em 2026-11-11, um `exec python3 -m unittest discover -s bin` num
rebase -i deixou o .git/config do TCC com `bare = true`,
`hooksPath = /dev/null` e o usuário `t <t@t>`.

A lista é a do próprio git (`git rev-parse --local-env-vars`), e acompanha
a versão instalada. Nela estão também o GIT_CONFIG_PARAMETERS, que levaria
aos testes o `git -c` de quem os chamou, e o GIT_CONFIG_COUNT, que levaria
os pares GIT_CONFIG_KEY_<n> e GIT_CONFIG_VALUE_<n> do ambiente dele.

Sem o git no PATH, o import falha, e com ele a suíte inteira.
"""

import os
import subprocess


def _variaveis():
    saida = subprocess.run(["git", "rev-parse", "--local-env-vars"],
                           capture_output=True, text=True, check=True)
    return saida.stdout.split()


for _nome in _variaveis():
    os.environ.pop(_nome, None)
