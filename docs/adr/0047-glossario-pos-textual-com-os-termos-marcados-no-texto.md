# 0047. O glossário pós-textual com os termos marcados no texto

2026-11-04. O leitor de fora da área encontra longe da definição palavras
comuns que o trabalho usa num sentido estreito, como notação, propagação e
núcleo, e, sem glossário, folheia até achar onde cada uma foi definida. O
glossário é opcional (NBR 14724:2024, 4.2.3.2), e a decisão inclui tê-lo.

Critérios:

- a definição ao alcance de quem encontra o termo longe dela, como nas siglas
  (ADR 0027);
- as páginas de cada termo no glossário;
- o glossário acompanha o texto: o termo que sai num corte sai da lista;
- o PDF do corpo não muda em nenhuma palavra;
- depois das Referências, com título centralizado, sem número e no sumário.

O glossário pós-textual sai com os termos marcados no texto, por decisão do
autor, porque só o link dá a prévia no leitor de PDF e as páginas. Cada termo se escreve `[[gls:notacao]]` em toda ocorrência no corpo,
como as siglas, com as entradas em `latex/glossario.tex`, e o `\glossario` da
classe o imprime. O termo não tem expansão e sai com link já na primeira
ocorrência (`\glsunsetall[main]`, e o `\glsresetall` da classe só para as
siglas), e por isso o que limita as siglas em título, legenda e nota (a L1 do
ADR 0027) aqui só muda a lista de páginas; a regra de não marcar nesses lugares
é a mesma. A primeira versão tem 24
termos: os de sentido próprio do trabalho, sem sigla, sem as 14 DCs, que têm
seção própria, e sem os termos do processo.

Em vez de: o `\glsaddall`, que imprime todas as entradas sem marcar nada; o
`.org` e o diff ficam como estão, mas o glossário não dá as páginas de cada
termo nem há prévia, e o termo que sai do texto continua na lista (falham o
primeiro, o segundo e o terceiro).
Em vez de: marcar só a definição e a primeira ocorrência de cada capítulo; o
`.org` fica mais leve, e as páginas apontam o essencial, mas a prévia falta nas
outras ocorrências e a lista engana quem a lê como completa (falham o primeiro
e o segundo).
Em vez de: o trabalho sem glossário; é o que dá menos trabalho e a norma
permite, mas a definição fica só onde o texto a dá (falha o primeiro).
Custo: o `.org` e o diff em palavras mostram `[[gls:notacao]]`, e os termos
mais usados têm listas longas de páginas; a forma que a entrada não imprime
fica sem marca; o termo escrito sem link fica fora das páginas, e nada avisa; o
link de busca de `texto/fontes/<chave>.org` para um parágrafo que abre com um
termo leva a marca com os colchetes escapados; os apêndices ficam sem marca e
sem páginas; `bin/conferir-fontes.py` só aceita busca num capítulo, e as
citações de `latex/glossario.tex` ficam fora da matriz.

Fontes: NBR 14724:2024, 4.2.3.2, pelo corpo da tarefa tcc-14bn; ADRs 0023, 0026
e 0027.
