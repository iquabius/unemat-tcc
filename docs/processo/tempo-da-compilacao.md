# O tempo da compilação do TCC

Referência. A primeira compilação numa worktree nova levava 50 s, e o
latexmk sem `-pvc-` ficava vigiando os arquivos, sem terminar. Recriar
o cache do minted quase não pesa. O PDF do latexdiff ao vivo levava de
18 a 19 s depois de salvar o `.org`, e 32 s quando o `.aux` pedia uma
segunda passada do LuaLaTeX, que gasta uns 13 s de cada passada; nos
ensaios do LuaLaTeX, compilar parte do documento deu as maiores reduções
medidas. Depois das mudanças que o autor escolheu (seções "O que se
escolheu" e "Depois das mudanças"), a worktree nova termina sem
`-pvc-` e, com os auxiliares do checkout principal, compilou nos
ensaios em duas passadas do pdflatex, e o PDF da primeira passada do
latexdiff ao vivo chega uns 16 s antes do da segunda. As medições são
de 2026-11-18 e de 2026-11-19; as de antes das mudanças, na base
`a44440a7` do ramo principal (a edição medida no latexdiff ao vivo do
checkout principal, contra `0bd05de9`), no host de 8 núcleos; os
tempos variaram entre as medições e com a carga do host.

## A primeira compilação numa worktree

Em 2026-11-18, `latexmk -time -cd -r texto/latex/latexmkrc -pvc-
-view=none texto/latex/tcc.tex`, numa worktree sem `texto/pdf/`:

| Etapa | Tempo |
|---|---|
| pdflatex, 1ª passada | 6,3 s |
| biber | 1,2 s |
| pdflatex, 2ª passada | 10,2 s |
| biber | 1,1 s |
| pdflatex, 3ª, 4ª e 5ª passadas | 10,0, 9,8 e 10,3 s |
| total | 49,7 s |

- Sem `-pvc-`, o mesmo comando, repetido com a saída já atualizada, não
  termina: o
  `~/.config/latexmk/latexmkrc` do autor liga
  `$preview_continuous_mode`, e o latexmk, sem nada a compilar, para em
  "Watching for updated files" (com `timeout 45`, saiu pelo timeout).
- A 5ª passada vem só do `tcc.run.xml`: na 4ª, o biblatex troca o
  `active="1"` do pedido de passada por `active="0"`, e o latexmk vê o
  arquivo mudado. O `.aux` é o mesmo da 3ª à 5ª passada; a 4ª vem do
  `.aux`, do `.lof`, do `.lot` e do `.toc` que a 3ª mudou, e também do
  `tcc.run.xml`.
- Recriar o cache do minted quase não pesa: uma passada do pdflatex
  sobre os auxiliares da compilação acima levou 10,3 e 10,3 s com o
  `_minted` e 10,5 e 10,2 s sem ele, que o latexminted refez inteiro
  (os arquivos de destaque, o índice e o estilo).
- Com os auxiliares do checkout principal copiados (sem o
  `tcc.fdb_latexmk`), a mesma compilação levou 37 s: um biber e três
  passadas.

## O latexdiff ao vivo

Em 2026-11-18, o `bin/latexdiff-ao-vivo.sh` rodou numa worktree própria (`VIEW=none`,
`SEGUIR=none`), e uma palavra acrescentada a uma linha de
`texto/intro.org`, três vezes, deu a hora de cada etapa pela data dos
arquivos de `texto/pdf/ao-vivo/`:

| Etapa | Tempo |
|---|---|
| ver a mudança: sondagem de 1 s e 2 s de arquivos parados | 2,2 a 2,9 s, estimado pela diferença |
| exportar o `.org` (`bin/exportar-org.sh`) | 1,6 s, dos quais 1,3 s em abrir o Emacs e carregar o init |
| latexdiff e filtros (`bin/latexdiff-tcc.sh`) | 0,9 s |
| LuaLaTeX, do `.tex` ao `.aux`, com uma passada | 12,6 a 12,8 s |
| do `.aux` ao PDF copiado | 0,7 s |
| total, com uma passada (duas das três edições) | 18 a 19 s |
| total, com duas passadas (a outra, com o `.aux` mudado) | 32 s |

No checkout principal, a edição de `texto/intro.org` gravada às
22:02:47 virou PDF às 22:03:23, 35 s depois, o tempo do caso das duas
passadas. Os filtros que compilam (`bin/figura-no-latexdiff.py` e
`bin/tabela-no-latexdiff.py`) não compilaram nas edições medidas, que
não mexem em figura nem em tabela.

O LuaLaTeX, sobre o `.tex` do latexdiff ao vivo (79 páginas), com os
auxiliares e o `_minted` do `build/`:

- o `.tex` inteiro, 14 s; só o preâmbulo, 2,7 s; uns 0,14 s por
  página, na média;
- o preâmbulo com um capítulo só: a introdução, 3,3 s (4 páginas); os
  modelos, 7,1 s (28); a comparação, 4,3 s (14); a conclusão, as
  referências e os apêndices, 6,3 s (24);
- nenhum dos cinco recursos testados pesa sozinho: no capítulo dos
  modelos, que nesse ensaio levou 6,4 s, sem as
  figuras TikZ, 6,1 s; sem as listagens, 5,7 s; com o todonotes
  desligado, sem o fundo do lua-ul ou com o `\gls` das siglas e dos
  verbetes do glossário trocado pela chave do verbete, de 6,6 a 6,7 s.

## O que se escolheu

Em 2026-11-18, o autor escolheu, de cada caso, o que não muda o PDF
final:

- para a worktree nova, desligar o modo contínuo no
  `texto/latex/latexmkrc` e tirar a passada que só o `tcc.run.xml`
  pede, o que vale para toda compilação por esse rc, e copiar os
  auxiliares do checkout principal;
- no latexdiff ao vivo, ver a mudança mais cedo (sondagem de 0,2 s e
  0,5 s de arquivos parados), mostrar o PDF da primeira passada quando
  o `.aux` pede outra e exportar por um Emacs que fica aberto, sem
  carregar o `init.el` a cada edição.

Ficou de fora compilar só o capítulo mudado, em que o LuaLaTeX levou de
3,3 s (a introdução) a 7,1 s (os modelos), mas que mostraria no PDF só
aquele capítulo.

## Depois das mudanças

Medido em 2026-11-18, à noite (o último item, em 2026-11-19): o `.tex`
inteiro do latexdiff ao vivo, das mesmas 79 páginas, que levara uns
14 s no LuaLaTeX, levou 17,4 s.

- Na worktree, a compilação do zero, sem `-pvc-`, termina, com quatro
  passadas do pdflatex e dois biber (43 e 53 s em duas medições; na de
  53 s, a última passada veio pelo `.aux`, o `.lof`, o `.lot` e o
  `.toc`). Com a
  cópia dos auxiliares do checkout principal, que o `latexmkrc` faz
  sozinho (numa versão anterior dele, que copiava a pasta inteira menos
  o `tcc.fdb_latexmk`), foram um biber e duas passadas, em 29 s, com o
  texto do PDF igual ao da compilação do zero. Noutra medição, depois de um
  `latexmk -c`, a cópia levou a compilação a 20,5 s, também com um
  biber e duas passadas, contra 36,6 s do zero na mesma hora.
- No latexdiff ao vivo, a exportação termina de 0,7 a 0,8 s depois de
  gravado o `.org` (eram de 3,8 a 4,5 s), e o latexdiff, 1,2 s depois
  dela; o resto é sobretudo o LuaLaTeX, de 16 a 17 s por passada nessa
  carga. Com duas passadas, o PDF que o Evince lê mudou aos 19,7 s,
  com a primeira, e aos 36,1 s, com a segunda; antes, só o da segunda
  chegava.
- A exportação de dois capítulos pelo Emacs que fica aberto leva 0,6 s,
  contra 2,3 s pelo `--batch`, e a que abre o daemon, 3,5 s.
- Em 2026-11-19, com o salto do Evince no PDF da primeira passada, uma
  edição de `texto/intro.org` com duas passadas atualizou o PDF aos
  15,7 s, com o salto pedido na mesma hora, e de novo aos 30,6 s, sem
  outro salto.
