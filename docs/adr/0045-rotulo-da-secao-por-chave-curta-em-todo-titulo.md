# 0045. Rótulo da seção por chave curta em todo título

03/11/2026. O autor, ao citar uma seção, escreve o rótulo dela, e o
rótulo tirado do título inteiro é longo
(`sec:as-interfaces-e-as-exigencias-de-coordenacao`), difícil de lembrar
e muda com o título enquanto a seção não tem `CUSTOM_ID`: a 3.1.5 ("A
avaliação") citava a 2.6 por `sec:dimensoes-cognitivas`, e mudar o
título da 2.6 quebraria a referência; ce48312b lhe deu um `CUSTOM_ID`
junto do título novo. Até 26/10/2026, antes do rótulo pelo
título, o Org sorteava o `\label` de cada título a cada exportação, e
essas linhas enchiam a saída do `git diff` de cada commit do texto.

Critérios:

- duas exportações do mesmo `.org` saem iguais;
- o rótulo diz de que seção é, em um ou dois termos que se lembram;
- todo título do documento aparece no `C-u C-c ]` do org-ref, e o clique
  no `ref:` leva a ele, em qualquer capítulo;
- o rótulo não muda quando o título muda.

O rótulo da seção é uma chave curta, escrita à mão no `CUSTOM_ID` de todo
título de `texto/*.org` (fora `* Footnotes`), citado ou não: um ou dois
termos, com a sigla quando houver (`sec:dcs`, e não
`sec:dimensoes-cognitivas`), como os nomes dos arquivos do texto
(`intro.org`, `modelos.org`) e os rótulos dos capítulos (`chap:prog`),
únicos no documento (tarefa tcc-k9tu, de 02/11/2026). O rótulo tirado do título continua no init do Emacs, nos
dotfiles, a partir da lista `gambi/org-document-files` do
`.dir-locals.el`: o título sem `CUSTOM_ID` sai com `sec:` mais o título
sem acento, com hífens, e o repetido leva antes o do ancestral mais
próximo que não se repete (`sec:contador-prolixidade`). Ele fica só para o
título novo que ainda não tem chave, e o org-ref o lista no `C-u C-c ]`.

Em vez de: o rótulo pelo título, congelado como `CUSTOM_ID` ao ser
citado pelo `C-c ]` (decisão de 26/10/2026); não pedia nada escrito à
mão e deixava sem gaveta o título que ninguém cita, mas o rótulo sai
tão longo quanto o título (falha o segundo critério) e, na seção sem
`CUSTOM_ID`, acompanha o título, como o da 2.6 antes de ce48312b (falha
o quarto).
Em vez de: a chave curta só nas seções citadas; seriam menos gavetas,
mas a seção que ninguém cita fica com o rótulo longo, que muda com o
título, e a primeira citação a ela pede escolher a chave na hora (falha o
segundo e o quarto).

Custo: cada título de `texto/*.org` ganha uma gaveta de `CUSTOM_ID`; a
chave se escolhe à mão, sem conferência de que é única, e pode deixar de
dizer a seção quando o assunto dela muda; o título novo fica com o rótulo
longo até ganhar a chave, e a citação feita antes disso pelo `C-c ]`
grava esse rótulo longo como `CUSTOM_ID`; o rótulo pelo título vive no
init do Emacs, fora do repositório, e envolve por advice seis funções
internas do org-ref (20260915.1033), que uma atualização pode mudar; e o
capítulo novo precisa entrar na lista, ou volta ao rótulo sorteado.

Fontes: `org-export-new-reference` em `ox.el` e `org-latex--label` em
`ox-latex.el`, do Org 9.8.7 do Emacs 31.1; `org-ref-ref-label-regexps`
em `org-ref-ref-links.el`; ce48312b; as tarefas tcc-61a1 e tcc-k9tu.
