#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Testes do bin/par-no-latexdiff.py, sem o latexdiff nem o LaTeX: os
pares vêm da forma que o bin/latexdiff-tcc.sh lhes deu em 2026-11-19,
até o bin/listagem-no-latexdiff.py, com as listagens do desconto de
texto/modelos.org (o Código do laço for e o do filter e map, que viraram
as colunas (a) e (b) de um Código só), reduzidas ao que o filtro lê. O
PDF compilado, nos dois sentidos e nos dois motores, está no
ParLadoALado do bin/test_latexdiff_tcc.py.

    python3 -m unittest discover -s bin -p 'test_*.py'
"""
import importlib.util
import itertools
import tempfile
import unittest
from pathlib import Path

import git_isolado  # noqa: F401, tira do ambiente o repositório herdado

SCRIPT = Path(__file__).with_name("par-no-latexdiff.py")
spec = importlib.util.spec_from_file_location("par_no_latexdiff", SCRIPT)
par = importlib.util.module_from_spec(spec)
spec.loader.exec_module(par)

INICIO = "\\documentclass{article}\n\\begin{document}\n"
# A coluna (b), comparada linha a linha pelo bin/listagem-no-latexdiff.py.
COMPARADA = ("\\begingroup\n\\DIFlstinicio{DIFlst1}%\n"
             "\\begin{Verbatim}[commandchars=\\\\\\{\\}]\nconst ds = xs;\n\\end{Verbatim}\n"
             "\\endgroup%\n")
NOVA = COMPARADA.replace("\\DIFlstinicio", "\\DIFlstnova")
MINTED = "\\begin{minted}[]{typescript}\nfor (;;) {}\n\\end{minted}\n"
SOBRA = (r"""\DIFdelbegin \fonte{\DIFdel{FONTE}}
%DIFAUXCMD
%DIFDELCMD < \end{listing}
%DIFDELCMD <
%
%DIFDELCMD < \begin{listing}[htbp]
%DIFDELCMD < %%%
%DIFDELCMD < \caption{%
{%DIFAUXCMD
%DIFDELCMD < \label{code:precos-map}%%%
\DIFdel{Os mesmos descontos com o \texttt{map}, do Código~\ref{code:carrinho}.}}
%DIFAUXCMD
\DIFdelend """)


def uma_para_duas(fonte_velha="elaborado pelo autor.", coluna_b=COMPARADA,
                  argumento="[1]"):
    """O float novo do par, como o latexdiff o deixa quando duas
    listagens viram as colunas dele."""
    return (INICIO + r"""\begin{listing}[htbp]
\caption{\DIFdelbegin %DIFDELCMD < \label{code:precos-for}%%%
\DIFdelend \DIFaddbegin \label{code:precos}\DIFaddend O desconto com o laço \texttt{for}\DIFaddbegin \DIFadd{ e com o \texttt{map}}\DIFaddend .}
\DIFaddbegin \begin{ladoalado}""" + argumento + r"""
\colunadecodigo[code:precos-for]{Laço \texttt{for}}
\DIFaddend \def\listagemalvo{code:precos-for}%
""" + MINTED + "\\let\\listagemalvo\\undefined\n"
            + SOBRA.replace("FONTE", fonte_velha)
            + "\\DIFaddbegin \\colunadecodigo[code:precos-map]{\\texttt{map}}\n"
            "\\DIFaddend \\def\\listagemalvo{code:precos-map}%\n" + coluna_b
            + "\\let\\listagemalvo\\undefined\n\\DIFaddbegin \\end{ladoalado}\n"
            "\\DIFaddend \\fonte{elaborado pelo autor.}\n\\end{listing}\n\n"
            "Depois.\n\\end{document}\n")


DUAS_PARA_UMA = INICIO + r"""\begin{listing}[htbp]
\caption{\DIFdelbegin %DIFDELCMD < \label{code:precos}%%%
\DIFdelend \DIFaddbegin \label{code:precos-for}\DIFaddend O desconto com o laço \texttt{for}\DIFdelbegin \DIFdel{ e com o \texttt{map}}\DIFdelend .}
\DIFdelbegin %DIFDELCMD < \begin{ladoalado}[1]
%DIFDELCMD < \colunadecodigo[code:precos-for]{Laço \texttt{for}}
%DIFDELCMD < %%%
\DIFdelend \def\listagemalvo{code:precos-for}%
""" + MINTED + r"""\let\listagemalvo\undefined
\DIFdelbegin %DIFDELCMD < \colunadecodigo[code:precos-map]{\texttt{map}}
%DIFDELCMD < %%%
\DIFdelend \DIFaddbegin \fonte{\DIFadd{elaborado pelo autor.}}
\end{listing}

\begin{listing}[htbp]
\caption{\label{code:precos-map}\DIFadd{Os mesmos descontos com o \texttt{map}.}}
\DIFaddend \def\listagemalvo{code:precos-map}%
""" + COMPARADA + r"""\let\listagemalvo\undefined
\DIFdelbegin %DIFDELCMD < \end{ladoalado}
%DIFDELCMD < %%%
\DIFdelend \fonte{elaborado pelo autor.}
\end{listing}

Depois.
\end{document}
"""


def corpo(tex):
    return tex.split("\\begin{document}", 1)[1]


DIRETORIOS = tempfile.TemporaryDirectory()
NUMERO = itertools.count()
PAR_PADRAO = "elaborado pelo autor."


def pares(tex, velha=PAR_PADRAO, do_par=PAR_PADRAO):
    """O filtro com os diretórios dos .tex dos dois lados: no velho, a
    listagem da coluna (a) (code:precos-for) com a fonte velha; no novo,
    o par (code:precos) com a fonte do par, ou sem fonte (None). Um par de
    diretórios por chamada, porque o float_na_fonte() guarda a leitura de
    cada um."""
    raiz = Path(DIRETORIOS.name) / str(next(NUMERO))
    for lado, rotulo, fonte in (("velho", "code:precos-for", velha),
                                ("novo", "code:precos", do_par)):
        (raiz / lado).mkdir(parents=True)
        (raiz / lado / "modelos.tex").write_text(
            "\\begin{listing}[htbp]\n\\caption{\\label{%s}A legenda.}\n%s\\end{listing}\n"
            % (rotulo, "" if fonte is None else "\\fonte{%s}\n" % fonte))
    return par.pares(tex, str(raiz / "velho"), str(raiz / "novo"))


def tearDownModule():
    DIRETORIOS.cleanup()


class DeUmaParaDuas(unittest.TestCase):
    def setUp(self):
        self.saida = corpo(pares(uma_para_duas()))

    def test_legenda_apagada_logo_abaixo_da_nova(self):
        legenda = ("\\DIFlegendaapagada{\\DIFdel{Os mesmos descontos com o \\texttt{map}, "
                   "do Código~\\ref{code:carrinho}.}}\n")
        self.assertIn(".}\n" + legenda + "\\DIFaddbegin \\begin{ladoalado}[1]", self.saida)

    def test_bloco_de_entre_as_colunas_sai(self):
        # A fonte apagada, igual à do par, e o resto dos dois floats.
        self.assertNotIn("\\fonte{\\DIFdel", self.saida)
        self.assertNotIn("%DIFDELCMD < \\end{listing}", self.saida)
        self.assertIn("\\let\\listagemalvo\\undefined\n\\DIFaddbegin \\colunadecodigo"
                      "[code:precos-map]", self.saida)

    def test_titulos_novos_marcados(self):
        self.assertIn("\\colunadecodigo[code:precos-for]{\\DIFadd{Laço \\texttt{for}}}",
                      self.saida)
        self.assertIn("\\colunadecodigo[code:precos-map]{\\DIFadd{\\texttt{map}}}",
                      self.saida)

    def test_aba_antes_do_codigo_de_cada_coluna(self):
        # A da coluna (a), um minted que não mudou, na margem esquerda; a
        # da (b), comparada, na direita.
        self.assertIn("\\DIFlstlargura{1}{listagem antes~na largura~toda}\n"
                      "\\def\\listagemalvo{code:precos-for}%\n\\begin{minted}",
                      self.saida)
        self.assertIn("\\DIFlstlargura{0}{listagem antes~na largura~toda}\n"
                      "\\def\\listagemalvo{code:precos-map}%\n\\begingroup",
                      self.saida)

    def test_aba_no_minted_sem_alvo(self):
        # A listagem sem #+NAME sai sem o \listagemalvo: o minted, que a
        # leitura tem por literal, começa ele mesmo o código.
        tex = uma_para_duas().replace("\\def\\listagemalvo{code:precos-for}%\n", "")
        self.assertIn("\\DIFlstlargura{1}{listagem antes~na largura~toda}\n"
                      "\\begin{minted}", corpo(pares(tex)))

    def test_preambulo_com_a_moldura(self):
        saida = pares(uma_para_duas())
        preambulo = saida.split("\\begin{document}", 1)[0]
        self.assertIn("\\providecommand\\DIFlstlargura", preambulo)
        self.assertIn("\\providecommand{\\DIFmolduraaba}", preambulo)


class DeUmaParaDuasComFonteDiferente(unittest.TestCase):
    def test_bloco_fica_e_as_abas_entram(self):
        # A fonte apagada diz outra coisa que a do par: o bloco fica como
        # o latexdiff o deixou, com a legenda, e as abas e os títulos
        # entram mesmo assim.
        saida = corpo(pares(uma_para_duas("adaptado de Fulano (2020)."),
                            velha="adaptado de Fulano (2020)."))
        self.assertIn("\\fonte{\\DIFdel{adaptado de Fulano (2020).}}", saida)
        self.assertNotIn("\\DIFlegendaapagada", saida)
        self.assertEqual(saida.count("\\DIFlstlargura{"), 2)

    def test_diferente_so_no_codigo_apagado(self):
        # A fonte velha tem a mais um \url, que o latexdiff 1.4.0 põe no
        # %DIFDELCMD < (a forma que ele deu em 2026-11-19 para
        # "adaptado de \url{...}" contra "adaptado de"): é outra fonte.
        tex = uma_para_duas().replace(
            "\\fonte{\\DIFdel{elaborado pelo autor.}}",
            "\\fonte{\\DIFdel{adaptado de }%DIFDELCMD < \\url{https://exemplo.org}%%%\n}").replace(
                "\\fonte{elaborado pelo autor.}", "\\fonte{adaptado de}")
        self.assertIn("%DIFDELCMD < \\url", tex)
        saida = corpo(pares(tex, velha="adaptado de \\url{https://exemplo.org}",
                            do_par="adaptado de"))
        self.assertIn("%DIFDELCMD < \\url{https://exemplo.org}", saida)
        self.assertNotIn("\\DIFlegendaapagada", saida)

    def test_diferente_so_num_mbox_do_autor(self):
        # O \mbox que o autor escreveu não é o que o latexdiff põe em
        # volta da citação: no .tex, as fontes diferem.
        tex = uma_para_duas("adaptado de \\mbox{X}.").replace(
            "\\fonte{elaborado pelo autor.}", "\\fonte{adaptado de X.}")
        saida = corpo(pares(tex, velha="adaptado de \\mbox{X}.", do_par="adaptado de X."))
        self.assertIn("\\fonte{\\DIFdel{adaptado de \\mbox{X}.}}", saida)
        self.assertNotIn("\\DIFlegendaapagada", saida)

    def test_diferente_so_pelo_comentario(self):
        # O comentário come o resto da linha: na velha, o TeX lê "X Y.",
        # e no par, só "X" (a chave que fecha, na linha seguinte). Com os
        # espaços juntos, as duas sairiam iguais.
        saida = corpo(pares(uma_para_duas(), velha="X % nota\nY.", do_par="X % nota Y.\n"))
        self.assertIn("\\fonte{\\DIFdel{elaborado pelo autor.}}", saida)
        self.assertNotIn("\\DIFlegendaapagada", saida)

    def test_igual_escrita_de_outra_forma_fica(self):
        # As fontes se comparam cruas: a mesma fonte com outra quebra, outro
        # espaço ou um comentário cai no fallback, que é seguro.
        for velha in ("X\nY.", "X  Y.", "X % nota\nY.", "X%\n   Y."):
            with self.subTest(velha=velha):
                saida = corpo(pares(uma_para_duas(), velha=velha, do_par="X Y."))
                self.assertIn("\\fonte{\\DIFdel{elaborado pelo autor.}}", saida)
                self.assertNotIn("\\DIFlegendaapagada", saida)

    def test_sem_os_diretorios_o_bloco_fica(self):
        # Sem o .tex dos dois lados, a fonte apagada não se compara.
        saida = corpo(par.pares(uma_para_duas()))
        self.assertIn("\\fonte{\\DIFdel{elaborado pelo autor.}}", saida)
        self.assertNotIn("\\DIFlegendaapagada", saida)
        self.assertEqual(saida.count("\\DIFlstlargura{"), 2)

    def test_legenda_nova_dentro_do_bloco_acrescentado(self):
        # A legenda nova no mesmo bloco acrescentado que o
        # \begin{ladoalado}: a apagada iria acima dela, e o bloco fica.
        tex = uma_para_duas()
        i = tex.index("\\caption{\\DIFdelbegin")
        j = tex.index("\\DIFaddbegin \\begin{ladoalado}") + len("\\DIFaddbegin ")
        tex = (tex[:i] + "\\DIFaddbegin \\caption{\\label{code:precos}"
               "\\DIFadd{Os descontos.}}\n" + tex[j:])
        saida = corpo(pares(tex))
        self.assertIn("%DIFDELCMD < \\caption{%", saida)
        self.assertNotIn("\\DIFlegendaapagada", saida)
        self.assertEqual(saida.count("\\DIFlstlargura{"), 2)

    def test_par_sem_fonte_nao_usa_a_do_float_seguinte(self):
        # O par sem \fonte e, depois dele, outro float com a mesma fonte
        # que a apagada: a comparação para no fim do float do par.
        tex = uma_para_duas().replace(
            "\\DIFaddend \\fonte{elaborado pelo autor.}\n\\end{listing}\n",
            "\\DIFaddend \\end{listing}\n\n\\begin{listing}\n" + MINTED
            + "\\fonte{elaborado pelo autor.}\n\\end{listing}\n")
        saida = corpo(pares(tex, do_par=None))
        self.assertIn("\\fonte{\\DIFdel{elaborado pelo autor.}}", saida)
        self.assertNotIn("\\DIFlegendaapagada", saida)


class DeUmaParaDuasComCitacaoNaFonte(unittest.TestCase):
    def test_fonte_igual_com_citacao_sai(self):
        # A citação apagada sai num \mbox, com %DIFAUXCMD e \hskip0pt, na
        # forma que o latexdiff 1.4.0 deu em 2026-11-19 para a fonte de
        # texto/modelos.org; a do par fica sem marca.
        citacao = "adaptado de \\textcite[p.~2]{meyerovich2009}."
        tex = uma_para_duas(
            "adaptado de \\mbox{%DIFAUXCMD\n\\textcite[p.~2]{meyerovich2009}}"
            "\\hskip0pt%DIFAUXCMD\n.").replace(
                "\\fonte{elaborado pelo autor.}", "\\fonte{" + citacao + "}")
        saida = corpo(pares(tex, velha=citacao, do_par=citacao))
        self.assertNotIn("\\mbox", saida)
        self.assertIn("\\DIFlegendaapagada", saida)

    def test_citacao_seguida_de_palavra(self):
        # A forma que o latexdiff 1.4.0 deu em 2026-11-19 para a fonte
        # "\textcite[p.~2]{meyerovich2009} adaptado.", com a palavra colada
        # ao %DIFAUXCMD do \hskip0pt.
        citacao = "\\textcite[p.~2]{meyerovich2009} adaptado."
        tex = uma_para_duas(
            "\\mbox{%DIFAUXCMD\n\\textcite[p.~2]{meyerovich2009} }"
            "\\hskip0pt%DIFAUXCMD\nadaptado.").replace(
                "\\fonte{elaborado pelo autor.}", "\\fonte{" + citacao + "}")
        saida = corpo(pares(tex, velha=citacao, do_par=citacao))
        self.assertNotIn("\\mbox", saida)
        self.assertIn("\\DIFlegendaapagada", saida)


class DeUmaParaDuasSemFonte(unittest.TestCase):
    def test_legenda_sai_do_bloco(self):
        # Sem a \fonte (a listagem sem :fonte no Org), o bloco abre no
        # comentário, depois do espaço que segue o \DIFdelbegin.
        tex = uma_para_duas().replace(
            "\\DIFdelbegin \\fonte{\\DIFdel{elaborado pelo autor.}}\n%DIFAUXCMD\n"
            "%DIFDELCMD < \\end{listing}", "\\DIFdelbegin %DIFDELCMD < \\end{listing}").replace(
            "\\DIFaddend \\fonte{elaborado pelo autor.}\n", "\\DIFaddend ")
        self.assertIn("\\DIFdelbegin %DIFDELCMD < \\end{listing}", tex)
        saida = corpo(pares(tex))
        self.assertIn("\\DIFlegendaapagada{", saida)
        self.assertNotIn("%DIFDELCMD < \\end{listing}", saida)


class BlocoComOutraLinhaApagada(unittest.TestCase):
    def test_fica_como_veio(self):
        # Um \index apagado entre as duas listagens velhas: o bloco tem
        # mais que a legenda e a fonte, e fica, com ele.
        tex = uma_para_duas().replace(
            "%DIFDELCMD < \\end{listing}\n",
            "%DIFDELCMD < \\index{Outro texto apagado}\n%DIFDELCMD < \\end{listing}\n")
        saida = corpo(pares(tex))
        self.assertIn("%DIFDELCMD < \\index{Outro texto apagado}", saida)
        self.assertNotIn("\\DIFlegendaapagada", saida)


class DeUmaParaDuasComFonteDoParMudada(unittest.TestCase):
    def test_fonte_apagada_igual_ao_texto_novo_sai(self):
        # A fonte do par vem comparada com a da segunda listagem e muda;
        # a apagada, da primeira, é igual ao texto novo dela.
        tex = uma_para_duas().replace(
            "\\DIFaddend \\fonte{elaborado pelo autor.}\n",
            "\\DIFaddend \\fonte{\\DIFdelbegin \\DIFdel{adaptado de Fulano (2020).}"
            "\\DIFdelend \\DIFaddbegin \\DIFadd{elaborado pelo autor.}\\DIFaddend }\n")
        saida = corpo(pares(tex))
        self.assertNotIn("\\fonte{\\DIFdel{elaborado", saida)
        self.assertIn("\\DIFlegendaapagada", saida)


class ColunaNovaInteira(unittest.TestCase):
    def test_sem_aba_de_largura(self):
        # A coluna (b) é uma listagem nova, que já leva a aba "listagem
        # nova" do bin/listagem-no-latexdiff.py.
        saida = corpo(pares(uma_para_duas(coluna_b=NOVA)))
        self.assertEqual(saida.count("\\DIFlstlargura{"), 1)
        self.assertIn("\\DIFlstlargura{1}", saida)


class ArgumentoDoParMudado(unittest.TestCase):
    def test_fica_como_veio(self):
        # O ladoalado apagado e o novo no mesmo float: o par já existia,
        # e só o argumento mudou.
        tex = uma_para_duas(argumento="[2]").replace(
            "\\DIFaddbegin \\begin{ladoalado}[2]",
            "\\DIFdelbegin %DIFDELCMD < \\begin{ladoalado}[1]\n%DIFDELCMD < %%%\n"
            "\\DIFdelend \\DIFaddbegin \\begin{ladoalado}[2]")
        self.assertEqual(pares(tex), tex)

    def test_com_o_titulo_da_coluna_a_mudado(self):
        # O argumento e o título da (a) mudam juntos (o argumento leva os
        # algarismos da maior linha), e o latexdiff põe o \colunadecodigo
        # velho no bloco apagado do \begin{ladoalado}, antes do novo: o
        # par continua, e a coluna não se desfez.
        tex = (INICIO + "\\begin{listing}[htbp]\n\\caption{\\label{code:par}O par.}\n"
               "\\DIFdelbegin %DIFDELCMD < \\begin{ladoalado}[1]\n"
               "%DIFDELCMD < \\colunadecodigo[code:for]{Laço for}\n%DIFDELCMD < %%%\n"
               "\\DIFdelend \\DIFaddbegin \\begin{ladoalado}[2]\n"
               "\\colunadecodigo[code:for]{Laço for clássico}\n"
               "\\DIFaddend \\def\\listagemalvo{code:for}%\n" + MINTED
               + "\\let\\listagemalvo\\undefined\n\\colunadecodigo[code:map]{O map}\n"
               "\\def\\listagemalvo{code:map}%\n" + COMPARADA
               + "\\let\\listagemalvo\\undefined\n\\end{ladoalado}\n"
               "\\fonte{elaborado pelo autor.}\n\\end{listing}\n\nDepois.\n\\end{document}\n")
        self.assertEqual(pares(tex), tex)


class DeDuasParaUma(unittest.TestCase):
    def setUp(self):
        self.saida = corpo(pares(DUAS_PARA_UMA))

    def test_titulo_apagado_e_aba_antes_de_cada_codigo(self):
        self.assertIn("\\DIFcolunaapagada{a}{\\DIFdel{Laço \\texttt{for}}}\n"
                      "\\DIFlstlargura{0}{listagem antes~na coluna~(a)}\n"
                      "\\def\\listagemalvo{code:precos-for}%\n\\begin{minted}",
                      self.saida)
        self.assertIn("\\DIFaddend \\DIFcolunaapagada{b}{\\DIFdel{\\texttt{map}}}\n"
                      "\\DIFlstlargura{0}{listagem antes~na coluna~(b)}\n"
                      "\\def\\listagemalvo{code:precos-map}%\n\\begingroup",
                      self.saida)

    def test_titulo_mudado_num_par_que_continua(self):
        # O \colunadecodigo apagado dentro de um ladoalado que continua é
        # o título que mudou, e não uma coluna que sumiu.
        tex = uma_para_duas().replace(
            "\\DIFaddbegin \\colunadecodigo[code:precos-map]{\\texttt{map}}\n",
            "\\DIFdelbegin %DIFDELCMD < \\colunadecodigo[code:precos-map]{Velho}\n"
            "%DIFDELCMD < %%%\n\\DIFdelend \\DIFaddbegin "
            "\\colunadecodigo[code:precos-map]{\\texttt{map}}\n")
        self.assertNotIn("\\DIFcolunaapagada", corpo(pares(tex)))

    def test_sem_fim_apagado_nao_passa_do_float(self):
        # Sem o \end{ladoalado} apagado e sem o código da coluna (b), o
        # minted de um terceiro float não ganha o título da (b).
        tex = DUAS_PARA_UMA.replace(
            "\\DIFdelbegin %DIFDELCMD < \\end{ladoalado}\n%DIFDELCMD < %%%\n\\DIFdelend ", "")
        tex = tex.replace("\\def\\listagemalvo{code:precos-map}%\n" + COMPARADA, "")
        tex = tex.replace("Depois.\n", "Depois.\n\\begin{listing}\n" + MINTED + "\\end{listing}\n")
        self.assertNotIn("\\DIFcolunaapagada{b}", corpo(pares(tex)))

    def test_titulo_em_duas_linhas(self):
        # O título quebrado em duas linhas fica em duas linhas %DIFDELCMD,
        # e a chave que o fecha, na segunda, num comentário.
        tex = DUAS_PARA_UMA.replace(
            "%DIFDELCMD < \\colunadecodigo[code:precos-for]{Laço \\texttt{for}}\n",
            "%DIFDELCMD < \\colunadecodigo[code:precos-for]{Laço\n"
            "%DIFDELCMD < \\texttt{for}}\n")
        self.assertIn("\\DIFcolunaapagada{a}{\\DIFdel{Laço\n\\texttt{for}}}\n"
                      "\\DIFlstlargura{0}{listagem antes~na coluna~(a)}\n",
                      corpo(pares(tex)))

    def test_titulo_com_comando_so_do_preambulo_velho(self):
        # O comando que só o preâmbulo velho define (o latexdiff comenta a
        # definição com %DIF <) pararia o LaTeX no título que volta: a
        # coluna fica como o latexdiff a deixou. O comando que o preâmbulo
        # novo também define volta.
        tex = DUAS_PARA_UMA.replace("{Laço \\texttt{for}}", "{\\Velho{} for}").replace(
            "\\begin{document}", "%DIF < \\newcommand\\Velho{Laço}\n\\begin{document}")
        saida = corpo(pares(tex))
        self.assertNotIn("\\DIFcolunaapagada{a}", saida)
        self.assertIn("\\DIFcolunaapagada{b}", saida)
        # A menção do comando no preâmbulo novo, sem defini-lo, não basta.
        mencao = tex.replace("\\begin{document}",
                             "\\newcommand\\Outro{\\Velho}\n\\begin{document}")
        self.assertNotIn("\\DIFcolunaapagada{a}", corpo(pares(mencao)))
        tex = tex.replace("\\begin{document}", "\\newcommand\\Velho{Laço}\n\\begin{document}")
        self.assertIn("\\DIFcolunaapagada{a}", corpo(pares(tex)))

    def test_sem_o_fim_apagado_nenhum_titulo_volta(self):
        # Sem o \end{ladoalado} apagado depois da coluna, nada prova que
        # o par se desfez ali.
        tex = DUAS_PARA_UMA.replace(
            "\\DIFdelbegin %DIFDELCMD < \\end{ladoalado}\n%DIFDELCMD < %%%\n\\DIFdelend ", "")
        self.assertNotIn("\\DIFcolunaapagada", corpo(pares(tex)))

    def test_coluna_fora_do_float_do_par_que_fica(self):
        # O par que fica num float não faz continuar o par desfeito que
        # vem depois do fim desse float.
        tex = (INICIO + "\\begin{listing}\n\\begin{ladoalado}[1]\n\\colunadecodigo{X}\n"
               + MINTED + "\\end{ladoalado}\n\\end{listing}\n"
               "\\DIFdelbegin %DIFDELCMD < \\begin{ladoalado}[1]\n"
               "%DIFDELCMD < \\colunadecodigo[code:y]{Velho}\n%DIFDELCMD < %%%\n"
               "\\DIFdelend \\def\\listagemalvo{code:y}%\n" + MINTED
               + "\\let\\listagemalvo\\undefined\n"
               "\\DIFdelbegin %DIFDELCMD < \\end{ladoalado}\n%DIFDELCMD < %%%\n"
               "\\DIFdelend Depois.\n\\end{document}\n")
        self.assertIn("\\DIFcolunaapagada{a}{\\DIFdel{Velho}}", corpo(pares(tex)))

    def test_titulo_depois_do_fim_apagado(self):
        # O \colunadecodigo apagado depois do \end{ladoalado} apagado não
        # é coluna do par que se desfez.
        fim = "\\DIFdelbegin %DIFDELCMD < \\end{ladoalado}\n%DIFDELCMD < %%%\n\\DIFdelend "
        tex = DUAS_PARA_UMA.replace(
            fim, fim + "\\DIFdelbegin %DIFDELCMD < \\colunadecodigo[code:x]{Outra}\n"
            "%DIFDELCMD < %%%\n\\DIFdelend \\def\\listagemalvo{code:x}%\n" + MINTED
            + "\\let\\listagemalvo\\undefined\n")
        self.assertNotIn("Outra}}", corpo(pares(tex)))

    def test_codigo_de_outra_coluna_nao_ganha_o_titulo(self):
        # O par desfeito com as listagens na ordem trocada: o primeiro
        # código depois do título "Laço for" é o do map. O rótulo da
        # coluna e o \listagemalvo do código não casam, e a coluna fica
        # como o latexdiff a deixou, em vez de dar ao map o título do for.
        tex = DUAS_PARA_UMA.replace("\\def\\listagemalvo{code:precos-for}%",
                                    "\\def\\listagemalvo{code:precos-outra}%")
        saida = corpo(pares(tex))
        self.assertNotIn("\\DIFcolunaapagada{a}", saida)
        self.assertIn("\\DIFcolunaapagada{b}", saida)

    def test_minted_sem_alvo(self):
        tex = DUAS_PARA_UMA.replace("\\def\\listagemalvo{code:precos-for}%\n", "")
        self.assertIn("\\DIFlstlargura{0}{listagem antes~na coluna~(a)}\n"
                      "\\begin{minted}", corpo(pares(tex)))


class SemPar(unittest.TestCase):
    def test_fica_como_veio(self):
        tex = INICIO + "\\begin{listing}\n" + MINTED + "\\end{listing}\n\\end{document}\n"
        self.assertEqual(pares(tex), tex)

    def test_sem_documento(self):
        self.assertEqual(pares("\\relax\n"), "\\relax\n")


class AbaNaCorEscura(unittest.TestCase):
    def test_contraste_do_branco(self):
        # O texto branco da aba sobre o azul-acinzentado escuro passa do
        # 4,5:1 da WCAG 1.4.3.
        import re
        cor = re.search(r"\\providecolor\{DIFlstlargura\}\{HTML\}\{(\w{6})\}",
                        par.PREAMBULO)[1]

        def linear(c):
            c /= 255
            return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
        r, g, b = (linear(int(cor[i:i + 2], 16)) for i in (0, 2, 4))
        luminancia = 0.2126 * r + 0.7152 * g + 0.0722 * b
        self.assertGreaterEqual(1.05 / (luminancia + 0.05), 4.5)


if __name__ == "__main__":
    unittest.main()
