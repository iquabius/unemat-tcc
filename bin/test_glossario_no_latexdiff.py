#!/usr/bin/env python3
"""Testes do bin/glossario-no-latexdiff.py, sem o TeX Live: a descrição
mudada sai velha e nova, a igual (ou só com outros espaços) sai como está,
o verbete novo sai em azul e o que saiu fica definido, em vermelho. O
comentário, com um \\newglossaryentry, uma chave ou uma description dentro,
não conta, nem a mudança só nele, mas o % no fim da linha, que junta as
duas linhas no TeX, conta, e o \\% escapado não é comentário. O caso real
é o ae022215, com quatro descrições mudadas. Sem a
linha do \\loadglsentries{glossario}, a saída é a entrada; sem o glossário
novo, com uma chave sem par ou com o tipo do glossário, também, com um
aviso. A compilação do glossário marcado está no test_latexdiff_tcc.py.

    python3 -m unittest discover -s bin -p 'test_*.py'
"""
import contextlib
import importlib.util
import io
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import git_isolado  # noqa: F401, tira do ambiente o repositório herdado

SCRIPT = Path(__file__).with_name("glossario-no-latexdiff.py")
spec = importlib.util.spec_from_file_location("glossario", SCRIPT)
glossario = importlib.util.module_from_spec(spec)
spec.loader.exec_module(glossario)


def verbete(rotulo, descricao, nome=None):
    return ("\\newglossaryentry{%s}{name={%s}, sort={%s},\n"
            "  text={%s}, plural={%ss},\n"
            "  description={%s}}\n" % (rotulo, nome or rotulo, rotulo,
                                       rotulo, rotulo, descricao))


TEX = ("\\documentclass{article}\n"
       "\\loadglsentries{siglas}\n"
       "\\loadglsentries{glossario}  % os termos\n"
       "\\begin{document}\nx\n\\end{document}\n")


class Marcar(unittest.TestCase):
    def test_descricao_mudada_sai_velha_e_nova(self):
        velho = verbete("nucleo", "As sete interfaces \\cite[p.~1]{a}.")
        novo = verbete("nucleo", "As cinco interfaces \\cite[p.~1]{a}.")
        saida = glossario.marcar(velho, novo)
        self.assertIn("description={\\DIFglsdel{As sete interfaces "
                      "\\cite[p.~1]{a}.} \\DIFglsadd{As cinco interfaces "
                      "\\cite[p.~1]{a}.}}", saida)
        self.assertIn("name={nucleo}", saida)

    def test_descricao_igual_sai_como_esta(self):
        velho = verbete("a", "Um {texto} com chaves.") + verbete("b", "Dois.")
        novo = verbete("a", "Um {texto}\n  com chaves.") + verbete("b", "Dois.")
        self.assertEqual(glossario.marcar(velho, novo), novo)

    def test_so_o_nome_mudado_nao_marca(self):
        velho = verbete("a", "Igual.", nome="velho")
        novo = verbete("a", "Igual.", nome="novo")
        self.assertEqual(glossario.marcar(velho, novo), novo)

    def test_verbete_novo_sai_em_azul(self):
        novo = verbete("a", "Um.") + verbete("b", "Dois.")
        saida = glossario.marcar(verbete("a", "Um."), novo)
        self.assertIn("description={\\DIFglsadd{Dois.}}", saida)
        self.assertNotIn("DIFglsdel", saida)

    def test_verbete_que_saiu_fica_definido_em_vermelho(self):
        velho = verbete("a", "Um.") + verbete("b", "Dois.")
        saida = glossario.marcar(velho, verbete("a", "Um."))
        self.assertIn("\\newglossaryentry{b}", saida)
        self.assertIn("description={\\DIFglsdel{Dois.}}", saida)

    def test_comentario_com_chave_nao_fecha_o_verbete(self):
        velho = verbete("a", "Um % chave } no comentario\n fim.")
        novo = verbete("a", "Outro % chave } no comentario\n fim.")
        saida = glossario.marcar(velho, novo)
        self.assertIn("\\DIFglsadd{Outro % chave } no comentario\n fim.}",
                      saida)

    def test_comentario_entre_os_campos_nao_desvia_a_descricao(self):
        def com_comentario(descricao):
            return ("\\newglossaryentry{a}{name={A}, % } description={falsa}\n"
                    "  description={" + descricao + "}}\n")
        saida = glossario.marcar(com_comentario("Velha."),
                                 com_comentario("Nova."))
        self.assertIn("description={\\DIFglsdel{Velha.} \\DIFglsadd{Nova.}}",
                      saida)
        self.assertIn("% } description={falsa}", saida)

    def test_verbete_comentado_nao_conta(self):
        cabecalho = "% \\newglossaryentry{a}{ sem fechar\n% \\newglossaryentry{b}{x}\n"
        velho = cabecalho + verbete("a", "Um.")
        novo = cabecalho + verbete("a", "Dois.")
        saida = glossario.marcar(velho, novo)
        self.assertTrue(saida.startswith(cabecalho))
        self.assertIn("\\DIFglsdel{Um.} \\DIFglsadd{Dois.}", saida)
        self.assertNotIn("verbete que saiu", saida)

    def test_porcento_no_fim_da_linha_junta_as_linhas(self):
        # No TeX, "inter%" e "face" na linha de baixo dão "interface".
        velho = verbete("a", "inter%\n  face.")
        novo = verbete("a", "inter face.")
        self.assertIn("\\DIFglsdel{inter%\n  face.} \\DIFglsadd{inter face.}",
                      glossario.marcar(velho, novo))

    def test_so_o_comentario_mudado_nao_marca(self):
        velho = verbete("a", "Um. % nota velha\n")
        novo = verbete("a", "Um. % nota nova\n")
        self.assertEqual(glossario.marcar(velho, novo), novo)

    def test_porcento_escapado_nao_e_comentario(self):
        velho = verbete("a", "Cem \\% e um.")
        novo = verbete("a", "Cem \\% e dois.")
        self.assertIn("\\DIFglsdel{Cem \\% e um.} \\DIFglsadd{Cem \\% e dois.}",
                      glossario.marcar(velho, novo))


def do_git(ref):
    """O texto/latex/glossario.tex de ref, ou None fora do repositório."""
    r = subprocess.run(["git", "-C", str(SCRIPT.parent), "show",
                        f"{ref}:texto/latex/glossario.tex"],
                       capture_output=True)
    return r.stdout.decode("utf-8") if r.returncode == 0 else None


class CasoReal(unittest.TestCase):
    """O ae022215 muda a descrição de quatro verbetes do glossário."""

    def test_marca_so_os_quatro_verbetes(self):
        velho, novo = do_git("ae022215^"), do_git("ae022215")
        if velho is None or novo is None:
            self.skipTest("sem o ae022215 no repositório")
        saida = glossario.marcar(velho, novo)
        marcados = re.findall(r"\\newglossaryentry\{([^}]*)\}[^\n]*\n"
                              r"[^\n]*\n  description=\{\\DIFglsdel", saida)
        self.assertEqual(sorted(marcados),
                         ["benchmark", "entorno", "nucleo", "rodada"])
        self.assertEqual(saida.count("\\DIFglsadd{"), 4)
        self.assertEqual(len(glossario.verbetes(saida)),
                         len(glossario.verbetes(novo)))


class Filtrar(unittest.TestCase):
    def test_troca_a_linha_pelos_verbetes(self):
        saida = glossario.filtrar(TEX, verbete("a", "Um."),
                                  verbete("a", "Dois."))
        self.assertNotIn("\\loadglsentries{glossario}", saida)
        self.assertIn("\\loadglsentries{siglas}\n", saida)
        self.assertIn("\\DeclareRobustCommand{\\DIFglsadd}", saida)
        self.assertIn("\\DIFglsdel{Um.} \\DIFglsadd{Dois.}", saida)
        self.assertIn("%DIF FIM DO GLOSSARIO\n\\begin{document}", saida)

    def test_sem_glossario_velho_tudo_e_novo(self):
        saida = glossario.filtrar(TEX, None, verbete("a", "Um."))
        self.assertIn("description={\\DIFglsadd{Um.}}", saida)

    def test_sem_a_linha_ou_sem_o_novo_sai_a_entrada(self):
        sem_linha = TEX.replace("\\loadglsentries{glossario}  % os termos\n",
                                "")
        self.assertEqual(glossario.filtrar(sem_linha, "", verbete("a", "U.")),
                         sem_linha)
        with contextlib.redirect_stderr(io.StringIO()) as erros:
            self.assertEqual(glossario.filtrar(TEX, verbete("a", "U."), None),
                             TEX)
        self.assertIn("sem o glossario.tex", erros.getvalue())

    def test_linha_final_sem_quebra(self):
        tex = "\\documentclass{article}\n\\loadglsentries{glossario}"
        saida = glossario.filtrar(tex, None, verbete("a", "Um."))
        self.assertTrue(saida.endswith("%DIF FIM DO GLOSSARIO\n"))
        self.assertIn("\\documentclass{article}\n%DIF GLOSSARIO", saida)

    def test_chave_sem_par_sai_a_entrada_com_aviso(self):
        with tempfile.TemporaryDirectory() as d:
            novo = os.path.join(d, "glossario.tex")
            Path(novo).write_text("\\newglossaryentry{a}{name={A},\n",
                                  encoding="utf-8")
            r = subprocess.run([sys.executable, str(SCRIPT), novo, novo],
                               input=TEX, capture_output=True, text=True,
                               check=True)
        self.assertEqual(r.stdout, TEX)
        self.assertIn("chave sem fechar", r.stderr)

    def test_sem_o_novo_avisa(self):
        r = subprocess.run([sys.executable, str(SCRIPT), "/nao/ha.tex",
                            "/nao/ha.tex"], input=TEX, capture_output=True,
                           text=True, check=True)
        self.assertEqual(r.stdout, TEX)
        self.assertIn("sem o glossario.tex do lado novo", r.stderr)

    def test_linha_recuada_tambem_se_troca(self):
        recuado = TEX.replace("\\loadglsentries{glossario}",
                              "  \\loadglsentries{glossario}")
        saida = glossario.filtrar(recuado, None, verbete("a", "Um."))
        self.assertNotIn("\\loadglsentries{glossario}", saida)

    def test_com_o_tipo_fica_e_avisa(self):
        com_tipo = TEX.replace("{glossario}", "[main]{glossario}")
        with tempfile.TemporaryDirectory() as d:
            novo = os.path.join(d, "glossario.tex")
            Path(novo).write_text(verbete("a", "Um."), encoding="utf-8")
            r = subprocess.run([sys.executable, str(SCRIPT), novo, novo],
                               input=com_tipo, capture_output=True, text=True,
                               check=True)
        self.assertEqual(r.stdout, com_tipo)
        self.assertIn("tipo do glossário", r.stderr)

    def test_pela_linha_de_comando(self):
        with tempfile.TemporaryDirectory() as d:
            novo = os.path.join(d, "glossario.tex")
            Path(novo).write_text(verbete("a", "Um."), encoding="utf-8")
            saida = subprocess.run(
                [sys.executable, str(SCRIPT), os.path.join(d, "nao-ha.tex"),
                 novo], input=TEX, capture_output=True, text=True,
                check=True).stdout
        self.assertIn("description={\\DIFglsadd{Um.}}", saida)


if __name__ == "__main__":
    unittest.main()
