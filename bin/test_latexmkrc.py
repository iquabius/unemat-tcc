#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Testes da cópia dos auxiliares do checkout principal para uma worktree
nova, no texto/latex/latexmkrc.

O rc se carrega num Perl que faz o papel do latexmk 4.87: guarda os
ganchos do add_hook, anunciando cada um na saída, aplica depois do rc o que as opções resolvem (o
-auxdir depois do -r, que vale por cima do rc, e o -g, em qualquer
lugar), grava o .aux trivial que o latexmk grava quando falta o .aux e
chama o before_xlatex duas vezes, como em duas passadas, ou nenhuma,
como no -c. A worktree e o checkout principal são
pastas de teste, com o .git de arquivo e o .git de diretório.

    python3 -m unittest discover -s bin -p 'test_*.py'
"""
import os
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

import git_isolado  # noqa: F401, tira do ambiente o repositório herdado

RC = Path(__file__).resolve().parent.parent / "texto/latex/latexmkrc"

# @ARGV é o que fica depois do -r; AUX_DIR e GO_MODE, o que o latexmk
# resolve com todas as opções; PASSADAS, quantas passadas há.
LATEXMK = r"""
our ($aux_dir, $go_mode) = ('', 0);
my @ganchos;
sub add_hook { print "============== ADDING HOOK to $_[0]\n"; push @ganchos, [@_] }
@ARGV = split ' ', ($ENV{DEPOIS_DO_R} // '');
do $ENV{RC} or die "rc: " . ($@ || $!) for 1 .. ($ENV{LEITURAS} // 1);
$aux_dir = $ENV{AUX_DIR} if length($ENV{AUX_DIR} // '');
$go_mode = $ENV{GO_MODE} // 0;
# Sem o .aux, o latexmk 4.87 grava um trivial antes da primeira passada
# (set_trivial_aux_fdb).
if (($ENV{PASSADAS} // 2) && !-e "$aux_dir/tcc.aux") {
  open(my $aux, '>', "$aux_dir/tcc.aux") or die "$aux_dir/tcc.aux: $!";
  print $aux "\\relax \n";
  close $aux;
}
for my $passada (1 .. ($ENV{PASSADAS} // 2)) {
  $_->[1]->() for grep { $_->[0] eq 'before_xlatex' } @ganchos;
}
"""


class Auxiliares(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        raiz = Path(tmp.name)
        principal = raiz / "principal"
        (principal / ".git/worktrees/wt").mkdir(parents=True)
        fonte = principal / "texto/pdf/auxiliares"
        fonte.mkdir(parents=True)
        for nome, texto in (("tcc.aux", "aux"), ("tcc.bbl", "bbl"),
                            ("tcc.log", "sem erro\n"), ("tcc.blg", "ok\n")):
            (fonte / nome).write_text(texto)
        # O .fdb_latexmk depois do .aux: a compilação de lá terminou.
        (fonte / "tcc.fdb_latexmk").write_text("fdb")
        antes = time.time() - 60
        os.utime(fonte / "tcc.aux", (antes, antes))
        self.wt = raiz / "wt"
        (self.wt / "texto/latex").mkdir(parents=True)
        (self.wt / "texto/latex/tcc.tex").write_text("x")
        (self.wt / ".git").write_text(f"gitdir: {principal}/.git/worktrees/wt\n")
        # O latexmk cria o aux_dir antes da primeira passada.
        self.destino = self.wt / "texto/pdf/auxiliares"
        self.destino.mkdir(parents=True)
        self.outra = raiz / "outra"
        self.outra.mkdir()

    def compilar(self, depois_do_r="tcc.tex", aux_dir="", go_mode="0", passadas="2",
                 leituras="1"):
        return subprocess.run(
            ["perl", "-e", LATEXMK], cwd=self.wt / "texto/latex",
            env=dict(os.environ, RC=str(RC), DEPOIS_DO_R=depois_do_r,
                     AUX_DIR=aux_dir, GO_MODE=go_mode, PASSADAS=passadas,
                     LEITURAS=leituras),
            capture_output=True, text=True, check=True).stdout

    def copiou(self):
        # O .bbl só vem com a cópia; o .aux, o latexmk grava quando falta,
        # antes da primeira passada.
        return (self.destino / "tcc.bbl").exists()

    def test_copia_na_worktree_nova(self):
        saida = self.compilar()
        self.assertTrue(self.copiou())
        self.assertEqual((self.destino / "tcc.aux").read_text(), "aux")
        self.assertFalse((self.destino / "tcc.fdb_latexmk").exists())
        self.assertEqual(saida.count("auxiliares copiados"), 1)  # só na primeira passada

    def test_rc_lido_duas_vezes_copia_uma(self):
        # De texto/: o do do texto/latexmkrc e o -r de latex/latexmkrc.
        saida = self.compilar(leituras="2")
        self.assertTrue(self.copiou())
        self.assertLessEqual(saida.count("ADDING HOOK"), 1)
        self.assertEqual(saida.count("auxiliares copiados"), 1)

    def test_worktree_com_aux_nao_copia(self):
        (self.destino / "tcc.aux").write_text("da worktree")
        saida = self.compilar()
        self.assertFalse(self.copiou())
        self.assertEqual((self.destino / "tcc.aux").read_text(), "da worktree")
        self.assertNotIn("ADDING HOOK", saida)  # sem o que decidir, sem gancho

    def test_auxdir_depois_do_r_nao_copia(self):
        # Só o -auxdir depois do -r muda o $aux_dir: o de antes perde para
        # o do rc, e os auxiliares vão para a worktree (latexmk 4.87,
        # 2026-11-19).
        self.compilar(depois_do_r=f"-auxdir={self.outra} tcc.tex", aux_dir=str(self.outra))
        self.assertFalse(self.copiou())
        self.assertFalse((self.outra / "tcc.bbl").exists())

    def test_limpeza_antes_do_r_nao_copia(self):
        # latexmk -c -r texto/latex/latexmkrc tcc.tex: sem passada, sem gancho.
        self.compilar(passadas="0")
        self.assertFalse(self.copiou())

    def test_g_antes_do_r_nao_copia(self):
        # latexmk -g -r texto/latex/latexmkrc tcc.tex
        self.compilar(go_mode="1")
        self.assertFalse(self.copiou())

    def test_gt_copia(self):
        # latexmk -gt: só exige uma passada do *latex.
        self.compilar(go_mode="3")
        self.assertTrue(self.copiou())

    def test_auxdir_que_e_a_pasta_da_worktree_copia(self):
        # O caminho absoluto da mesma pasta, como o -auxdir que a repete.
        self.compilar(depois_do_r=f"-auxdir={self.destino} tcc.tex", aux_dir=str(self.destino))
        self.assertTrue(self.copiou())


if __name__ == "__main__":
    unittest.main()
