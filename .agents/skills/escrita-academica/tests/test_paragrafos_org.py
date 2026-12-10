# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Testes do scripts/paragrafos_org.py: cada regra do paragrafos.sty, num .org
pequeno, pelo rótulo que cada linha recebe.

    python3 -m unittest discover -s tests -v      # da raiz da skill
"""

import sys
import textwrap
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import paragrafos_org as po  # noqa: E402


def rotulos(texto):
    """{linha: rótulo} das linhas com marca, contadas de 1."""
    marcas = po.marcas(textwrap.dedent(texto).lstrip("\n"))
    return {n: po.rotulo(m) for n, m in marcas.items()}


def numerados(texto):
    """[(linha, rótulo)] das linhas em que o PDF imprime um §."""
    marcas = po.marcas(textwrap.dedent(texto).lstrip("\n"))
    return [(n, "§" + m.rotulo) for n, m in sorted(marcas.items()) if m.novo]


class Contagem(unittest.TestCase):

    def test_paragrafo_de_varias_linhas_conta_uma_vez(self):
        r = rotulos("""
            Primeira linha
            e a segunda.

            Outro.
            """)
        self.assertEqual(r, {1: "§1", 2: "§1", 4: "§2"})

    def test_a_secao_recomeca_e_a_subsecao_nao(self):
        self.assertEqual(numerados("""
            Antes.

            * Um
            Dentro.
            ** Sub
            Na sub.
            * Dois
              :PROPERTIES:
              :CUSTOM_ID: sec:dois
              :END:
              Recuado.
            """), [(1, "§1"), (4, "§1.1"), (6, "§1.2"), (11, "§2.1")])

    def test_num_nil_nas_opcoes_tira_o_numero_de_toda_secao(self):
        """Com num:nil ou num:0 no #+OPTIONS, o Org exporta todo título como
        \\section*, e a conta não recomeça."""
        for opcao in ("num:nil", "num:0"):
            self.assertEqual(numerados(f"""
                #+OPTIONS: toc:nil {opcao}
                Antes.

                * A
                Na A.
                * B
                Na B.
                """), [(2, "§1"), (5, "§2"), (7, "§3")])

    def test_num_nil_dentro_de_um_bloco_nao_vale(self):
        """O #+OPTIONS que um example mostra é texto: as seções seguem
        numeradas."""
        self.assertEqual(numerados("""
            Antes.

            #+begin_example
            #+OPTIONS: num:nil
            #+end_example

            * A
            Na A.
            """), [(1, "§1"), (8, "§1.1")])

    def test_todo_e_prioridade_antes_do_comment(self):
        """A palavra de estado (TODO, DONE ou a do #+TODO) e a prioridade
        antes do COMMENT não o desfazem: a subárvore não sai."""
        self.assertEqual(numerados("""
            Antes.

            * TODO COMMENT Oculto
            Prosa oculta.
            * DONE [#B] COMMENT Oculto
            Outra.
            * A
            Na A.
            """), [(1, "§1"), (8, "§1.1")])
        self.assertEqual(numerados("""
            #+TODO: PENDENTE | FEITO
            * PENDENTE [#A] COMMENT Oculto
            Prosa oculta.
            * TODO COMMENT Não é palavra de estado aqui
            Na seção.
            """), [(5, "§1.1")])
        # O #+TODO dentro do example é texto e não muda as palavras.
        self.assertEqual(numerados("""
            #+begin_example
            #+TODO: PAUSA | FEITO
            #+end_example
            * TODO COMMENT Oculto
            Prosa oculta.
            * A
            Na A.
            """), [(7, "§1.1")])

    def test_unnumbered_so_vale_na_gaveta_do_titulo(self):
        """Fora da gaveta :PROPERTIES:, a linha :UNNUMBERED: t é texto e
        não desfaz a seção."""
        self.assertEqual(numerados("""
            Antes.

            * A

            :UNNUMBERED: t

            Na A.
            """), [(1, "§1"), (5, "§1.1"), (7, "§1.2")])

    def test_hashtag_no_comeco_da_linha_e_texto(self):
        """Só o # seguido de espaço é comentário, e só o #+ é palavra-chave:
        o parágrafo que começa por #hashtag conta."""
        self.assertEqual(numerados("""
            Antes.

            #hashtag abre o parágrafo.

            Fim.
            """), [(1, "§1"), (3, "§2"), (5, "§3")])

    def test_secao_sem_numero_nao_mexe_na_conta(self):
        self.assertEqual(numerados("""
            Primeiro.
            * Sem número
              :PROPERTIES:
              :UNNUMBERED: t
              :END:
            Segundo.
            * Numerada
            Terceiro.
            """), [(1, "§1"), (6, "§2"), (8, "§1.1")])

    def test_subarvore_que_nao_sai_fica_fora(self):
        self.assertEqual(numerados("""
            * COMMENT Rascunho
            Some.
            ** Sub
            Também.
            * Publicada
            Fica.
            * Notas :noexport:
            Some.
            * Outra
            Fica.
            * Mais :a:noexport:b:
            Some.
            * COMMENTARIO
            Fica, porque o COMMENT do Org pede um espaço depois.
            * COMMENT\tTab
            Fica: a tabulação não serve.
            """), [(6, "§1.1"), (10, "§2.1"), (14, "§3.1"), (16, "§4.1")])

    def test_palavra_chave_nao_separa(self):
        self.assertEqual(numerados("""
            Começo
            #+LATEX: \\relax
            #+NAME: x
            e fim.
            """), [(1, "§1")])

    def test_comentario_separa(self):
        """A exportação troca o comentário por uma linha em branco, também
        no item, onde o texto depois dele é outro parágrafo do item."""
        r = rotulos("""
            Começo
            # comentário
            e fim.

            - Termo: :: definição
              # outro
              segundo parágrafo do item.
            """)
        self.assertEqual(r, {1: "§1", 3: "§2", 5: "§3", 7: "§4"})

    def test_bloco_comment_separa(self):
        """Como o comentário de linha: a exportação o troca por uma linha
        em branco, e o PDF dá § ao texto colado depois."""
        self.assertEqual(numerados("""
            Começo
            #+begin_comment
            nada
            #+end_comment
            e fim.
            """), [(1, "§1"), (5, "§2")])

    def test_latex_que_acaba_o_paragrafo_separa(self):
        """O \\par, o \\clearpage, o \\cleardoublepage, o \\newpage e o
        \\FloatBarrier num #+LATEX: acabam o parágrafo; o \\medskip não."""
        self.assertEqual(numerados("""
            Um
            #+LATEX: \\clearpage
            dois
            #+LATEX: \\FloatBarrier
            três
            #+LATEX: \\par
            quatro
            #+LATEX: \\newpage
            cinco
            #+LATEX: \\cleardoublepage
            seis
            #+LATEX: \\medskip
            ainda seis.
            """), [(1, "§1"), (3, "§2"), (5, "§3"), (7, "§4"), (9, "§5"),
                   (11, "§6")])

    def test_subtitulo_da_footnotes_fica_fora(self):
        """O Org não exporta a prosa da seção Footnotes, nem a de um
        subtítulo dela: só a definição sai, no rodapé, também a que vem
        depois do subtítulo; a seção seguinte volta à conta."""
        r = rotulos("""
            Texto[fn:1].

            * Footnotes
            Prosa solta.
            [fn:1] A nota.
            ** Sub
            Prosa na sub.

            [fn:2] Outra nota.
            * Seção
            Conta.
            """)
        self.assertEqual(r, {1: "§1", 5: "rodapé", 9: "rodapé", 11: "§1.1"})

    def test_logbook_nao_sai_e_a_outra_gaveta_sim(self):
        r = rotulos("""
            Antes
            :LOGBOOK:
            - Nota do log
            CLOCK: [2026-11-18 qua 10:00]
            :END:
            depois.

            :INFO:
            Valor
            :END:
            """)
        self.assertEqual(r, {1: "§1", 6: "§1", 9: "§2"})

    def test_regua_abre_paragrafo_sem_recuo(self):
        """O ox-latex põe a régua num \\noindent\\rule, com uma linha em
        branco antes, e o texto colado depois dela continua esse parágrafo."""
        r = rotulos("""
            Antes
            -----
            colado.

            Depois.
            """)
        self.assertEqual(r, {1: "§1", 3: "§1, sem recuo", 5: "§2"})

    def test_noindent_de_linha_propria(self):
        """O #+LATEX: \\noindent tira o recuo do parágrafo que ele abre; no
        meio do parágrafo, não faz nada. A linha dele, que vai ao LaTeX como
        está, leva a marca do trecho em que fica."""
        r = rotulos("""
            Antes.

            #+LATEX: \\noindent
            Sem recuo.

            Depois
            #+LATEX: \\noindent
            colado.

            #+LATEX: \\noindent

            Com recuo.
            """)
        self.assertEqual(r, {1: "§1", 3: "§1, sem recuo", 4: "§1, sem recuo",
                             6: "§2", 7: "§2", 8: "§2", 10: "§2, sem recuo",
                             12: "§3"})

    def test_exportacao_latex_com_texto(self):
        """O texto do export latex é parágrafo, como no .org; o \\relax não
        abre parágrafo, e a tikzpicture, uma caixa, fica no parágrafo
        aberto, sem as linhas de dentro."""
        r = rotulos("""
            Antes.

            #+begin_export latex
            \\relax
            Texto exportado.
            \\begin{tikzpicture}
              a -- b;
            \\end{tikzpicture}
            #+end_export
            colado.

            #+begin_export html
            <p>Fora do PDF.</p>
            #+end_export
            Depois.
            """)
        self.assertEqual(r, {1: "§1", 5: "§2", 6: "§2", 10: "§2", 15: "§3"})

    def test_caixa_e_comando_que_imprime_no_export_latex_abrem_paragrafo(self):
        """Fora da figura, a tikzpicture e a minipage, caixas, abrem o
        parágrafo, como o \\ref sozinho e o grupo com texto; o center, o
        \\vspace e o \\setlength, não."""
        r = rotulos("""
            Antes.

            #+begin_export latex
            \\begin{tikzpicture}
            \\draw (0,0) -- (1,0);
            \\end{tikzpicture}

            \\begin{minipage}{0.4\\linewidth}
            Texto na minipage.
            \\end{minipage}

            \\ref{sec:x}

            {\\small pequeno}

            \\begin{center}
            centrado
            \\end{center}

            \\vspace{1em}
            \\setlength{\\parskip}{0pt}
            #+end_export
            """)
        self.assertEqual(r, {1: "§1", 4: "§2", 8: "§3", 12: "§4", 14: "§5"})

    def test_texto_colado_ao_ambiente_de_lista_do_export_continua(self):
        """O \\end{center} e o \\end{itemize} do export latex agem como o
        fim do bloco em lista do Org: o texto colado depois continua o
        parágrafo, sem §; o \\end{quote}, como o do quote, o acaba."""
        for ambiente, corpo in (("center", "centro"),
                                ("itemize", "\\item um")):
            r = rotulos(f"""
                Primeiro.

                #+begin_export latex
                \\begin{{{ambiente}}}
                {corpo}
                \\end{{{ambiente}}}
                #+end_export
                Colado depois.

                Terceiro.
                """)
            self.assertEqual(r, {1: "§1", 8: "§1, continuação", 10: "§2"})
        self.assertEqual(numerados("""
            Primeiro.

            #+begin_export latex
            \\begin{quote}
            citação
            \\end{quote}
            #+end_export
            Colado depois.
            """), [(1, "§1"), (8, "§2")])

    def test_comando_vertical_sozinho_num_latex_inline_nao_abre(self):
        """O @@latex:\\vspace{1em}@@ sozinho na linha se lê pelo LaTeX de
        dentro: não abre parágrafo, como o \\bigskip e o \\label."""
        for comando in ("\\vspace{1em}", "\\bigskip", "\\label{x}"):
            self.assertEqual(numerados(f"""
                Primeiro.

                @@latex:{comando}@@

                Segundo.
                """), [(1, "§1"), (5, "§2")], comando)

    def test_ambiente_latex_cru_na_prosa_se_le_como_o_export(self):
        """O \\begin{...} na prosa, sem export, vai ao LaTeX como está: as
        linhas de dentro da figura e do itemize não abrem §."""
        self.assertEqual(numerados("""
            Primeiro.

            \\begin{figure}[htbp]
            \\centering
            \\fbox{figura crua}
            \\caption{Legenda}
            \\end{figure}

            Segundo.

            \\begin{itemize}
            \\item item cru
            \\end{itemize}

            Terceiro.
            """), [(1, "§1"), (9, "§2"), (15, "§3")])

    def test_quebra_no_fim_ou_no_comeco_da_linha_do_latex(self):
        """O \\par no fim de uma linha do export latex acaba o parágrafo, e
        a seguinte abre outro; no #+LATEX: \\par Segundo., a quebra vem
        antes do texto, que abre outro."""
        self.assertEqual(numerados("""
            Antes.

            #+begin_export latex
            Texto um.\\par
            Texto dois.
            #+end_export

            Primeiro
            #+LATEX: \\par Segundo.
            """), [(1, "§1"), (4, "§2"), (5, "§3"), (8, "§4"), (9, "§5")])

    def test_description_e_ambiente_de_fonte_no_export_latex(self):
        """No description, cada \\item e cada parágrafo dele contam; no
        small, o parágrafo conta como fora, também logo depois do fim de
        uma lista, porque o \\begin desfaz o efeito dele."""
        self.assertEqual(numerados("""
            #+begin_export latex
            \\begin{description}
            \\item[T] A.

            B no mesmo item.
            \\item[U] C.
            \\end{description}
            \\begin{small}
            Primeiro no small.

            Segundo no small.
            \\end{small}
            #+end_export
            """), [(3, "§1"), (5, "§2"), (6, "§3"), (9, "§4"), (11, "§5")])

    def test_quote_em_coluna_0_depois_do_item_fecha_a_lista(self):
        """O #+begin_quote em coluna 0 logo depois de um item fecha a lista,
        e o texto colado depois da citação é § novo."""
        self.assertEqual(numerados("""
            Enunciado.
            - item
            #+begin_quote
            q
            #+end_quote
            colado depois do quote.
            """), [(1, "§1"), (6, "§2")])

    def test_comandos_verticais_e_o_argumento_opcional_nao_abrem(self):
        """O \\enlargethispage, o \\singlespacing e o \\pagebreak[4] num
        #+LATEX: de linha própria não abrem parágrafo."""
        for comando in ("\\enlargethispage{2\\baselineskip}",
                        "\\singlespacing", "\\onehalfspacing",
                        "\\doublespacing",
                        "\\linespread{1.5}\\selectfont", "\\pagebreak[4]",
                        "\\nopagebreak[3]", "\\needspace{6\\baselineskip}"):
            self.assertEqual(numerados(f"""
                Primeiro.

                #+LATEX: {comando}

                Segundo.
                """), [(1, "§1"), (5, "§2")], comando)

    def test_quebra_no_meio_da_linha_abre_paragrafo_na_coluna(self):
        """O \\par num @@latex:...@@ no meio da linha acaba o parágrafo: o
        texto depois dele abre outro, como depois da nota inline; no fim da
        linha, a linha seguinte abre."""
        texto = ("Primeiro. @@latex:\\par@@ Segundo.\n\nTerceiro.\n\n"
                 "Quarto @@latex:\\newpage@@\ncolado depois.\n")
        m = po.marcas(texto)
        self.assertEqual([(n, r) for n, _, r in po.abertos(m)],
                         [(1, "§1"), (1, "§2"), (3, "§3"), (5, "§4"),
                          (6, "§5")])
        self.assertEqual(m[1].meio, ((texto.index("@@ Segundo") + 2, "2"),))

    def test_comando_que_acaba_o_paragrafo_sozinho_na_linha_de_prosa(self):
        """O \\newpage e o \\FloatBarrier sozinhos na linha, sem #+LATEX:,
        separam como nele: não ganham §, e o texto colado depois abre um."""
        self.assertEqual(numerados("""
            Antes.

            \\newpage

            Depois do newpage.
            \\FloatBarrier
            Colado depois da barreira.
            """), [(1, "§1"), (5, "§2"), (7, "§3")])

    def test_linha_de_prosa_so_de_comandos_que_nao_abrem_e_palavra_chave(self):
        """O \\vspace{1em} sozinho na linha de prosa não ganha marca nem
        separa: o § vai ao texto seguinte, e no meio do parágrafo ele
        continua."""
        r = rotulos("""
            Antes.

            \\vspace{1em}
            Depois do vspace.
            \\label{x}
            ainda no mesmo.
            """)
        self.assertEqual(r, {1: "§1", 4: "§2", 6: "§2"})

    def test_exportacao_latex_que_comeca_por_comando_de_texto(self):
        """O comando de texto (\\textbf{...}, \\LaTeX{}) e a declaração de
        fonte seguida de texto abrem o parágrafo, como a letra; o
        \\vspace e o \\label, não; o \\par e o \\clearpage o acabam."""
        r = rotulos("""
            Antes.

            #+begin_export latex
            \\textbf{Negrito} abre.

            \\LaTeX{} abre.

            \\small Pequeno abre.

            \\textbf{Só negrito}

            \\vspace{1em}
            \\label{x}
            Depois do vspace.
            Dentro
            \\par
            depois do par
            \\clearpage
            depois do clearpage.
            #+end_export
            colado.
            """)
        self.assertEqual(r, {1: "§1", 4: "§2", 6: "§3", 8: "§4", 10: "§5",
                             14: "§6", 15: "§6", 17: "§7", 19: "§8",
                             21: "§8"})

    def test_rodape_fica_fora(self):
        r = rotulos("""
            Texto[fn:1].

            * Footnotes
            [fn:1] A nota.
            """)
        self.assertEqual(r, {1: "§1", 4: "rodapé"})

    def test_num_nil_num_bloco_com_elementos_vale(self):
        """O #+OPTIONS num:nil dentro de um quote ou de um bloco especial
        vale, como fora de bloco; no verse, que só tem texto, não."""
        texto = """
            #+begin_{0}
            #+OPTIONS: num:nil
            #+end_{0}

            Antes.

            * A
            Na A.
            """
        for bloco in ("quote", "note"):
            self.assertEqual(numerados(texto.format(bloco)),
                             [(5, "§1"), (8, "§2")], bloco)
        self.assertEqual(numerados(texto.format("verse")),
                         [(5, "§1"), (8, "§1.1")])

    def test_da_subarvore_arquivada_so_o_titulo_sai(self):
        """O título :ARCHIVE: avança a seção, e o corpo e os subtítulos dele
        não saem."""
        self.assertEqual(rotulos("""
            Antes.

            * A :ARCHIVE:
            Arquivado.
            ** Sub
            Na sub.

            * B
            Na B.
            """), {1: "§1", 9: "§2.1"})

    def test_linha_de_planejamento_nao_sai(self):
        self.assertEqual(rotulos("""
            * A
            DEADLINE: <2026-11-20 Fri>

            Na A.
            """), {4: "§1.1"})

    def test_cerquilha_mais_sem_nome_e_texto(self):
        """O #+ sem o nome e os dois-pontos não é palavra-chave."""
        self.assertEqual(numerados("""
            Antes.

            #+ texto que parece chave

            Fim.
            """), [(1, "§1"), (3, "§2"), (5, "§3")])

    def test_unnumbered_na_gaveta_do_titulo_arquivado(self):
        """O título :ARCHIVE: com :UNNUMBERED: é um \\section*, que não
        avança a seção."""
        self.assertEqual(numerados("""
            Antes.

            * A :ARCHIVE:
            :PROPERTIES:
            :UNNUMBERED: t
            :END:
            Arquivado.

            * B
            Na B.
            """), [(1, "§1"), (10, "§1.1")])

    def test_propriedades_fora_do_lugar_sao_gaveta_comum(self):
        """Só a :PROPERTIES: logo depois do título (ou da linha de
        planejamento) é a gaveta de propriedades; noutro lugar, também
        depois de uma linha em branco, é gaveta comum, e o PDF imprime o
        corpo."""
        self.assertEqual(numerados("""
            Antes.

            :PROPERTIES:
            :NOME: valor
            :END:

            Fim.
            """), [(1, "§1"), (4, "§2"), (7, "§3")])
        self.assertEqual(numerados("""
            Antes.

            * A

            :PROPERTIES:
            :UNNUMBERED: t
            :END:
            Na A.

            * B
            Na B.
            """), [(1, "§1"), (6, "§1.1"), (11, "§2.1")])
        self.assertEqual(numerados("""
            * A
            DEADLINE: <2026-11-20 Fri>
            :PROPERTIES:
            :UNNUMBERED: t
            :END:
            Na A.
            """), [(6, "§1")])

    def test_gaveta_do_titulo_nao_atravessa_o_titulo_seguinte(self):
        """Sem o :END: antes do título seguinte, a :PROPERTIES: não é a
        gaveta do título, e o :END: da gaveta seguinte não a fecha."""
        linhas = textwrap.dedent("""\
            * A
            :PROPERTIES:
            :ID: x
            Na A.

            * B
            :PROPERTIES:
            :END:
            Na B.
            """).splitlines()
        self.assertEqual(po.gaveta_do_titulo(linhas, 1), range(0))
        self.assertEqual(po.gaveta_do_titulo(linhas, 6), range(7, 9))
        # a linha de texto antes do :END: também tira dela a gaveta
        linhas = ["* A", ":PROPERTIES:", ":ID: x", "Texto cite:y.", ":END:"]
        self.assertEqual(po.gaveta_do_titulo(linhas, 1), range(0))
        linhas[3] = ":CUSTOM_ID: sec:a"
        self.assertEqual(po.gaveta_do_titulo(linhas, 1), range(2, 6))

    def test_options_no_latex_cru_e_o_ultimo_num(self):
        """O #+OPTIONS de dentro de um latex-environment é texto, e, de
        vários, vale o último num:."""
        for antes in ("\\begin{center}\n#+OPTIONS: num:nil\n\\end{center}\n",
                      "\\begin{verbatim}\n#+OPTIONS: num:nil\n"
                      "\\end{verbatim}\n",
                      "#+OPTIONS: num:nil\n#+OPTIONS: num:t\n"):
            m = po.marcas(antes + "\n* A\nNa A.\n\n* B\nNa B.\n")
            self.assertEqual([r for _, _, r in po.abertos(m)],
                             ["§1.1", "§2.1"], antes)
        m = po.marcas("#+OPTIONS: num:t\n#+OPTIONS: num:nil\n\n* A\nNa A.\n")
        self.assertEqual([r for _, _, r in po.abertos(m)], ["§1"])

    def test_footnotes_com_etiqueta_ou_estado_e_a_secao_das_notas(self):
        for titulo in ("Footnotes :x:", "TODO Footnotes"):
            self.assertEqual(numerados(f"""
                Antes.

                * A
                Na A.

                * {titulo}
                Prosa fora.

                * B
                Na B.
                """), [(1, "§1"), (4, "§1.1"), (10, "§2.1")], titulo)

    def test_planejamento_so_logo_depois_do_titulo(self):
        """Na primeira linha do arquivo, sem título antes, DEADLINE: é
        texto."""
        self.assertEqual(numerados("""
            DEADLINE: amanhã é o prazo.

            Fim.
            """), [(1, "§1"), (3, "§2")])

    def test_planejamento_em_minusculas_nao_sai(self):
        self.assertEqual(numerados("""
            * A
            deadline: amanhã

            Na A.
            """), [(4, "§1.1")])

    def test_opcoes_da_subarvore_comment_nao_valem(self):
        """A exportação apaga a subárvore COMMENT antes de ler o
        #+OPTIONS."""
        self.assertEqual(numerados("""
            * COMMENT X
            #+OPTIONS: num:nil

            * A
            Na A.
            """), [(5, "§1.1")])

    def test_arch_nil_e_tasks_nil_tiram_a_subarvore_inteira(self):
        """Com arch:nil, a :ARCHIVE: não sai, nem o título; com tasks:nil,
        a subárvore da tarefa também não."""
        for opcao, titulo in (("arch:nil", "A :ARCHIVE:"),
                              ("tasks:nil", "TODO A")):
            self.assertEqual(numerados(f"""
                #+OPTIONS: {opcao}

                * {titulo}
                Fora.

                * B
                Na B.
                """), [(7, "§1.1")], opcao)

    def test_footnotes_de_nivel_2_nao_sai(self):
        self.assertEqual(numerados("""
            * A
            Na A.
            ** Footnotes
            Prosa.
            * B
            Na B.
            """), [(2, "§1.1"), (6, "§2.1")])

    def test_section_no_latex_e_a_secao(self):
        """O \\section num #+LATEX: avança a seção e recomeça a conta; o
        \\section* não."""
        self.assertEqual(numerados("""
            Antes.

            #+LATEX: \\section{Nova}

            Na nova.

            #+LATEX: \\section*{Sem número}

            Outro.
            """), [(1, "§1"), (5, "§1.1"), (9, "§1.2")])


class LeituraDoLatex(unittest.TestCase):
    """A caixa, a nota e o título no LaTeX que a linha passa ao PDF, cada
    caso com os § do PDF compilado de um .org igual."""

    def abertos(self, texto):
        return po.abertos(po.marcas(texto))

    def test_par_no_rodape_nao_separa(self):
        for meio in ("#+begin_export latex\nTexto\\footnote{A\\par B} fim.\n"
                     "#+end_export",
                     "Texto @@latex:\\footnote{A\\par B}@@ fim.",
                     "Texto \\parbox{3cm}{A\\par B} fim."):
            self.assertEqual(
                [r for _, _, r in self.abertos(f"Um.\n\n{meio}\n\nDois.\n")],
                ["§1", "§2", "§3"], meio)

    def test_nada_conta_nem_separa_na_caixa(self):
        """O item de definição, a prosa, o \\par e a linha em branco
        dentro da figure ou da minipage."""
        casos = (("Um.\n\n#+LATEX: \\begin{figure}\n- T :: Dentro.\n"
                  "#+LATEX: \\end{figure}\n\nDois.\n", [1, 7]),
                 ("Um.\n\n#+LATEX: \\begin{minipage}{5cm}\n- a :: b\n"
                  "- c :: d\n#+LATEX: \\end{minipage}\n\nDois.\n", [1, 3, 8]),
                 ("Um.\n\n#+LATEX: \\begin{figure}\n#+LATEX: \\par\nProsa.\n"
                  "#+LATEX: \\end{figure}\nColado.\n\nDois.\n", [1, 7, 9]),
                 ("Um.\n#+LATEX: \\begin{figure}\n\nProsa.\n\n"
                  "#+LATEX: \\end{figure}\nColado.\n\nDois.\n", [1, 9]))
        for texto, linhas in casos:
            self.assertEqual([n for n, _, _ in self.abertos(texto)], linhas,
                             texto)

    def test_nota_inline_lida_no_latex(self):
        """Num #+LATEX: com texto depois, no export latex, crua na prosa e
        depois de outro LaTeX do mesmo @@latex:...@@."""
        casos = (("Antes.\n#+LATEX: \\notamudou[inline]{N} Depois.\n",
                  [(1, 0, "§1"), (2, 0, "§2")]),
                 ("#+begin_export latex\nAntes.\n\\notamudou[inline]{N}\n"
                  "Depois.\n#+end_export\n", [(2, 0, "§1"), (4, 0, "§2")]),
                 ("Um \\notamudou[inline]{N} dois.\n",
                  [(1, 0, "§1"), (1, 24, "§2")]),
                 ("@@latex:\\textbf{X}\\notamudou[inline]{y}@@ depois.\n",
                  [(1, 0, "§1"), (1, 41, "§2")]))
        for texto, esperado in casos:
            self.assertEqual(self.abertos(texto), esperado, texto)

    def test_nota_no_codigo_e_texto(self):
        for texto in ("Um ~@@latex:\\notamudou[inline]{x}@@~ e mais.\n",
                      "Um =@@latex:\\notamudou[inline]{x}@@= e mais.\n"):
            self.assertEqual(self.abertos(texto), [(1, 0, "§1")], texto)

    def test_titulos_do_latex(self):
        """O \\subsection separa sem mudar a conta, e o \\chapter a
        recomeça sem seção."""
        texto = ("* S\nUm.\n\n#+LATEX: \\subsection{Sub}\nColado.\n\n"
                 "#+LATEX: \\subsection*{Outra}\n\nDois.\n"
                 "#+LATEX: \\chapter{C}\nTres.\n")
        self.assertEqual([r for _, _, r in self.abertos(texto)],
                         ["§1.1", "§1.2", "§1.3", "§1"])

    def test_export_tex_vai_ao_latex(self):
        texto = "Um.\n\n#+begin_export tex\nDo export.\n#+end_export\n"
        self.assertEqual(self.abertos(texto), [(1, 0, "§1"), (4, 0, "§2")])


class Listas(unittest.TestCase):

    def test_item_da_lista_e_parte_do_paragrafo_de_antes(self):
        r = rotulos("""
            Especificamente:

            - um;
            - dois,
              que continua.

            Depois.
            """)
        self.assertEqual(r, {1: "§1", 3: "§1, lista", 4: "§1, lista",
                             5: "§1, lista", 7: "§2"})

    def test_texto_colado_na_lista_continua_o_paragrafo(self):
        r = rotulos("""
            Antes:
            - um
            continua o parágrafo.

            Novo.
            """)
        self.assertEqual(r[3], "§1, continuação")
        self.assertEqual(r[5], "§2")

    def test_paragrafo_dentro_do_item_nao_conta(self):
        r = rotulos("""
            Antes:

            - um

              ainda o item.
            """)
        self.assertEqual(r[5], "§1, lista")

    def test_cada_item_da_lista_de_definicao_conta(self):
        self.assertEqual(numerados("""
            As dimensões:

            - Viscosidade: :: a resistência.

              Segundo parágrafo do item.
            - Visibilidade: :: ver.
              - um item dentro dele;
            """), [(1, "§1"), (3, "§2"), (5, "§3"), (6, "§4")])

    def test_item_com_asterisco_recuado(self):
        r = rotulos("""
            Antes:

              * um

              * dois
            """)
        self.assertEqual(r, {1: "§1", 3: "§1, lista", 5: "§1, lista"})

    def test_citacao_dentro_do_item_nao_fecha_a_lista(self):
        r = rotulos("""
            Antes:

            - um
            - dois
              #+begin_quote
              Citado.
              #+end_quote

              ainda o item.

            Fim.
            """)
        self.assertEqual(r[9], "§1, lista")
        self.assertEqual(r[11], "§2")

    def test_o_primeiro_item_da_o_tipo_da_lista(self):
        self.assertEqual(numerados("""
            - termo :: um
            - dois sem termo
            - tres :: x

            Antes:

            - comum
            - a :: b
            """), [(1, "§1"), (2, "§2"), (3, "§3"), (5, "§4")])

    def test_duas_linhas_em_branco_fecham_a_lista(self):
        self.assertEqual(numerados("""
            - um


              Fora da lista.
            """), [(4, "§1")])

    def test_comentario_e_quebra_na_coluna_do_marcador_fecham_a_lista(self):
        """O comentário e o \\clearpage sozinho na coluna do marcador fecham
        a lista, e o texto recuado depois deles é parágrafo; o comentário
        recuado sob o item só separa, dentro dele."""
        for linha in ("# comentário", "\\clearpage"):
            self.assertEqual(numerados(f"""
                Antes.

                - item um
                {linha}
                  depois.
                """), [(1, "§1"), (5, "§2")], linha)
        self.assertEqual(numerados("""
            Antes.

            - item um
              # comentário
              depois.
            """), [(1, "§1")])

    def test_noindent_no_comeco_do_item_de_definicao(self):
        """O item cujo texto começa por \\noindent fica sem §, no Org e no
        description do LaTeX."""
        self.assertEqual(numerados("""
            - termo :: \\noindent um.
            - outro :: dois.
            """), [(2, "§1")])
        self.assertEqual(numerados("""
            #+begin_export latex
            \\begin{description}
            \\item[a] \\noindent x
            \\item[b] z
            \\end{description}
            #+end_export
            """), [(4, "§1")])

    def test_transparente_no_item_de_definicao_do_org(self):
        """O small dentro do item é o ambiente corrente: o parágrafo de
        dentro dele não conta, e o do item depois dele, sim."""
        self.assertEqual(numerados("""
            - termo :: def
              #+begin_export latex
              \\begin{small}
              Dentro.

              Outro dentro.
              \\end{small}
              #+end_export

              Depois no item.
            """), [(1, "§1"), (10, "§2")])


class Blocos(unittest.TestCase):

    def test_citacao_longa_e_parte_do_paragrafo_e_o_texto_colado_e_novo(self):
        """A citacao, que a classe põe no lugar do quote, fica no parágrafo
        de antes, e o \\par do fim dela desliga o \\@endpe: o texto colado
        depois ganha § no PDF, ao contrário do verse e do center."""
        r = rotulos("""
            Kiss conclui:

            #+begin_quote
            O toolkit dominou.
            #+end_quote
            e o texto segue.

            Novo.
            #+begin_verse
            Verso.
            #+end_verse
            colado no verso.
            """)
        self.assertEqual(r, {1: "§1", 4: "§1, citação", 6: "§2", 8: "§3",
                             10: "§3, citação", 12: "§3, continuação"})

    def test_texto_colado_a_citacao_longa_no_item_de_definicao_e_novo(self):
        """No item da lista de definição, que numera os parágrafos dele, o
        texto colado depois da citação também ganha §."""
        self.assertEqual(numerados("""
            - termo :: primeiro parágrafo do item
              #+begin_quote
              Citação no item.
              #+end_quote
              colado depois da citação.
            - outro :: item.
            """), [(1, "§1"), (5, "§2"), (6, "§3")])

    def test_tabela_seguinte_nao_herda_a_legenda_da_anterior(self):
        """A tabela sem legenda depois da que tem uma, com linha em branco
        no meio, fica no center, e o texto colado a ela continua."""
        r = rotulos("""
            Antes.

            #+CAPTION: Legenda.
            | a | b |

            | c | d |
            Colado depois da tabela.

            Fim.
            """)
        self.assertEqual(r, {1: "§1", 7: "§1, continuação", 9: "§2"})

    def test_figura_nao_deixa_nada_no_lugar(self):
        self.assertEqual(numerados("""
            Antes
            #+begin_figure
            #+begin_export latex
            \\begin{tikzpicture}

            \\end{tikzpicture}
            #+end_export
            #+end_figure
            e depois, no mesmo parágrafo.

            #+begin_figure
            #+end_figure
            Parágrafo novo.
            """), [(1, "§1"), (13, "§2")])

    def test_example_com_legenda_continua_no_verbatim(self):
        # O ox-latex não leva o example legendado a um flutuante: o
        # verbatim fica no lugar, e o texto colado continua o parágrafo.
        r = rotulos("""
            Antes.

            #+CAPTION: Um exemplo.
            #+begin_example
            x
            #+end_example
            Colado ao verbatim.

            #+CAPTION: Outro.
            #+INCLUDE: "a.txt" example
            Colado à inclusão.
            """)
        self.assertEqual(r[7], "§1, continuação")
        self.assertEqual(r[11], "§1, continuação")

    def test_codigo_sem_legenda_e_lista_e_com_legenda_e_flutuante(self):
        r = rotulos("""
            Antes.

            #+begin_src js
            x()
            #+end_src
            Colado ao Verbatim.

            #+CAPTION: Um código.
            #+begin_src js
            y()
            #+end_src
            Depois do flutuante.

            #+CAPTION: Outro.
            #+INCLUDE: "a.js" src js
            Depois da inclusão.

            #+INCLUDE: "b.js" src js
            Colado à inclusão.
            """)
        self.assertEqual(r[4], "§1, citação")
        self.assertEqual(r[6], "§1, continuação")
        self.assertNotIn(10, r)
        self.assertEqual(r[12], "§2")
        self.assertEqual(r[16], "§3")
        self.assertEqual(r[19], "§3, continuação")

    def test_tabela_sem_legenda_fica_no_center(self):
        r = rotulos("""
            Antes.

            | a | b |
            Colado à tabela.

            #+CAPTION: Uma tabela.
            | c | d |
            Depois do flutuante.
            """)
        self.assertEqual(r[4], "§1, continuação")
        self.assertEqual(r[8], "§2")
        r = rotulos("""
            Um.

            #+CAPTION: Duas linhas.
            | a | b |
            | c | d |
            Dois.
            """)
        self.assertEqual(r[6], "§2")

    def test_tabela_so_com_nome_vira_flutuante(self):
        """Com #+NAME e sem #+CAPTION, o ox-latex põe a tabela num table:
        depois de uma linha em branco, o texto colado a ela ganha §; sem a
        linha em branco, continua o parágrafo de antes. O src com nome
        continua no minted."""
        r = rotulos("""
            Antes.

            #+NAME: tab:y
            | a | b |
            Depois da tabela com nome.

            Outro
            #+NAME: tab:z
            | a | b |
            colado.

            Código
            #+NAME: code:x
            #+begin_src js
            let x = 1;
            #+end_src
            colado ao código.
            """)
        self.assertEqual(r[5], "§2")
        self.assertEqual(r[10], "§3")
        self.assertEqual(r[17], "§4, continuação")

    def test_largura_fixa_fica_no_verbatim(self):
        r = rotulos("""
            Antes.

            : x
            :
            : y
            Colado ao verbatim.

            Depois.
            """)
        self.assertEqual(r, {1: "§1", 3: "§1, citação", 5: "§1, citação",
                             6: "§1, continuação", 8: "§2"})

    def test_imagem_fica_no_center_e_com_legenda_vira_figura(self):
        """Sem legenda, ou com texto no mesmo parágrafo, o ox-latex põe a
        imagem num center; sozinha no parágrafo e com legenda, numa figura,
        que não deixa nada no lugar."""
        r = rotulos("""
            Antes.

            [[file:x.png]]
            Colado ao center.

            Um
            #+CAPTION: Com texto depois.
            [[file:y.png]]
            colado.

            #+CAPTION: Sozinha.
            [[./z.pdf]]

            Depois.
            """)
        self.assertEqual(r, {1: "§1", 4: "§1, continuação", 6: "§2",
                             9: "§2, continuação", 14: "§3"})
        self.assertEqual(numerados("""
            Antes
            #+CAPTION: Sozinha.
            [[file:z.png]]
            #+LATEX: \\relax
            e o parágrafo continua.
            """), [(1, "§1")])

    def test_citacao_da_classe_e_como_o_quote(self):
        """O #+begin_citacao é o ambiente da classe que o quote usa: o corpo
        fica fora da conta, e o texto colado depois dele é parágrafo."""
        self.assertEqual(rotulos("""
            Antes.

            #+begin_citacao
            Citado.
            #+end_citacao
            Colado.
            """), {1: "§1", 4: "§1, citação", 6: "§2"})

    def test_comentario_no_export_latex_nao_separa(self):
        """No TeX, só a linha em branco separa: a linha só de comentário
        some, e o texto antes e depois dela é um parágrafo só."""
        self.assertEqual(numerados("""
            #+begin_export latex
            Primeiro.
            % comentário
            Segundo.
            #+end_export
            """), [(2, "§1")])

    def test_noindent_depois_do_par_no_export_latex_nao_conta(self):
        r = po.marcas("#+begin_export latex\n"
                      "Primeiro.\\par\\noindent Segundo.\n"
                      "#+end_export\n")
        self.assertEqual(po.abertos(r), [(2, 0, "§1")])

    def test_noindent_depois_de_comandos_e_no_description(self):
        """O \\noindent tira o § também depois de um comando que não abre
        parágrafo (\\small) e no parágrafo do description, depois do \\par
        ou de uma linha em branco."""
        r = rotulos("""
            #+begin_export latex
            \\small\\noindent y
            #+end_export
            """)
        self.assertEqual(r, {2: "sem recuo"})
        for quebra in ("\\par\n", "\n\n"):
            m = po.marcas("#+begin_export latex\n\\begin{description}\n"
                          f"\\item[a] x{quebra}\\noindent y\n"
                          "\\item[b] z\n\\end{description}\n#+end_export\n")
            self.assertEqual([r for _, _, r in po.abertos(m)], ["§1", "§2"],
                             repr(quebra))

    def test_ambiente_transparente_no_description_nao_conta(self):
        """No small dentro do description, o ambiente corrente não é o
        description, e o parágrafo não conta."""
        self.assertEqual(numerados("""
            #+begin_export latex
            \\begin{description}
            \\item[a] x
            \\begin{small}
            y

            z
            \\end{small}
            \\item[b] w
            \\end{description}
            #+end_export
            """), [(3, "§1"), (9, "§2")])

    def test_comandos_verticais_sozinhos_no_export_latex_nao_abrem(self):
        for comando in ("\\vfill", "\\thispagestyle{plain}",
                        "\\vskip 1em plus 2pt", "\\vskip\\baselineskip",
                        "\\def\\coisa#1{x#1}"):
            self.assertEqual(numerados(f"""
                Antes.

                #+begin_export latex
                {comando}
                #+end_export

                Fim.
                """), [(1, "§1"), (7, "§2")], comando)
        self.assertTrue(po.imprime("\\vskip 1em texto"))
        self.assertTrue(po.imprime("\\def\\coisa{x} texto"))

    def test_latex_da_chave_tira_o_comentario_depois_da_barra_dupla(self):
        """O % depois de \\\\ abre comentário; o de \\% é o caractere."""
        self.assertEqual(po.latex_da_chave("#+LATEX: a\\\\% b"), "a\\\\")
        self.assertEqual(po.latex_da_chave("#+LATEX: 10\\% b % c"), "10\\% b")

    def test_nada_conta_dentro_de_uma_caixa(self):
        """Na figure e na minipage, nem o \\item do description conta, como
        no \\ifinner do pacote; o \\begin da minipage abre o §."""
        for caixa, esperado in (("figure", [(1, "§1"), (11, "§2")]),
                                ("minipage", [(1, "§1"), (4, "§2"),
                                              (11, "§3")])):
            self.assertEqual(numerados(f"""
                Antes.

                #+begin_export latex
                \\begin{{{caixa}}}{{}}
                \\begin{{description}}
                \\item[Teste] A.
                \\end{{description}}
                \\end{{{caixa}}}
                #+end_export

                Fim.
                """), esperado, caixa)

    def test_prosa_dentro_de_ambiente_aberto_antes(self):
        """A prosa do .org dentro do center aberto num #+LATEX: ou num
        export latex não conta; o export de depois não esquece o center."""
        self.assertEqual(numerados("""
            #+LATEX: \\begin{center}
            Dentro.

            Outro.
            #+LATEX: \\end{center}

            Fim.
            """), [(7, "§1")])
        self.assertEqual(numerados("""
            #+begin_export latex
            \\begin{center}
            #+end_export
            Dentro.

            Outro.
            #+begin_export latex
            \\end{center}
            #+end_export

            Fim.
            """), [(11, "§1")])

    def test_termos_e_a_lista_da_classe(self):
        """O #+begin_termos é o \\begin{termos}: o texto solto nele não
        conta, e a lista de definição de dentro, sim."""
        self.assertEqual(numerados("""
            #+begin_termos
            Texto no termos.
            #+end_termos

            Fim.
            """), [(5, "§1")])
        self.assertEqual(numerados("""
            #+begin_termos
            - a :: um.
            - b :: dois.
            #+end_termos
            """), [(2, "§1"), (3, "§2")])


class Notas(unittest.TestCase):

    def test_nota_inline_fica_fora_e_o_texto_depois_dela_e_novo(self):
        r = rotulos("""
            Antes.

            @@latex:\\notamudou[inline]{Nota com \\textbf{grupo}.}@@
            Depois da nota.
            """)
        self.assertEqual(r, {1: "§1", 3: "§1, nota", 4: "§2"})

    def test_nota_inline_num_latex_de_linha_propria(self):
        r = rotulos("""
            Antes.
            #+LATEX: \\notamudou[inline]{Nota longa.}
            Depois.

            #+LATEX: \\notaproxima{Some.}
            Fim.
            """)
        self.assertEqual(r, {1: "§1", 2: "§1, nota", 3: "§2", 6: "§3"})

    def test_definicao_de_rodape_fora_da_secao_footnotes(self):
        r = rotulos("""
            Texto[fn:1].

            [fn:1] A nota.

            Segundo parágrafo da nota.


            Fora da nota.
            """)
        self.assertEqual(r, {1: "§1", 3: "rodapé", 5: "rodapé", 8: "§2"})

    def test_export_latex_na_definicao_de_rodape_fica_na_caixa(self):
        """O export latex dentro da definição de rodapé vai à caixa da nota,
        também depois de uma linha em branco: não abre §."""
        self.assertEqual(numerados("""
            Antes[fn:1].

            [fn:1] Nota.
            #+begin_export latex

            Prosa do export.
            #+end_export

            Fim.
            """), [(1, "§1")])

    def test_so_a_coluna_0_abre_a_definicao_de_rodape(self):
        """A chamada [fn:1] no começo de uma linha recuada, onde o
        preenchimento pode pô-la, continua o parágrafo, e o rodapé inline
        [fn:: x] no começo da linha abre um parágrafo: no PDF, §2 e §3
        seguem numerados (tmp/scripts/sonda-c3/r1.org)."""
        self.assertEqual(numerados("""
            Primeiro com uma nota
              [fn:1] que o preenchimento pôs no começo da linha.

            Segundo.

            [fn:: Nota inline] do terceiro.
            """), [(1, "§1"), (4, "§2"), (6, "§3")])

    def test_export_latex_recuado_no_item_fica_na_lista(self):
        """O Emacs põe o export latex recuado sob o item no itemize, também
        depois de uma linha em branco: o texto dele não abre §; na lista
        de definição, abre, como o parágrafo do item."""
        r = rotulos("""
            Antes.
            - item um

              #+begin_export latex
              Texto exportado no item.
              #+end_export
            - item dois

            Seguinte.

            - Termo: :: definição.

              #+begin_export latex
              Exportado na definição.
              #+end_export
            """)
        self.assertEqual(r, {1: "§1", 2: "§1, lista", 5: "§1, lista",
                             7: "§1, lista", 9: "§2", 11: "§3", 14: "§4"})
        # O bloco menos recuado que o item fecha a lista: o texto dele
        # continua o parágrafo de antes dela, sem §.
        self.assertEqual(rotulos("""
            Antes.
            - item
            #+begin_export latex
            Fora da lista.
            #+end_export
            """), {1: "§1", 2: "§1, lista", 4: "§1, continuação"})

    def test_latex_que_imprime_texto_e_linha_do_export(self):
        """O #+LATEX: \\textbf{Texto.} com prosa abre o parágrafo, com
        recuo, e o #+LATEX: colado a um parágrafo o continua, como a linha
        do export latex; o comando que não imprime nada fica de fora."""
        r = rotulos("""
            Antes.

            #+LATEX: \\textbf{Texto.} com prosa.

            Depois.
            #+LATEX: Colado no parágrafo.

            #+LATEX: \\vspace{1em}

            Fim.
            """)
        self.assertEqual(r, {1: "§1", 3: "§2", 5: "§3", 6: "§3", 10: "§4"})

    def test_bloco_especial_se_le_como_o_texto_em_volta(self):
        """O #+begin_note vira \\begin{note}, que a classe não define: o
        LaTeX acusa o erro e imprime o corpo como texto, e no PDF cada
        parágrafo dele ganha §, e o texto colado ao bloco continua o
        parágrafo (tmp/scripts/sonda-c3/r6c.org)."""
        self.assertEqual(numerados("""
            Antes.

            #+begin_note
            Dentro da nota.

            Segundo da nota.
            #+end_note

            Depois.
            #+begin_aviso
            Colado.
            #+end_aviso
            Mais colado.
            """), [(1, "§1"), (4, "§2"), (6, "§3"), (9, "§4")])

    def test_nota_inline_no_meio_do_item_de_definicao_abre_paragrafo(self):
        """No item da lista de definição, o texto depois da nota inline é
        parágrafo novo, com §, como fora da lista; no item da lista comum,
        não (tmp/scripts/sonda-c3/r6f.org e r6a2.org)."""
        texto = textwrap.dedent("""
            Antes.

            - A :: Antes @@latex:\\todo[inline]{N}@@ depois.
            - B :: Outro.

            Meio.

            - item @@latex:\\todo[inline]{M}@@ e o resto.
            """).lstrip("\n")
        marcas = po.marcas(texto)
        self.assertEqual([r for _, _, r in po.abertos(marcas)],
                         ["§1", "§2", "§3", "§4", "§5"])
        self.assertEqual(marcas[3].meio, ((len("- A :: Antes @@latex:"
                                                "\\todo[inline]{N}@@"), "3"),))

    def test_nota_inline_no_meio_da_linha(self):
        r = rotulos("""
            Antes @@latex:\\notamudou[inline]{A {nota}.}@@ depois,
            que continua.

            Texto @@latex:\\notamudou[inline]{Fim da linha.}@@
            na linha seguinte.

            Seguinte @@latex:\\notamudou{Margem.}@@ fica.
            """)
        self.assertEqual(r, {1: "§1", 2: "§2", 4: "§3", 5: "§4", 7: "§5"})

    def test_a_marca_diz_o_paragrafo_que_abre_no_meio_da_linha(self):
        """O § que abre depois da caixa fica na marca da linha, com a
        coluna, um por nota; a marca leva o número sem o §."""
        linha = ("A @@latex:\\notamudou[inline]{1}@@ B"
                 " @@latex:\\notamudou[inline]{2}@@ C")
        m = po.marcas(linha + "\n\nD.\n")
        self.assertEqual(m[1].meio, ((linha.index("@@ B") + 2, "2"),
                                     (linha.index("@@ C") + 2, "3")))
        self.assertEqual(m[3].rotulo, "4")

    def test_nota_inline_depois_de_outro_latex_no_mesmo_trecho(self):
        """A nota que vem depois de outro LaTeX no mesmo @@latex:...@@ (o
        } que fecha o grupo aberto antes) também abre § no texto depois
        dela."""
        m = po.marcas("Antes @@latex:\\realce{@@trecho@@latex:}"
                      "\\notamudou[inline]{nota}@@ depois.\n\nOutro.\n")
        self.assertEqual([(n, r) for n, _, r in po.abertos(m)],
                         [(1, "§1"), (1, "§2"), (3, "§3")])

    def test_opcoes_da_nota_separadas_por_virgula(self):
        """[noinline] não é inline: a nota fica na margem, no parágrafo."""
        self.assertEqual(numerados("""
            Antes @@latex:\\todo[noinline]{Margem.}@@ fica.

            #+LATEX: \\todo[color=red, inline]{Caixa.}
            Depois.
            """), [(1, "§1"), (4, "§2")])
        self.assertEqual(rotulos("""
            Antes.
            #+LATEX: \\todo[noinline]{Margem.}
            e mais.
            """), {1: "§1", 3: "§1"})

    def test_nota_da_margem_fica_no_paragrafo(self):
        self.assertEqual(numerados("""
            Texto
            @@latex:\\notamudou{A margem.}@@
            e mais.
            """), [(1, "§1")])

    def test_nota_da_margem_sozinha_nao_abre_o_paragrafo(self):
        """Entre linhas em branco, a nota da margem vai à margem e o PDF
        não imprime § para ela; no começo do parágrafo, ele abre no texto
        da linha seguinte."""
        r = rotulos("""
            Antes.

            @@latex:\\notamudou{Margem.}@@

            Depois.

            #+LATEX: \\notamudou{Outra.}
            Texto da linha seguinte.
            """)
        self.assertEqual(r, {1: "§1", 5: "§2", 8: "§3"})

    def test_nota_inline_que_quebra_de_linha(self):
        """O {...} da nota continua na linha seguinte: a caixa vai até o
        @@ que a fecha, e o texto depois dela é parágrafo novo, com o § na
        coluna da linha em que a nota acaba."""
        texto = textwrap.dedent("""\
            Antes cite:a @@latex:\\notamudou[inline]{nota
            em duas cite:x}@@ depois cite:b.

            @@latex:\\notamudou[inline]{só
            a nota}@@
            Seguinte.

            Margem @@latex:\\notamudou{quebrada
            em duas}@@ fica.
            """)
        m = po.marcas(texto)
        self.assertEqual({n: po.rotulo(x) for n, x in m.items()},
                         {1: "§1", 2: "§1, nota", 4: "§2, nota",
                          5: "§2, nota", 6: "§3", 8: "§4", 9: "§4"})
        linha = texto.splitlines()[1]
        self.assertEqual(m[2].meio, ((linha.index("@@") + 2, "2"),))
        self.assertEqual(po.rotulo_na(m, 2, linha.index("cite:x")), "§1, nota")
        self.assertEqual(po.rotulo_na(m, 2, linha.index("cite:b")), "§2")
        self.assertFalse(po.continua(m[1], m[2]))

    def test_nota_desligada_nao_abre_o_paragrafo(self):
        self.assertEqual(numerados("""
            @@latex:\\notaproxima{Some no PDF.}@@
            O parágrafo começa aqui.

            @@latex:\\todo[disable]{Também.}@@
            """), [(2, "§1")])

    def test_noindent_no_item_de_definicao_nao_conta(self):
        r = rotulos("""
            - Termo: :: definição.

              @@latex:\\noindent@@ Sem recuo.
            """)
        self.assertEqual(r, {1: "§1", 3: "§1, sem recuo"})

    def test_noindent_de_linha_propria_no_item_de_definicao(self):
        r = rotulos("""
            - termo :: definição.

              #+LATEX: \\noindent
              sem recuo.
            """)
        self.assertEqual(r, {1: "§1", 3: "§1, sem recuo", 4: "§1, sem recuo"})

    def test_o_que_segue_a_quebra_inline_lido_como_latex(self):
        """Depois do @@latex:\\par@@, o \\noindent abre o trecho sem §, e
        o \\relax sozinho não abre nada: a linha seguinte abre o §."""
        self.assertEqual(numerados("""
            Antes.

            Um @@latex:\\par@@ @@latex:\\noindent@@ dois.

            Fim.
            """), [(1, "§1"), (3, "§2"), (5, "§3")])
        self.assertEqual(numerados("""
            Um @@latex:\\par@@ @@latex:\\relax@@
            dois.
            """), [(1, "§1"), (2, "§2")])

    def test_noindent_nao_conta(self):
        r = rotulos("""
            @@latex:\\noindent@@ Sem recuo.

            Com recuo.
            """)
        self.assertEqual(r, {1: "sem recuo", 3: "§1"})

    def test_quebra_lida_no_latex_da_linha(self):
        """O \\par se lê no LaTeX que a linha passa ao PDF: no meio do
        @@latex:...@@, seguido de \\relax ou de texto, e na prosa; no
        código (~x~), é texto."""
        casos = (("Um @@latex:\\par\\relax@@ dois.",
                  [(1, 0, "§1"), (1, 15, "§2")]),
                 ("Antes @@latex:\\par Depois.@@",
                  [(1, 0, "§1"), (1, 18, "§2")]),
                 ("Antes ~@@latex:\\par@@~ depois.", [(1, 0, "§1")]),
                 ("Tres. \\par Quatro.", [(1, 0, "§1"), (1, 10, "§2")]),
                 ("Um.\n\\par Dois.", [(1, 0, "§1"), (2, 4, "§2")]))
        for texto, esperado in casos:
            self.assertEqual(po.abertos(po.marcas(texto)), esperado, texto)


class Trechos(unittest.TestCase):
    """O rótulo de um trecho de várias linhas, o de um ponto dele e a
    continuação de uma linha na seguinte, que o conferir-fontes.py e o
    orçamento do metricas_texto.py usam."""

    TEXTO = textwrap.dedent("""\
        Antes cite:a @@latex:\\notamudou[inline]{N}@@ depois cite:b,
        que continua cite:c.

        Especificamente:
        - um;
        - dois.
        """)

    def test_rotulo_do_trecho_com_o_paragrafo_aberto_no_meio(self):
        m = po.marcas(self.TEXTO)
        self.assertEqual(po.rotulo_do_trecho({n: m[n] for n in (1, 2)}),
                         "§1–2")
        self.assertEqual(po.rotulo_do_trecho({n: m[n] for n in (4, 5, 6)}),
                         "§3")
        self.assertEqual(po.rotulo_do_trecho({5: m[5], 6: m[6]}), "§3, lista")
        self.assertIsNone(po.rotulo_do_trecho({}))

    def test_rotulo_na_coluna_da_citacao(self):
        m = po.marcas(self.TEXTO)
        linha = self.TEXTO.splitlines()[0]
        self.assertEqual(po.rotulo_na(m, 1, linha.index("cite:a")), "§1")
        self.assertEqual(po.rotulo_na(m, 1, linha.index("cite:b")), "§2")
        self.assertEqual(po.rotulo_na(m, 2), "§2")
        self.assertEqual(po.rotulo_na(m, 3), "§2")   # sem marca na linha
        self.assertEqual(po.rotulo_na(m, 5), "§3, lista")
        self.assertIsNone(po.rotulo_na({5: m[5]}, 4))

    def test_rotulo_na_depois_da_quebra_para_o_sem_recuo(self):
        m = po.marcas(self.QUEBRA_SEM_RECUO)
        linha = self.QUEBRA_SEM_RECUO.splitlines()[0]
        self.assertEqual(po.rotulo_na(m, 1, linha.index("cite:b")),
                         "§1, sem recuo")

    def test_trecho_que_comeca_na_lista_e_abre_outro_paragrafo(self):
        """O trecho que começa na lista do §1 e abre o §2 cobre os dois."""
        m = po.marcas("Enunciado.\n\n- item\n#+LATEX: \\par\nTexto novo.\n")
        trecho = {n: m[n] for n in (3, 5)}
        self.assertEqual(po.paragrafos_do_trecho(trecho), ["1", "2"])
        self.assertEqual(po.rotulo_do_trecho(trecho), "§1–2")

    def test_continua(self):
        m = po.marcas(self.TEXTO)
        self.assertTrue(po.continua(m[1], m[2]))   # o § aberto no meio
        self.assertFalse(po.continua(m[2], m[4]))  # outro §
        self.assertFalse(po.continua(m[4], m[5]))  # outro tipo
        self.assertTrue(po.continua(m[5], m[6]))
        self.assertTrue(po.continua(None, None))
        self.assertFalse(po.continua(m[6], None))

    QUEBRA_SEM_RECUO = ("Antes cite:a @@latex:\\par@@ @@latex:\\noindent@@"
                        " Texto cite:b.\ncontinua.\n")

    def test_o_ponto_depois_da_quebra_para_o_sem_recuo(self):
        """O trecho sem recuo que abre no meio da linha vai em Marca.meio,
        com o número "": a citação dele não é do § de antes."""
        m = po.marcas(self.QUEBRA_SEM_RECUO)
        linha = self.QUEBRA_SEM_RECUO.splitlines()[0]
        self.assertEqual(po.paragrafo_na(m, 1, linha.index("cite:a")), "1")
        self.assertIsNone(po.paragrafo_na(m, 1, linha.index("cite:b")))
        self.assertEqual(po.abertos(m), [(1, 0, "§1")])
        self.assertTrue(po.continua(m[1], m[2]))


if __name__ == "__main__":
    unittest.main()
