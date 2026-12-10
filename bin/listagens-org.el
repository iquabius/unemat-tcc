;;; listagens-org.el --- listagens de código por #+INCLUDE  -*- lexical-binding: t; -*-
;; SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
;; SPDX-License-Identifier: MIT

;; O texto puxa cada listagem de um arquivo de código com
;;
;;   #+INCLUDE: "codigo/cronometro-solid.jsx" src jsx :trecho "listagem"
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
;; bin/exportar-org.sh, com -l. Os ganchos e os advices (abaixo) são
;; globais: o do :fonte age em todo bloco com o atributo, o do :coluna, em
;; todo bloco com ele, o do par, em todo bloco ladoalado, e os outros, só
;; sobre o que vem de um #+INCLUDE com :trecho; o bloco escrito no próprio
;; Org e o coderef dele saem como o Org os faz, salvo o rótulo que um
;; desses includes também tem, que para a exportação quando a frase o cita.

;;; Code:

(require 'cl-lib)
(require 'ox)
(require 'org-src)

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

(defun listagens-org--cada-include (funcao &optional tolerante)
  "Chama FUNCAO em cada #+INCLUDE com :trecho que o Org expandiria.
Com o ponto no começo da linha e o match-data de `listagens-org--include',
FUNCAO recebe a linha. O #+INCLUDE citado dentro de um bloco ou sob um
título COMMENT, que o Org não expande, fica de fora. O de forma errada
para a exportação; com TOLERANTE, fica de fora também."
  (let ((case-fold-search t))
    (goto-char (point-min))
    (while (re-search-forward "^[ \t]*#\\+include:.*:trecho\\_>" nil t)
      (beginning-of-line)
      (when (and (eq (org-element-type (org-element-at-point)) 'keyword)
                 (not (org-in-commented-heading-p)))
        (let ((linha (string-trim (buffer-substring-no-properties
                                   (point) (line-end-position)))))
          ;; Fora dessa forma, ou com :lines junto, o Org ignoraria o :trecho
          ;; e puxaria outro recorte, calado.
          (let ((erro (cond ((not (looking-at listagens-org--include))
                             "caminho e :trecho vão entre aspas")
                            ((string-match-p ":lines\\_>" linha)
                             ":trecho e :lines no mesmo include"))))
            (cond ((not erro) (funcall funcao linha))
                  ((not tolerante) (user-error "Listagem: %s: %s" erro linha))))))
      (goto-char (line-end-position)))))

;; Uma linha da listagem se cita pelo coderef do Org, [[(rótulo)]], que
;; exporta \linhadocodigo{<#+NAME>}{N}: "linha N do Código M" num link só
;; para a linha (o comando e a âncora de cada linha estão no
;; unemat-comp.cls). Com descrição, [[(rótulo)][linha]], sai a forma curta,
;; \linhadocodigo[{linha}]{<#+NAME>}{N}: "linha N", para a frase que já
;; citou o Código. O rótulo vem de um de dois lugares:
;;
;;   - um comentário no fim da linha do arquivo, que o include tira com -r
;;     e reconhece pelo -l, com a sintaxe de comentário da linguagem:
;;       return () => clearInterval(intervalo); // (ref:linha-react-limpeza)
;;       #+INCLUDE: "codigo/x.jsx" src jsx -r -l "// (ref:%s)" :trecho "listagem"
;;   - um :linha "rótulo" "padrão" no include, para a cópia de uma fonte,
;;     que não leva comentário: o padrão é texto e casa uma linha só do
;;     trecho, senão a exportação para.
;;
;; Antes de o Org expandir os includes, cada rótulo dos includes com :trecho
;; entra numa tabela, com o #+NAME do bloco e o número da linha, e só o link
;; que está nela vira \linhadocodigo; a âncora entra em todo bloco com #+NAME
;; desses includes. N conta da primeira linha não vazia do trecho, porque o
;; Org apara as linhas em branco do começo do include, e o minted numera o
;; que sobra. O bloco do rótulo precisa de #+NAME, de onde saem a âncora e o
;; \ref do Código, e a forma longa, de #+CAPTION, sem a qual o bloco não ganha
;; número. O rótulo vale no capítulo exportado, e não no documento inteiro:
;; o exportador lê um .org por vez.

(defconst listagens-org--linha
  "[ \t]+:linha[ \t]+\"\\([^\"]+\\)\"[ \t]+\"\\([^\"]+\\)\""
  "O :linha \"rótulo\" \"padrão\" de um #+INCLUDE com :trecho.")

(defvar listagens-org--rotulos nil
  "Os rótulos da exportação em curso: (RÓTULO NAME N LEGENDA TIPO).
N é o número da linha na listagem; LEGENDA diz se o bloco tem #+CAPTION; TIPO é `comentario' ou `padrao'.")

(defvar listagens-org--blocos nil
  "Os #+NAME dos blocos de #+INCLUDE com :trecho da exportação em curso.")

(defun listagens-org--pares-de-linha (texto)
  "Os pares (RÓTULO . PADRÃO) dos :linha de TEXTO, na ordem."
  (let ((inicio 0) pares)
    (while (string-match listagens-org--linha texto inicio)
      (push (cons (match-string 1 texto) (match-string 2 texto)) pares)
      (setq inicio (match-end 0)))
    (nreverse pares)))

(defun listagens-org--par-p (elemento)
  "Se ELEMENTO é um bloco ladoalado."
  (and (eq (org-element-type elemento) 'special-block)
       (string= (downcase (org-element-property :type elemento)) "ladoalado")))

(defun listagens-org--no-par-p (elemento)
  "Se ELEMENTO está dentro de um bloco ladoalado, pelo parser do Org: o
#+begin_ladoalado citado num bloco de exemplo não conta."
  (seq-find #'listagens-org--par-p (org-element-lineage elemento)))

(defun listagens-org--afiliadas ()
  "(NAME . LEGENDA) do #+INCLUDE no ponto, lidos pelo próprio Org.
NAME é o #+NAME, ou nil; LEGENDA diz se há #+CAPTION, curta ou não, ou
se o include é uma coluna de um ladoalado, que o \\colunadecodigo numera."
  (let ((elemento (org-element-at-point)))
    (cons (org-element-property :name elemento)
          (and (or (org-element-property :caption elemento)
                   (listagens-org--no-par-p elemento))
               t))))

(defun listagens-org--linhas-do-trecho (arquivo intervalo)
  "Cada linha do INTERVALO \"A-B\" de ARQUIVO: (LINHA-NO-ARQUIVO N TEXTO).
N conta da primeira linha não vazia, como a listagem numera; antes dela, nil."
  (let* ((ab (mapcar #'string-to-number (split-string intervalo "-")))
         (a (car ab)) primeira linhas)
    (with-temp-buffer
      (insert-file-contents arquivo)
      (goto-char (point-min))
      (forward-line (1- a))
      (dotimes (i (- (cadr ab) a))
        (let ((texto (buffer-substring-no-properties (point) (line-end-position))))
          (when (and (not primeira) (string-match-p "[^ \t]" texto))
            (setq primeira (+ a i)))
          (push (list (+ a i) (and primeira (1+ (- (+ a i) primeira))) texto)
                linhas))
        (forward-line 1)))
    (nreverse linhas)))

(defun listagens-org--rotulos-do-include (arquivo intervalo linha)
  "Os rótulos do #+INCLUDE de texto LINHA: (RÓTULO LINHA-NO-ARQUIVO N TIPO).
Lê os comentários do trecho de ARQUIVO no INTERVALO e os :linha da LINHA.
Para a exportação quando um comentário sairia no PDF: o include sem -r ou
sem -l, ou o (ref:...) fora do formato do -l."
  (let* ((linhas (listagens-org--linhas-do-trecho arquivo intervalo))
         ;; As opções do bloco vêm antes da primeira :propriedade; depois, um
         ;; "-r" pode ser texto do :trecho ou do padrão de um :linha.
         (opcoes (let ((case-fold-search t))
                   (string-match (concat "\\`#\\+include:[ \t]*\"[^\"]*\""
                                         "\\(\\(?:[ \t]+\\(?:\"[^\"]*\""
                                         "\\|[^ \t\":][^ \t]*\\)\\)*\\)")
                                 linha)
                   (match-string 1 linha)))
         (fmt (and (string-match "[ \t]-l[ \t]+\"\\([^\"]+\\)\"" opcoes)
                   (match-string 1 opcoes)))
         (r (string-match-p "[ \t]-r\\_>" opcoes))
         rotulos)
    (dolist (l linhas)
      (let ((texto (nth 2 l)))
        (cond
         ((and fmt (string-match (org-src-coderef-regexp fmt) texto))
          (unless r
            (user-error "Listagem: o include do rótulo \"%s\" precisa do -r"
                        (match-string 3 texto)))
          (push (list (match-string 3 texto) (nth 0 l) (nth 1 l) 'comentario)
                rotulos))
         ;; O rótulo na forma padrão do Org, em qualquer ponto da linha, sem o
         ;; -l que o casaria inteiro, deixaria o comentário no PDF.
         ((string-match "(ref:\\([-a-zA-Z0-9_ ]+\\))" texto)
          (user-error "Listagem: o rótulo \"%s\" de %s está fora do -l do include"
                      (match-string 1 texto) arquivo)))))
    (dolist (par (listagens-org--pares-de-linha linha))
      (let ((achadas (seq-filter (lambda (l) (string-search (cdr par) (nth 2 l)))
                                 linhas)))
        (pcase achadas
          (`(,l) (push (list (car par) (nth 0 l) (nth 1 l) 'padrao) rotulos))
          ('nil (user-error "Listagem: :linha \"%s\" não casa no trecho de %s"
                            (cdr par) arquivo))
          (_ (user-error "Listagem: :linha \"%s\" casa %d linhas do trecho de %s"
                         (cdr par) (length achadas) arquivo)))))
    (nreverse rotulos)))

(defun listagens-org-expandir-trechos (&rest _)
  "Troca :trecho \"nome\" por :lines \"A-B\" nos #+INCLUDE do buffer.
Roda em `org-export-before-processing-functions', antes de o Org expandir
os includes, e guarda os rótulos e os #+NAME desses includes."
  (setq listagens-org--rotulos nil
        listagens-org--blocos nil)
  (listagens-org--cada-include
   (lambda (linha)
     (let ((arquivo (expand-file-name (match-string 1)))
           (nome (match-string 3))
           (ini (match-beginning 2))
           (fim (match-end 2))
           (afiliadas (listagens-org--afiliadas)))
       ;; A busca no arquivo troca o match-data: ini e fim vêm antes dela.
       (let ((linhas (listagens-org--linhas arquivo nome)))
         (when (car afiliadas)
           (push (car afiliadas) listagens-org--blocos))
         (dolist (rotulo (listagens-org--rotulos-do-include arquivo linhas linha))
           (unless (car afiliadas)
             (user-error "Listagem: o rótulo \"%s\" está num include sem #+NAME"
                         (car rotulo)))
           (when (assoc (car rotulo) listagens-org--rotulos)
             (user-error "Listagem: rótulo \"%s\" repetido" (car rotulo)))
           (push (list (car rotulo) (car afiliadas) (nth 2 rotulo) (cdr afiliadas)
                       (nth 3 rotulo))
                 listagens-org--rotulos))
         (delete-region ini fim)
         (goto-char ini)
         (insert (format ":lines \"%s\"" linhas))
         ;; Sem o :linha, que o Org passaria ao bloco como argumento.
         (let ((fim-da-linha (copy-marker (line-end-position))))
           (beginning-of-line)
           (while (re-search-forward listagens-org--linha fim-da-linha t)
             (replace-match ""))
           (set-marker fim-da-linha nil)))))))

(add-hook 'org-export-before-processing-functions
          #'listagens-org-expandir-trechos)

;; A ABNT pede a fonte embaixo de toda ilustração, e o ox-latex exporta o
;; bloco src com legenda num \begin{listing} sem lugar para ela. O atributo
;;
;;   #+ATTR_LATEX: :fonte "elaborado pelo autor."
;;
;; põe "\fonte{elaborado pelo autor.}" antes do \end{listing} (ou do
;; \end{listing*}, no :float multicolumn): o comando da
;; unemat-comp.cls centra a linha e lhe dá o mesmo espaço acima que na
;; figura e na tabela, sem o que o minted deixa depois da borda. O valor
;; vai ao LaTeX como está, sem passar pelo Org: um %, um & ou uma citação
;; se escrevem em LaTeX (\%, \cite{...}). O bloco sem o atributo sai como o
;; ox-latex o faz; com o atributo, sem legenda e sem :float t ou
;; multicolumn, não há listing, e a exportação para.

(defun listagens-org--fonte (exportar bloco conteudo info)
  "Chama EXPORTAR (`org-latex-src-block') e põe a fonte do BLOCO no listing."
  (let ((saida (funcall exportar bloco conteudo info))
        (fonte (listagens-org--atributo bloco :fonte)))
    (cond
     ((not fonte) saida)
     ;; O bloco sem código sai como nil, que fica como o Org o deixou,
     ;; mas o :fonte sem legenda nem :float t ou multicolumn para também.
     ((not (stringp saida))
      (unless (or (org-export-get-caption bloco)
                  (member (plist-get (org-export-read-attribute :attr_latex bloco)
                                     :float)
                          '("t" "multicolumn")))
        (user-error "Listagem: :fonte \"%s\" num bloco sem legenda" fonte))
      saida)
     ;; listing* é o do :float multicolumn.
     ((not (string-match "\\\\end{listing\\*?}[ \t\n]*\\'" saida))
      (user-error "Listagem: :fonte \"%s\" num bloco sem legenda" fonte))
     (t
      (concat (substring saida 0 (match-beginning 0))
              "\\fonte{" fonte "}\n"
              (substring saida (match-beginning 0)))))))

(advice-add 'org-latex-src-block :around #'listagens-org--fonte)

;; A listagem longa demais para uma página, como o módulo inteiro de uma
;; implementação do núcleo (ADR 0017), não cabe no listing, que é float e
;; não quebra. O minted do ox-latex ignora o :float nil no bloco com
;; legenda: põe o \captionof dentro de um listing. Com o atributo
;;
;;   #+ATTR_LATEX: :float nil :fonte "elaborado pelo autor."
;;
;; o listing vira a listagemcorrida do texto/latex/src_code.sty, que fica
;; no fluxo do texto e deixa o minted atravessar a página, com a legenda
;; em cima, do \captionof, e a fonte embaixo. Vem depois do :fonte, que a
;; põe antes do \end{listing}.

(defun listagens-org--corrida (exportar bloco conteudo info)
  "Chama EXPORTAR e, no BLOCO com :float nil, troca o listing pela
listagemcorrida."
  (let ((saida (funcall exportar bloco conteudo info))
        ;; O Org lê o "nil" do atributo como nil, o mesmo que o atributo
        ;; que falta: só o plist-member os distingue.
        (atributos (org-export-read-attribute :attr_latex bloco)))
    ;; O bloco sem código sai como nil, que fica como o Org o deixou.
    (if (not (and (stringp saida)
                  (plist-member atributos :float)
                  (null (plist-get atributos :float))
                  (string-match "\\`\\\\begin{listing}\\(\\[[^]\n]*\\]\\)?\n"
                                saida)))
        saida
      (setq saida (replace-match "\\\\begin{listagemcorrida}\n" t nil saida))
      (if (string-match "\\\\end{listing}\\([ \t\n]*\\)\\'" saida)
          (replace-match "\\\\end{listagemcorrida}\\1" t nil saida)
        saida))))

(advice-add 'org-latex-src-block :around #'listagens-org--corrida)

(defun listagens-org--blocos-com-rotulo (rotulo info)
  "Quantos blocos src do documento têm o coderef ROTULO no código."
  (length
   (org-element-map (plist-get info :parse-tree) 'src-block
     (lambda (bloco)
       (with-temp-buffer
         (insert (org-element-property :value bloco))
         (goto-char (point-min))
         (and (re-search-forward
               (org-src-coderef-regexp
                (or (org-element-property :label-fmt bloco)
                    org-coderef-label-format)
                rotulo)
               nil t)
              bloco)))
     info)))

(defun listagens-org--link (exportar link desc info)
  "No coderef de um include com :trecho, \\linhadocodigo; senão, EXPORTAR."
  (let ((rotulo (and (string= (org-element-property :type link) "coderef")
                     (assoc (org-element-property :path link)
                            listagens-org--rotulos))))
    (if (not rotulo)
        (funcall exportar link desc info)
      (pcase-let ((`(,nome-do-rotulo ,nome ,num ,legenda ,tipo) rotulo))
        ;; O mesmo rótulo num bloco escrito no próprio Org: o include do
        ;; comentário é o único bloco que o pode ter, o do :linha, nenhum.
        (unless (= (listagens-org--blocos-com-rotulo nome-do-rotulo info)
                   (if (eq tipo 'comentario) 1 0))
          (user-error "Listagem: rótulo \"%s\" repetido" nome-do-rotulo))
        ;; Sem #+CAPTION, o bloco não ganha número, e sairia "Código ??".
        (unless (or desc legenda)
          (user-error "Listagem: o rótulo \"%s\" está num bloco sem #+CAPTION"
                      nome-do-rotulo))
        (if desc
            (format "\\linhadocodigo[{%s}]{%s}{%d}" desc nome num)
          (format "\\linhadocodigo{%s}{%d}" nome num))))))

(advice-add 'org-latex-link :around #'listagens-org--link)

(defun listagens-org--alvo (exportar bloco conteudo info)
  "Chama EXPORTAR e, no BLOCO de um include com :trecho, define
\\listagemalvo com o #+NAME antes do minted e o apaga depois dele.
Enquanto ele existe, o unemat-comp.cls põe a âncora <#+NAME>:N em cada
linha numerada."
  (let ((saida (funcall exportar bloco conteudo info))
        (nome (org-element-property :name bloco)))
    (if (not (and (member nome listagens-org--blocos)
                  (string-match "\\\\begin{minted}" saida)))
        saida
      ;; N conta de 1, e a âncora segue o número do minted: com outro começo
      ;; (o -n K, o +n, o firstnumber do :options), o texto e o link
      ;; errariam a linha.
      (when (and (seq-some (lambda (r) (equal (nth 1 r) nome))
                           listagens-org--rotulos)
                 (string-match "\\\\begin{minted}\\[[^]\n]*firstnumber=\\([^],\n]+\\)"
                               saida)
                 (not (equal (match-string 1 saida) "1")))
        (user-error "Listagem: o bloco %s tem rótulo e começa a numeração em %s"
                    nome (match-string 1 saida)))
      (string-match "\\\\begin{minted}" saida)
      (setq saida (concat (substring saida 0 (match-beginning 0))
                          (format "\\def\\listagemalvo{%s}%%\n" nome)
                          (substring saida (match-beginning 0))))
      (string-match "\\\\end{minted}\n?" saida)
      ;; No bloco sem legenda, o Org não quebra a linha depois do
      ;; \end{minted}, e o \let colado nele para a compilação ("FancyVerb
      ;; Error: Extraneous input ... between \end{minted} and line end").
      (concat (substring saida 0 (match-end 0))
              (if (string-suffix-p "\n" (match-string 0 saida)) "" "\n")
              "\\let\\listagemalvo\\undefined\n"
              (substring saida (match-end 0))))))

(advice-add 'org-latex-src-block :around #'listagens-org--alvo)

;; Duas listagens lado a lado num Código só, (a) e (b) (o ladoalado do
;; texto/latex/src_code.sty, escolhas do autor de 2026-11-18):
;;
;;   #+CAPTION: O Contador no Web Component e no React.
;;   #+NAME: code:contador
;;   #+ATTR_LATEX: :fonte "elaborado pelo autor."
;;   #+begin_ladoalado
;;   #+NAME: code:contador-wc
;;   #+ATTR_LATEX: :coluna "Web Component"
;;   #+INCLUDE: "codigo/contador-wc.ts" src typescript :trecho "listagem"
;;   #+NAME: code:contador-react
;;   #+ATTR_LATEX: :coluna "React"
;;   #+INCLUDE: "codigo/contador-react.tsx" src tsx :trecho "listagem"
;;   #+end_ladoalado
;;
;; O bloco vira o listing, com a legenda, o #+NAME, o :options ([htbp],
;; sem ele) e o :fonte do bloco; cada coluna, um \colunadecodigo com o
;; título do :coluna e o #+NAME dela, que leva o coderef a "linha N do
;; Código M(a)". O ladoalado recebe os algarismos da maior linha das
;; duas colunas, para o vão caber os números da coluna (b), e o
;; :largura do bloco, quando ele vem: a largura da coluna (a), em
;; caracteres do código, que o bin/largura-do-par.py sugere.

(defun listagens-org--sem-aspas (valor)
  "VALOR de um atributo sem as aspas que o Org devolve com ele."
  (replace-regexp-in-string "\\`\"\\(.*\\)\"\\'" "\\1" valor))

(defun listagens-org--atributo (bloco chave)
  "O atributo CHAVE do #+ATTR_LATEX do BLOCO, sem as aspas, ou nil.
O Org parte o #+ATTR_LATEX em cada palavra que começa com dois-pontos,
também entre aspas: em :fonte \"Ver :largura aqui\", o :fonte fica
com a primeira aspa e o Ver, e o :largura, com o aqui e a outra aspa.
O valor com aspas sem par para a exportação; o \\\" do LaTeX, o trema
(M\\\"{u}ller), não conta, e a aspa depois da barra dobrada, a quebra
de linha do LaTeX (\"A\\\\\"), conta."
  (let ((valor (org-export-read-attribute :attr_latex bloco chave)))
    (when (and valor
               ;; tira, da esquerda para a direita, cada barra seguida de
               ;; outra barra ou de uma aspa
               (cl-oddp (cl-count ?\" (replace-regexp-in-string "\\\\[\\\\\"]" "" valor))))
      (user-error "Listagem: o %s tem aspas sem par: %s. Entre aspas, a palavra que começa com dois-pontos vira outro atributo no Org"
                  chave valor))
    (and valor (listagens-org--sem-aspas valor))))

(defun listagens-org--coluna (exportar bloco conteudo info)
  "Chama EXPORTAR e, no BLOCO com :coluna, põe o \\colunadecodigo antes."
  (let ((coluna (listagens-org--atributo bloco :coluna)))
    (if (not coluna)
        (funcall exportar bloco conteudo info)
      (unless (listagens-org--par-p (org-element-lineage bloco '(special-block)))
        (user-error "Listagem: :coluna fora de um ladoalado: \"%s\"" coluna))
      ;; A legenda é a do Código do par; a da coluna abriria um listing
      ;; dentro da minipage dela.
      (when (org-element-property :caption bloco)
        (user-error "Listagem: a coluna \"%s\" não leva #+CAPTION, que é do ladoalado"
                    coluna))
      (let ((nome (org-element-property :name bloco)))
        (concat (format "\\colunadecodigo%s{%s}\n"
                        (if nome (format "[%s]" nome) "") coluna)
                (funcall exportar bloco conteudo info))))))

(advice-add 'org-latex-src-block :around #'listagens-org--coluna)

(defun listagens-org--linhas-dos-minted (latex)
  "Quantas linhas tem cada minted de LATEX."
  (let ((inicio 0) contas)
    (while (string-match "\\\\begin{minted}[^\n]*\n\\(\\(?:.*\n\\)*?\\)\\\\end{minted}"
                         latex inicio)
      (push (cl-count ?\n (match-string 1 latex)) contas)
      (setq inicio (match-end 0)))
    (nreverse contas)))

(defun listagens-org--par (exportar bloco conteudo info)
  "No BLOCO ladoalado, o listing com as duas colunas; senão, EXPORTAR."
  (if (not (listagens-org--par-p bloco))
      (funcall exportar bloco conteudo info)
    ;; As colunas se contam na árvore do Org, e não no LaTeX exportado,
    ;; em que o código de uma coluna pode citar o \colunadecodigo.
    (let* ((nome (or (org-element-property :name bloco) "sem #+NAME"))
           (blocos (org-element-map bloco 'src-block #'identity info))
           (colunas (seq-count (lambda (b)
                                 (org-export-read-attribute :attr_latex b :coluna))
                               blocos))
           (linhas (listagens-org--linhas-dos-minted (or conteudo "")))
           (fonte (listagens-org--atributo bloco :fonte))
           (opcoes (org-export-read-attribute :attr_latex bloco :options))
           (largura (listagens-org--atributo bloco :largura)))
      (unless (and (= (length blocos) 2) (= colunas 2) (= (length linhas) 2))
        (user-error "Listagem: o ladoalado %s precisa de duas colunas com :coluna"
                    nome))
      (unless (org-element-property :caption bloco)
        (user-error "Listagem: o ladoalado %s precisa de #+CAPTION" nome))
      ;; Com ou sem aspas, como o :fonte. O :largura sem valor o Org lê
      ;; como nil, e só o plist-member o separa do que falta.
      (when (and (plist-member (org-export-read-attribute :attr_latex bloco) :largura)
                 (not (and largura (string-match-p "\\`[1-9][0-9]*\\'" largura))))
        (user-error "Listagem: o :largura do ladoalado %s é um número inteiro de caracteres: \"%s\""
                    nome (or largura "")))
      (concat "\\begin{listing}" (or opcoes "[htbp]") "\n"
              (org-latex--caption/label-string bloco info)
              (format "\\begin{ladoalado}[%d]%s\n"
                      (length (number-to-string (apply #'max linhas)))
                      (if largura (format "[%s]" largura) ""))
              conteudo
              "\\end{ladoalado}\n"
              (if fonte (format "\\fonte{%s}\n" fonte) "")
              "\\end{listing}"))))

(advice-add 'org-latex-special-block :around #'listagens-org--par)

;; No Emacs, o Org procura o rótulo do [[(rótulo)]] só no próprio .org, e
;; ele está no arquivo que o include puxa. O gancho abaixo o procura nos
;; mesmos #+INCLUDE com :trecho que a exportação lê e abre o arquivo de
;; código na linha.

(defun listagens-org--onde (rotulo)
  "(ARQUIVO . LINHA) do ROTULO nos #+INCLUDE com :trecho do buffer, ou nil."
  (catch 'achado
    (org-with-wide-buffer
     (listagens-org--cada-include
      (lambda (linha)
        ;; O include que a exportação recusaria (o de forma errada, o
        ;; arquivo que falta, o trecho por escrever) não impede de achar o
        ;; rótulo nos outros, nem o coderef de um bloco do próprio Org, que o
        ;; Org procura depois.
        (let* ((arquivo (expand-file-name (match-string 1)))
               (r (ignore-error user-error
                    (assoc rotulo (listagens-org--rotulos-do-include
                                   arquivo
                                   (listagens-org--linhas arquivo (match-string 3))
                                   linha)))))
          (when r
            (throw 'achado (cons arquivo (nth 1 r))))))
      t))
    nil))

(defun listagens-org-abrir-rotulo (caminho)
  "Abre o arquivo de código na linha do coderef CAMINHO, se ele vier de um
#+INCLUDE com :trecho. Fica em `org-open-link-functions'."
  (let ((link (org-element-context)))
    (when (and (eq (org-element-type link) 'link)
               (string= (org-element-property :type link) "coderef")
               (string= (org-element-property :path link) caminho))
      (let ((onde (listagens-org--onde caminho)))
        (when onde
          (org-mark-ring-push)
          (find-file (car onde))
          ;; A linha conta do começo do arquivo, e o buffer já aberto pode
          ;; estar estreitado.
          (widen)
          (goto-char (point-min))
          (forward-line (1- (cdr onde)))
          t)))))

(add-hook 'org-open-link-functions #'listagens-org-abrir-rotulo)

(provide 'listagens-org)

;;; listagens-org.el ends here
