#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Testes do bin/marcar-quebras.py, sem o latexdiff: os trechos vêm
da saída do latexdiff 1.4.0 (2026-10-08) para dois parágrafos fundidos, um
dividido, um apagado inteiro e um inserido inteiro, uma sequência de linhas
em branco inserida, uma listagem minted inserida e outra apagada e uma
figura tikzpicture inserida e outra apagada (construídas pelo rastro do
minted). São construídos sobre esse rastro a sequência de linhas em
branco apagada e a figura apagada que passa também pelo
bin/figura-no-latexdiff.py. O trecho do float é construído: o latexdiff
abre a tabela com \\DIFaddbegin, sem FL, e usa \\DIFaddFL só no
conteúdo; o teste cobre os blocos FL do latexdiff entre os marcos
antigos (v0.1..v0.4).

    python3 -m unittest discover -s bin -p 'test_*.py'
"""
import importlib.util
import os
import subprocess
import sys
import unittest
from pathlib import Path

import git_isolado  # noqa: F401, tira do ambiente o repositório herdado

SCRIPT = Path(os.environ.get("MARCAR_QUEBRAS_SCRIPT",
                             Path(__file__).with_name("marcar-quebras.py")))
spec = importlib.util.spec_from_file_location("marcar_quebras", SCRIPT)
mq = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mq)

# O PICTUREENV que o bin/latexdiff-tcc.sh passa ao filtro, pela mesma
# expansão da linha PICT= do script.
PICTUREENV = subprocess.run(
    ["bash", "-c", 'eval "$(grep "^PICT=" "$1")"; printf %s "${PICT#PICTUREENV=}"', "_",
     str(Path(__file__).with_name("latexdiff-tcc.sh"))],
    capture_output=True, text=True, check=True).stdout

PREAMBULO = """\\documentclass{article}
\\providecommand{\\DIFaddbegin}{} %DIF PREAMBLE

\\providecommand{\\DIFdelbegin}{} %DIF PREAMBLE
\\begin{document}
"""


def marcar(texto):
    return mq.marcar(texto, PICTUREENV)


# O que fica no lugar da linha em branco que o latexdiff mantém antes dos
# parágrafos apagados inteiros e da última quebra apagada antes do texto da
# versão nova: o TeX decide. Com um parágrafo aberto, o ¶ sai ali e a
# quebra do fim é um \par; em modo vertical (depois de um título ou de uma
# lista), sai ali o \par da linha em branco, que o \@doendpe do LaTeX
# espera depois de uma lista para devolver o recuo ao parágrafo seguinte,
# e a do fim é o ¶ da quebra removida, como sem a troca. O \P aparece uma
# vez só, porque o bin/anotar-latexdiff.py conta os parágrafos que saíram
# pelo \P dos \DIFdel.
ANTES = ("\\gdef\\DIFquebrafim{\\ifhmode\\DIFdel{\\P}\\ \\fi}"
         "\\ifhmode\\DIFquebrafim\\global\\let\\DIFquebrafim\\par"
         "\\else\\par\\fi\n")
FIM = "\\DIFquebrafim\n"
APAGADO_NO_FIM_DO_DE_ANTES = """Um dois.
""" + ANTES + """%
\\DIFdelbegin \\DIFdel{Tres quatro.
}%DIFDELCMD <
""" + FIM + """%
%DIFDELCMD < %%%
\\DIFdelend Cinco seis.
"""


class Marcar(unittest.TestCase):
    def test_quebra_removida_ganha_pilcrow_riscado_no_meio_do_paragrafo(self):
        # A linha em branco vira "%", e o parágrafo continua, com o ¶ entre
        # "gama." e "Delta", e o espaço depois dele, o "\\ ". O
        # \\ifhmode cala o ¶ depois de título, tabela ou lista, onde a linha
        # em branco não fecha parágrafo: o TeX decide, não o filtro.
        tex = PREAMBULO + """Alfa beta gama.
\\DIFdelbegin %DIFDELCMD < 

%DIFDELCMD < %%%
\\DIFdelend Delta epsilon zeta.
"""
        self.assertEqual(marcar(tex), PREAMBULO + """Alfa beta gama.
\\DIFdelbegin %DIFDELCMD < 
\\ifhmode\\DIFdel{\\P}\\ \\fi
%
%DIFDELCMD < %%%
\\DIFdelend Delta epsilon zeta.
""")

    def test_sequencia_de_linhas_em_branco_removida_some_inteira(self):
        # Uma linha em branco que sobrasse da sequência quebraria o
        # parágrafo sozinha. Trecho construído: o latexdiff 1.4.0 deixa
        # uma linha só na sequência apagada (2026-11-11), e o filtro não
        # deve contar com isso.
        tex = PREAMBULO + """Alfa beta.
\\DIFdelbegin %DIFDELCMD < 


%DIFDELCMD < %%%
\\DIFdelend Gama delta.
"""
        self.assertEqual(marcar(tex), PREAMBULO + """Alfa beta.
\\DIFdelbegin %DIFDELCMD < 
\\ifhmode\\DIFdel{\\P}\\ \\fi
%
%
%DIFDELCMD < %%%
\\DIFdelend Gama delta.
""")

    def test_quebra_inserida_ganha_pilcrow_sublinhado_antes_da_linha_em_branco(self):
        tex = PREAMBULO + """Eta teta
\\DIFaddbegin 

\\DIFaddend iota kapa.
"""
        self.assertEqual(marcar(tex), PREAMBULO + """Eta teta
\\DIFaddbegin 
\\ifhmode\\DIFadd{\\P}\\fi

\\DIFaddend iota kapa.
""")

    def test_paragrafo_apagado_e_outro_inserido_na_mesma_mudanca(self):
        # "Cinco seis." abre, na versão nova, o parágrafo depois de "Um
        # dois.": a quebra que o latexdiff mantém vai para a última quebra
        # apagada antes dele, e "Tres quatro." sai no fim de "Um dois.".
        tex = PREAMBULO + """Um dois.

\\DIFdelbegin \\DIFdel{Tres quatro.
}%DIFDELCMD <

%DIFDELCMD < %%%
\\DIFdel{Cinco seis}\\DIFdelend \\DIFaddbegin \\DIFadd{Cinco seis.
}

\\DIFadd{Sete oito}\\DIFaddend .
"""
        self.assertEqual(marcar(tex), PREAMBULO + """Um dois.
""" + ANTES + """%
\\DIFdelbegin \\DIFdel{Tres quatro.
}%DIFDELCMD <
""" + FIM + """%
%DIFDELCMD < %%%
\\DIFdel{Cinco seis}\\DIFdelend \\DIFaddbegin \\DIFadd{Cinco seis.
}
\\ifhmode\\DIFadd{\\P}\\fi

\\DIFadd{Sete oito}\\DIFaddend .
""")

    def test_paragrafos_apagados_inteiros_saem_no_fim_do_de_antes(self):
        # O latexdiff 1.4.0 deixa a linha em branco antes do bloco e apaga
        # as que fecham os parágrafos dele (texto/latex/intro.tex,
        # 2026-12-06, com o \cite e o \notamudou tirados). A quebra que fica
        # vai para depois do bloco, e o ¶ dela, para antes: o parágrafo que
        # segue começa no PDF onde começa no texto novo, e o apagado sai no
        # fim do de antes, e não no começo do de depois.
        tex = PREAMBULO + """Um dois.

\\DIFdelbegin \\DIFdel{Tres quatro.
}%DIFDELCMD <

%DIFDELCMD < %%%
\\DIFdel{Cinco seis.
}%DIFDELCMD <

%DIFDELCMD < %%%
\\DIFdelend Sete oito.
"""
        self.assertEqual(marcar(tex), PREAMBULO + """Um dois.
""" + ANTES + """%
\\DIFdelbegin \\DIFdel{Tres quatro.
}%DIFDELCMD <
\\ifhmode\\DIFdel{\\P}\\ \\fi
%
%DIFDELCMD < %%%
\\DIFdel{Cinco seis.
}%DIFDELCMD <
""" + FIM + """%
%DIFDELCMD < %%%
\\DIFdelend Sete oito.
""")

    def test_paragrafo_apagado_inteiro_sai_no_fim_do_de_antes(self):
        tex = PREAMBULO + """Um dois.

\\DIFdelbegin \\DIFdel{Tres quatro.
}%DIFDELCMD <

%DIFDELCMD < %%%
\\DIFdelend Cinco seis.
"""
        self.assertEqual(marcar(tex), PREAMBULO + APAGADO_NO_FIM_DO_DE_ANTES)

    def test_apagado_inteiro_com_o_texto_que_fica_na_linha_seguinte(self):
        # O \\DIFdelend sozinho na linha, ou seguido de um comentário: o
        # texto que fica vem antes da próxima linha em branco, e não na
        # mesma linha.
        for depois in ("\n", " % nota\n"):
            with self.subTest(depois=depois):
                tex = PREAMBULO + """Um dois.

\\DIFdelbegin \\DIFdel{Tres quatro.
}%DIFDELCMD <

%DIFDELCMD < %%%
\\DIFdelend""" + depois + """Cinco seis.
"""
                self.assertEqual(marcar(tex), PREAMBULO + APAGADO_NO_FIM_DO_DE_ANTES.replace(
                    "\\DIFdelend Cinco", "\\DIFdelend" + depois + "Cinco"))

    def test_apagado_inteiro_recuado(self):
        # O latexdiff 1.4.0 põe antes do \\DIFdelbegin o recuo da linha do
        # .tex.
        tex = PREAMBULO + """Um dois.

  \\DIFdelbegin \\DIFdel{Tres quatro.
}%DIFDELCMD <

%DIFDELCMD < %%%
\\DIFdelend Cinco seis.
"""
        self.assertEqual(marcar(tex), PREAMBULO + APAGADO_NO_FIM_DO_DE_ANTES.replace(
            "\\DIFdelbegin", "  \\DIFdelbegin"))

    def test_linhas_mantidas_separadas_por_comentario_sao_uma_quebra(self):
        # Trecho construído sobre o do apagado inteiro, com um comentário
        # entre duas linhas em branco mantidas antes do bloco: o TeX lê as
        # duas como uma quebra só, e a troca vai na primeira, que fecha o
        # parágrafo aberto. Na segunda, o TeX já está em modo vertical, e o
        # apagado sairia no começo do parágrafo seguinte.
        tex = PREAMBULO + """Um dois.

% nota

\\DIFdelbegin \\DIFdel{Tres quatro.
}%DIFDELCMD <

%DIFDELCMD < %%%
\\DIFdelend Cinco seis.
"""
        self.assertEqual(marcar(tex), PREAMBULO + APAGADO_NO_FIM_DO_DE_ANTES.replace(
            "%\n\\DIFdelbegin", "%\n% nota\n\\DIFdelbegin"))

    def test_linhas_mantidas_separadas_por_codigo_apagado_sao_uma_quebra(self):
        # Trecho construído sobre o do apagado inteiro, com um comando
        # apagado entre duas linhas em branco mantidas antes do bloco: as
        # marcas e o "%DIFDELCMD < " não põem nada no PDF, e o TeX lê as
        # duas linhas como uma quebra só, como as separadas só por
        # comentário.
        meio = ("\\DIFdelbegin %DIFDELCMD < \\vspace{1em}\n"
                "%DIFDELCMD < %%%\n\\DIFdelend\n")
        tex = PREAMBULO + "Um dois.\n\n" + meio + """
\\DIFdelbegin \\DIFdel{Tres quatro.
}%DIFDELCMD <

%DIFDELCMD < %%%
\\DIFdelend Cinco seis.
"""
        self.assertEqual(marcar(tex), PREAMBULO + APAGADO_NO_FIM_DO_DE_ANTES.replace(
            "%\n\\DIFdelbegin", "%\n" + meio + "\\DIFdelbegin", 1))

    def test_comentario_entre_o_apagado_e_a_linha_mantida_e_transparente(self):
        # Saída do latexdiff 1.4.0 (2026-12-06) para "Um dois.", "Tres
        # quatro." e "Cinco seis." com um comentário antes, depois ou dos
        # dois lados do parágrafo apagado, entre linhas em branco. Depois
        # dele, o latexdiff põe o comentário no fim do \\DIFdelend e mantém
        # a linha em branco que vem em seguida. Na versão nova, as linhas
        # mantidas dos dois lados são uma quebra só, como as separadas só
        # por comentário: a saída é a do apagado sem comentário, com o
        # comentário no lugar e sem as linhas mantidas depois da primeira.
        antes, depois = "% nota\n\n", " % outra\n\n"
        for com_antes, com_depois in ((True, False), (False, True), (True, True)):
            with self.subTest(antes=com_antes, depois=com_depois):
                tex = PREAMBULO + "Um dois.\n\n" + (antes if com_antes else "") + """\\DIFdelbegin \\DIFdel{Tres quatro.
}%DIFDELCMD <

%DIFDELCMD < %%%
\\DIFdelend""" + (depois if com_depois else " ") + "Cinco seis.\n"
                esperado = APAGADO_NO_FIM_DO_DE_ANTES
                if com_antes:
                    esperado = esperado.replace("%\n\\DIFdelbegin", "%\n% nota\n\\DIFdelbegin")
                if com_depois:
                    esperado = esperado.replace("\\DIFdelend Cinco", "\\DIFdelend % outra\nCinco")
                self.assertEqual(marcar(tex), PREAMBULO + esperado)

    def test_linha_mantida_entre_dois_apagados_entra_numa_troca_so(self):
        # Trecho construído sobre o do apagado inteiro, com dois parágrafos
        # apagados e uma linha em branco mantida entre eles, depois do
        # \\DIFdelend, seguido ou não de um comentário. A linha do meio é
        # da quebra da primeira mantida: sai da saída, e não ganha outro
        # ANTES, que daria dois \\gdef e um \\P a mais no PDF.
        for depois in (" % nota\n", "\n"):
            with self.subTest(depois=depois):
                tex = PREAMBULO + """Um dois.

\\DIFdelbegin \\DIFdel{Apagado A.
}%DIFDELCMD <

%DIFDELCMD < %%%
\\DIFdelend""" + depois + """
\\DIFdelbegin \\DIFdel{Apagado B.
}%DIFDELCMD <

%DIFDELCMD < %%%
\\DIFdelend Cinco seis.
"""
                self.assertEqual(marcar(tex), PREAMBULO + """Um dois.
""" + ANTES + """%
\\DIFdelbegin \\DIFdel{Apagado A.
}%DIFDELCMD <
\\ifhmode\\DIFdel{\\P}\\ \\fi
%
%DIFDELCMD < %%%
\\DIFdelend""" + depois + """\\DIFdelbegin \\DIFdel{Apagado B.
}%DIFDELCMD <
""" + FIM + """%
%DIFDELCMD < %%%
\\DIFdelend Cinco seis.
""")

    def test_linha_mantida_depois_do_apagado_nao_separa_as_figuras(self):
        # Trecho construído sobre o do apagado inteiro e o da figura
        # apagada: o bloco apagado acaba num tikzpicture velho depois da
        # quebra apagada, e a linha em branco mantida depois do \\DIFdelend
        # é o único separador antes do tikzpicture novo. O
        # bin/figura-no-latexdiff.py, que roda depois deste filtro, só junta
        # o apagado e o acrescentado separados só por espaços; a linha
        # mantida, que é da quebra da primeira, não pode deixar texto entre
        # os dois blocos.
        spec_f = importlib.util.spec_from_file_location(
            "figura_no_latexdiff", Path(__file__).with_name("figura-no-latexdiff.py"))
        fig = importlib.util.module_from_spec(spec_f)
        spec_f.loader.exec_module(fig)
        tex = PREAMBULO + """Um dois.

\\DIFdelbegin \\DIFdel{Tres quatro.
}%DIFDELCMD <

%DIFDELCMD < \\begin{tikzpicture}
%DIFDELCMD < \\node (a) {Alfa};
%DIFDELCMD < \\end{tikzpicture}
%DIFDELCMD < %%%
\\DIFdelend

\\DIFaddbegin \\begin{tikzpicture}
\\node (a) {Beta};
\\end{tikzpicture}
\\DIFaddend Cinco seis.
"""
        saida = marcar(tex)
        self.assertIn(mq.FIM, saida)  # a troca da quebra acontece
        corpo = saida[saida.index("\\begin{document}"):]
        pares = [(a and a.lado, b and b.lado)
                 for a, b in fig.trocas(fig.sd.ler(corpo, desde=0))]
        self.assertEqual(pares, [("del", "add")])

    def test_begin_num_verb_ou_num_comentario_do_apagado_nao_conta(self):
        # Só o \\begin que o TeX lê como comando segura a troca: o de um
        # código em linha ou de um comentário é texto.
        for trecho in ("\\verb|\\begin{minted}|", "% \\begin{minted}\n"):
            with self.subTest(trecho=trecho):
                tex = PREAMBULO + """Um dois.

\\DIFdelbegin \\DIFdel{Tres """ + trecho + """quatro.
}%DIFDELCMD <

%DIFDELCMD < %%%
\\DIFdelend Cinco seis.
"""
                self.assertEqual(marcar(tex), PREAMBULO + APAGADO_NO_FIM_DO_DE_ANTES.replace(
                    "Tres quatro", "Tres " + trecho + "quatro"))

    def test_apagado_inteiro_depois_de_float_apagado_fica(self):
        # A linha em branco depois do \\DIFdelend de um float apagado é a
        # que o bin/movida-no-latexdiff.py procura como parágrafo novo: a
        # troca não a toca, e o apagado sai como antes, no começo do
        # parágrafo seguinte.
        tex = PREAMBULO + """Um dois.

\\DIFdelbegin %DIFDELCMD < \\begin{figure}
%DIFDELCMD < \\end{figure}
%DIFDELCMD < %%%
\\DIFdelend

\\DIFdelbegin \\DIFdel{Tres quatro.
}%DIFDELCMD <

%DIFDELCMD < %%%
\\DIFdelend Cinco seis.
"""
        self.assertEqual(marcar(tex), PREAMBULO + """Um dois.

\\DIFdelbegin %DIFDELCMD < \\begin{figure}
%DIFDELCMD < \\end{figure}
%DIFDELCMD < %%%
\\DIFdelend

\\DIFdelbegin \\DIFdel{Tres quatro.
}%DIFDELCMD <
\\ifhmode\\DIFdel{\\P}\\ \\fi
%
%DIFDELCMD < %%%
\\DIFdelend Cinco seis.
""")

    def test_float_no_bloco_apagado_fica(self):
        # O float apagado no mesmo bloco dos parágrafos: a linha em branco
        # em volta dele é a do bin/movida-no-latexdiff.py.
        tex = PREAMBULO + """Um dois.

\\DIFdelbegin \\DIFdel{Tres quatro.
}%DIFDELCMD <

%DIFDELCMD < \\begin{figure}
%DIFDELCMD < \\end{figure}
%DIFDELCMD < %%%
\\DIFdelend Cinco seis.
"""
        self.assertEqual(marcar(tex), PREAMBULO + """Um dois.

\\DIFdelbegin \\DIFdel{Tres quatro.
}%DIFDELCMD <
\\ifhmode\\DIFdel{\\P}\\ \\fi
%
%DIFDELCMD < \\begin{figure}
%DIFDELCMD < \\end{figure}
%DIFDELCMD < %%%
\\DIFdelend Cinco seis.
""")

    def test_apagado_inteiro_depois_de_lista(self):
        # Depois da lista, em modo vertical, o ANTES dá o \\par da linha em
        # branco que ele tira: sem ele, o \\@doendpe tira o recuo do
        # parágrafo seguinte.
        tex = PREAMBULO + """\\begin{itemize}
\\item Alfa.
\\end{itemize}

\\DIFdelbegin \\DIFdel{Tres quatro.
}%DIFDELCMD <

%DIFDELCMD < %%%
\\DIFdelend Cinco seis.
"""
        self.assertEqual(marcar(tex), PREAMBULO + APAGADO_NO_FIM_DO_DE_ANTES.replace(
            "Um dois.\n", "\\begin{itemize}\n\\item Alfa.\n\\end{itemize}\n"))

    def test_apagado_inteiro_com_o_paragrafo_seguinte_editado(self):
        # Saída do latexdiff 1.4.0 (2026-12-06) para "Delete this text."
        # apagado e "Charlie delta." trocado por "Echo delta.": o
        # "Charlie" apagado fica no bloco, depois da quebra apagada, e o
        # texto da versão nova vem depois do bloco.
        tex = PREAMBULO + """Um dois.

\\DIFdelbegin \\DIFdel{Delete this text.
}%DIFDELCMD <

%DIFDELCMD < %%%
\\DIFdel{Charlie }\\DIFdelend \\DIFaddbegin \\DIFadd{Echo }\\DIFaddend delta.
"""
        self.assertEqual(marcar(tex), PREAMBULO + """Um dois.
""" + ANTES + """%
\\DIFdelbegin \\DIFdel{Delete this text.
}%DIFDELCMD <
""" + FIM + """%
%DIFDELCMD < %%%
\\DIFdel{Charlie }\\DIFdelend \\DIFaddbegin \\DIFadd{Echo }\\DIFaddend delta.
""")

    def test_quote_apagado_inteiro(self):
        # Saída do latexdiff 1.4.0 (2026-12-06) para uma citação quote
        # apagada entre dois parágrafos: o \\begin comentado não é float.
        tex = PREAMBULO + """Um dois.

\\DIFdelbegin %DIFDELCMD < \\begin{quote}
%DIFDELCMD < %%%
\\DIFdel{Tres quatro.
}%DIFDELCMD < \\end{quote}
%DIFDELCMD <

%DIFDELCMD < %%%
\\DIFdelend Cinco seis.
"""
        self.assertEqual(marcar(tex), PREAMBULO + """Um dois.
""" + ANTES + """%
\\DIFdelbegin %DIFDELCMD < \\begin{quote}
%DIFDELCMD < %%%
\\DIFdel{Tres quatro.
}%DIFDELCMD < \\end{quote}
%DIFDELCMD <
""" + FIM + """%
%DIFDELCMD < %%%
\\DIFdelend Cinco seis.
""")

    def test_dois_blocos_apagados_seguidos(self):
        # Trecho construído: dois blocos apagados, cada um com a quebra
        # apagada, separados só pelo fim da linha. A quebra que fica vai
        # para a última, a do segundo bloco.
        tex = PREAMBULO + """Um dois.

\\DIFdelbegin \\DIFdel{Tres quatro.
}%DIFDELCMD <

%DIFDELCMD < %%%
\\DIFdelend
\\DIFdelbegin \\DIFdel{Cinco seis.
}%DIFDELCMD <

%DIFDELCMD < %%%
\\DIFdelend Sete oito.
"""
        self.assertEqual(marcar(tex), PREAMBULO + """Um dois.
""" + ANTES + """%
\\DIFdelbegin \\DIFdel{Tres quatro.
}%DIFDELCMD <
\\ifhmode\\DIFdel{\\P}\\ \\fi
%
%DIFDELCMD < %%%
\\DIFdelend
\\DIFdelbegin \\DIFdel{Cinco seis.
}%DIFDELCMD <
""" + FIM + """%
%DIFDELCMD < %%%
\\DIFdelend Sete oito.
""")

    def test_bloco_apagado_colado_a_outro(self):
        # Trecho construído: um bloco apagado sem quebra, colado ao bloco
        # dos parágrafos apagados, só com um comentário entre os dois.
        tex = PREAMBULO + """Um dois.

\\DIFdelbegin \\DIFdel{Velho }\\DIFdelend %
\\DIFdelbegin \\DIFdel{Tres quatro.
}%DIFDELCMD <

%DIFDELCMD < %%%
\\DIFdelend Cinco seis.
"""
        self.assertEqual(marcar(tex), PREAMBULO + """Um dois.
""" + ANTES + """%
\\DIFdelbegin \\DIFdel{Velho }\\DIFdelend %
\\DIFdelbegin \\DIFdel{Tres quatro.
}%DIFDELCMD <
""" + FIM + """%
%DIFDELCMD < %%%
\\DIFdelend Cinco seis.
""")

    def test_apagado_inteiro_antes_do_fim_do_documento_fica(self):
        # Saída do latexdiff 1.4.0 (2026-12-06) para o último parágrafo
        # apagado: o \\end{document} não é texto da versão nova, e não há
        # parágrafo seguinte a abrir.
        tex = PREAMBULO + """Um dois.

 \\DIFdelbegin \\DIFdel{Tres quatro.
}%DIFDELCMD <

%DIFDELCMD <  %%%
\\DIFdelend\\end{document}
"""
        self.assertEqual(marcar(tex), PREAMBULO + """Um dois.

 \\DIFdelbegin \\DIFdel{Tres quatro.
}%DIFDELCMD <
\\ifhmode\\DIFdel{\\P}\\ \\fi
%
%DIFDELCMD <  %%%
\\DIFdelend\\end{document}
""")

    def test_linha_em_branco_fora_dos_blocos_e_no_preambulo_fica(self):
        tex = PREAMBULO + """Um dois.

\\DIFaddbegin \\DIFadd{tres }\\DIFaddend quatro.

Cinco.
"""
        self.assertEqual(marcar(tex), tex)

    def test_sequencia_de_linhas_em_branco_e_uma_quebra_so(self):
        # O latexdiff deixa as linhas em branco extras junto do \\PAR, dentro
        # do bloco; o LaTeX as lê como uma quebra só.
        tex = PREAMBULO + """A b c.
\\DIFaddbegin 



\\DIFaddend D e f.
"""
        self.assertEqual(marcar(tex), PREAMBULO + """A b c.
\\DIFaddbegin 
\\ifhmode\\DIFadd{\\P}\\fi



\\DIFaddend D e f.
""")

    def test_linha_em_branco_dentro_de_minted_inserido_e_codigo(self):
        # O PICTUREENV do latexdiff-tcc.sh faz o latexdiff inserir a listagem
        # inteira, sem marcação por dentro.
        tex = PREAMBULO + """Antes.
\\DIFaddbegin \\begin{minted}{js}
let a = 1;

let b = 2;
\\end{minted}

\\DIFadd{Depois.}\\DIFaddend
"""
        self.assertEqual(marcar(tex), PREAMBULO + """Antes.
\\DIFaddbegin \\begin{minted}{js}
let a = 1;

let b = 2;
\\end{minted}
\\ifhmode\\DIFadd{\\P}\\fi

\\DIFadd{Depois.}\\DIFaddend
""")

    def test_linha_em_branco_dentro_de_minted_apagado_e_codigo(self):
        # O latexdiff comenta a listagem apagada linha a linha, menos a linha
        # em branco, que sai crua; o \\begin{minted} comentado basta para
        # reconhecê-la como código. A quebra mantida antes da listagem vai
        # para a de depois dela, como nos parágrafos apagados inteiros.
        tex = PREAMBULO + """Quatro cinco.

\\DIFdelbegin %DIFDELCMD < \\begin{minted}{js}
%DIFDELCMD < let a = 1;
%DIFDELCMD < 

%DIFDELCMD < let b = 2;
%DIFDELCMD < \\end{minted}
%DIFDELCMD < 

%DIFDELCMD < %%%
\\DIFdelend \\begin{table}[h]
"""
        self.assertEqual(marcar(tex), PREAMBULO + """Quatro cinco.
""" + ANTES + """%
\\DIFdelbegin %DIFDELCMD < \\begin{minted}{js}
%DIFDELCMD < let a = 1;
%DIFDELCMD < 
%DIFDELCMD < 
%DIFDELCMD < let b = 2;
%DIFDELCMD < \\end{minted}
%DIFDELCMD < 
""" + FIM + """%
%DIFDELCMD < %%%
\\DIFdelend \\begin{table}[h]
""")

    def test_linha_em_branco_dentro_de_tikzpicture_inserido_fica_sem_marca(self):
        # O tikzpicture também está no PICTUREENV: a figura entra inteira, e
        # um ¶ entre dois caminhos quebraria o TikZ.
        tex = PREAMBULO + """Antes.
\\DIFaddbegin \\begin{tikzpicture}
\\node (a) {Alfa};

\\node[right=of a] (b) {Beta};
\\end{tikzpicture}

\\DIFadd{Depois.}\\DIFaddend
"""
        self.assertEqual(marcar(tex), PREAMBULO + """Antes.
\\DIFaddbegin \\begin{tikzpicture}
\\node (a) {Alfa};

\\node[right=of a] (b) {Beta};
\\end{tikzpicture}
\\ifhmode\\DIFadd{\\P}\\fi

\\DIFadd{Depois.}\\DIFaddend
""")

    def test_linha_em_branco_dentro_de_tikzpicture_apagado_fica_sem_marca(self):
        # Como no minted apagado: o \\begin{tikzpicture} comentado basta, a
        # linha em branco crua entre os caminhos fica, e a quebra mantida
        # antes da figura vai para a de depois dela.
        tex = PREAMBULO + """Um dois.

\\DIFdelbegin %DIFDELCMD < \\begin{tikzpicture}
%DIFDELCMD < \\node (a) {Alfa};
%DIFDELCMD < 

%DIFDELCMD < \\node[right=of a] (b) {Beta};
%DIFDELCMD < \\end{tikzpicture}
%DIFDELCMD < 

%DIFDELCMD < %%%
\\DIFdelend Três quatro.
"""
        self.assertEqual(marcar(tex), PREAMBULO + """Um dois.
""" + ANTES + """%
\\DIFdelbegin %DIFDELCMD < \\begin{tikzpicture}
%DIFDELCMD < \\node (a) {Alfa};
%DIFDELCMD < 
%DIFDELCMD < 
%DIFDELCMD < \\node[right=of a] (b) {Beta};
%DIFDELCMD < \\end{tikzpicture}
%DIFDELCMD < 
""" + FIM + """%
%DIFDELCMD < %%%
\\DIFdelend Três quatro.
""")

    def test_begin_num_comentario_do_texto_nao_abre_ambiente(self):
        # O \\begin{minted} de um comentário do autor não é listagem: a
        # quebra removida depois dele ganha o ¶, como as outras. Só o
        # "%DIFDELCMD < " marca a listagem apagada; o \\\\ antes do % é a
        # quebra de linha, e o % abre o comentário.
        tex = PREAMBULO + """% exemplo: \\begin{minted}
Alfa.\\\\% \\begin{minted}
Beta gama.
\\DIFdelbegin %DIFDELCMD < 

%DIFDELCMD < %%%
\\DIFdelend Delta.
"""
        self.assertEqual(marcar(tex), PREAMBULO + """% exemplo: \\begin{minted}
Alfa.\\\\% \\begin{minted}
Beta gama.
\\DIFdelbegin %DIFDELCMD < 
\\ifhmode\\DIFdel{\\P}\\ \\fi
%
%DIFDELCMD < %%%
\\DIFdelend Delta.
""")

    def test_end_num_comentario_da_figura_apagada_nao_fecha_ambiente(self):
        # Saída do latexdiff 1.4.0 para uma figura apagada com um comentário
        # dentro: o latexdiff o comenta com "%DIFDELCMD < " como as outras
        # linhas, e o \\end{minted} dele não fecha a figura. A linha em branco
        # de depois vira um "%DIFDELCMD < " vazio, sem ¶; só a quebra de
        # depois da figura vira o FIM.
        tex = PREAMBULO + """Um dois.

\\DIFdelbegin %DIFDELCMD < \\begin{tikzpicture}
%DIFDELCMD < \\node (a) {Alfa};
%DIFDELCMD < % antes era um \\end{minted}
%DIFDELCMD < 

%DIFDELCMD < \\node[right=of a] (b) {Beta};
%DIFDELCMD < \\end{tikzpicture}
%DIFDELCMD < 

%DIFDELCMD < %%%
\\DIFdelend Três quatro.
"""
        self.assertEqual(marcar(tex), PREAMBULO + """Um dois.
""" + ANTES + """%
\\DIFdelbegin %DIFDELCMD < \\begin{tikzpicture}
%DIFDELCMD < \\node (a) {Alfa};
%DIFDELCMD < % antes era um \\end{minted}
%DIFDELCMD < 
%DIFDELCMD < 
%DIFDELCMD < \\node[right=of a] (b) {Beta};
%DIFDELCMD < \\end{tikzpicture}
%DIFDELCMD < 
""" + FIM + """%
%DIFDELCMD < %%%
\\DIFdelend Três quatro.
""")

    def test_figura_apagada_sai_igual_no_filtro_das_figuras(self):
        # A linha em branco crua de dentro da figura apagada vira um
        # "%DIFDELCMD < " vazio, e o bin/figura-no-latexdiff.py, que tira
        # esse prefixo, monta a mesma figura velha que montava antes.
        spec_f = importlib.util.spec_from_file_location(
            "figura_no_latexdiff", Path(__file__).with_name("figura-no-latexdiff.py"))
        fig = importlib.util.module_from_spec(spec_f)
        spec_f.loader.exec_module(fig)
        tex = PREAMBULO + """Um dois.

\\DIFdelbegin %DIFDELCMD < \\begin{tikzpicture}
%DIFDELCMD < \\node (a) {Alfa};
%DIFDELCMD < 

%DIFDELCMD < \\node[right=of a] (b) {Beta};
%DIFDELCMD < \\end{tikzpicture}
%DIFDELCMD < 

%DIFDELCMD < %%%
\\DIFdelend Três quatro.
"""
        velhas = [[fig.velha_de(m) for m in fig.VELHA.finditer(t)]
                  for t in (tex, marcar(tex))]
        self.assertEqual(len(velhas[0]), 1)
        self.assertEqual(velhas[1], velhas[0])

    def test_linha_em_branco_dentro_de_picture_fica_sem_marca(self):
        # O picture está no PICTUREENV desde que ele entrou no
        # bin/latexdiff-tcc.sh, mas a lista que o filtro repetia à mão não o
        # tinha, e o ¶ caía entre dois \\put.
        tex = PREAMBULO + """Antes.
\\DIFaddbegin \\begin{picture}(10,10)
\\put(0,0){Alfa}

\\put(5,5){Beta}
\\end{picture}

\\DIFadd{Depois.}\\DIFaddend
"""
        self.assertEqual(marcar(tex), PREAMBULO + """Antes.
\\DIFaddbegin \\begin{picture}(10,10)
\\put(0,0){Alfa}

\\put(5,5){Beta}
\\end{picture}
\\ifhmode\\DIFadd{\\P}\\fi

\\DIFadd{Depois.}\\DIFaddend
""")

    def test_sem_o_picturenv_sai_com_o_uso(self):
        p = subprocess.run([sys.executable, str(SCRIPT)], input="",
                           capture_output=True, text=True)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("uso:", p.stderr)

    def test_bloco_FL_de_float_recebe_o_mesmo_marcador(self):
        tex = PREAMBULO + """\\begin{figure}
\\DIFaddbeginFL 

\\DIFaddendFL \\DIFdelbeginFL %DIFDELCMD < 

%DIFDELCMD < %%%
\\DIFdelendFL
\\end{figure}
"""
        self.assertEqual(marcar(tex), PREAMBULO + """\\begin{figure}
\\DIFaddbeginFL 
\\ifhmode\\DIFadd{\\P}\\fi

\\DIFaddendFL \\DIFdelbeginFL %DIFDELCMD < 
\\ifhmode\\DIFdel{\\P}\\ \\fi
%
%DIFDELCMD < %%%
\\DIFdelendFL
\\end{figure}
""")


if __name__ == "__main__":
    unittest.main()
