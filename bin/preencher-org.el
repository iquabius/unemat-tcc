;;; preencher-org.el --- o M-q do Org como formatador, com travas  -*- lexical-binding: t; -*-
;; SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
;; SPDX-License-Identifier: MIT

;; As regras do preenchimento dos capítulos: 80 colunas, cada frase começando numa
;; linha (fill-paragraph-semlf, do Emacs 31), sem partir abreviatura, link nem
;; export snippet. O bin/preencher-org.sh carrega este arquivo com emacs -Q, para
;; escrever e conferir: o resultado não depende do resto do init do autor. O
;; .dir-locals.el o carrega ao abrir um Org de texto/ e liga `preencher-org-mode'.
;;
;; O formatador só devolve um texto que passou pelas três travas de
;; `preencher-org--conferir': as mesmas palavras, a mesma estrutura do Org e o
;; resultado estável numa segunda passada. O --word-diff não vê a segunda: a
;; quebra que deixa "- " no começo da linha faz da frase um item de lista sem
;; mudar palavra.

;;; Code:

(require 'org)
(require 'org-element)

(defconst preencher-org-abreviaturas '("p" "pp" "ex" "al" "cf" "fig" "e.g" "i.e")
  "Palavras cujo ponto final não termina a frase.")

(defun preencher-org-nobreak-p ()
  "Não nil depois de abreviatura, ou dentro de link ou de export snippet.
Nesses três lugares não termina frase nem entra quebra de linha."
  (or (looking-back (concat "\\(?:^\\|[^[:alnum:]]\\)"
                            (regexp-opt preencher-org-abreviaturas) "\\.[ \t]*")
                    (pos-bol))
      (looking-back "\\[\\[[^]\n]*\\(?:\\]\\[[^]\n]*\\)?" (pos-bol))
      (looking-back "@@[-A-Za-z0-9]+:\\(?:[^@]\\|@[^@]\\)*" (pos-bol))))

(defun preencher-org-forward-sentence (&optional arg)
  "Como `forward-sentence-default-function', além de `preencher-org-nobreak-p'."
  (if (and arg (< arg 0))
      (forward-sentence-default-function arg)
    (dotimes (_ (or arg 1))
      (let (start)
        (while (progn (setq start (point))
                      (forward-sentence-default-function 1)
                      (and (> (point) start) (preencher-org-nobreak-p))))))))

(defun preencher-org-configurar ()
  "Põe no buffer de Org a largura, o fim de frase e o predicado das regras.
Devolve o estado de antes, para `buffer-local-restore-state'."
  (add-hook 'fill-nobreak-predicate #'preencher-org-nobreak-p nil t)
  (buffer-local-set-state fill-column 80
                          sentence-end-double-space nil
                          sentence-end-base "[.?!…‽][]\"'”’)}»›@]*"))

(defun preencher-org-paragrafo (&optional justify region)
  "Preenche o parágrafo, ou a região ativa, com cada frase começando numa linha.
`fill-paragraph-semlf', com o fim de frase de `preencher-org-forward-sentence'."
  (interactive (progn
                 (barf-if-buffer-read-only)
                 (list (if current-prefix-arg 'full) t)))
  (let ((forward-sentence-function #'preencher-org-forward-sentence))
    (fill-paragraph-semlf justify region)))

(defun preencher-org--modo ()
  "Liga o Org no buffer temporário, sem os hooks e o estado do init."
  (let ((org-mode-hook nil)
        (text-mode-hook nil)
        (org-inhibit-startup t)
        (org-startup-folded nil))
    (org-mode))
  (preencher-org-configurar))

(defun preencher-org--preencher (texto)
  "Devolve TEXTO com cada parágrafo preenchido.
Só parágrafos: tabela, bloco, diretiva e título ficam como estão. A restrição
começa na linha do parágrafo para o item de lista contar com o marcador dele."
  (with-temp-buffer
    (insert texto)
    (preencher-org--modo)
    (dolist (par (reverse
                  (org-element-map (org-element-parse-buffer) 'paragraph
                    (lambda (p)
                      (cons (org-element-property :contents-begin p)
                            (org-element-property :contents-end p))))))
      (save-restriction
        (goto-char (car par))
        (narrow-to-region (line-beginning-position) (cdr par))
        (goto-char (car par))
        (preencher-org-paragrafo)))
    (buffer-string)))

(defun preencher-org--estrutura (texto)
  "Devolve os tipos dos elementos e dos objetos de TEXTO, na ordem do arquivo.
O valor literal de um objeto vai junto, e o destino de um link, porque o
preenchimento comprime os espaços dentro deles, o que muda um =verbatim=, um \\verb
num snippet ou o arquivo de um link, e a trava das palavras não vê. A quebra de
linha ali conta como um espaço, e dois espaços, não; no snippet, não conta, porque
unir as linhas pode pôr um comando depois de um % do LaTeX."
  (with-temp-buffer
    (insert texto)
    (preencher-org--modo)
    (org-element-map (org-element-parse-buffer)
        (append org-element-all-elements org-element-all-objects)
      (lambda (e)
        (let ((tipo (org-element-type e))
              (valor (or (org-element-property :value e)
                         (org-element-property :raw-link e))))
          (cond ((not (and valor (memq tipo org-element-all-objects))) tipo)
                ((eq tipo 'export-snippet) (list tipo valor))
                (t (list tipo (replace-regexp-in-string
                               "[ \t]*\n[ \t]*" " " valor)))))))))

(defun preencher-org--conferir (antes depois)
  "Sinaliza erro se DEPOIS for mais que ANTES com outras quebras e espaços na prosa."
  (unless (equal (split-string antes) (split-string depois))
    (error "as palavras mudaram"))
  (let ((a (preencher-org--estrutura antes))
        (b (preencher-org--estrutura depois)))
    (while (and a b (equal (car a) (car b)))
      (setq a (cdr a) b (cdr b)))
    (when (or a b)
      (error "a estrutura do Org mudou em %S" (car (or a b)))))
  (unless (equal depois (preencher-org--preencher depois))
    (error "o resultado muda numa segunda passada")))

(defun preencher-org-formatar (texto)
  "Devolve TEXTO preenchido, ou sinaliza erro se uma trava não passar."
  (let ((novo (preencher-org--preencher texto)))
    (preencher-org--conferir texto novo)
    novo))

;;; Em lote, com emacs -Q --batch

(defun preencher-org--ler (arquivo)
  "Devolve o conteúdo de ARQUIVO."
  (with-temp-buffer
    (let ((coding-system-for-read 'utf-8-unix))
      (insert-file-contents arquivo))
    (buffer-string)))

(defun preencher-org--gravar (arquivo antes texto)
  "Troca ANTES por TEXTO em ARQUIVO, por um temporário vizinho e rename.
Recusa se o arquivo mudou desde a leitura, e o que se escreveu nele fica."
  (let* ((alvo (file-truename arquivo))
         (temporario (make-temp-file (concat alvo ".") nil ".tmp"))
         (coding-system-for-write 'utf-8-unix)
         (write-region-inhibit-fsync nil))
    (unwind-protect
        (progn
          (write-region texto nil temporario nil 'silent)
          (set-file-modes temporario (file-modes alvo))
          (unless (equal antes (preencher-org--ler alvo))
            (error "o arquivo mudou durante o preenchimento"))
          (rename-file temporario alvo t))
      (when (file-exists-p temporario)
        (delete-file temporario)))))

(defun preencher-org-lote ()
  "Lê de `command-line-args-left': [--check] [--base DIR] ARQUIVO...
--base é o diretório em que o #+SETUPFILE se resolve, quando ARQUIVO é a cópia
de outro lugar. Sai com 0, com 1 se --check achou arquivo por preencher, e com 2
se uma trava recusou um arquivo, que fica como estava."
  (let ((conferir nil) (base nil) (saida 0))
    (while (member (car command-line-args-left) '("--check" "--base"))
      (if (equal (pop command-line-args-left) "--check")
          (setq conferir t)
        (setq base (file-name-as-directory
                    (expand-file-name (pop command-line-args-left))))))
    (dolist (arquivo command-line-args-left)
      (let* ((caminho (expand-file-name arquivo))
             (default-directory (or base (file-name-directory caminho))))
        (condition-case err
            (let* ((antes (preencher-org--ler caminho))
                   (novo (preencher-org-formatar antes)))
              (unless (equal antes novo)
                (if conferir
                    (progn (princ (format "por preencher: %s\n" arquivo)
                                  #'external-debugging-output)
                           (setq saida (max saida 1)))
                  (preencher-org--gravar caminho antes novo))))
          (error
           (princ (format "recusado: %s: %s\n" arquivo (error-message-string err))
                  #'external-debugging-output)
           (setq saida 2)))))
    (setq command-line-args-left nil)
    (kill-emacs saida)))

;;; Ao salvar, no Emacs

(defconst preencher-org-capitulos
  (let ((lista (expand-file-name
                "preencher-org-capitulos.txt"
                (file-name-directory (or load-file-name buffer-file-name)))))
    (with-temp-buffer
      (insert-file-contents lista)
      (split-string (buffer-string) "\n" t)))
  "Os arquivos que se preenchem ao salvar, a partir da raiz do repositório.
A lista é a mesma do bin/preencher-org.sh, que lê o mesmo arquivo.")

(defun preencher-org--capitulo-p (arquivo)
  "Não nil se ARQUIVO for um capítulo, e não a cópia dele noutra pasta."
  (let ((raiz (locate-dominating-file arquivo ".git")))
    (and raiz (member (file-relative-name arquivo raiz) preencher-org-capitulos))))

(defun preencher-org--ao-salvar ()
  "Preenche o buffer inteiro, sem nunca impedir o salvamento.
`replace-region-contents' mantém o ponto e troca só o que difere."
  (condition-case err
      (let* ((origem (current-buffer))
             (antes (save-restriction
                      (widen)
                      (buffer-substring-no-properties (point-min) (point-max))))
             (novo (preencher-org-formatar antes)))
        (unless (equal antes novo)
          (with-temp-buffer
            (insert novo)
            (let ((copia (current-buffer)))
              (with-current-buffer origem
                (save-restriction
                  (widen)
                  (replace-region-contents (point-min) (point-max) copia)))))))
    (error (message "preencher-org: %s; salvo sem preencher"
                    (error-message-string err)))))

(defun preencher-org--ligar-ao-salvar ()
  "Liga o preenchimento ao salvar, se o buffer for de um capítulo."
  (when (and buffer-file-name (preencher-org--capitulo-p buffer-file-name))
    (add-hook 'before-save-hook #'preencher-org--ao-salvar nil t)))

;; O remap cobre o M-q do ErgoEmacs, cujo mapa vem antes do mapa dos modos. Um
;; defconst, porque o .dir-locals.el recarrega este arquivo, e um defvar manteria
;; o mapa de antes de um `git switch'.
(defconst preencher-org-mode-map
  (define-keymap
    "M-q" #'preencher-org-paragrafo
    "<remap> <ergoemacs-compact-uncompact-block>" #'preencher-org-paragrafo))

(defvar-local preencher-org--estado nil
  "O que `preencher-org-configurar' trocou neste buffer, para o modo devolver.")

(define-minor-mode preencher-org-mode
  "As regras, o M-q e o preenchimento ao salvar, só neste buffer.
O .dir-locals.el liga este modo, e nenhum outro Org muda."
  :keymap preencher-org-mode-map
  (if preencher-org-mode
      (progn
        (unless preencher-org--estado
          (setq preencher-org--estado (preencher-org-configurar)))
        (preencher-org--ligar-ao-salvar))
    (buffer-local-restore-state preencher-org--estado)
    (setq preencher-org--estado nil)
    (remove-hook 'fill-nobreak-predicate #'preencher-org-nobreak-p t)
    (remove-hook 'before-save-hook #'preencher-org--ao-salvar t)))

(provide 'preencher-org)
;;; preencher-org.el ends here
