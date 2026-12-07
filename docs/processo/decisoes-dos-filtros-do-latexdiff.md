# As decisões dos filtros do latexdiff: da saída ou do .tex

Referência. Levantamento de 17/11/2026, sobre o ramo principal em
`3b38fef0` (tarefa tcc-wcfo): das decisões que os filtros de `bin/`
tiram da saída do latexdiff, quase todas são sobre o que mudou, e só a
comparação tem esse fato. As que saem do `.tex` velho ou do novo são
as de conteúdo, o corpo de uma ilustração apagada, e não as de posição:
o parágrafo novo no lugar velho da ilustração movida, que motivou a
tarefa, está na versão nova, mas num ponto que só a saída localiza.

## O que os filtros recebem

O `bin/latexdiff-tcc.sh` copia os `.tex` dos diretórios dos dois lados
para um diretório temporário, reescreve as cópias (a "Fonte:" das
listagens e os passos `antes` do `bin/realce-no-latexdiff.py`, do
`bin/nota-no-latexdiff.py`, que é de 24/11/2026, do
`bin/fonte-no-latexdiff.py` e, depois dele, do
`bin/rodape-no-latexdiff.py`, que é de 01/12/2026) e as passa ao
`latexdiff --flatten`, que resolve os `\input`. Em `3b38fef0`, os filtros depois dele liam só a
saída, pela entrada padrão, e nenhum recebia o caminho dos dois `.tex`;
o `bin/figura-no-latexdiff.py` e o `bin/tabela-no-latexdiff.py`
recebiam o diretório do novo, para compilar. A exceção era o
`bin/glossario-no-latexdiff.py`, que lê os dois `glossario.tex` e
decide por eles, porque o `--flatten` não expande o
`\loadglsentries`. O `bin/bibliografia-no-latexdiff.py`, de
06/12/2026, também decide pelos dois lados: lê as chaves citadas nos
`.tex` de cada um e marca a referência que só um deles cita. Depois
do levantamento, a listagem e a tabela recebem também o diretório do
velho, e o par lado a lado, o do velho e
o do novo (seção "O que passou a ler o .tex velho"); o passo `antes` do
`bin/nota-no-latexdiff.py`, desde 26/11/2026, a pasta de cada lado, e lê
as notas das duas juntas para dar o mesmo nome às de cada par, e o do
`bin/rodape-no-latexdiff.py`, desde 01/12/2026, lê assim as notas de
rodapé, para abrir só as que têm cópia igual no outro lado.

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
20/11/2026; as das outras seções seguem o levantamento de 17/11/2026.

- O par: a apagada e a nova do mesmo tipo com o mesmo rótulo
  (`bin/movida-no-latexdiff.py:217` a `:259`). Desde 20/11/2026, a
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
| `marcar-quebras.py` (06/12/2026) | parágrafos apagados inteiros: depois de uma linha em branco fora dos blocos, o primeiro texto ou comando da versão nova (fora dos blocos apagados, sem o `\end{document}`) só vem depois de quebras apagadas, e a quebra mantida vai para a última delas, com as linhas em branco fora dos blocos entre as quais só há comentários, marcas e código apagado, antes dos blocos ou depois de uma quebra apagada, contadas como uma quebra desde 07/12/2026, com a primeira trocada pelo ¶ ou pelo `\par`, conforme o modo do TeX, e as outras tiradas, para a linha tirada não separar o apagado e o acrescentado de uma figura trocada; fora a linha em branco seguida, antes do texto novo, de uma quebra inserida, de outra linha em branco mantida com texto apagado entre ela e a quebra de antes (a restrição do texto apagado, desde 07/12/2026) ou de uma quebra apagada num bloco FL, e a com um float apagado ao lado, sem texto novo entre os dois | não: a linha em branco que o latexdiff mantém e a que ele apaga são da comparação; o modo do TeX (parágrafo aberto ou não) decide na compilação |
| `fonte-no-latexdiff.py depois` | o `\TCCemph` num bloco mudado sai um comando por palavra, salvo, desde 24/11/2026, o que tem um `%` | não: o bloco é da comparação; o passo `antes` já age no `.tex` |
| `fonte-no-latexdiff.py depois` (24/11/2026) | o `\enquote` de fora volta, com os de dentro, se a abertura saiu fora dos blocos e o miolo, sem marca; senão, os sinais do csquotes | não: depende do que a comparação marcou |
| `nota-no-latexdiff.py antes` (26/11/2026) | a nota velha e a nova que formam par, com o mesmo nome: as cópias iguais, ou a cópia que sobra de um lado e a que sobra do outro, do mesmo comando, com pelo menos metade das palavras da mais curta na outra, na mesma ordem; a velha sem par nem cópia no lado novo tem um nome que o lado novo não tem | sim: das notas das duas pastas, antes do latexdiff, que casa as notas pelo nome do comando |
| `nota-no-latexdiff.py depois` (24/11/2026) | a opção colada à chave volta à nota; a que uma marca separou dela vai à nota viva de antes, salvo num bloco apagado | não: o bloco é da comparação; o passo `antes` já age no `.tex` |
| `nota-no-latexdiff.py depois` (24/11/2026) | o bloco que cruza a chave da nota viva se parte nela | não: o bloco é da comparação |
| `rodape-no-latexdiff.py antes` (01/12/2026) | a nota de rodapé que se abre ao latexdiff: a que tem cópia igual no outro lado (com os espaços em branco normalizados como o `achar()` diz; o comentário conta), a k-ésima cópia de um lado com a k-ésima do outro, sem argumento opcional, sem espaço antes da chave nem `\protect` vivo antes do nome no mesmo parágrafo (com espaços ou comentários no meio), fora de comentário e de literal e fora de outra nota aberta; a do preâmbulo do arquivo principal, antes do `\begin{document}` no começo de uma linha, sem recuo, fica fechada | sim: das notas das duas pastas, antes do latexdiff, que, sem o filtro, compara a nota inteira como uma palavra |
| `rodape-no-latexdiff.py soltas` (01/12/2026) | a nota aberta cujas marcas não ficaram uma abertura e um fim, os dois comandos vivos (e não texto de um literal) e fora dos blocos mudados, também do de fora de um aninhado, ou que tem entre elas um `\DIF...` ou um `%DIF` do latexdiff, volta ao `\footnote` nas duas pastas, e a comparação se refaz | não: o casamento é da comparação; o `fechar` age no `.tex` antes da comparação seguinte |
| `realce-no-latexdiff.py depois` | o `\realce` volta se o miolo saiu sem marca | não: depende do que a comparação marcou |
| `listagem-no-latexdiff.py` | o par é o bloco apagado com um `minted` seguido do acrescentado com um da mesma linguagem | não: a adjacência é da saída |
| `listagem-no-latexdiff.py` | o código da velha, tirado do `%DIFDELCMD <` (`velho_de()`) | sim, pelo `\label` do float; o latexdiff escreve duas linhas vazias seguidas como uma (`LINHA_VELHA`), e o `.tex` velho as dá exatas (seção "O que passou a ler o .tex velho") |
| `par-no-latexdiff.py` (19/11/2026) | o par que se forma é o `\begin{ladoalado}` num bloco acrescentado, sem outro `\begin{ladoalado}` apagado no mesmo float; o que se desfaz, o `\colunadecodigo` apagado entre um `\begin{ladoalado}` apagado e o `\end` dele, num float sem `ladoalado` novo; a coluna cujo código já existia é o `minted` fora de bloco acrescentado ou a listagem comparada | não: o que é novo e o que já existia é da comparação |
| `par-no-latexdiff.py` (19/11/2026) | o título apagado da coluna, tirado do `%DIFDELCMD <` (`titulo_apagado()`), e o comando que aparece numa linha `%DIF <` do preâmbulo e que o preâmbulo vivo não define (`so_no_velho()`) | sim, pelo `.tex` velho, mas o filtro os lê na saída: o título sai inteiro dela, e o comando de um pacote que só o preâmbulo velho carrega fica sem conferência |
| `par-no-latexdiff.py` (19/11/2026) | a fonte apagada igual à do par | do `.tex`, pelo `\label`: a da listagem velha no velho, pelo rótulo da coluna, e a do par no novo (seção "O que passou a ler o .tex velho") |
| `tabela-no-latexdiff.py` | a tabela inteira num bloco acrescentado ou apagado | não: o bloco é da comparação |
| `tabela-no-latexdiff.py` | o corpo da apagada; em `3b38fef0`, com um `%DIFAUXCMD` dentro, ficava no comentário (`restaurar()`), e o que a envolvia (um `\resizebox`, um `\small`) não voltava | a com `%DIFAUXCMD`, sim, pelo `\label` do float (seção "O que passou a ler o .tex velho"); o que a envolvia está no `.tex` velho, mas achá-lo pede ler os argumentos de cada comando como o TeX os lê |
| `figura-no-latexdiff.py` | o par é o bloco apagado seguido do acrescentado, do mesmo FL (`trocas()`, `:772`) | não |
| `figura-no-latexdiff.py` | o corpo da velha, tirado do comentário (`velha_de()`, `separar()`); o par pelo `\label` de dentro do TikZ e pela semelhança (`alinhar()`, `:604`) | o corpo, sim, pela ordem dos `tikzpicture`; a saída já o devolve inteiro, e o `.tex` não muda o resultado |
| `glossario-no-latexdiff.py` | a descrição que mudou | já lê os dois `glossario.tex` |
| `bibliografia-no-latexdiff.py` (06/12/2026) | a referência que saiu ou entrou: a chave que só um lado cita | já lê os `.tex` dos dois lados; na saída, a citação apagada pode estar no `\DIFdel`, num `%DIFDELCMD` ou numa legenda apagada, e a que mudou de lugar pode sair apagada e acrescentada |

As molduras, a compilação de conferência e o preâmbulo que os filtros
põem são do documento que eles escrevem, e não de uma das versões.

## O que passou a ler o .tex velho

O conteúdo das ilustrações apagadas, nos casos raros que a saída perde
(decisão do autor de 17/11/2026), e as fontes do par lado a lado, que a
saída deforma, a da listagem velha no `.tex` velho e a do par no novo
(decisão do autor de 19/11/2026):

- a listagem apagada, sozinha ou a velha de um par, com duas linhas
  vazias seguidas, que o comentário junta numa;
- a tabela apagada com `%DIFAUXCMD` no `tabular`; em 17/11/2026, os
  `.tex` do texto tinham cinco `tabular`, todos em
  `texto/latex/apendices/revisao.tex`;
- a fonte da listagem que virou coluna de um par e a fonte do par, que
  o `bin/par-no-latexdiff.py` compara para tirar a apagada igual à do
  par (decisão do autor de 19/11/2026): na saída, o latexdiff põe em
  volta do texto apagado `\mbox`, `\hskip0pt` e comentários, e comenta
  o comando que não sabe marcar (um `\url`), e cada forma pedia uma
  regra. Ele recebe também o diretório do `.tex` novo (`--novo`), e a
  listagem velha se acha pelo rótulo da coluna. As fontes se comparam
  cruas, sem tirar os comentários nem juntar os espaços, que pediriam
  imitar o TeX; sem as duas fontes, ou com as duas escritas de outra
  forma, o bloco com a fonte apagada fica.

O que envolvia a tabela apagada (um `\resizebox`, um `\small`) também
está no `.tex` velho, mas fica no comentário (decisão do autor de
17/11/2026): achá-lo pede ler os argumentos de cada comando como o TeX
os lê, e em 17/11/2026 os `.tex` do texto não tinham nenhum
`\resizebox`.

O `bin/latexdiff-tcc.sh` passa ao `bin/listagem-no-latexdiff.py` e ao
`bin/tabela-no-latexdiff.py` o diretório do `.tex` velho (`--velho`),
e ao `bin/par-no-latexdiff.py` também o do novo (`--novo`), sem as
mudanças dos passos `antes`. Os três acham o float no `.tex` pelo
`\label` (o `float_na_fonte()` do `bin/saida_do_latexdiff.py`), e não
pela ordem, o que dispensa achatar os `.tex`; a listagem e a tabela
tiram o rótulo da saída pelo `rotulo_do_float()`, e o par, pelo
`\label` do par (`rotulo_vivo()`) e pelo rótulo do `\colunadecodigo`.
No par lado a lado, a listagem toma dentro do float o
`minted` da mesma coluna (`coluna_do_par()`). O que a listagem e a
tabela acham só entra quando bate com o comentário: na
listagem, as mesmas linhas salvo as vazias seguidas; na tabela, um
tabular só no float, do mesmo ambiente e com a mesma primeira linha.
Senão, fica o comentário, como antes. A tabela com `%DIFAUXCMD` que sai
do `.tex` velho perde a marca das palavras apagadas, que só a saída
tem; a moldura vermelha continua a dizer que ela saiu.

O parágrafo novo da movida não entra aqui: o casamento que ele pediria
é refazer a comparação.

## Histórico

Levantada em 17/11/2026 pela tarefa tcc-wcfo, que dependia do módulo
comum `bin/saida_do_latexdiff.py` (tcc-439w). A varredura das decisões
foi do Codex, conferida nos filtros.

Em 19/11/2026, entrou na tabela de "Os outros filtros" o
`bin/par-no-latexdiff.py`, que veio depois do levantamento. Em
01/12/2026, entraram as linhas do `bin/rodape-no-latexdiff.py`. Em
06/12/2026, entrou a linha dos parágrafos apagados inteiros do
`bin/marcar-quebras.py`.
