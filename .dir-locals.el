;; SPDX-FileCopyrightText: 2020 Josias Duarte Busiquia
;; SPDX-License-Identifier: MIT
((nil . ((ispell-local-dictionary . "pt_BR,en_US")
         (org-export-headline-levels . 5)
         (org-latex-caption-above . (image src-block table special-block))
         (org-latex-prefer-user-labels . t)
         (org-latex-src-block-backend . minted)
         (org-ref-cite-insert-version . 2)))
 ("texto" . ((org-mode . ((bibtex-completion-bibliography . ("refs.bib"))
                           (bibtex-completion-additional-search-fields . ("peso"))
                           ;; A matriz de fontes, um arquivo por chave (ADR 0035),
                           ;; para o org-ref abrir pela citação. O caminho é
                           ;; absoluto: relativo, o bibtex-completion o procura de
                           ;; novo de dentro de fontes/ e escreve o modelo de notas
                           ;; por cima do arquivo que já existe.
                           (eval . (setq-local bibtex-completion-notes-path
                                               (expand-file-name
                                                "texto/fontes/"
                                                (locate-dominating-file
                                                 default-directory ".dir-locals.el"))))
                           ;; O M-q e o preenchimento ao salvar, com as regras
                           ;; da árvore do checkout, as mesmas do pre-commit.
                           (eval . (when (load (expand-file-name
                                                "bin/preencher-org.el"
                                                (locate-dominating-file
                                                 default-directory ".dir-locals.el"))
                                               t t)
                                     (preencher-org-mode 1)))
                           ;; O :trecho do #+INCLUDE e o :fonte das listagens
                           ;; (readme.org, "Listagens de código"). Sem o
                           ;; arquivo, como na cópia de texto/ sem bin/ que
                           ;; o bin/dividir-texto.py exporta, o load não dá
                           ;; erro: o erro num eval faz o Emacs parar de
                           ;; aplicar as variáveis seguintes, e a
                           ;; gambi/org-document-files, que dá o rótulo de
                           ;; cada seção, não chegaria ao buffer. O preço: no
                           ;; C-c C-e de uma árvore assim, o Org ignora o
                           ;; :trecho e puxa o arquivo inteiro, sem aviso. O
                           ;; bin/exportar-org.sh o carrega por conta própria.
                           (eval . (load (expand-file-name
                                          "bin/listagens-org.el"
                                          (locate-dominating-file
                                           default-directory ".dir-locals.el"))
                                         t t))
                           ;; Só a chave: os campos do modelo saem no formato da
                           ;; APA ("Myers, Brad ({1994})"), e a referência curta
                           ;; se completa à mão.
                           (bibtex-completion-notes-template-multiple-files
                            . "#+title: ${=key=}: \n#+startup: overview\n\n")
                           (my/org-ref-glossary-files . ("latex/siglas.tex" "latex/glossario.tex"))
                           ;; Os capítulos na ordem do latex/tcc.tex, o
                           ;; tcc.tex e os apêndices: o rótulo de cada título
                           ;; sai do título (sec:delineamento), único no
                           ;; documento, e o ref: do org-ref lista e segue os
                           ;; rótulos de todos eles; o ref:chap:X abre o .org
                           ;; do capítulo (readme.org).
                           ;; Arquivo fora da lista, como os de fontes/, fica
                           ;; com o rótulo sorteado do Org.
                           (gambi/org-document-files
                            . ("intro.org" "modelos.org" "comparacao.org"
                               "conclusao.org" "latex/tcc.tex"
                               "latex/apendices/*.tex"))))))
 ;; O PDF que o latexmk escreve (texto/latex/latexmkrc), para o AUCTeX abrir
 ;; no C-c C-v o texto/pdf/tcc.pdf, e não procurá-lo ao lado do tcc.tex.
 ("texto/latex" . ((nil . ((TeX-output-dir . "../pdf"))))))
