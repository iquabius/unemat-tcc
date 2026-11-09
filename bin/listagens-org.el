;;; listagens-org.el --- listagens de código por #+INCLUDE  -*- lexical-binding: t; -*-

;; O texto puxa cada listagem de um arquivo de código com
;;
;;   #+INCLUDE: "codigo/contador-atribuicao.ts" src typescript :trecho "listagem"
;;
;; e o trecho é o que fica entre as linhas dos marcadores, que saem de fora:
;;
;;   // #region listagem
;;   ...
;;   // #endregion listagem
;;
;; Um arquivo pode ter vários trechos, de nomes diferentes.
;;
;; No include como bloco src, o Org só recorta por número de linha (:lines),
;; que quebra em silêncio quando o arquivo muda; o :trecho vira :lines "A-B"
;; antes de o Org expandir o include, contado a partir dos marcadores.
;; Qualquer sintaxe de comentário serve, porque só se procura "#region nome".
;; O caminho é relativo ao .org, como o do próprio include. Trecho que falta,
;; repetido ou vazio interrompe a exportação, em vez de sair uma listagem
;; errada.
;;
;; O .dir-locals.el carrega este arquivo ao abrir um Org de texto/, e o
;; bin/exportar-org.sh, com -l. O gancho e o advice do :fonte (abaixo)
;; são globais e não fazem nada no buffer sem :trecho nem no bloco sem :fonte.

;;; Code:

(require 'ox)

(defun listagens-org--linhas (arquivo nome)
  "Devolve \"A-B\" para o trecho NOME de ARQUIVO, no formato de :lines.
A é a linha logo depois do #region, e B a do #endregion, que o :lines exclui."
  (unless (file-readable-p arquivo)
    (user-error "Listagem: não existe %s" arquivo))
  (with-temp-buffer
    (insert-file-contents arquivo)
    (let* ((q (regexp-quote nome))
           ;; O nome termina em espaço ou no fim da linha, para "a" não casar
           ;; com "ab" e o fecho de um comentário (/* ... */) caber depois.
           (abre (concat "#region[ \t]+" q "\\([ \t]\\|$\\)"))
           (fecha (concat "#endregion[ \t]+" q "\\([ \t]\\|$\\)"))
           (ini (and (re-search-forward abre nil t) (line-number-at-pos)))
           (fim (and ini (re-search-forward fecha nil t) (line-number-at-pos))))
      (unless (and ini fim)
        (user-error "Listagem: trecho \"%s\" não encontrado em %s" nome arquivo))
      (goto-char (point-min))
      (re-search-forward abre)
      (when (re-search-forward abre nil t)
        (user-error "Listagem: trecho \"%s\" repetido em %s" nome arquivo))
      (when (= (1+ ini) fim)
        (user-error "Listagem: trecho \"%s\" vazio em %s" nome arquivo))
      (format "%d-%d" (1+ ini) fim))))

(defconst listagens-org--include
  (concat "[ \t]*#\\+include:[ \t]+\"\\([^\"]+\\)\".*?"
          "\\(:trecho[ \t]+\"\\([^\"]+\\)\"\\)")
  "O #+INCLUDE com o caminho e o :trecho entre aspas, a forma que se troca.")

(defun listagens-org-expandir-trechos (&rest _)
  "Troca :trecho \"nome\" por :lines \"A-B\" nos #+INCLUDE do buffer.
Roda em `org-export-before-processing-functions', antes de o Org expandir
os includes. Só conta a linha que o Org expandiria, como ele mesmo faz: o
#+INCLUDE citado dentro de um bloco ou sob um título COMMENT fica como está."
  (let ((case-fold-search t))
    (goto-char (point-min))
    (while (re-search-forward "^[ \t]*#\\+include:.*:trecho\\_>" nil t)
      (beginning-of-line)
      (when (and (eq (org-element-type (org-element-at-point)) 'keyword)
                 (not (org-in-commented-heading-p)))
        (let ((linha (string-trim (buffer-substring (point) (line-end-position)))))
          ;; Fora dessa forma, ou com :lines junto, o Org ignoraria o :trecho
          ;; e puxaria outro recorte, calado.
          (unless (looking-at listagens-org--include)
            (user-error "Listagem: caminho e :trecho vão entre aspas: %s" linha))
          (when (string-match-p ":lines\\_>" linha)
            (user-error "Listagem: :trecho e :lines no mesmo include: %s" linha))
          (let ((arquivo (expand-file-name (match-string 1)))
                (nome (match-string 3))
                (ini (match-beginning 2))
                (fim (match-end 2)))
            ;; A busca no arquivo troca o match-data: ini e fim vêm antes dela.
            (let ((linhas (listagens-org--linhas arquivo nome)))
              (delete-region ini fim)
              (goto-char ini)
              (insert (format ":lines \"%s\"" linhas))))))
      (goto-char (line-end-position)))))

(add-hook 'org-export-before-processing-functions
          #'listagens-org-expandir-trechos)

;; A ABNT pede a fonte embaixo de toda ilustração, e o ox-latex exporta o
;; bloco src com legenda num \begin{listing} sem lugar para ela. O atributo
;;
;;   #+ATTR_LATEX: :fonte "elaborado pelo autor."
;;
;; põe "{\centering\small Fonte: elaborado pelo autor.\par}" antes do
;; \end{listing}, centrada como a das figuras, que têm \centering. O valor
;; vai ao LaTeX como está, sem passar pelo Org: um %, um & ou uma citação
;; se escrevem em LaTeX (\%, \cite{...}). O bloco sem o atributo sai como o
;; ox-latex o faz; com o atributo e sem legenda, não há listing, e a
;; exportação para.

(defun listagens-org--fonte (exportar bloco conteudo info)
  "Chama EXPORTAR (`org-latex-src-block') e põe a fonte do BLOCO no listing."
  (let ((saida (funcall exportar bloco conteudo info))
        (fonte (org-export-read-attribute :attr_latex bloco :fonte)))
    (if (not fonte)
        saida
      ;; O Org devolve o valor com as aspas.
      (setq fonte (replace-regexp-in-string "\\`\"\\(.*\\)\"\\'" "\\1" fonte))
      ;; listing* é o do :float multicolumn.
      (unless (string-match "\\\\end{listing\\*?}[ \t\n]*\\'" saida)
        (user-error "Listagem: :fonte \"%s\" num bloco sem legenda" fonte))
      (concat (substring saida 0 (match-beginning 0))
              "{\\centering\\small Fonte: " fonte "\\par}\n"
              (substring saida (match-beginning 0))))))

(advice-add 'org-latex-src-block :around #'listagens-org--fonte)

(provide 'listagens-org)

;;; listagens-org.el ends here
