#!/usr/bin/env python3
"""Testes das listagens por #+INCLUDE (bin/listagens-org.el), exportando um Org
de verdade com o ox-latex; sem Emacs, saem pulados.

    python3 -m unittest discover -s bin -p 'test_listagens_org.py'
"""
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import git_isolado  # noqa: F401, tira do ambiente o repositório herdado

EL = Path(__file__).resolve().parent / "listagens-org.el"

if shutil.which("emacs"):
    EMACS = ["emacs"]
elif shutil.which("distrobox-host-exec") and subprocess.run(
        ["distrobox-host-exec", "bash", "-lc", "command -v emacs"],
        capture_output=True).returncode == 0:
    EMACS = ["distrobox-host-exec", "emacs"]
else:
    EMACS = None

CODIGO = """\
declare const botao: HTMLButtonElement;

// #region clique
let valor = 0;
botao.addEventListener("click", () => {
  valor = valor + 1;
});
// #endregion clique

function f() {
  /* #region dentro */
  if (valor > 0) {
    return 1;
  }
  /* #endregion dentro */
}

// #region cliques
outro();
// #endregion cliques
"""

# As opções do .dir-locals.el que mudam o bloco exportado.
OPCOES = """(setq org-latex-src-block-backend 'minted
      org-latex-prefer-user-labels t
      org-latex-caption-above '(src-block))"""


@unittest.skipUnless(EMACS, "sem Emacs")
class Base(unittest.TestCase):
    def setUp(self):
        # Na pasta de usuário, que o host e o container enxergam igual.
        cache = Path.home() / ".cache"
        cache.mkdir(exist_ok=True)
        tmp = tempfile.TemporaryDirectory(dir=cache, prefix="listagens-")
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        (self.tmp / "texto" / "codigo").mkdir(parents=True)
        (self.tmp / "texto" / "codigo" / "contador.ts").write_text(CODIGO)

    def exportar(self, org):
        """Exporta texto/teste.org e devolve (returncode, .tex, stderr)."""
        f = self.tmp / "texto" / "teste.org"
        tex = self.tmp / "teste.tex"
        f.write_text(org)
        r = subprocess.run(
            [*EMACS, "-Q", "--batch", "-l", str(EL), "--eval",
             f"""(progn (require 'ox-latex) {OPCOES}
                   (find-file "{f}")
                   (org-export-to-file 'latex "{tex}" nil nil nil t))"""],
            capture_output=True, text=True)
        return r.returncode, tex.read_text() if tex.exists() else "", r.stderr


def include(trecho, acima=""):
    return (f"* T\n\n  {acima}#+INCLUDE: \"codigo/contador.ts\" src typescript"
            f" :trecho \"{trecho}\"\n")


class Trecho(Base):
    def test_recorta_entre_os_marcadores(self):
        rc, tex, err = self.exportar(include("clique"))
        self.assertEqual(rc, 0, err)
        self.assertIn('let valor = 0;\nbotao.addEventListener("click", () => {\n'
                      "  valor = valor + 1;\n});\n\\end{minted}", tex)
        self.assertNotIn("region", tex)
        self.assertNotIn("declare", tex)

    def test_tira_a_indentacao_comum_e_aceita_bloco_de_comentario(self):
        rc, tex, err = self.exportar(include("dentro"))
        self.assertEqual(rc, 0, err)
        self.assertIn("\nif (valor > 0) {\n  return 1;\n}\n\\end{minted}", tex)

    def test_nome_nao_casa_com_prefixo_de_outro(self):
        rc, tex, err = self.exportar(include("cliques"))
        self.assertEqual(rc, 0, err)
        self.assertIn("outro();", tex)
        self.assertNotIn("valor", tex)

    def test_caption_e_name_passam_ao_bloco(self):
        rc, tex, err = self.exportar(
            "* T\n\n  #+CAPTION: O clique.\n  #+NAME: code:clique\n"
            + include("clique").split("\n\n", 1)[1])
        self.assertEqual(rc, 0, err)
        self.assertIn("\\caption{\\label{code:clique}O clique.}", tex)

    def test_trecho_que_falta_interrompe(self):
        rc, tex, err = self.exportar(include("nenhum"))
        self.assertNotEqual(rc, 0)
        self.assertIn('trecho "nenhum" não encontrado', err)

    def test_trecho_repetido_interrompe(self):
        codigo = self.tmp / "texto" / "codigo" / "contador.ts"
        codigo.write_text(CODIGO + "// #region clique\nx;\n// #endregion clique\n")
        rc, tex, err = self.exportar(include("clique"))
        self.assertNotEqual(rc, 0)
        self.assertIn('trecho "clique" repetido', err)

    def test_trecho_vazio_interrompe(self):
        codigo = self.tmp / "texto" / "codigo" / "contador.ts"
        codigo.write_text("// #region v\n// #endregion v\n")
        rc, tex, err = self.exportar(include("v"))
        self.assertNotEqual(rc, 0)
        self.assertIn('trecho "v" vazio', err)

    def test_caminho_sem_aspas_interrompe(self):
        rc, tex, err = self.exportar(
            '* T\n\n  #+INCLUDE: codigo/contador.ts src typescript :trecho "clique"\n')
        self.assertNotEqual(rc, 0)
        self.assertIn("vão entre aspas", err)

    def test_trecho_com_lines_interrompe(self):
        rc, tex, err = self.exportar(include("clique").replace(
            " :trecho", ' :lines "1-2" :trecho'))
        self.assertNotEqual(rc, 0)
        self.assertIn(":trecho e :lines", err)

    def test_include_citado_num_bloco_fica_como_esta(self):
        # Sem o gancho, o Org exporta a linha como texto do bloco; o arquivo
        # citado nem existe.
        rc, tex, err = self.exportar(
            "* T\n\n  #+begin_example\n"
            '  #+INCLUDE: "nada.ts" src typescript :trecho "x"\n'
            "  #+end_example\n")
        self.assertEqual(rc, 0, err)
        self.assertIn(':trecho "x"', tex)

    def test_include_sob_titulo_comment_fica_como_esta(self):
        # O Org não exporta a seção COMMENT nem expande o include dela.
        rc, tex, err = self.exportar(
            "* T\n\n  Texto.\n\n* COMMENT Rascunho\n\n"
            '  #+INCLUDE: "nada.ts" src typescript :trecho "x"\n')
        self.assertEqual(rc, 0, err)
        self.assertIn("Texto.", tex)
        self.assertNotIn("Rascunho", tex)

    def test_arquivo_que_falta_interrompe(self):
        rc, tex, err = self.exportar(include("clique").replace("contador", "outro"))
        self.assertNotEqual(rc, 0)
        self.assertIn("não existe", err)


class Fonte(Base):
    def test_fonte_entra_antes_do_fim_do_listing(self):
        rc, tex, err = self.exportar(
            "* T\n\n  #+CAPTION: O clique.\n  #+NAME: code:clique\n"
            '  #+ATTR_LATEX: :fonte "elaborado pelo autor."\n'
            + include("clique").split("\n\n", 1)[1])
        self.assertEqual(rc, 0, err)
        self.assertIn("\\end{minted}\n{\\centering\\small Fonte: elaborado pelo"
                      " autor.\\par}\n\\end{listing}", tex)

    def test_bloco_sem_fonte_fica_como_o_ox_latex_faz(self):
        rc, tex, err = self.exportar(
            "* T\n\n  #+CAPTION: O clique.\n"
            + include("clique").split("\n\n", 1)[1])
        self.assertEqual(rc, 0, err)
        self.assertIn("\\end{minted}\n\\end{listing}", tex)
        self.assertNotIn("Fonte", tex)

    def test_fonte_sem_legenda_interrompe(self):
        rc, tex, err = self.exportar(
            include("clique", '#+ATTR_LATEX: :fonte "x."\n  '))
        self.assertNotEqual(rc, 0)
        self.assertIn("sem legenda", err)


class DirLocals(Base):
    """O .dir-locals.el de verdade carrega o listagens-org.el da árvore."""

    def test_exporta_com_trecho_e_fonte_sem_carregar_a_mao(self):
        shutil.copy2(EL.parent.parent / ".dir-locals.el", self.tmp)
        (self.tmp / "bin").mkdir()
        shutil.copy2(EL, self.tmp / "bin")
        f = self.tmp / "texto" / "teste.org"
        tex = self.tmp / "teste.tex"
        f.write_text("* T\n\n  #+CAPTION: O clique.\n"
                     '  #+ATTR_LATEX: :fonte "elaborado pelo autor."\n'
                     + include("clique").split("\n\n", 1)[1])
        r = subprocess.run(
            [*EMACS, "-Q", "--batch", "--eval",
             f"""(progn (require 'ox-latex) (setq enable-local-variables :all)
                   (find-file "{f}")
                   (org-export-to-file 'latex "{tex}" nil nil nil t))"""],
            capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        saida = tex.read_text()
        self.assertIn("Fonte: elaborado pelo autor.", saida)
        self.assertNotIn("declare", saida)


if __name__ == "__main__":
    unittest.main()
