#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Testes do bin/espaco-no-latexdiff.py, sem o latexdiff: os trechos são
a saída do latexdiff 1.4.0 com MAXCHANGESLETTER=0 (2026-11-28) para uma
letra a mais ou a menos numa palavra e para o trecho apagado que cola na
palavra de antes; os de comentário, de literal e de conflito são
construídos. O
EspacosEmVoltaDasMarcas de bin/test_latexdiff_tcc.py confere o PDF.

    python3 -m unittest discover -s bin -p 'test_*.py'
"""
import importlib.util
import os
import re
import unittest
from pathlib import Path

import git_isolado  # noqa: F401, tira do ambiente o repositório herdado

SCRIPT = Path(os.environ.get("ESPACO_NO_LATEXDIFF_SCRIPT",
                             Path(__file__).with_name("espaco-no-latexdiff.py")))
spec = importlib.util.spec_from_file_location("espaco_no_latexdiff", SCRIPT)
en = importlib.util.module_from_spec(spec)
spec.loader.exec_module(en)

DOC = "\\documentclass{article}\n\\begin{document}\n%s\n\\end{document}\n"


def consertar(corpo):
    tex = en.consertar(DOC % corpo)
    return tex.split("\\begin{document}\n", 1)[1].rsplit("\n\\end{document}", 1)[0]


def troca(velha, nova):
    return (f"\\DIFdelbegin \\DIFdel{{{velha}}}\\DIFdelend \\DIFaddbegin "
            f"\\DIFadd{{{nova}}}\\DIFaddend ")


class PorLetra(unittest.TestCase):
    def test_letra_no_fim_guarda_o_espaco(self):
        self.assertEqual(consertar("e " + troca("deixa ", "deixam ") + "a antiga"),
                         "e deixa\\DIFaddbegin \\DIFadd{m}\\DIFaddend{} a antiga")

    def test_letra_no_fim_antes_de_pontuacao_fica_colada(self):
        self.assertEqual(consertar("e " + troca("deixa", "deixam") + "."),
                         "e deixa\\DIFaddbegin \\DIFadd{m}\\DIFaddend .")

    def test_letra_apagada_no_fim_da_linha(self):
        self.assertEqual(consertar("os " + troca("gatos\n", "gato\n") + "pretos"),
                         "os gato\\DIFdelbegin \\DIFdel{s}\\DIFdelend{}\npretos")

    def test_letra_no_fim_do_documento(self):
        # Antes do \end{document}, o latexdiff não escreve o espaço depois
        # do \DIFaddend.
        texto = troca("gato", "gatos")[:-1]
        self.assertEqual(consertar("os " + texto),
                         "os gato\\DIFaddbegin \\DIFadd{s}\\DIFaddend ")

    def test_letra_no_meio(self):
        self.assertEqual(consertar("ele " + troca("canta ", "caanta ") + "bem"),
                         "ele ca\\DIFaddbegin \\DIFadd{a}\\DIFaddend nta bem")

    def test_troca_de_letra_fica_inteira(self):
        texto = "ele " + troca("cantou ", "cantor ") + "bem"
        self.assertEqual(consertar(texto), texto)

    def test_figura_fica_inteira(self):
        texto = ("x \\DIFdelbeginFL \\DIFdelFL{gato}\\DIFdelendFL "
                 "\\DIFaddbeginFL \\DIFaddFL{gatos}\\DIFaddendFL .")
        self.assertEqual(consertar(texto), texto)

    def test_marca_num_comentario_nao_conta(self):
        texto = "% " + troca("deixa ", "deixam ") + "a"
        self.assertEqual(consertar(texto), texto)

    def test_marca_num_literal_nao_conta(self):
        texto = "x \\verb|" + troca("gato ", "gatos ") + "a|"
        self.assertEqual(consertar(texto), texto)

    def test_acento_combinante_fica_com_a_letra(self):
        cafe = "cafe" + chr(0x301)  # o "é" decomposto
        self.assertEqual(consertar("um " + troca(cafe + " ", cafe + "s ") + "bom"),
                         "um " + cafe + "\\DIFaddbegin \\DIFadd{s}\\DIFaddend{} bom")

    def test_espaco_inseparavel_fica_depois_da_marca(self):
        # "deixa a" e "deixam a" com o U+00A0, e com o ~, que o latexdiff
        # já deixa fora da marca.
        nbsp = chr(0xA0)
        self.assertEqual(
            consertar("ele " + troca("deixa" + nbsp, "deixam" + nbsp) + "a"),
            "ele deixa\\DIFaddbegin \\DIFadd{m}\\DIFaddend{}" + nbsp + "a")
        # O estreito, U+202F: "gato preto" contra "gatos preto".
        estreito = chr(0x202F)
        self.assertEqual(
            consertar("o " + troca("gato" + estreito, "gatos" + estreito) + "preto"),
            "o gato\\DIFaddbegin \\DIFadd{s}\\DIFaddend{}" + estreito + "preto")
        self.assertEqual(consertar("ele " + troca("deixa", "deixam") + "~a"),
                         "ele deixa\\DIFaddbegin \\DIFadd{m}\\DIFaddend ~a")

    def test_combinante_fora_da_primeira_faixa_fica_com_a_letra(self):
        # U+1DC4, dos suplementos: "deixa" com ele contra o mesmo com "m".
        deixa = "deixa" + chr(0x1DC4)
        self.assertEqual(consertar("ele " + troca(deixa + " ", deixa + "m ") + "a"),
                         "ele " + deixa + "\\DIFaddbegin \\DIFadd{m}\\DIFaddend{} a")


class Colada(unittest.TestCase):
    def test_palavra_apagada_ganha_o_espaco(self):
        self.assertEqual(
            consertar("preços\\DIFdelbegin \\DIFdel{cria }\\DIFdelend uma"),
            "preços \\DIFdelbegin \\DIFdel{cria }\\DIFdelend uma")

    def test_acento_em_comando(self):
        self.assertEqual(
            consertar("a\\DIFdelbegin \\DIFdel{\\'eter }\\DIFdelend c"),
            "a \\DIFdelbegin \\DIFdel{\\'eter }\\DIFdelend c")

    def test_comando_de_fonte(self):
        self.assertEqual(
            consertar("a\\DIFdelbegin \\emph{\\DIFdel{b}} \\DIFdelend c\n"
                      "a\\DIFdelbegin \\textsc{\\DIFdel{b}} \\DIFdelend c"),
            "a \\DIFdelbegin \\emph{\\DIFdel{b}} \\DIFdelend c\n"
            "a \\DIFdelbegin \\textsc{\\DIFdel{b}} \\DIFdelend c")

    def test_textsl_e_textnormal(self):
        # "cães \textsl{bravos} aqui" contra "cães, aqui": o latexdiff põe
        # o \textsl, que conhece, fora do \DIFdel, e o \textnormal dentro.
        self.assertEqual(
            consertar("cães\\DIFdelbegin \\textsl{\\DIFdel{bravos}} %DIFAUXCMD\n"
                      "\\DIFdelend ,\n"
                      "cães\\DIFdelbegin \\DIFdel{\\textnormal{bravos} }\\DIFdelend ,"),
            "cães \\DIFdelbegin \\textsl{\\DIFdel{bravos}} %DIFAUXCMD\n"
            "\\DIFdelend ,\n"
            "cães \\DIFdelbegin \\DIFdel{\\textnormal{bravos} }\\DIFdelend ,")

    def test_comandos_de_fonte_dos_outros_filtros_estao_na_lista(self):
        def carregar(nome):
            caminho = SCRIPT.with_name(nome)
            spec = importlib.util.spec_from_file_location(caminho.stem, caminho)
            modulo = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(modulo)
            return modulo

        glossario = carregar("glossario-no-latexdiff.py")
        fonte = carregar("fonte-no-latexdiff.py")
        comandos = {c for c in glossario.COM_ARGUMENTO
                    if c == "emph" or c.startswith("text") and "cite" not in c}
        comandos |= {"TCC" + c for c in re.search(
            r"\(\?P<cmd>([a-z|]+)\)", fonte.DEVOLVER.pattern)[1].split("|")}
        self.assertGreater(len(comandos), 10)
        for c in sorted(comandos):
            self.assertRegex("\\" + c + "{", "^" + en.FONTE + "$")

    def test_parentese_fica_colado(self):
        # "\texttt{map(f)}" contra "\texttt{map}": o "(f)" já vinha colado.
        texto = "\\texttt{map\\DIFdelbegin \\DIFdel{(f)}\\DIFdelend }"
        self.assertEqual(consertar(texto), texto)

    def test_pontuacao_apagada_fica_colada(self):
        texto = "preços\\DIFdelbegin \\DIFdel{, e }\\DIFdelend uma"
        self.assertEqual(consertar(texto), texto)

    def test_depois_de_algarismo_fica_colada(self):
        # "2.5kg" e "2.5 kg" saem iguais do latexdiff contra "2.5,".
        texto = "2.5\\DIFdelbegin \\DIFdel{kg}\\DIFdelend ,"
        self.assertEqual(consertar(texto), texto)

    def test_ideograma_fica_colado(self):
        ha, mo = chr(0x306F), chr(0x3082)  # は e も, sem espaço entre palavras
        texto = (chr(0x732B) + "\\DIFdelbegin \\DIFdel{" + ha + "}\\DIFdelend "
                 "\\DIFaddbegin \\DIFadd{" + mo + "}\\DIFaddend x")
        self.assertEqual(consertar(texto), texto)

    def test_acento_combinante_antes_da_marca(self):
        cafe = "cafe" + chr(0x301)  # o "é" decomposto, contra "café,"
        self.assertEqual(
            consertar(cafe + "\\DIFdelbegin \\DIFdel{velho}\\DIFdelend ,"),
            cafe + " \\DIFdelbegin \\DIFdel{velho}\\DIFdelend ,")

    def test_depois_de_sinal_fica_colada(self):
        vezes, dividido = chr(0xD7), chr(0xF7)  # × e ÷, no meio da faixa latina
        texto = ("a" + vezes + "\\DIFdelbegin \\DIFdel{b}\\DIFdelend ,\n"
                 "a" + dividido + "\\DIFdelbegin \\DIFdel{b}\\DIFdelend ,")
        self.assertEqual(consertar(texto), texto)

    def test_letra_grega_e_cirilica_ganham_o_espaco(self):
        # "O λ cria" contra "O λ, as duas criam", e "O par λ uma" contra
        # "O par, as duas uma".
        lam, ja = chr(0x3BB), chr(0x44F)  # λ e я
        self.assertEqual(
            consertar("O " + lam + "\\DIFdelbegin \\DIFdel{cria }\\DIFdelend ,\n"
                      "O par\\DIFdelbegin \\DIFdel{" + lam + " }\\DIFdelend ,\n"
                      "O " + ja + "\\DIFdelbegin \\DIFdel{" + ja + " }\\DIFdelend ,"),
            "O " + lam + " \\DIFdelbegin \\DIFdel{cria }\\DIFdelend ,\n"
            "O par \\DIFdelbegin \\DIFdel{" + lam + " }\\DIFdelend ,\n"
            "O " + ja + " \\DIFdelbegin \\DIFdel{" + ja + " }\\DIFdelend ,")

    def test_acento_com_chaves_fica_colado(self):
        # "caf\'{e} aqui" contra "caf, aqui" e "a\c{c}\~{a}o aqui" contra
        # "a\c{c}, aqui": o latexdiff não junta o acento com chaves às
        # letras vizinhas, e o trecho apagado vem colado de propósito. Do
        # outro lado da marca, o "caf\'{e}" antes de "cria" também fica.
        texto = ("caf\\DIFdelbegin \\DIFdel{\\'{e} }\\DIFdelend ,\n"
                 "a\\c{c}\\DIFdelbegin \\DIFdel{\\~{a}o }\\DIFdelend ,\n"
                 "caf\\'{e}\\DIFdelbegin \\DIFdel{cria }\\DIFdelend ,\n"
                 "a\\DIFdelbegin \\DIFdel{\\c {c}a }\\DIFdelend ,\n"
                 "a\\DIFdelbegin \\DIFdel{\\cite{x} }\\DIFdelend ,")
        self.assertEqual(consertar(texto), texto)

    def test_acento_sem_chaves_conta_como_letra(self):
        # "caf\'e cria" contra "caf\'e,".
        self.assertEqual(
            consertar("caf\\'e\\DIFdelbegin \\DIFdel{cria }\\DIFdelend ,"),
            "caf\\'e \\DIFdelbegin \\DIFdel{cria }\\DIFdelend ,")

    def test_marcador_do_realce_antes_do_bloco(self):
        # "\realce{O par dos preços} cria" contra "\realce{O par dos
        # preços}, as duas criam", com os marcadores do
        # bin/realce-no-latexdiff.py.
        self.assertEqual(
            consertar("preços\\REALCEfim{}\\DIFdelbegin \\DIFdel{cria }\\DIFdelend ,"),
            "preços\\REALCEfim{} \\DIFdelbegin \\DIFdel{cria }\\DIFdelend ,")
        texto = "o \\REALCEinicio{}\\DIFdelbegin \\DIFdel{cria }\\DIFdelend ,"
        self.assertEqual(consertar(texto), texto)

    def test_palavra_depois_da_quebra_de_linha_ganha_o_espaco(self):
        # "igual.\\palavra cria" contra "igual.\\palavra, as duas criam".
        self.assertEqual(
            consertar("igual.\\\\palavra\\DIFdelbegin \\DIFdel{cria }\\DIFdelend ,"),
            "igual.\\\\palavra \\DIFdelbegin \\DIFdel{cria }\\DIFdelend ,")

    def test_letra_pelo_nome_do_unicode(self):
        # "ⱥ" (U+2C65), latina fora das faixas da latina acentuada, e "Ꙁ"
        # (U+A640), cirílica, ganham o espaço; "Ϣ" (U+03E2), copta no
        # bloco do grego, fica colado.
        latina, cirilica, copta = chr(0x2C65), chr(0xA640), chr(0x3E2)
        self.assertEqual(
            consertar("O " + latina + "\\DIFdelbegin \\DIFdel{cria }\\DIFdelend ,\n"
                      "O " + cirilica + "\\DIFdelbegin \\DIFdel{cria }\\DIFdelend ,"),
            "O " + latina + " \\DIFdelbegin \\DIFdel{cria }\\DIFdelend ,\n"
            "O " + cirilica + " \\DIFdelbegin \\DIFdel{cria }\\DIFdelend ,")
        texto = "O " + copta + "\\DIFdelbegin \\DIFdel{cria }\\DIFdelend ,"
        self.assertEqual(consertar(texto), texto)

    def test_acento_de_letra_com_espaco(self):
        # "cães \c ca agora" contra "cães, agora".
        self.assertEqual(
            consertar("cães\\DIFdelbegin \\DIFdel{\\c ca }\\DIFdelend ,"),
            "cães \\DIFdelbegin \\DIFdel{\\c ca }\\DIFdelend ,")

    def test_comando_apagado_comentado_antes_do_bloco(self):
        # "preços \realce{cria uma lista nova} fim" contra "preços, as duas
        # criam fim": o realce que saiu inteiro deixa o marcador numa
        # linha %DIFDELCMD.
        self.assertEqual(
            consertar("preços\\DIFdelbegin %DIFDELCMD < \\REALCEinicio{}%%%\n"
                      "\\DIFdel{cria uma lista nova}%DIFDELCMD < \\REALCEfim{} %%%\n"
                      "\\DIFdelend ,"),
            "preços \\DIFdelbegin %DIFDELCMD < \\REALCEinicio{}%%%\n"
            "\\DIFdel{cria uma lista nova}%DIFDELCMD < \\REALCEfim{} %%%\n"
            "\\DIFdelend ,")

    def test_depois_de_fechamento_ganha_o_espaco(self):
        # "o \emph{framework} cria" contra "o \emph{framework}, as duas
        # criam", e o mesmo depois do "(2020)", das aspas e do \cite.
        antes = ("\\emph{framework}", "Silva (2020)", "``estado''",
                 "\\cite{x}", "[1]", "o “estado”",
                 "\\textcite[p.~3]{x}", "\\cites{a}{b}", "\\enquote{a {b} c}",
                 "«estado»", "\\TCCabreaspas{o}estado\\TCCfechaaspas{o}",
                 "a \\gls{pr}", "\\glspl{tecnologia}", "\\Gls{pr}",
                 "\\Glspl{tecnologia}", "\\autocite{x}", "\\citeauthor{x}",
                 "\\citeyear{x}", "Seção~\\ref{x}", "\\autoref{x}")
        texto = "\n".join(a + "\\DIFdelbegin \\DIFdel{cria }\\DIFdelend ,"
                          for a in antes)
        self.assertEqual(consertar(texto),
                         "\n".join(a + " \\DIFdelbegin \\DIFdel{cria }\\DIFdelend ,"
                                   for a in antes))

    def test_depois_de_comando_que_nao_imprime_o_argumento_fica_colada(self):
        # "\alvopergunta{p1}Pergunta-se" abre o parágrafo, e o "{[}" é o
        # colchete que abre, como o exportador do org o escreve.
        antes = ("\\alvopergunta{p1}", "\\ldots{}", "{[}", "caf{\\'e}",
                 "d'", "d’", "\\label{x}", "\\{a\\}", "gato\\}", "\\verb)gato)",
                 "\\verb|a}|", "\"gato\"")
        texto = "\n".join(a + "\\DIFdelbegin \\DIFdel{cria }\\DIFdelend ,"
                          for a in antes)
        self.assertEqual(consertar(texto), texto)

    def test_depois_de_palavra_de_controle_fica_colada(self):
        texto = "\\ldots\\DIFdelbegin \\DIFdel{x}\\DIFdelend ,"
        self.assertEqual(consertar(texto), texto)

    def test_troca_colada_fica_inteira(self):
        self.assertEqual(consertar("deixa" + troca("s ", "sm ") + "a"),
                         "deixa " + troca("s ", "sm ") + "a")


if __name__ == "__main__":
    unittest.main()
