# As decisões dos filtros do latexdiff: da saída ou do .tex

Referência. Levantamento de 2026-11-17, sobre o ramo principal em
`c40adb50` (tarefa tcc-wcfo): das decisões que os filtros de `bin/`
tiram da saída do latexdiff, quase todas são sobre o que mudou, e só a
comparação tem esse fato. As que saem do `.tex` velho ou do novo são
as de conteúdo, o corpo de uma ilustração apagada, e não as de posição:
o parágrafo novo no lugar velho da ilustração movida, que motivou a
tarefa, está na versão nova, mas num ponto que só a saída localiza.

## O que os filtros recebem

O `bin/latexdiff-tcc.sh` copia os `.tex` dos diretórios dos dois lados
para um diretório temporário, reescreve as cópias (a "Fonte:" das
listagens e os passos `antes` do `bin/realce-no-latexdiff.py` e do
`bin/fonte-no-latexdiff.py`) e as passa ao `latexdiff --flatten`, que
resolve os `\input`. Em `c40adb50`, os filtros depois dele liam só a
saída, pela entrada padrão, e nenhum recebia o caminho dos dois `.tex`;
o `bin/figura-no-latexdiff.py` e o `bin/tabela-no-latexdiff.py`
recebiam o diretório do novo, para compilar. A exceção era o
`bin/glossario-no-latexdiff.py`, que lê os dois `glossario.tex` e
decide por eles, porque o `--flatten` não expande o
`\loadglsentries`. Depois do levantamento, a listagem e a tabela
recebem também o diretório do velho (seção "O que passou a ler o .tex
velho").

Ler o `.tex` pede o caminho dele passado ao filtro e um casamento entre
a posição na saída e a posição no `.tex`, que o latexdiff não dá: a
leitura do `bin/saida_do_latexdiff.py` guarda posições da saída, e o
`linhas_novas()` devolve linhas da versão nova como trechos da saída,
sem número de linha do `.tex`.

## Como se casa uma posição da saída com a do .tex

- Pelo `\label` do float: a chave que a movida já usa. Acha o float no
  velho e no novo quando o rótulo é único de cada lado, em qualquer dos
  `.tex` do diretório, sem achatá-los; o float sem rótulo fica sem
  casamento.
- Pelo nome do ambiente e a ordem: o k-ésimo `tabular` da versão velha
  é o k-ésimo da saída que não está num bloco acrescentado. Pede os dois
  `.tex` achatados como o `--flatten` os achata, e já reescritos pelos
  passos `antes`, ou a contagem de um não casa com a do outro.
- Pelo texto em volta: é refazer a comparação, com a ambiguidade das
  frases repetidas.

Nem o rótulo nem a ordem localizam na versão nova o ponto em que estava
uma ilustração que saiu: esse ponto não tem rótulo nem ambiente no novo,
só o texto de antes e o de depois, e procurá-lo por eles é o terceiro
casamento, que refaz a comparação.

## A movida

As linhas de `bin/movida-no-latexdiff.py` desta seção são as de
2026-11-20; as das outras seções seguem o levantamento de 2026-11-17.

- O par: a apagada e a nova do mesmo tipo com o mesmo rótulo
  (`bin/movida-no-latexdiff.py:217` a `:259`). Desde 2026-11-20, a
  listagem que é uma coluna de um Código lado a lado leva o rótulo do
  último `\colunadecodigo` do mesmo lado entre o `\begin{ladoalado}` e
  ela (`COLUNA` e `LADOALADO`, `:148` e `:150`), e não o `\label` do
  Código inteiro, e o `\begin` e o `\end` do `ladoalado` se emparelham
  entre os do lado dela (`:213`); o lado (o código da versão velha ou
  o da nova) é o dos blocos da saída. O rótulo está nos dois `.tex`,
  mas o lado (apagada ou nova) e a marca que os filtros das três deixam
  são da saída. O `.tex` confirmaria o rótulo, sem dispensar a saída.
- Se mudou de lugar (`vizinhos()`, `:349`): há texto fora dos blocos
  mudados entre os dois floats. "Fora dos blocos mudados" é o
  alinhamento do latexdiff; só a saída.
- A legenda no lugar velho (`LEGENDA`, `:156`): a forma em que o
  latexdiff parte o `\caption` entre o comentário e o grupo. Só a
  saída.
- O lugar do `\DIFmovidafim` (`antes_do_texto()`, `:295`): uma posição
  da saída, depois do ¶ do `bin/marcar-quebras.py`, que só a saída
  tem.
- O parágrafo novo (`paragrafo_novo()` e `lado_com_linha_em_branco()`,
  `:313` e `:335`): se a versão nova tem uma linha em branco antes do
  `\DIFdelbegin` ou depois do `\DIFdelend` do bloco que leva a
  ilustração. O fato está no `.tex` novo, mas no ponto em que a
  ilustração estava, que o novo não marca. O filtro já lê a versão nova,
  dentro da saída, pelo `linhas_novas()`, que pula as quebras dos
  blocos apagados. Lê-la no `.tex` novo pediria achar ali esse ponto
  pelo texto vizinho, o terceiro casamento acima.
- O lugar velho: o float ou a coluna está no `.tex` velho e se acha
  pelo rótulo do par, o `\label` do float ou o do `\colunadecodigo`,
  mas o que o filtro precisa dele é a posição na saída, onde insere os
  comandos. Fora de coluna, a marca do float cujos `\label` do lado não
  dão um rótulo só não forma par (`:252`), e o `.tex` não muda isso. Se o float sai
  inteiro, com o `\begin` e o `\end` apagados e sem um float vivo por
  cima (`:204`), também é a saída que diz.

Quando a tarefa tcc-wcfo foi aberta, o código chamava `versao_nova` o
que hoje é o `linhas_novas()` do módulo comum.

## Os outros filtros

| Filtro | Decisão | Do `.tex`? |
|---|---|---|
| `marcar-quebras.py` | linha em branco num bloco acrescentado ou apagado: quebra inserida ou removida; a de dentro de um literal ou do `PICTUREENV` fica | não: inserida ou removida é comparação |
| `fonte-no-latexdiff.py depois` | o `\TCCemph` num bloco mudado sai um comando por palavra | não: o bloco é da comparação; o passo `antes` já age no `.tex` |
| `realce-no-latexdiff.py depois` | o `\realce` volta se o miolo saiu sem marca | não: depende do que a comparação marcou |
| `listagem-no-latexdiff.py` | o par é o bloco apagado com um `minted` seguido do acrescentado com um da mesma linguagem | não: a adjacência é da saída |
| `listagem-no-latexdiff.py` | o código da velha, tirado do `%DIFDELCMD <` (`velho_de()`) | sim, pelo `\label` do float; o latexdiff escreve duas linhas vazias seguidas como uma (`LINHA_VELHA`), e o `.tex` velho as dá exatas (seção "O que passou a ler o .tex velho") |
| `tabela-no-latexdiff.py` | a tabela inteira num bloco acrescentado ou apagado | não: o bloco é da comparação |
| `tabela-no-latexdiff.py` | o corpo da apagada; em `c40adb50`, com um `%DIFAUXCMD` dentro, ficava no comentário (`restaurar()`), e o que a envolvia (um `\resizebox`, um `\small`) não voltava | a com `%DIFAUXCMD`, sim, pelo `\label` do float (seção "O que passou a ler o .tex velho"); o que a envolvia está no `.tex` velho, mas achá-lo pede ler os argumentos de cada comando como o TeX os lê |
| `figura-no-latexdiff.py` | o par é o bloco apagado seguido do acrescentado, do mesmo FL (`trocas()`, `:772`) | não |
| `figura-no-latexdiff.py` | o corpo da velha, tirado do comentário (`velha_de()`, `separar()`); o par pelo `\label` de dentro do TikZ e pela semelhança (`alinhar()`, `:604`) | o corpo, sim, pela ordem dos `tikzpicture`; a saída já o devolve inteiro, e o `.tex` não muda o resultado |
| `glossario-no-latexdiff.py` | a descrição que mudou | já lê os dois `glossario.tex` |

As molduras, a compilação de conferência e o preâmbulo que os filtros
põem são do documento que eles escrevem, e não de uma das versões.

## O que passou a ler o .tex velho

Só o conteúdo das ilustrações apagadas, nos casos raros que a saída
perde (decisão do autor de 2026-11-17):

- a listagem apagada, sozinha ou a velha de um par, com duas linhas
  vazias seguidas, que o comentário junta numa;
- a tabela apagada com `%DIFAUXCMD` no `tabular`; em 2026-11-17, os
  `.tex` do texto tinham cinco `tabular`, todos em
  `texto/latex/apendices/revisao.tex`.

O que envolvia a tabela apagada (um `\resizebox`, um `\small`) também
está no `.tex` velho, mas fica no comentário (decisão do autor de
2026-11-17): achá-lo pede ler os argumentos de cada comando como o TeX
os lê, e em 2026-11-17 os `.tex` do texto não tinham nenhum
`\resizebox`.

O `bin/latexdiff-tcc.sh` passa ao `bin/listagem-no-latexdiff.py` e ao
`bin/tabela-no-latexdiff.py` o diretório do `.tex` velho (`--velho`),
sem as mudanças dos passos `antes`. Os dois casam pelo `\label` do
float (o `rotulo_do_float()` e o `float_na_fonte()` do
`bin/saida_do_latexdiff.py`), e não pela ordem, o que dispensa achatar
os `.tex`; no par lado a lado, a listagem toma dentro do float o
`minted` da mesma coluna (`coluna_do_par()`). O que acham só entra quando bate com o comentário: na
listagem, as mesmas linhas salvo as vazias seguidas; na tabela, um
tabular só no float, do mesmo ambiente e com a mesma primeira linha.
Senão, fica o comentário, como antes. A tabela com `%DIFAUXCMD` que sai
do `.tex` velho perde a marca das palavras apagadas, que só a saída
tem; a moldura vermelha continua a dizer que ela saiu.

O parágrafo novo da movida não entra aqui: o casamento que ele pediria
é refazer a comparação.

## Histórico

Levantada em 2026-11-17 pela tarefa tcc-wcfo, que dependia do módulo
comum `bin/saida_do_latexdiff.py` (tcc-439w). A varredura das decisões
foi do Codex, conferida nos filtros.
