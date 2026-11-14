#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Testes do bin/dividir-texto.py, num repositório temporário e sem o Emacs:

    python3 -m unittest discover -s bin -p 'test_*.py'

O exportador falso escreve no .tex o .org com um cabeçalho, para o teste
ver de que .org o .tex saiu.
"""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import git_isolado  # noqa: F401, tira do ambiente o repositório herdado

SCRIPT = Path(__file__).with_name("dividir-texto.py")

EXPORTADOR = """#!/bin/sh
[ "$1" = -o ] || exit 9
saida=$2; shift 2
for f; do
  { echo "% exportado"; cat "$f"; } > "$saida/$(basename "${f%.org}").tex"
  echo "exportado: $f"
done
"""

INTRO = "".join(f"Parágrafo {k} do texto.\n\n" for k in range(1, 6))
FONTE = "#+title: a2020\n\n* [[file:../intro.org::Parágrafo 1][Parágrafo 1]]\nTrecho.\n"


class DividirTexto(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.raiz = Path(d.name, "repo")
        self.env = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull,
                    "GIT_CONFIG_NOSYSTEM": "1", "GIT_AUTHOR_NAME": "t",
                    "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
                    "GIT_COMMITTER_EMAIL": "t@t"}
        self.env.pop("GIT_INDEX_FILE", None)
        self.exportador = Path(d.name, "exportar.sh")
        self.exportador.write_text(EXPORTADOR)
        self.exportador.chmod(0o755)
        self.raiz.mkdir()
        self.git("init", "-q")
        self.escrever(".dir-locals.el", "()\n")
        self.escrever("texto/intro.org", INTRO)
        self.escrever("texto/fontes/a2020.org", FONTE)
        self.escrever("texto/refs.bib", "@book{a2020,\n}\n")
        self.escrever("texto/latex/intro.tex", "% exportado\n" + INTRO)
        self.git("add", ".")
        self.git("commit", "-qm", "base")

    def git(self, *args, env=None):
        return subprocess.run(["git", *args], cwd=self.raiz, check=True, text=True,
                              capture_output=True, env={**self.env, **(env or {})}).stdout

    def escrever(self, caminho, texto):
        p = self.raiz / caminho
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(texto, encoding="utf-8")

    def ler(self, caminho):
        return (self.raiz / caminho).read_text(encoding="utf-8")

    def rodar(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *args], cwd=self.raiz,
                              capture_output=True, text=True, env=self.env)

    def ids(self, *caminhos):
        p = self.rodar("listar", *caminhos)
        self.assertEqual(p.returncode, 0, p.stderr)
        return {linha.split()[1]: linha.split()[0] for linha in p.stdout.split("\n") if linha}

    def montar(self, *ids):
        p = self.rodar("montar", ",".join(ids), "--exportar", str(self.exportador))
        self.assertEqual(p.returncode, 0, p.stderr)
        return p.stdout.strip()

    def commitar(self, indice, msg):
        self.git("commit", "-qm", msg, env={"GIT_INDEX_FILE": indice})
        p = self.rodar("sincronizar")
        self.assertEqual(p.returncode, 0, p.stderr)
        return p.stderr

    def corrigir_dois_paragrafos(self):
        texto = INTRO.replace("Parágrafo 2 do", "Parágrafo 2 corrigido do")
        texto = texto.replace("Parágrafo 4 do", "Parágrafo 4 cortado do")
        self.escrever("texto/intro.org", texto)
        return texto

    def test_listar_mostra_um_trecho_por_paragrafo_com_a_linha_na_arvore(self):
        self.corrigir_dois_paragrafos()
        p = self.rodar("listar")
        self.assertEqual(p.returncode, 0, p.stderr)
        linhas = p.stdout.splitlines()
        self.assertEqual(len(linhas), 2)
        self.assertIn("texto/intro.org:3  -1 +1  Parágrafo 2 corrigido", linhas[0])
        self.assertIn("texto/intro.org:7", linhas[1])

    def test_montar_leva_so_o_grupo_e_nao_toca_a_arvore_nem_o_indice(self):
        arvore = self.corrigir_dois_paragrafos()
        ids = self.ids()
        indice = self.montar(ids["texto/intro.org:3"])
        esperado = INTRO.replace("Parágrafo 2 do", "Parágrafo 2 corrigido do")
        org = self.git("show", ":texto/intro.org", env={"GIT_INDEX_FILE": indice})
        tex = self.git("show", ":texto/latex/intro.tex",
                       env={"GIT_INDEX_FILE": indice})
        self.assertEqual(org, esperado)
        self.assertEqual(tex, "% exportado\n" + esperado)
        self.assertEqual(self.ler("texto/intro.org"), arvore)
        self.assertEqual(self.git("diff", "--cached", "--name-only"), "")

    def test_os_ids_valem_depois_do_commit_do_primeiro_grupo(self):
        arvore = self.corrigir_dois_paragrafos()
        ids = self.ids()
        self.commitar(self.montar(ids["texto/intro.org:3"]), "grupo 1")
        self.commitar(self.montar(ids["texto/intro.org:7"]), "grupo 2")
        self.assertEqual(self.git("show", "HEAD:texto/intro.org"), arvore)
        self.assertEqual(self.git("show", "HEAD~1:texto/intro.org"),
                         INTRO.replace("Parágrafo 2 do", "Parágrafo 2 corrigido do"))
        self.assertEqual(self.git("status", "--porcelain", "--", "texto",
                                  ":(exclude)texto/latex"), "")

    def test_sincronizar_leva_o_indice_ao_head_e_deixa_a_versao_do_autor(self):
        self.corrigir_dois_paragrafos()
        self.escrever("texto/refs.bib", "@book{a2020,\n  peso = {apoio},\n}\n")
        ids = self.ids()
        self.git("add", "texto/refs.bib")  # a versão do autor no índice
        self.escrever("texto/refs.bib", "@book{a2020,\n  peso = {central},\n}\n")
        bib = self.ids()["texto/refs.bib:2"]
        aviso = self.commitar(self.montar(ids["texto/intro.org:3"], bib), "grupo")
        self.assertIn("texto/intro.org: índice no HEAD", aviso)
        self.assertIn("texto/refs.bib: o índice guarda outra versão", aviso)
        self.assertEqual(self.git("diff", "--cached", "--name-only"), "texto/refs.bib\n")

    def test_insercao_com_dois_titulos_se_divide_em_dois_trechos(self):
        novas = ("* [[file:../intro.org::Parágrafo 2][Parágrafo 2]]\nUm.\n\n"
                 "* [[file:../intro.org::Parágrafo 3][Parágrafo 3]]\nDois.\n")
        self.escrever("texto/fontes/a2020.org", FONTE + novas)
        ids = self.ids()
        self.assertIn("texto/fontes/a2020.org:5", ids)
        self.assertIn("texto/fontes/a2020.org:8", ids)
        indice = self.montar(ids["texto/fontes/a2020.org:8"])
        fonte = self.git("show", ":texto/fontes/a2020.org", env={"GIT_INDEX_FILE": indice})
        self.assertEqual(fonte, FONTE + novas.split("\n\n")[1])
        self.assertEqual(self.git("ls-files", "texto/latex", env={"GIT_INDEX_FILE": indice}),
                         "texto/latex/intro.tex\n")

    def test_arquivo_novo_fora_do_git_entra_inteiro(self):
        self.escrever("texto/fontes/b2021.org", "#+title: b2021\n")
        ids = self.ids()
        indice = self.montar(ids["texto/fontes/b2021.org:1"])
        self.assertEqual(self.git("show", ":texto/fontes/b2021.org",
                                  env={"GIT_INDEX_FILE": indice}), "#+title: b2021\n")

    def test_latex_de_texto_nao_se_lista(self):
        self.escrever("texto/latex/intro.tex", "% reexportado\n" + INTRO)
        self.escrever("texto/latex/siglas.tex", "% nova\n")
        self.assertEqual(self.ids(), {})

    def test_ultima_linha_sem_quebra(self):
        self.escrever("texto/intro.org", INTRO + "Fim sem quebra")
        ids = self.ids()
        indice = self.montar(*ids.values())
        self.assertEqual(self.git("show", ":texto/intro.org", env={"GIT_INDEX_FILE": indice}),
                         INTRO + "Fim sem quebra")

    def test_trechos_iguais_guardam_o_id_depois_do_commit_de_um_deles(self):
        texto = INTRO
        for k in (1, 2, 3):
            texto = texto.replace(f"{k} do texto.\n", f"{k} do texto.\nMesmo.\n")
        self.escrever("texto/intro.org", texto)
        ids = self.ids()
        self.assertEqual(len(ids), 3)
        self.assertTrue(all("@" in i for i in ids.values()))
        self.commitar(self.montar(ids["texto/intro.org:2"]), "primeiro")
        depois = self.ids()
        self.assertEqual(depois, {k: v for k, v in ids.items() if k != "texto/intro.org:2"})
        indice = self.montar(ids["texto/intro.org:8"])
        self.assertEqual(self.git("show", ":texto/intro.org", env={"GIT_INDEX_FILE": indice}),
                         texto.replace("2 do texto.\nMesmo.\n", "2 do texto.\n"))

    def test_id_com_arroba_vale_depois_que_o_trecho_fica_unico(self):
        texto = INTRO
        for k in (1, 2):
            texto = texto.replace(f"{k} do texto.\n", f"{k} do texto.\nMesmo.\n")
        self.escrever("texto/intro.org", texto)
        ids = self.ids()
        self.commitar(self.montar(ids["texto/intro.org:2"]), "primeiro")
        self.assertNotIn("@", list(self.ids().values())[0])
        indice = self.montar(ids["texto/intro.org:5"])
        self.assertEqual(self.git("show", ":texto/intro.org", env={"GIT_INDEX_FILE": indice}),
                         texto)

    def test_inter_hunk_context_da_configuracao_nao_junta_os_trechos(self):
        self.git("config", "diff.interHunkContext", "5")
        texto = self.corrigir_dois_paragrafos()
        ids = self.ids()
        self.assertEqual(len(ids), 2)
        indice = self.montar(*ids.values())
        self.assertEqual(self.git("show", ":texto/intro.org", env={"GIT_INDEX_FILE": indice}),
                         texto)

    def test_caractere_de_controle_nao_parte_a_linha(self):
        self.escrever("texto/intro.org", INTRO + "a\x0cxyz fim\n")
        indice = self.montar(*self.ids().values())
        self.assertEqual(self.git("show", ":texto/intro.org", env={"GIT_INDEX_FILE": indice}),
                         INTRO + "a\x0cxyz fim\n")

    def test_capitulo_apagado_leva_o_tex(self):
        (self.raiz / "texto/intro.org").unlink()
        indice = self.montar(*self.ids().values())
        self.assertEqual(self.git("ls-files", "texto/intro.org", "texto/latex",
                                  env={"GIT_INDEX_FILE": indice}), "")

    def test_insercao_de_duas_entradas_no_bib_se_divide(self):
        self.escrever("texto/refs.bib", "@book{a2020,\n}\n@book{b2021,\n}\n@book{c2022,\n}\n")
        self.assertEqual(sorted(self.ids()), ["texto/refs.bib:3", "texto/refs.bib:5"])

    def test_subtitulo_nao_divide_a_entrada(self):
        nova = "* [[file:../intro.org::Parágrafo 2][Parágrafo 2]]\n** Nota\nUm.\n"
        self.escrever("texto/fontes/a2020.org", FONTE + nova)
        self.assertEqual(list(self.ids()), ["texto/fontes/a2020.org:5"])

    def test_sincronizar_recusa_o_commit_que_nao_partiu_da_base(self):
        self.corrigir_dois_paragrafos()
        indice = self.montar(self.ids()["texto/intro.org:3"])
        self.git("commit", "-q", "--allow-empty", "-m", "outra sessão")
        self.git("commit", "-qm", "grupo", env={"GIT_INDEX_FILE": indice})
        p = self.rodar("sincronizar")
        self.assertEqual(p.returncode, 1)
        self.assertIn("não partiu da base", p.stderr)
        self.assertEqual(self.git("diff", "--cached", "--name-only", "HEAD~1"), "")

    def test_montar_recusa_o_head_que_andou_durante_a_exportacao(self):
        self.corrigir_dois_paragrafos()
        outro = self.exportador.with_name("exportar-e-commitar.sh")
        outro.write_text(EXPORTADOR + f'git -C "{self.raiz}" commit -q --allow-empty -m outra\n')
        outro.chmod(0o755)
        p = self.rodar("montar", self.ids()["texto/intro.org:3"], "--exportar", str(outro))
        self.assertEqual(p.returncode, 1)
        self.assertEqual(p.stdout, "")
        self.assertIn("o HEAD andou", p.stderr)

    def com_listagem(self):
        """modelos.org puxa codigo/a.ts; o .tex commitado é o de antes."""
        self.escrever("texto/modelos.org",
                      '#+INCLUDE: "codigo/a.ts" src typescript :trecho "listagem"\n')
        self.escrever("texto/codigo/a.ts", "let a = 1;\n")
        self.escrever("texto/codigo/b.ts", "let b = 1;\n")
        self.escrever("texto/latex/modelos.tex", "velho\n")
        self.git("add", ".")
        self.git("commit", "-qm", "listagem")

    def test_trecho_so_do_codigo_reexporta_o_capitulo_que_o_puxa(self):
        self.com_listagem()
        self.escrever("texto/codigo/a.ts", "let a = 2;\n")
        indice = self.rodar("montar", self.ids()["texto/codigo/a.ts:1"],
                            "--exportar", str(self.exportador))
        self.assertEqual(indice.returncode, 0, indice.stderr)
        env = {"GIT_INDEX_FILE": indice.stdout.strip()}
        self.assertEqual(self.git("show", ":texto/codigo/a.ts", env=env), "let a = 2;\n")
        self.assertTrue(self.git("show", ":texto/latex/modelos.tex", env=env)
                        .startswith("% exportado\n"))
        self.assertEqual(self.git("show", ":texto/latex/intro.tex", env=env),
                         "% exportado\n" + INTRO)
        self.assertIn("texto/latex/modelos.tex: exportado", indice.stderr)
        self.assertNotIn("intro.tex: exportado", indice.stderr)

    def test_codigo_que_nenhum_capitulo_puxa_nao_exporta(self):
        self.com_listagem()
        self.escrever("texto/codigo/b.ts", "let b = 2;\n")
        p = self.rodar("montar", self.ids()["texto/codigo/b.ts:1"], "--exportar", "false")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertNotIn("exportado", p.stderr)

    def test_arquivo_que_nao_e_utf8_sai_com_2(self):
        (self.raiz / "texto/fig.org").write_bytes(b"\xff\xfe\n")
        p = self.rodar("listar")
        self.assertEqual(p.returncode, 2)
        self.assertIn("texto/fig.org: não é UTF-8", p.stderr)

    def test_id_que_nao_existe_sai_com_2(self):
        self.corrigir_dois_paragrafos()
        p = self.rodar("montar", "000000", "--exportar", str(self.exportador))
        self.assertEqual(p.returncode, 2)
        self.assertIn("000000", p.stderr)

    def test_exportacao_que_falha_sai_com_1(self):
        self.corrigir_dois_paragrafos()
        p = self.rodar("montar", self.ids()["texto/intro.org:3"], "--exportar", "false")
        self.assertEqual(p.returncode, 1)

    def test_exportacao_sem_o_tex_sai_com_1(self):
        self.corrigir_dois_paragrafos()
        p = self.rodar("montar", self.ids()["texto/intro.org:3"], "--exportar", "true")
        self.assertEqual(p.returncode, 1)
        self.assertIn("não escreveu o .tex de texto/intro.org", p.stderr)


if __name__ == "__main__":
    unittest.main()
