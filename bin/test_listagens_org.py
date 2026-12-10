#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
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
        # Entre o minted e a fonte, só o fim do \listagemalvo do bloco.
        self.assertIn("\\end{minted}\n\\let\\listagemalvo\\undefined\n"
                      "\\fonte{elaborado pelo autor.}\n\\end{listing}",
                      tex)

    def test_bloco_sem_fonte_fica_como_o_ox_latex_faz(self):
        rc, tex, err = self.exportar(
            "* T\n\n  #+CAPTION: O clique.\n"
            + include("clique").split("\n\n", 1)[1])
        self.assertEqual(rc, 0, err)
        self.assertIn("\\end{minted}\n\\end{listing}", tex)
        self.assertNotIn("Fonte", tex)

    def test_palavra_com_dois_pontos_entre_as_aspas_interrompe(self):
        # O Org parte o valor nela, e o :fonte sairia cortado.
        rc, tex, err = self.exportar(
            "* T\n\n  #+CAPTION: O clique.\n"
            '  #+ATTR_LATEX: :fonte "Ver :nota aqui."\n'
            + include("clique").split("\n\n", 1)[1])
        self.assertNotEqual(rc, 0)
        self.assertIn("o :fonte tem aspas sem par", err)

    def test_trema_do_latex_nao_conta_como_aspa(self):
        rc, tex, err = self.exportar(
            "* T\n\n  #+CAPTION: O clique.\n"
            '  #+ATTR_LATEX: :fonte "adaptado de M\\"{u}ller."\n'
            + include("clique").split("\n\n", 1)[1])
        self.assertEqual(rc, 0, err)
        self.assertIn('\\fonte{adaptado de M\\"{u}ller.}\n\\end{listing}', tex)

    def test_aspa_depois_da_barra_dobrada_fecha_o_valor(self):
        # O \\ do LaTeX, a quebra de linha, antes da aspa que fecha: a
        # aspa não é a do trema.
        rc, tex, err = self.exportar(
            "* T\n\n  #+CAPTION: O clique.\n"
            '  #+ATTR_LATEX: :fonte "adaptado de X\\\\"\n'
            + include("clique").split("\n\n", 1)[1])
        self.assertEqual(rc, 0, err)
        self.assertIn('\\fonte{adaptado de X\\\\}\n\\end{listing}', tex)

    def test_fonte_sem_legenda_interrompe(self):
        rc, tex, err = self.exportar(
            include("clique", '#+ATTR_LATEX: :fonte "x."\n  '))
        self.assertNotEqual(rc, 0)
        self.assertIn("sem legenda", err)

    def test_bloco_vazio_com_fonte_sem_legenda_interrompe(self):
        # O ox-latex devolve nil para o bloco sem código, mas o :fonte sem
        # legenda nem :float t ou multicolumn para a exportação também ali.
        rc, tex, err = self.exportar(
            '* T\n\n  #+ATTR_LATEX: :fonte "x."\n'
            "  #+begin_src typescript\n  #+end_src\n\n  Fim.\n")
        self.assertNotEqual(rc, 0)
        self.assertIn("sem legenda", err)


class Corrida(Base):
    """A listagem longa demais para uma página (o módulo inteiro de uma
    implementação do núcleo) sai do float, que não quebra, pelo :float nil."""

    def exportar_corrida(self, atributos):
        return self.exportar(
            "* T\n\n  #+CAPTION: O clique.\n  #+NAME: code:clique\n"
            f"  #+ATTR_LATEX: {atributos}\n"
            + include("clique").split("\n\n", 1)[1])

    def test_float_nil_troca_o_listing_pela_listagem_corrida(self):
        rc, tex, err = self.exportar_corrida(
            ':float nil :fonte "elaborado pelo autor."')
        self.assertEqual(rc, 0, err)
        self.assertNotIn("\\begin{listing}", tex)
        self.assertIn("\\begin{listagemcorrida}\n"
                      "\\captionof{listing}{\\label{code:clique}O clique.}\n",
                      tex)
        self.assertIn("\\let\\listagemalvo\\undefined\n"
                      "\\fonte{elaborado pelo autor.}\n"
                      "\\end{listagemcorrida}", tex)

    def test_float_nil_sem_fonte_tambem_sai_corrida(self):
        rc, tex, err = self.exportar_corrida(":float nil")
        self.assertEqual(rc, 0, err)
        self.assertNotIn("\\begin{listing}", tex)
        self.assertIn("\\end{minted}\n\\let\\listagemalvo\\undefined\n"
                      "\\end{listagemcorrida}", tex)

    def test_sem_float_nil_continua_no_listing(self):
        rc, tex, err = self.exportar_corrida(':fonte "elaborado pelo autor."')
        self.assertEqual(rc, 0, err)
        self.assertIn("\\begin{listing}[htbp]", tex)
        self.assertNotIn("listagemcorrida", tex)

    def test_bloco_vazio_com_float_nil_exporta_como_o_org(self):
        # O ox-latex não exporta o bloco sem código e devolve nil, que a
        # troca pela listagem corrida não pode tratar como texto.
        rc, tex, err = self.exportar(
            "* T\n\n  #+CAPTION: O vazio.\n  #+ATTR_LATEX: :float nil\n"
            "  #+begin_src typescript\n  #+end_src\n\n  Fim.\n")
        self.assertEqual(rc, 0, err)
        self.assertIn("Fim.", tex)
        self.assertNotIn("listagemcorrida", tex)

    def test_bloco_vazio_com_float_nil_e_fonte_exporta_como_o_org(self):
        # O advice do :fonte também recebe o nil do bloco sem código.
        rc, tex, err = self.exportar(
            "* T\n\n  #+CAPTION: O vazio.\n"
            '  #+ATTR_LATEX: :float nil :fonte "elaborado pelo autor."\n'
            "  #+begin_src typescript\n  #+end_src\n\n  Fim.\n")
        self.assertEqual(rc, 0, err)
        self.assertIn("Fim.", tex)
        self.assertNotIn("listagemcorrida", tex)


def lado_a_lado(coluna_b='#+ATTR_LATEX: :coluna "Depois"\n  '):
    """O par lado a lado (escolha do autor de 2026-11-18): o clique na
    coluna (a) e o cliques, com o :linha, na (b), e a frase que cita a
    linha da (b)."""
    return ("* T\n\n  #+CAPTION: O par.\n  #+NAME: code:par\n"
            '  #+ATTR_LATEX: :fonte "elaborado pelo autor."\n'
            "  #+begin_ladoalado\n"
            '  #+NAME: code:par-a\n  #+ATTR_LATEX: :coluna "Antes"\n'
            '  #+INCLUDE: "codigo/contador.ts" src typescript :trecho "clique"\n'
            f"  #+NAME: code:par-b\n  {coluna_b}"
            '#+INCLUDE: "codigo/contador.ts" src typescript :trecho "cliques"'
            ' :linha "linha-outro" "outro();"\n'
            "  #+end_ladoalado\n\n  Veja a [[(linha-outro)]].\n")


class LadoALado(Base):
    def test_par_vira_um_listing_com_as_duas_colunas(self):
        rc, tex, err = self.exportar(lado_a_lado())
        self.assertEqual(rc, 0, err)
        # Um listing só, com a legenda do bloco; o maior trecho tem 4
        # linhas, um algarismo.
        self.assertEqual(tex.count("\\begin{listing}"), 1, tex)
        self.assertIn("\\begin{listing}[htbp]\n\\caption{\\label{code:par}O par.}\n"
                      "\\begin{ladoalado}[1]\n"
                      "\\colunadecodigo[code:par-a]{Antes}\n"
                      "\\def\\listagemalvo{code:par-a}%\n\\begin{minted}", tex)
        # O \let numa linha própria: colado ao \end{minted}, ele para a
        # compilação.
        self.assertNotIn("\\end{minted}\\let", tex)
        self.assertIn("\\end{minted}\n\\let\\listagemalvo\\undefined\n"
                      "\\colunadecodigo[code:par-b]{Depois}\n"
                      "\\def\\listagemalvo{code:par-b}%\n\\begin{minted}", tex)
        self.assertIn("\\let\\listagemalvo\\undefined\n\\end{ladoalado}\n"
                      "\\fonte{elaborado pelo autor.}\n\\end{listing}", tex)
        # A coluna não leva \label nem legenda próprios: o rótulo dela é o
        # do \colunadecodigo, que imprime "N(b)".
        self.assertEqual(tex.count("\\label{code:par-b}"), 0, tex)
        self.assertIn("\\linhadocodigo{code:par-b}{1}", tex)

    def test_largura_passa_ao_ladoalado(self):
        # A largura da coluna (a), em caracteres, vai no segundo argumento
        # opcional, depois dos algarismos.
        rc, tex, err = self.exportar(lado_a_lado().replace(
            '"elaborado pelo autor."\n', '"elaborado pelo autor." :largura 34\n'))
        self.assertEqual(rc, 0, err)
        self.assertIn("\\begin{ladoalado}[1][34]\n", tex)

    def test_largura_entre_aspas_passa_sem_elas(self):
        rc, tex, err = self.exportar(lado_a_lado().replace(
            '"elaborado pelo autor."\n', '"elaborado pelo autor." :largura "34"\n'))
        self.assertEqual(rc, 0, err)
        self.assertIn("\\begin{ladoalado}[1][34]\n", tex)

    def test_largura_entre_as_aspas_do_fonte_ou_do_coluna_interrompe(self):
        # Sem a conferência, o :fonte saía cortado, \fonte{"Exemplo}, ou a
        # exportação parava pelo :largura, que não é um número.
        for de, para, chave in (
                ('"elaborado pelo autor."', '"Exemplo :largura em texto."', ":fonte"),
                ('"elaborado pelo autor."', '"Exemplo :largura 34"', ":fonte"),
                (':coluna "Antes"', ':coluna "Antes :largura 34"', ":coluna")):
            with self.subTest(para=para):
                rc, tex, err = self.exportar(lado_a_lado().replace(de, para))
                self.assertNotEqual(rc, 0)
                self.assertIn(f"o {chave} tem aspas sem par", err)

    def test_largura_que_nao_e_inteiro_positivo_interrompe(self):
        # O :largura sem valor também, que o Org lê como nil.
        for valor in ("0.4", "0", "034", ""):
            with self.subTest(valor=valor):
                rc, tex, err = self.exportar(lado_a_lado().replace(
                    '"elaborado pelo autor."\n',
                    f'"elaborado pelo autor." :largura {valor}\n'))
                self.assertNotEqual(rc, 0)
                self.assertIn("número inteiro de caracteres", err)

    def test_coluna_fora_do_par_interrompe(self):
        rc, tex, err = self.exportar(
            include("clique", '#+ATTR_LATEX: :coluna "Antes"\n  '))
        self.assertNotEqual(rc, 0)
        self.assertIn(":coluna fora de um ladoalado", err)

    def test_par_sem_duas_colunas_interrompe(self):
        rc, tex, err = self.exportar(lado_a_lado(coluna_b=""))
        self.assertNotEqual(rc, 0)
        self.assertIn("duas colunas", err)

    def test_par_sem_legenda_interrompe(self):
        rc, tex, err = self.exportar(lado_a_lado().replace("  #+CAPTION: O par.\n", ""))
        self.assertNotEqual(rc, 0)
        self.assertIn("precisa de #+CAPTION", err)

    def test_coluna_com_legenda_interrompe(self):
        # A legenda é a do Código do par: a da coluna abriria um listing
        # dentro da minipage dela.
        rc, tex, err = self.exportar(lado_a_lado(
            coluna_b='#+CAPTION: Outra.\n  #+ATTR_LATEX: :coluna "Depois"\n  '))
        self.assertNotEqual(rc, 0)
        self.assertIn("não leva #+CAPTION", err)

    def test_coluna_citada_no_codigo_nao_conta(self):
        # Um \colunadecodigo dentro do código da coluna (a) não é coluna:
        # a (b) sem :coluna ainda para a exportação.
        (self.tmp / "texto" / "codigo" / "contador.ts").write_text(
            CODIGO.replace("// #region clique\n",
                           "// #region clique\n// \\colunadecodigo{x}\n"))
        rc, tex, err = self.exportar(lado_a_lado(coluna_b=""))
        self.assertNotEqual(rc, 0)
        self.assertIn("duas colunas", err)

    def test_par_citado_num_exemplo_nao_e_par(self):
        # O #+begin_ladoalado dentro de um bloco de exemplo é texto: o
        # include sem #+CAPTION depois dele não ganha a forma longa.
        rc, tex, err = self.exportar(
            "* T\n\n  #+begin_example\n  #+begin_ladoalado\n"
            "  #+end_example\n\n  #+NAME: code:solto\n"
            '  #+INCLUDE: "codigo/contador.ts" src typescript :trecho "cliques"'
            ' :linha "linha-outro" "outro();"\n\n'
            "  Veja a [[(linha-outro)]].\n")
        self.assertNotEqual(rc, 0)
        self.assertIn("sem #+CAPTION", err)


RELOGIO = """\
// cópia de outro lugar

// #region listagem
const id = setInterval(tique, 1000);
function parar() {
  clearInterval(id); // (ref:linha-parar)
}
// #endregion listagem
"""


def bloco_relogio(texto, opcoes='-r -l "// (ref:%s)"', name=True):
    nome = "  #+NAME: code:relogio\n" if name else ""
    return (f"* T\n\n  {texto}\n\n  #+CAPTION: O relógio.\n{nome}"
            f'  #+INCLUDE: "codigo/relogio.js" src javascript {opcoes}'
            ' :trecho "listagem"\n')


class Linha(Base):
    """A linha citada pelo coderef: [[(rótulo)]] e \\linhadocodigo."""

    def setUp(self):
        super().setUp()
        (self.tmp / "texto" / "codigo" / "relogio.js").write_text(RELOGIO)

    def test_comentario_vira_numero_da_linha_e_sai_do_codigo(self):
        rc, tex, err = self.exportar(bloco_relogio("Na [[(linha-parar)]]."))
        self.assertEqual(rc, 0, err)
        self.assertIn("Na \\linhadocodigo{code:relogio}{3}.", tex)
        self.assertIn("  clearInterval(id);\n}", tex)
        self.assertNotIn("ref:", tex)

    def test_descricao_da_a_forma_curta(self):
        rc, tex, err = self.exportar(
            bloco_relogio("Na ([[(linha-parar)][linha]])."))
        self.assertEqual(rc, 0, err)
        self.assertIn("Na (\\linhadocodigo[{linha}]{code:relogio}{3}).", tex)

    def test_bloco_com_name_ganha_o_alvo_em_volta_do_minted(self):
        rc, tex, err = self.exportar(bloco_relogio("Texto."))
        self.assertEqual(rc, 0, err)
        self.assertRegex(tex, r"\\def\\listagemalvo\{code:relogio\}%\n"
                              r"\\begin\{minted\}")
        self.assertIn("\\end{minted}\n\\let\\listagemalvo\\undefined\n", tex)

    def test_bloco_sem_legenda_tem_o_fim_do_alvo_numa_linha_propria(self):
        # Sem legenda, o Org não quebra a linha depois do \end{minted}, e o
        # \let colado nele para a compilação (FancyVerb Error: Extraneous
        # input).
        rc, tex, err = self.exportar(include("clique", "#+NAME: code:clique\n  "))
        self.assertEqual(rc, 0, err)
        self.assertNotIn("\\end{minted}\\let", tex)
        self.assertIn("\\end{minted}\n\\let\\listagemalvo\\undefined\n", tex)

    def test_padrao_no_include_cita_a_copia_sem_comentario(self):
        # O :linha não chega ao bloco, e a linha conta do começo do trecho.
        rc, tex, err = self.exportar(bloco_relogio(
            "Na [[(linha-soma)]].").replace(
                ':trecho "listagem"', ':trecho "listagem" :linha'
                ' "linha-soma" "clearInterval"'))
        self.assertEqual(rc, 0, err)
        self.assertIn("Na \\linhadocodigo{code:relogio}{3}.", tex)
        self.assertNotIn(":linha", tex)

    def test_padrao_que_nao_casa_interrompe(self):
        rc, tex, err = self.exportar(bloco_relogio("Texto.").replace(
            ':trecho "listagem"', ':trecho "listagem" :linha "x" "nada disso"'))
        self.assertNotEqual(rc, 0)
        self.assertIn('"nada disso" não casa', err)

    def test_padrao_que_casa_duas_linhas_interrompe(self):
        # "id" está na linha 1 e na 3; a cópia de outro lugar, fora do
        # trecho, não conta.
        rc, tex, err = self.exportar(bloco_relogio("Texto.").replace(
            ':trecho "listagem"', ':trecho "listagem" :linha "x" "id"'))
        self.assertNotEqual(rc, 0)
        self.assertIn("casa 2 linhas", err)

    def test_padrao_sem_name_interrompe(self):
        rc, tex, err = self.exportar(bloco_relogio(
            "Texto.", name=False).replace(
                ':trecho "listagem"', ':trecho "listagem" :linha "x" "function parar"'))
        self.assertNotEqual(rc, 0)
        self.assertIn("sem #+NAME", err)

    def test_comentario_sem_r_interrompe(self):
        rc, tex, err = self.exportar(bloco_relogio(
            "Na [[(linha-parar)]].", opcoes='-l "// (ref:%s)"'))
        self.assertNotEqual(rc, 0)
        self.assertIn("precisa do -r", err)

    def test_comentario_sem_l_interrompe(self):
        # Sem o -l, o -r tiraria só o "(ref:...)", e o "//" ficaria no PDF.
        rc, tex, err = self.exportar(bloco_relogio("Texto.", opcoes="-r"))
        self.assertNotEqual(rc, 0)
        self.assertIn("fora do -l", err)

    def test_comentario_sem_r_interrompe_mesmo_sem_citacao(self):
        rc, tex, err = self.exportar(bloco_relogio(
            "Texto.", opcoes='-l "// (ref:%s)"'))
        self.assertNotEqual(rc, 0)
        self.assertIn("precisa do -r", err)

    def test_r_no_padrao_do_linha_nao_conta_como_opcao(self):
        # O "-r" depois da primeira :propriedade é texto, não a opção.
        org = bloco_relogio("Na [[(linha-parar)]].",
                            opcoes='-l "// (ref:%s)"').replace(
            ':trecho "listagem"',
            ':trecho "listagem" :linha "linha-soma" "id -r"')
        rc, tex, err = self.exportar(org)
        self.assertNotEqual(rc, 0)
        self.assertIn("precisa do -r", err)

    def test_rotulo_num_bloco_que_numera_de_outro_valor_interrompe(self):
        attr = "  #+ATTR_LATEX: :options firstnumber=7\n"
        for opcao, antes in (("-n 5 ", ""), ("", attr)):
            with self.subTest(opcao=opcao, antes=antes):
                rc, tex, err = self.exportar(bloco_relogio(
                    "Na [[(linha-parar)]].",
                    opcoes=f'{opcao}-r -l "// (ref:%s)"').replace(
                        "  #+CAPTION:", antes + "  #+CAPTION:"))
                self.assertNotEqual(rc, 0)
                self.assertIn("começa a numeração", err)

    def test_rotulo_num_bloco_com_n_de_1_exporta(self):
        rc, tex, err = self.exportar(bloco_relogio(
            "Na [[(linha-parar)]].", opcoes='-n -r -l "// (ref:%s)"'))
        self.assertEqual(rc, 0, err)
        self.assertIn("Na \\linhadocodigo{code:relogio}{3}.", tex)
        self.assertIn("firstnumber=1", tex)

    def test_forma_longa_sem_caption_interrompe(self):
        rc, tex, err = self.exportar(bloco_relogio("Na [[(linha-parar)]].")
                                     .replace("  #+CAPTION: O relógio.\n", ""))
        self.assertNotEqual(rc, 0)
        self.assertIn("sem #+CAPTION", err)

    def test_coderef_de_outro_bloco_sai_como_o_org_faz(self):
        # Só o rótulo de um include com :trecho vira \linhadocodigo; o bloco
        # escrito no próprio Org não ganha o \listagemalvo.
        rc, tex, err = self.exportar(
            "* T\n\n  Na [[(x)]].\n\n  #+NAME: code:solto\n"
            "  #+begin_src js -n -r\n  a(); (ref:x)\n  #+end_src\n")
        self.assertEqual(rc, 0, err)
        self.assertIn("Na 1.", tex)
        self.assertNotIn("linhadocodigo", tex)
        self.assertNotIn("listagemalvo", tex)

    def test_legenda_curta_conta_e_include_de_baixo_nao_herda_o_name(self):
        # O #+NAME e a #+CAPTION[curta] vêm do Org; o include empilhado logo
        # abaixo não os herda e fica sem âncora.
        org = bloco_relogio("Na [[(linha-parar)]].").replace(
            "#+CAPTION: O relógio.", "#+CAPTION[curta]: O relógio.")
        org += '  #+INCLUDE: "codigo/contador.ts" src typescript :trecho "clique"\n'
        rc, tex, err = self.exportar(org)
        self.assertEqual(rc, 0, err)
        self.assertIn("Na \\linhadocodigo{code:relogio}{3}.", tex)
        self.assertEqual(tex.count("\\def\\listagemalvo"), 1)

    def test_rotulo_repetido_num_bloco_do_org_interrompe(self):
        org = (bloco_relogio("Na [[(linha-parar)]].")
               + '\n  #+begin_src js -r -l "// (ref:%s)"\n'
               "  b(); // (ref:linha-parar)\n  #+end_src\n")
        rc, tex, err = self.exportar(org)
        self.assertNotEqual(rc, 0)
        self.assertIn('rótulo "linha-parar" repetido', err)

    def test_ref_no_meio_da_linha_fora_do_l_interrompe(self):
        codigo = self.tmp / "texto" / "codigo" / "relogio.js"
        codigo.write_text(RELOGIO.replace("function parar() {",
                                          "function parar() { /* (ref:x) */"))
        rc, tex, err = self.exportar(bloco_relogio("Texto."))
        self.assertNotEqual(rc, 0)
        self.assertIn('"x"', err)
        self.assertIn("fora do -l", err)

    def test_trecho_que_abre_com_linha_em_branco_conta_depois_dela(self):
        codigo = self.tmp / "texto" / "codigo" / "relogio.js"
        codigo.write_text(RELOGIO.replace("// #region listagem\n",
                                          "// #region listagem\n\n"))
        rc, tex, err = self.exportar(bloco_relogio("Na [[(linha-parar)]]."))
        self.assertEqual(rc, 0, err)
        self.assertIn("Na \\linhadocodigo{code:relogio}{3}.", tex)
        self.assertIn("\\begin{minted}[]{javascript}\nconst id", tex)

    def abrir(self, org, rotulo, antes=""):
        """Segue o link [[(ROTULO)]] no Emacs, depois de rodar ANTES;
        devolve "arquivo:linha", com a linha contada do começo do arquivo."""
        f = self.tmp / "texto" / "teste.org"
        f.write_text(org)
        r = subprocess.run(
            [*EMACS, "-Q", "--batch", "-l", str(EL), "--eval",
             f"""(progn {antes}
                   (find-file "{f}")
                   (search-forward "[[({rotulo})")
                   (org-open-at-point)
                   (princ (format "%s:%d" (file-name-nondirectory
                                           buffer-file-name)
                                  (line-number-at-pos nil t))))"""],
            capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def test_no_emacs_o_link_abre_o_codigo_na_linha_do_comentario(self):
        self.assertEqual(
            self.abrir(bloco_relogio("Na [[(linha-parar)]]."), "linha-parar"),
            "relogio.js:6")

    def test_no_emacs_o_link_pula_o_include_citado_num_bloco(self):
        # O include de exemplo, que a exportação não expande, aponta para um
        # arquivo que não existe; o link acha o include de verdade, depois.
        org = ("* T\n\n  #+begin_example\n"
               '  #+INCLUDE: "nada.js" src js -r -l "// (ref:%s)"'
               ' :trecho "listagem"\n  #+end_example\n\n'
               + bloco_relogio("Na [[(linha-parar)]].").split("\n\n", 1)[1])
        self.assertEqual(self.abrir(org, "linha-parar"), "relogio.js:6")

    def test_no_emacs_include_quebrado_nao_impede_o_coderef_do_org(self):
        # Um include para um arquivo que não existe; o coderef do bloco
        # escrito no Org ainda abre, pela busca do próprio Org.
        org = ('* T\n\n  Na [[(x)]].\n\n'
               '  #+INCLUDE: "nada.js" src js :trecho "listagem"\n\n'
               "  #+begin_src js\n  a(); (ref:x)\n  #+end_src\n")
        self.assertEqual(self.abrir(org, "x"), "teste.org:8")

    def test_no_emacs_include_de_forma_errada_nao_impede_o_coderef_do_org(self):
        # O :trecho com :lines, que a exportação recusa pela forma.
        org = ('* T\n\n  Na [[(x)]].\n\n'
               '  #+INCLUDE: "nada.js" src js :trecho "listagem" :lines "1-2"\n\n'
               "  #+begin_src js\n  a(); (ref:x)\n  #+end_src\n")
        self.assertEqual(self.abrir(org, "x"), "teste.org:8")

    def test_no_emacs_o_link_abre_na_linha_o_codigo_ja_aberto_e_estreitado(self):
        js = self.tmp / "texto" / "codigo" / "relogio.js"
        antes = (f'(with-current-buffer (find-file-noselect "{js}")'
                 " (goto-char (point-min)) (forward-line 3)"
                 " (narrow-to-region (point) (point-max)))")
        self.assertEqual(
            self.abrir(bloco_relogio("Na [[(linha-parar)]]."), "linha-parar",
                       antes),
            "relogio.js:6")

    def test_no_emacs_o_link_abre_a_copia_na_linha_do_padrao(self):
        org = bloco_relogio("Na [[(linha-soma)]].").replace(
            ':trecho "listagem"',
            ':trecho "listagem" :linha "linha-soma" "clearInterval"')
        self.assertEqual(self.abrir(org, "linha-soma"), "relogio.js:6")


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
        self.assertIn("\\fonte{elaborado pelo autor.}", saida)
        self.assertNotIn("declare", saida)


if __name__ == "__main__":
    unittest.main()
