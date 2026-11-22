#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Testes do bin/largura-do-par.py: sem o LaTeX, a leitura dos pares do
.tex exportado, o documento que os mede e a leitura do log; com ele (no
container, pelo distrobox-host-exec), o script inteiro sobre um par,
com o :largura que não deixa espaço à coluna (b) fora da medida.

    python3 -m unittest discover -s bin -p 'test_*.py'
"""
import importlib.util
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import git_isolado  # noqa: F401, tira do ambiente o repositório herdado

SCRIPT = Path(__file__).with_name("largura-do-par.py")
spec = importlib.util.spec_from_file_location("largura_do_par", SCRIPT)
largura = importlib.util.module_from_spec(spec)
spec.loader.exec_module(largura)

if shutil.which("latexmk"):
    HOST = []
elif shutil.which("distrobox-host-exec") and subprocess.run(
        ["distrobox-host-exec", "sh", "-c", "command -v latexmk"],
        capture_output=True).returncode == 0:
    HOST = ["distrobox-host-exec"]
else:
    HOST = None

# O par como a exportação o escreve (bin/listagens-org.el), com o
# Código do carrinho de texto/modelos.org reduzido.
PAR = """\\begin{listing}[htbp]
\\caption{\\label{code:carrinhos}O carrinho.}
\\begin{ladoalado}[2]%s
\\colunadecodigo[code:carrinho-classe]{Classe}
\\def\\listagemalvo{code:carrinho-classe}%%
\\begin{minted}[]{typescript}
class Carrinho {
  itens: number[] = [];
}
\\end{minted}
\\let\\listagemalvo\\undefined
\\colunadecodigo[code:carrinho-copia]{Função}
\\def\\listagemalvo{code:carrinho-copia}%%
\\begin{minted}[]{typescript}
type Carrinho = { itens: number[] };
\\end{minted}
\\let\\listagemalvo\\undefined
\\end{ladoalado}
\\fonte{elaborado pelo autor.}
\\end{listing}
"""


class Pares(unittest.TestCase):
    def test_rotulo_do_codigo_e_larguras_naturais(self):
        [par] = largura.pares(PAR % "")
        corpo = "".join(par.fatias)
        self.assertEqual(len(par.fatias), len(par.codigos) + 1)
        self.assertEqual((par.rotulo, par.digitos, par.largura), ("code:carrinhos", 2, None))
        # A maior linha de cada coluna, com a indentação.
        self.assertEqual(par.naturais, [len("  itens: number[] = [];"),
                                        len("type Carrinho = { itens: number[] };")])
        # Sem os rótulos e os alvos das colunas, que repetidos no
        # documento das medidas seriam rótulos duplicados, e sem os
        # minted, que vão a arquivos.
        self.assertNotIn("code:", corpo)
        self.assertNotIn("listagemalvo", corpo)
        self.assertNotIn("minted", corpo)
        self.assertEqual(corpo.count("\\colunadecodigo{"), 2)
        self.assertEqual(par.codigos[1], largura.Codigo(
            "[]", "typescript", "type Carrinho = { itens: number[] };\n"))

    def test_end_minted_recuado_nao_vira_uma_linha_a_mais(self):
        # O recuo do \end{minted} não é código; a linha em branco que o
        # código já tem no fim fica.
        com = (PAR % "").replace("type Carrinho = { itens: number[] };\n\\end{minted}",
                                 "type Carrinho = { itens: number[] };\n\n    \\end{minted}")
        [par] = largura.pares(com)
        self.assertEqual(par.codigos[1].codigo, "type Carrinho = { itens: number[] };\n\n")
        self.assertEqual(par.naturais[1], len("type Carrinho = { itens: number[] };"))

    def test_minted_vazio_com_o_end_recuado_fica_vazio(self):
        com = (PAR % "").replace("type Carrinho = { itens: number[] };\n\\end{minted}",
                                 "    \\end{minted}")
        [par] = largura.pares(com)
        self.assertEqual(par.codigos[1].codigo, "")
        self.assertEqual(par.naturais[1], 0)

    def test_end_ladoalado_no_codigo_nao_fecha_o_par(self):
        com = (PAR % "").replace("type Carrinho", "// \\end{ladoalado}\ntype Carrinho")
        [par] = largura.pares(com)
        self.assertEqual(len(par.codigos), 2)
        self.assertTrue(par.codigos[1].codigo.startswith("// \\end{ladoalado}\n"))

    def test_end_minted_no_meio_da_linha_nao_fecha_o_codigo(self):
        # O minted só termina no \end{minted} do começo da linha.
        linha = 'const fim = "\\end{minted}"; // \\end{ladoalado}\n'
        com = (PAR % "").replace("type Carrinho", linha + "type Carrinho")
        [par] = largura.pares(com)
        self.assertEqual("".join(par.fatias).count("\\colunadecodigo{"), 2)
        self.assertTrue(par.codigos[1].codigo.startswith(linha))

    def test_ladoalado_dentro_de_um_codigo_nao_e_par(self):
        # Um minted fora do par, que mostra um ladoalado, e um ladoalado
        # num comentário.
        exemplo = ("\\begin{minted}[]{latex}\n\\begin{ladoalado}[2]\n"
                   "\\end{ladoalado}\n\\end{minted}\n"
                   "% \\begin{ladoalado}[2] \\end{ladoalado}\n")
        self.assertEqual(len(list(largura.pares(exemplo + PAR % ""))), 1)

    def test_minted_comentado_pelo_latexdiff_entre_as_colunas_fica_na_fatia(self):
        # O leitor marca como código apagado o minted depois do
        # %DIFDELCMD <, e o pares() o deixa fora dos códigos do par.
        apagado = ("%DIFDELCMD < \\begin{minted}[]{text}\n%DIFDELCMD < x\n"
                   "%DIFDELCMD < \\end{minted}\n")
        com = (PAR % "").replace("\\colunadecodigo[code:carrinho-copia]",
                                 apagado + "\\colunadecodigo[code:carrinho-copia]")
        [par] = largura.pares(com)
        self.assertEqual(len(par.codigos), 2)
        self.assertEqual(par.naturais[1], len("type Carrinho = { itens: number[] };"))
        self.assertIn(apagado, par.fatias[1])

    def test_begin_minted_impresso_pelo_string_fica_na_fatia(self):
        # O \string\begin{minted} de um título não abre um minted: o
        # leitor o lê como texto.
        titulo = "\\colunadecodigo[code:carrinho-copia]{\\texttt{\\string\\begin{minted}}}"
        com = (PAR % "").replace("\\colunadecodigo[code:carrinho-copia]{Função}", titulo)
        [par] = largura.pares(com)
        self.assertEqual(len(par.codigos), 2)
        self.assertEqual(par.naturais[1], len("type Carrinho = { itens: number[] };"))
        self.assertIn("\\colunadecodigo{\\texttt{\\string\\begin{minted}}}", par.fatias[1])

    def test_colchete_dentro_das_chaves_das_opcoes(self):
        com = (PAR % "").replace("\\begin{minted}[]{typescript}\ntype",
                                 "\\begin{minted}[,breakafter={]}]{typescript}\ntype")
        [par] = largura.pares(com)
        self.assertEqual(par.codigos[1][:2], ("[,breakafter={]}]", "typescript"))

    def test_largura_que_o_par_ja_tem(self):
        [par] = largura.pares(PAR % "[34]")
        self.assertEqual(par.largura, 34)

    def test_legenda_com_titulo_curto(self):
        # O #+CAPTION[Curta]: Longa do Org sai com o argumento opcional.
        curta = (PAR % "").replace("\\caption{\\label", "\\caption[Curta]{\\label")
        [(rotulo, *_)] = largura.pares(curta)
        self.assertEqual(rotulo, "code:carrinhos")

    def test_legenda_com_colchete_nas_chaves_do_titulo_curto(self):
        curta = (PAR % "").replace("\\caption{\\label", "\\caption[Com {[B]}]{\\label")
        [(rotulo, *_)] = largura.pares(curta)
        self.assertEqual(rotulo, "code:carrinhos")

    def test_par_sem_legenda_vem_pelo_rotulo_da_coluna_a(self):
        sem = (PAR % "").replace("\\caption{\\label{code:carrinhos}O carrinho.}\n", "")
        [(rotulo, *_)] = largura.pares(sem)
        self.assertEqual(rotulo, "code:carrinho-classe")

    def test_par_sem_rotulo_vem_pelo_capitulo_e_pela_ordem(self):
        sem = (PAR % "").replace("\\caption{\\label{code:carrinhos}O carrinho.}\n", "")
        sem = sem.replace("[code:carrinho-classe]", "").replace("[code:carrinho-copia]", "")
        [(rotulo, *_)] = list(largura.pares(sem + sem, "modelos"))[1:]
        self.assertEqual(rotulo, "modelos:2")


class Documento(unittest.TestCase):
    def test_mede_iguais_a_atual_e_a_faixa(self):
        doc, arquivos = largura.documento(list(largura.pares(PAR % "[33]")), [30, 32],
                                          "/tmp/x")
        self.assertIn("\\typeout{IGUAIS p0", doc)
        self.assertEqual(doc.count("\\typeout{IGUAIS"), 1)
        for k in (30, 32, 33):
            self.assertIn(f"\\begin{{ladoalado}}[2][{k}]\\makeatother"
                          "\\input{/tmp/x/par0.tex}\\makeatletter"
                          "\\end{ladoalado}\n", doc)
            self.assertIn(f"\\typeout{{MEDIDA p0 {k} ", doc)
        self.assertEqual(doc.count("\\begin{lrbox}"), 4)
        # Cada caixa dentro de um listing, com a entrelinha e o espaço da
        # lista do Código.
        self.assertEqual(doc.count("\\begin{listing}[H]\n\\begin{lrbox}"), 4)

    def test_referencias_redefinidas_depois_do_preambulo_e_antes_do_par(self):
        # Depois do \begin{document}, onde o hyperref já definiu as dele,
        # e com o par nomeado antes da primeira medida.
        doc, _ = largura.documento(list(largura.pares(PAR % "")) * 2, [30], "/tmp/x")
        inicio = doc.index("\\begin{document}")
        self.assertLess(inicio, doc.index("\\medida@referencia{ref}"))
        for p in (0, 1):
            self.assertLess(doc.index(f"\\def\\medida@par{{p{p}}}%"),
                            doc.index(f"\\typeout{{IGUAIS p{p}"))

    def test_largura_que_nao_cabe_salta_a_medida(self):
        # Cada medida vai dentro do \ifdim que confere a (b), e o corpo do
        # par, num arquivo, para o salto pular só o \input.
        doc, arquivos = largura.documento(list(largura.pares(PAR % "")), [30], "/tmp/x")
        # O \ifdim confere a (b) com o vão largo do PDF do latexdiff.
        self.assertIn("\\ladoalado@largotrue\\ladoalado@larguras{2}{30}"
                      "\\ladoalado@largofalse%\n"
                      "\\ifdim\\ladoalado@colb>\\ladoalado@moldura\n", doc)
        # Os \ifdim das medidas, no corpo; o preâmbulo do tcc.tex tem os dele.
        corpo = doc[doc.index("\\begin{document}"):]
        self.assertEqual(corpo.count("\\ifdim"), corpo.count("\\end{listing}\n\\fi\n"))
        self.assertNotIn("\\begin{minted}", corpo)
        self.assertIn("\\definecolor{vrnevoa}", doc[:doc.index("\\begin{document}")])
        self.assertEqual(list(arquivos), ["par0.tex"])
        self.assertIn("\\begin{minted}[]{typescript}\n"
                      "type Carrinho = { itens: number[] };\n\\end{minted}\n",
                      arquivos["par0.tex"])

    def test_largura_escrita_acima_do_teto_fica_fora_da_medida(self):
        # Com 5000, a conta da coluna (a) passaria do maior comprimento do
        # TeX antes do \ifdim e abortaria a medida de todos os pares.
        doc, _ = largura.documento(list(largura.pares(PAR % "[5000]")), [30], "/tmp/x")
        self.assertNotIn("{5000}", doc)
        self.assertIn("\\ladoalado@larguras{2}{30}%", doc)
        # O próprio teto ainda se mede.
        teto = f"[{largura.TETO_DA_FAIXA}]"
        doc, _ = largura.documento(list(largura.pares(PAR % teto)), [30], "/tmp/x")
        self.assertIn(f"\\ladoalado@larguras{{2}}{{{largura.TETO_DA_FAIXA}}}%", doc)
        texto = largura.relatorio(list(largura.pares(PAR % "[5000]")),
                                  *largura.medidas(LOG), [30])
        self.assertIn("atual: :largura 5000, não cabe", texto)

    def test_titulo_da_coluna_fica_como_esta(self):
        # O código entra entre as fatias, e não por um marcador que um
        # título poderia repetir.
        com = (PAR % "").replace("{Classe}", "{{{CODIGO 1}}}")
        _, arquivos = largura.documento(list(largura.pares(com)), [30], "/tmp/x")
        self.assertIn("\\colunadecodigo{{{CODIGO 1}}}\n", arquivos["par0.tex"])
        self.assertEqual(arquivos["par0.tex"].count("\\begin{minted}[]{typescript}\n"), 2)


def blocos_do_relatorio(saida):
    """O relatório por par, {rótulo sem o "code:": as linhas de baixo}, no
    par de rótulo code:<nome>."""
    return dict(b.split("\n", 1) for b in ("\n" + saida).split("\ncode:")[1:])


LOG = """CARACTERE 327680
IGUAIS p0 13107200
MEDIDA p0 0 255.4pt
MEDIDA p0 30 241.0pt
MEDIDA p0 32 211.5pt
MEDIDA p0 33 220.0pt
MEDIDA p0 34 211.5pt
MEDIDA p0 36 226.0pt
"""


class Medidas(unittest.TestCase):
    def test_le_o_log(self):
        caractere, iguais, alturas, referencias = largura.medidas(LOG)
        # 5pt e 200pt, em sp.
        self.assertEqual(caractere, 327680)
        self.assertEqual(iguais, {"p0": 13107200})
        self.assertEqual(alturas["p0"][0], 255.4)
        self.assertEqual(alturas["p0"][34], 211.5)
        self.assertEqual(referencias, {})

    def test_referencias_do_log_sem_repetir_na_ordem(self):
        # O par se mede em cada largura, e a referência volta ao log a
        # cada medida.
        log = LOG + "REFERENCIA p0 ref*\nREFERENCIA p0 cref\nREFERENCIA p0 ref*\n"
        *_, referencias = largura.medidas(log)
        self.assertEqual(referencias, {"p0": ["ref*", "cref"]})
        texto = largura.relatorio(list(largura.pares(PAR % "")), *largura.medidas(log), [30])
        self.assertIn("  aviso: a medida, sem os rótulos do TCC, imprime como ?? o que"
                      " rodou de \\ref*, \\cref", texto)
        texto = largura.relatorio(list(largura.pares(PAR % "")), *largura.medidas(LOG), [30])
        self.assertNotIn("aviso:", texto)

    def test_mais_alta_entre_duas_menores_separa_as_sequencias(self):
        _, _, alturas, _ = largura.medidas(LOG)
        self.assertEqual(largura.menores(alturas["p0"]),
                         (211.5, [(32, 32), (34, 34)]))

    def test_vizinhas_na_faixa_medida_viram_uma_sequencia(self):
        self.assertEqual(largura.menores({0: 9, 20: 5, 22: 5, 24: 5, 26: 6, 28: 5}),
                         (5, [(20, 24), (28, 28)]))

    def test_relatorio_fica_na_faixa_e_mostra_a_atual(self):
        # A largura atual, 33, fora da faixa pedida, não entra na menor;
        # sem a 33, a 32 e a 34 são vizinhas na faixa medida.
        lista = list(largura.pares(PAR % "[33]"))
        texto = largura.relatorio(lista, *largura.medidas(LOG), [30, 32, 34, 36], passo=2)
        self.assertIn("iguais: (a) com 40 caracteres, 255pt", texto)
        self.assertIn("atual: :largura 33, 220pt", texto)
        self.assertIn("menor: 212pt (17% abaixo das iguais), com :largura 32 a 34,"
                      " medidas de 2 em 2", texto)

    def test_iguais_contam_os_caracteres_que_cabem_inteiros(self):
        # 198pt de 5pt são 39,6 caracteres: cabem 39, e não os 40 do
        # arredondado.
        lista = list(largura.pares(PAR % ""))
        log = LOG.replace("IGUAIS p0 13107200", "IGUAIS p0 12976128")
        texto = largura.relatorio(lista, *largura.medidas(log), [30])
        self.assertIn("iguais: (a) com 39 caracteres", texto)

    def test_iguais_contam_em_sp_a_coluna_de_caracteres_exatos(self):
        # 40 caracteres de 270001sp são 10800040sp; em pontos, 4.11989pt e
        # 164.79553pt, cuja divisão dá 39,99998.
        lista = list(largura.pares(PAR % ""))
        log = (LOG.replace("CARACTERE 327680", "CARACTERE 270001")
               .replace("IGUAIS p0 13107200", "IGUAIS p0 10800040"))
        texto = largura.relatorio(lista, *largura.medidas(log), [30])
        self.assertIn("iguais: (a) com 40 caracteres", texto)

    def test_colunas_iguais_mais_baixas_que_toda_a_faixa(self):
        lista = list(largura.pares(PAR % ""))
        log = LOG.replace("MEDIDA p0 0 255.4pt", "MEDIDA p0 0 200.0pt")
        texto = largura.relatorio(lista, *largura.medidas(log), [30, 32, 34, 36])
        self.assertIn("menor: as colunas iguais; nenhuma largura da faixa fica abaixo delas"
                      " (a melhor, 212pt, com :largura 32 a 34)", texto)
        self.assertNotIn("% abaixo", texto)

    def test_dois_pares_de_mesmo_rotulo_ficam_com_as_proprias_medidas(self):
        # Dois capítulos podem repetir o rótulo: o log nomeia o par pela
        # ordem, e cada um fica com a própria altura.
        lista = list(largura.pares(PAR % "")) * 2
        log = LOG + "IGUAIS p1 13107200\nMEDIDA p1 0 300.0pt\nMEDIDA p1 30 290.0pt\n"
        texto = largura.relatorio(lista, *largura.medidas(log), [30])
        self.assertIn("com 40 caracteres, 255pt", texto)
        self.assertIn("com 40 caracteres, 300pt", texto)

    def test_nenhuma_largura_da_faixa_cabe_e_ainda_diz_a_primeira(self):
        lista = list(largura.pares(PAR % ""))
        texto = largura.relatorio(lista, *largura.medidas(LOG), [90, 92])
        self.assertIn("menor: nenhuma largura da faixa cabe no par", texto)
        self.assertIn("não cabem: a partir de :largura 90", texto)

    def test_relatorio_diz_as_que_nao_cabem(self):
        lista = list(largura.pares(PAR % ""))
        texto = largura.relatorio(lista, *largura.medidas(LOG), [30, 32, 34, 36, 90, 92])
        self.assertIn("não cabem: a partir de :largura 90", texto)


class Faixa(unittest.TestCase):
    def test_faixa_invertida_passo_zero_ou_acima_do_teto_sai_antes_de_compilar(self):
        # Acima do teto, que fica longe da largura com que a conta da coluna
        # (a) passa do maior comprimento do TeX.
        for opcoes in (["--passo", "0"], ["--de", "40", "--ate", "20"], ["--de", "0"],
                       ["--ate", str(largura.TETO_DA_FAIXA + 1)]):
            with self.subTest(opcoes=opcoes):
                r = subprocess.run([sys.executable, str(SCRIPT), *opcoes, "/nada.tex"],
                                   capture_output=True, text=True)
                self.assertEqual(r.returncode, 2, r.stderr)
                self.assertIn("a faixa pede", r.stderr)

    def test_caminho_fora_dos_caracteres_testados_sai_antes_de_compilar(self):
        # Um # ou um { no caminho iria ao \input do corpo de cada par, e o
        # latexmk recusaria a aspa.
        for pasta in ("/tmp/a#b", "/tmp/a{b", '/tmp/a"b', "/tmp/a  b"):
            with self.subTest(pasta=pasta), \
                    mock.patch.object(largura.Path, "home", return_value=Path(pasta)):
                with self.assertRaises(SystemExit) as saida:
                    largura.compilar([], [30])
                self.assertIn("pode não o ler", str(saida.exception))

    def test_espaco_so_entre_dois_caracteres_do_caminho(self):
        # O espaço sozinho no meio passa; no começo, no fim ou dobrado,
        # não.
        for caminho, passa in (("/tmp/a b/.cache", True), (" /tmp/.cache", False),
                               ("/tmp/.cache ", False), ("/tmp/a  b", False)):
            with self.subTest(caminho=caminho):
                self.assertEqual(bool(largura.CAMINHO_DO_INPUT.fullmatch(caminho)), passa)

    def test_caminho_com_espaco_e_acento_passa_da_conferencia(self):
        # O caminho com eles chega à procura do latexmk.
        for pasta in ("/tmp/a b", "/tmp/ação_1.x-2"):
            with self.subTest(pasta=pasta), \
                    mock.patch.object(largura.Path, "home", return_value=Path(pasta)), \
                    mock.patch.object(largura.shutil, "which", return_value=None):
                with self.assertRaises(SystemExit) as saida:
                    largura.compilar([], [30])
                self.assertIn("sem latexmk", str(saida.exception))


@unittest.skipUnless(HOST is not None, "sem latexmk")
class ComOLatex(unittest.TestCase):
    def setUp(self):
        # Na pasta de usuário, que o host e o container enxergam igual.
        cache = Path.home() / ".cache"
        cache.mkdir(exist_ok=True)
        tmp = tempfile.TemporaryDirectory(dir=cache, prefix="test-largura-")
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)

    def test_script_mede_e_diz_as_que_nao_cabem(self):
        capitulo = self.tmp / "capitulo.tex"
        # A cor do destaque vem do preâmbulo do tcc.tex, como no capítulo;
        # o \fi do título não fecha o \ifdim das larguras que não cabem, e
        # o verbatim com uma chave avulsa, de um #+begin_example entre as
        # colunas, sai como no capítulo, e o \LaTeX@ do título é o \LaTeX
        # e uma arroba, como no capítulo, e não um comando só.
        capitulo.write_text((PAR % "").replace(
            "\\begin{minted}[]{typescript}\ntype",
            "\\begin{minted}[,highlightlines={1},highlightcolor=vrnevoa]{typescript}\ntype")
            .replace("{Classe}", "{Classe \\string\\fi}")
            .replace("{Função}", "{Função \\LaTeX@}")
            .replace("\\colunadecodigo[code:carrinho-copia]",
                     "\\begin{verbatim}\n{ \\fi\n\\end{verbatim}\n"
                     "\\colunadecodigo[code:carrinho-copia]"),
            encoding="utf-8")
        r = subprocess.run([sys.executable, str(SCRIPT), "--de", "20", "--ate", "200",
                            "--passo", "90", str(capitulo)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("naturais: (a) 23, (b) 36 caracteres", r.stdout)
        self.assertIn("menor:", r.stdout)
        self.assertIn("não cabem: a partir de :largura 110", r.stdout)

    def test_mede_a_altura_do_par_no_codigo(self):
        # O mesmo par, com as colunas iguais, num listing[htbp] do
        # documento, como no capítulo: a entrelinha simples do flutuante e
        # o espaço da lista do Código valem também para a medida.
        capitulo = self.tmp / "capitulo.tex"
        capitulo.write_text(PAR % "", encoding="utf-8")
        r = subprocess.run([sys.executable, str(SCRIPT), "--de", "20", "--ate", "20",
                            str(capitulo)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        medida = float(r.stdout.split("iguais: ")[1].split(", ")[1].split("pt")[0])
        par = PAR % ""
        bloco = par[par.index("\\begin{ladoalado}"):par.index("\\fonte")]
        doc = (largura.preambulo_do_tcc() + "\\newsavebox{\\caixa}\n\\begin{document}\n"
               "\\begin{listing}[htbp]\n\\begin{lrbox}{\\caixa}\\begin{minipage}{\\linewidth}\n"
               + bloco + "\\end{minipage}\\end{lrbox}\n"
               "\\typeout{ALTURA \\the\\dimexpr\\ht\\caixa+\\dp\\caixa\\relax}\n"
               "\\end{listing}\n\\end{document}\n")
        (self.tmp / "codigo.tex").write_text(doc, encoding="utf-8")
        c = subprocess.run(
            HOST + ["sh", "-c", 'cd "$1" && exec latexmk -lualatex -pvc- -view=none '
                    '-outdir="$2" -auxdir="$2" -interaction=nonstopmode -halt-on-error '
                    '"$2/codigo.tex"', "sh", str(largura.LATEX), str(self.tmp)],
            capture_output=True, text=True)
        self.assertEqual(c.returncode, 0, c.stdout[-2000:])
        log = (self.tmp / "codigo.log").read_text(encoding="utf-8", errors="replace")
        altura = float(log.split("ALTURA ")[1].split("pt")[0])
        self.assertAlmostEqual(medida, altura, delta=0.5)

    def test_referencia_que_o_tex_le_ganha_o_aviso(self):
        # Um par por título, numa compilação só. O \cref, sem o cleveref
        # no preâmbulo, não para a compilação, nem com a estrela, que não
        # imprime o rótulo; o \linhadocodigo sem o opcional, com ele vazio
        # ou só com um comentário chama o \ref*, e com o texto, não; o
        # \ref no $...$ de um comentário do código roda, pelo mathescape
        # do \setminted, e num comentário do título e num verbatim entre
        # as colunas, o TeX não o lê; o \edef do título não expande o
        # \ref, que roda depois, quando o título se imprime.
        segunda = "\\colunadecodigo[code:carrinho-copia]"
        rotulo = "code:x" + " palavra" * 30
        casos = {
            "ref": ("{Classe}", "{Classe do \\ref{code:x}}", "\\ref"),
            "edef": ("{Classe}", "{\\edef\\titulo{\\ref{code:x}}Classe do \\titulo}", "\\ref"),
            "cref": ("{Classe}", "{Classe da \\cref{%s}}" % rotulo, "\\cref"),
            "cref*": ("{Classe}", "{Classe da \\cref*{%s}}" % rotulo, "\\cref*"),
            "Cref": ("{Classe}", "{Classe da \\Cref{code:x}}", "\\Cref"),
            "mathescape": ("itens: number[] = [];", "itens: number[] = []; // $\\ref{code:x}$",
                           "\\ref"),
            "pageref": ("{Classe}", "{Classe da \\pageref{x}}", "\\pageref"),
            "eqref": ("{Classe}", "{Classe da \\eqref{x}}", "\\eqref, \\ref"),
            "autoref": ("{Classe}", "{Classe da \\autoref{x}}", "\\autoref"),
            "nameref": ("{Classe}", "{Classe da \\nameref{x}}", "\\nameref"),
            "linha": ("{Classe}", "{\\linhadocodigo{code:x}{3}}", "\\ref*"),
            "vazio": ("{Classe}", "{\\linhadocodigo[]{code:x}{3}}", "\\ref*"),
            "comentado": ("{Classe}", "{\\linhadocodigo[% c\n]{code:x}{3}}", "\\ref*"),
            "texto": ("{Classe}", "{\\linhadocodigo [linha]{code:x}{3}}", None),
            "comentario": ("{Classe}", "{Classe % \\ref{x}\n}", None),
            "verbatim": (segunda, "\\begin{verbatim}\n\\ref{x}\n\\end{verbatim}\n" + segunda,
                         None),
        }
        capitulo = self.tmp / "capitulo.tex"
        capitulo.write_text("".join(
            (PAR % "").replace("code:carrinhos", f"code:{nome}").replace(velho, novo)
            for nome, (velho, novo, _) in casos.items()), encoding="utf-8")
        r = subprocess.run([sys.executable, str(SCRIPT), "--de", "20", "--ate", "20",
                            str(capitulo)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        blocos = blocos_do_relatorio(r.stdout)
        for nome, (*_, aviso) in casos.items():
            with self.subTest(nome=nome):
                if aviso:
                    self.assertIn("  aviso: a medida, sem os rótulos do TCC, imprime como ??"
                                  f" o que rodou de {aviso}", blocos[nome].splitlines())
                else:
                    self.assertNotIn("aviso:", blocos[nome])
        # O rótulo longo, impresso como texto depois do ??, quebraria o
        # título em mais linhas.
        self.assertEqual(blocos["cref*"].split("iguais:")[1].split("\n")[0],
                         blocos["cref"].split("iguais:")[1].split("\n")[0])

    def test_compilacao_que_falha_nao_traz_as_referencias(self):
        # As referências vão só ao log, e não ao terminal, cujo fim vai à
        # mensagem de erro.
        capitulo = self.tmp / "capitulo.tex"
        capitulo.write_text((PAR % "").replace("{Classe}", "{Classe do \\ref{x} \\naoexiste}"),
                            encoding="utf-8")
        r = subprocess.run([sys.executable, str(SCRIPT), "--de", "20", "--ate", "20",
                            str(capitulo)], capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("a compilação falhou", r.stderr)
        self.assertNotIn("REFERENCIA", r.stderr)

    def test_largura_que_so_cabe_no_vao_estreito_nao_cabe(self):
        # Na mancha de 455pt, com caracteres de 5,18pt, a (b) ainda tem
        # largura no vão estreito em toda a faixa de 78 a 81, e no vão
        # largo do PDF do latexdiff, com os números de 8pt (32,8pt), só
        # até o :largura 79: o 80 já pararia o PDF do latexdiff com a (b)
        # mudada.
        capitulo = self.tmp / "capitulo.tex"
        capitulo.write_text(PAR % "", encoding="utf-8")
        r = subprocess.run([sys.executable, str(SCRIPT), "--de", "78", "--ate", "81",
                            str(capitulo)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("não cabem: a partir de :largura 80", r.stdout)


if __name__ == "__main__":
    unittest.main()
