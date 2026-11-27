#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Testes do bin/glossario-no-latexdiff.py, sem o TeX Live: a descrição
mudada sai velha e nova, com o trecho igual no tom claro e as palavras
que só um lado tem no forte, o comando com os argumentos como uma palavra;
a igual (ou só com outros espaços) sai como está, o verbete novo sai no
tom forte e o que saiu fica definido, no forte do vermelho. O
comentário, com um \\newglossaryentry, uma chave ou uma description dentro,
não conta, nem a mudança só nele, mas o % no fim da linha, que junta as
duas linhas no TeX, conta, e o \\% escapado não é comentário. O caso real
é o acf67caf, com quatro descrições mudadas. Sem a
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


def lado(nome, *corridas):
    """\\DIFgls<nome>{...} com as corridas, cada uma "=texto" (igual nos dois
    lados, tom claro) ou "+texto" (só deste lado, tom forte)."""
    tipo = {"=": "igual", "+": "mudou"}
    return "\\DIFgls%s{%s}" % (nome, "".join(
        "\\DIFgls%s%s{%s}" % (nome, tipo[c[0]], c[1:]) for c in corridas))


def troca(velha, nova, rotulo="a"):
    """A descrição que muda inteira: a velha, o recuo e a nova, sem trecho
    igual."""
    return (lado("del", "+" + velha) + "\\DIFglsrecuo{%s}" % rotulo
            + lado("add", "+" + nova))


TEX = ("\\documentclass{article}\n"
       "\\loadglsentries{siglas}\n"
       "\\loadglsentries{glossario}  % os termos\n"
       "\\begin{document}\nx\n\\end{document}\n")


class Marcar(unittest.TestCase):
    def test_descricao_mudada_sai_velha_e_nova(self):
        velho = verbete("nucleo", "As sete interfaces \\cite[p.~1]{a}.")
        novo = verbete("nucleo", "As cinco interfaces \\cite[p.~1]{a}.")
        saida = glossario.marcar(velho, novo)
        self.assertIn("description={"
                      + lado("del", "=As ", "+sete",
                             "= interfaces \\cite[p.~1]{a}.")
                      + "\\DIFglsrecuo{nucleo}"
                      + lado("add", "=As ", "+cinco",
                             "= interfaces \\cite[p.~1]{a}.") + "}", saida)
        self.assertIn("name={nucleo}", saida)

    def test_comando_com_argumentos_e_uma_palavra(self):
        # O espaço dentro do colchete não divide o \cites, e a chave do
        # argumento, com espaço dentro, vai junto do comando.
        cites = "\\cites[p.~1, 4 e 5]{a}[p.~2]{b}"
        velho = verbete("a", "Os eixos " + cites + ".")
        novo = verbete("a", "Os dois eixos " + cites + ". \\emph{Fim de} tudo.")
        saida = glossario.marcar(velho, novo)
        self.assertIn(lado("del", "=Os eixos " + cites + "."), saida)
        self.assertIn(lado("add", "=Os ", "+dois", "= eixos " + cites + ". ",
                           "+\\emph{Fim de} tudo."), saida)
        self.assertEqual(glossario.palavras("a \\x[b c]{d e}. {f g} h"),
                         ["a", "\\x[b c]{d e}.", "{f g}", "h"])
        # O comando no meio da palavra também leva o colchete.
        self.assertEqual(glossario.palavras("(\\cite[p. 1]{a}) x~\\cite[p. 2]{b}."),
                         ["(\\cite[p. 1]{a})", "x~\\cite[p. 2]{b}."])
        # O espaço entre o comando e o argumento não os separa.
        self.assertEqual(glossario.palavras("Um \\emph {texto velho}. \\par Dois"),
                         ["Um", "\\emph {texto velho}.", "\\par", "Dois"])
        # A forma estrelada também leva os argumentos.
        self.assertEqual(glossario.palavras("a \\cite*[p. 1]{b} c"),
                         ["a", "\\cite*[p. 1]{b}", "c"])
        # O colchete que não segue um comando é texto.
        self.assertEqual(glossario.palavras("[a b] \\% [c"), ["[a", "b]", "\\%", "[c"])
        # A chave no colchete o esconde, e o \] não o fecha.
        self.assertEqual(glossario.palavras("a \\cite[{x]y} z]{b} c \\x[d \\] e]{f} g"),
                         ["a", "\\cite[{x]y} z]{b}", "c", "\\x[d \\] e]{f}", "g"])
        # O colchete sem fecho vai até o fim do texto.
        self.assertEqual(glossario.palavras("a \\cite[p. 1"), ["a", "\\cite[p. 1"])

    def test_comando_que_a_marca_nao_divide_marca_inteira(self):
        # O ambiente partido deixaria a matemática aberta; a declaração
        # perderia o efeito depois da primeira marca; o argumento sem
        # chaves sairia separado do comando.
        for antes, depois in (
                ("O valor \\begin{math}x + y\\end{math}.",
                 "O valor \\begin{math}x - y\\end{math}."),
                ("Texto \\itshape palavra antiga final.",
                 "Texto \\itshape palavra nova final."),
                ("Cor \\color{red} antiga.", "Cor \\color{red} nova."),
                ("o a~\\emph b c", "o a~\\emph d c"),
                ("Ver \\cite[p. 1] b c.", "Ver \\cite[p. 1] b d."),
                ("Ver \\href{u} b c.", "Ver \\href{u} b d."),
                ("Um \\' a b.", "Um \\' a c."),
                ("Um \\'a b.", "Um \\'a c."),
                ("a \\\\ [2pt] b", "a \\\\ [3pt] b"),
                ("a \\\\* [2pt] b", "a \\\\* [3pt] b"),
                ("Texto antigo\\ ", "Texto novo\\ ")):
            self.assertEqual(glossario.comparar(antes, depois),
                             ("\\DIFglsdelmudou{%s}" % antes,
                              "\\DIFglsaddmudou{%s}" % depois))
        # O \ (barra e espaço) no fim, também com a quebra de linha no lugar
        # do espaço, guarda o espaço: sem ele, a barra escaparia a chave.
        self.assertEqual(glossario.comparar("Texto antigo\\\n", "Texto novo\\\n"),
                         ("\\DIFglsdelmudou{Texto antigo\\ }",
                          "\\DIFglsaddmudou{Texto novo\\ }"))
        # Basta um dos lados: o outro também sai inteiro.
        self.assertEqual(glossario.comparar("Um \\emph{a}.", "Um \\itshape a."),
                         ("\\DIFglsdelmudou{Um \\emph{a}.}",
                          "\\DIFglsaddmudou{Um \\itshape a.}"))
        # Os sem argumento que só imprimem não impedem a marca por palavra.
        _, depois = glossario.comparar("Um \\ldots{} dois. \\par Tres",
                                       "Um \\ldots{} quatro. \\par Tres")
        self.assertIn("\\DIFglsaddmudou{quatro.}", depois)
        # Nem os de um símbolo que só imprimem ou dão o espaço fino.
        _, depois = glossario.comparar("10\\% de a\\,b c", "10\\% de a\\,b d")
        self.assertIn("\\DIFglsaddmudou{d}", depois)

    def test_formula_e_uma_palavra(self):
        # O realce fechado no meio da fórmula deixaria a matemática aberta.
        self.assertEqual(glossario.palavras("O valor $x + y$. E \\(a \\$ b\\) $$c d$$ fim"),
                         ["O", "valor", "$x + y$.", "E", "\\(a \\$ b\\)", "$$c d$$", "fim"])
        saida = glossario.marcar(verbete("a", "O valor $x + y$."),
                                 verbete("a", "O valor $x - y$."))
        self.assertIn(lado("del", "=O valor ", "+$x + y$."), saida)

    def test_linha_em_branco_fica_como_par(self):
        saida = glossario.marcar(verbete("a", "Um.\n\nDois."),
                                 verbete("a", "Um.\n\nTres."))
        self.assertIn(lado("del", "=Um. \\par ", "+Dois."), saida)

    def test_lido_como_o_tex(self):
        # O comando antes do comentário não se emenda à linha de baixo; o
        # comentário antes da linha vazia não tira o \par; o espaço não
        # separável não é um espaço que o TeX junte.
        nbsp = chr(0xA0)
        self.assertEqual(glossario.lido("Texto.\\par% nota\nOutro."),
                         "Texto.\\par Outro.")
        self.assertEqual(glossario.lido("a%\n\nb c"), "a \\par b c")
        self.assertFalse(glossario.mesmo("a%\n\nb c", "a b c"))
        self.assertEqual(glossario.lido("a" + nbsp + "b  c"), "a" + nbsp + "b c")
        self.assertFalse(glossario.mesmo("a" + nbsp + "b", "a b"))

    def test_descricao_igual_sai_como_esta(self):
        velho = verbete("a", "Um {texto} com chaves.") + verbete("b", "Dois.")
        novo = verbete("a", "Um {texto}\n  com chaves.") + verbete("b", "Dois.")
        self.assertEqual(glossario.marcar(velho, novo), novo)

    def test_so_o_nome_mudado_nao_marca(self):
        velho = verbete("a", "Igual.", nome="velho")
        novo = verbete("a", "Igual.", nome="novo")
        self.assertEqual(glossario.marcar(velho, novo), novo)

    def test_verbete_novo_sai_no_tom_forte(self):
        novo = verbete("a", "Um.") + verbete("b", "Dois.")
        saida = glossario.marcar(verbete("a", "Um."), novo)
        self.assertIn("description={" + lado("add", "+Dois.") + "}", saida)
        self.assertNotIn("DIFglsdel", saida)

    def test_verbete_que_saiu_fica_definido_no_tom_forte(self):
        velho = verbete("a", "Um.") + verbete("b", "Dois.")
        saida = glossario.marcar(velho, verbete("a", "Um."))
        self.assertIn("\\newglossaryentry{b}", saida)
        self.assertIn("description={" + lado("del", "+Dois.") + "}", saida)

    def test_comentario_com_chave_nao_fecha_o_verbete(self):
        velho = verbete("a", "Um % chave } no comentario\n fim.")
        novo = verbete("a", "Outro % chave } no comentario\n fim.")
        saida = glossario.marcar(velho, novo)
        # A descrição marcada sai como o TeX a lê, sem o comentário.
        self.assertIn(lado("add", "+Outro", "= fim.") + "}}", saida)

    def test_comentario_entre_os_campos_nao_desvia_a_descricao(self):
        def com_comentario(descricao):
            return ("\\newglossaryentry{a}{name={A}, % } description={falsa}\n"
                    "  description={" + descricao + "}}\n")
        saida = glossario.marcar(com_comentario("Velha."),
                                 com_comentario("Nova."))
        self.assertIn("description={" + troca("Velha.", "Nova.") + "}", saida)
        self.assertIn("% } description={falsa}", saida)

    def test_verbete_comentado_nao_conta(self):
        cabecalho = "% \\newglossaryentry{a}{ sem fechar\n% \\newglossaryentry{b}{x}\n"
        velho = cabecalho + verbete("a", "Um.")
        novo = cabecalho + verbete("a", "Dois.")
        saida = glossario.marcar(velho, novo)
        self.assertTrue(saida.startswith(cabecalho))
        self.assertIn(troca("Um.", "Dois."), saida)
        self.assertNotIn("verbete que saiu", saida)

    def test_porcento_no_fim_da_linha_junta_as_linhas(self):
        # No TeX, "inter%" e "face" na linha de baixo dão "interface".
        velho = verbete("a", "inter%\n  face.")
        novo = verbete("a", "inter face.")
        self.assertIn(troca("interface.", "inter face."),
                      glossario.marcar(velho, novo))

    def test_so_o_comentario_mudado_nao_marca(self):
        velho = verbete("a", "Um. % nota velha\n")
        novo = verbete("a", "Um. % nota nova\n")
        self.assertEqual(glossario.marcar(velho, novo), novo)

    def test_porcento_escapado_nao_e_comentario(self):
        velho = verbete("a", "Cem \\% e um.")
        novo = verbete("a", "Cem \\% e dois.")
        self.assertIn(lado("del", "=Cem \\% e ", "+um.") + "\\DIFglsrecuo{a}"
                      + lado("add", "=Cem \\% e ", "+dois."),
                      glossario.marcar(velho, novo))

    def test_o_que_saiu_ganha_o_difglssaiu(self):
        saida = glossario.marcar(verbete("x", "Sai.", "X"), "")
        self.assertIn("\\DIFglssaiu{x}", saida)


def do_git(ref):
    """O texto/latex/glossario.tex de ref, ou None fora do repositório."""
    r = subprocess.run(["git", "-C", str(SCRIPT.parent), "show",
                        f"{ref}:texto/latex/glossario.tex"],
                       capture_output=True)
    return r.stdout.decode("utf-8") if r.returncode == 0 else None


class CasoReal(unittest.TestCase):
    """O acf67caf muda a descrição de quatro verbetes do glossário."""

    def test_marca_so_os_quatro_verbetes(self):
        velho, novo = do_git("acf67caf^"), do_git("acf67caf")
        if velho is None or novo is None:
            self.skipTest("sem o acf67caf no repositório")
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
        self.assertIn(troca("Um.", "Dois."), saida)
        self.assertIn("%DIF FIM DO GLOSSARIO\n\\begin{document}", saida)

    def test_sem_glossario_velho_tudo_e_novo(self):
        saida = glossario.filtrar(TEX, None, verbete("a", "Um."))
        self.assertIn("description={" + lado("add", "+Um.") + "}", saida)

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
        r = subprocess.run([sys.executable, str(SCRIPT), "/nao/glossario.tex",
                            "/nao/glossario.tex"], input=TEX,
                           capture_output=True,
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
        self.assertIn("description={" + lado("add", "+Um.") + "}", saida)


class Siglas(unittest.TestCase):
    """O siglas.tex, no mesmo filtro: a linha dele se troca como a do
    glossário, e as macros saem uma vez, antes do primeiro bloco."""

    def test_sigla_nova_marcada_e_macros_uma_vez_antes(self):
        saida = glossario.filtrar_todos(TEX, [
            ("glossario", verbete("a", "Um."), verbete("a", "Dois.")),
            ("siglas", verbete("s", "Velha."),
             verbete("s", "Velha.") + verbete("diel", "Nova.")),
        ])
        self.assertNotIn("\\loadglsentries{siglas}", saida)
        self.assertNotIn("\\loadglsentries{glossario}", saida)
        self.assertIn("description={" + lado("add", "+Nova.") + "}", saida)
        self.assertIn(troca("Um.", "Dois."), saida)
        self.assertEqual(saida.count("\\newlength{\\DIFglsrecuolargura}"), 1)
        self.assertLess(saida.index("%DIF GLOSSARIO"),
                        saida.index("\\newglossaryentry{s}"))
        self.assertIn("%DIF FIM DE siglas.tex\n", saida)
        self.assertIn("%DIF FIM DO GLOSSARIO\n\\begin{document}", saida)

    def test_sigla_que_entra_ou_sai_inteira_marca_o_nome(self):
        velho = verbete("s", "Fica.", "S") + verbete("x", "Sai.", "X")
        novo = verbete("s", "Fica mais.", "S") + verbete("n", "Entra.", "N")
        saida = glossario.marcar(velho, novo)
        self.assertIn("name={" + lado("add", "+N") + "}", saida)
        self.assertIn("name={" + lado("del", "+X") + "}", saida)
        self.assertIn("name={S}", saida)
        self.assertIn("description={" + lado("add", "+Entra.") + "}", saida)
        self.assertIn("description={" + lado("del", "+Sai.") + "}", saida)

    def test_rotulo_que_muda_de_lista_se_define_uma_vez(self):
        saida = glossario.filtrar_todos(TEX, [
            ("glossario", verbete("n", "Termo."), ""),
            ("siglas", "", verbete("n", "Sigla.", "N")),
        ])
        self.assertEqual(saida.count("\\newglossaryentry{n}"), 1)
        self.assertNotIn("\\DIFglssaiu{n}", saida)
        self.assertIn("name={" + lado("add", "+N") + "}", saida)

    def test_sem_text_ou_sort_o_nome_fica_sem_marca(self):
        # Sem o text, o glossaries usa o name no texto; sem o sort, na ordem.
        sem_text = "\\newglossaryentry{n}{name={N}, sort={n},\n  description={E.}}\n"
        sem_sort = "\\newglossaryentry{m}{name={M}, text={M},\n  description={F.}}\n"
        saida = glossario.marcar("", sem_text + sem_sort)
        self.assertIn("name={N}", saida)
        self.assertIn("name={M}", saida)
        self.assertIn("description={" + lado("add", "+E.") + "}", saida)

    def test_so_o_glossario_trocado_leva_as_macros(self):
        saida = glossario.filtrar_todos(TEX, [
            ("siglas", verbete("s", "X."), None),
            ("glossario", None, verbete("a", "Um.")),
        ])
        self.assertIn("\\loadglsentries{siglas}\n%DIF GLOSSARIO", saida)

    def test_pela_linha_de_comando(self):
        with tempfile.TemporaryDirectory() as d:
            novo = os.path.join(d, "novo")
            os.mkdir(novo)
            Path(novo, "glossario.tex").write_text(verbete("a", "Um."),
                                                   encoding="utf-8")
            Path(novo, "siglas.tex").write_text(verbete("s", "Sig."),
                                                encoding="utf-8")
            r = subprocess.run(
                [sys.executable, str(SCRIPT),
                 os.path.join(d, "glossario.tex"),
                 os.path.join(novo, "glossario.tex"),
                 os.path.join(d, "siglas.tex"),
                 os.path.join(novo, "siglas.tex")],
                input=TEX, capture_output=True, text=True, check=True)
        self.assertIn("description={" + lado("add", "+Sig.") + "}", r.stdout)
        self.assertIn("description={" + lado("add", "+Um.") + "}", r.stdout)

    def test_numero_impar_de_arquivos_recusa(self):
        r = subprocess.run([sys.executable, str(SCRIPT), "a.tex", "b.tex",
                            "c.tex"], input=TEX, capture_output=True,
                           text=True)
        self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main()
