# 0025. A raiz separa texto, LaTeX e interfaces gráficas

2026-10-31. Quem lê o código, o autor na análise e o orientador no
anexo, procura cada implementação pela interface e perde tempo com o que
está na árvore sem ser lido. Até 2026-10-14, a raiz misturava o material
do autor, a máquina LaTeX e o npm; depois,
`implementacoes/<interface>/<tecnologia>/` não tinha lugar para o
entorno do núcleo (ADR 0042), que usa o domínio, as cenas e o teste de
cada interface, nem para o código autoral.

Critérios:

- cada pasta da raiz e de cada interface guarda um tipo de material, e
  o caminho diz qual;
- o domínio, as cenas, as capturas e o teste de conformidade valem para
  as implementações do núcleo e para as do entorno (ADRs 0010 e 0041)
  e ficam num lugar só;
- as implementações do núcleo e as do entorno se apontam por um
  caminho cada, sem exceções, com o nome que o delineamento lhes dá
  (`GLOSSARY.md`, Núcleo; o entorno, no ADR 0042);
- o código fica na árvore só quando um comando o percorre ou quando é o
  código autoral, e o que o autor manda guardar continua ao alcance
  dos comandos;
- `latex/` compila sozinha, e o `latexdiff --flatten` acha os capítulos.

A raiz separa texto, LaTeX e interfaces gráficas: `texto/` com o que o
autor escreve; `latex/` com o que o `latexmk` lê, os `.tex` exportados
inclusive, compilada com `latexmk -cd latex/tcc.tex`, porque o
`latexdiff --flatten` resolve os `\input` pelo diretório do arquivo
principal; `interfaces-graficas/` com o código e uma pasta por
interface, que guarda o que vale para todas as tecnologias dela e três
irmãs com uma subpasta por tecnologia, `nucleo/`, com as
implementações do núcleo (decisão do autor em 2026-10-31), e duas
opcionais, que só existem quando têm código: `entorno/` (o nome é de
2026-10-26), sem interface desde 2026-11-09, quando o Lit e o Solid
passaram a `nucleo/`, e com o Cycle.js nos trabalhos futuros (ADR
0042), e `reserva/`, com o código que sai da análise e do
entorno e que o autor manda guardar. As duas são opcionais desde
2026-11-16, por decisões do autor: a terceira irmã, `fora/`, estava
vazia desde a saída do Web Component com *signals*, e nenhuma
interface tinha `entorno/`, e as regras davam como presentes duas
pastas que não existiam.
A `reserva/` entra no `GRUPOS` do `implementacoes-web.mts` e nos
*workspaces* no commit que lhe der código, e daí se testa e se captura
como as outras. O
código autoral fica congelado em `interfaces-graficas/autorais/`, e o
resto do que sai da análise sai do
repositório por `git rm`, como a pasta `fora-da-analise/` em
2026-10-25 (ADR 0001). Os marcos até a `v0.9` ficam com o `tcc.tex` na
raiz e o código em `casos/`, e a `v0.10`, com o código em
`implementacoes/` (decisões do autor em 2026-10-14 e, para o código, em
2026-10-25). O detalhe está no `interfaces-graficas/AGENTS.md`. A
parte do LaTeX foi substituída em 2026-11-09: ele fica em
`texto/latex/`, ao lado dos capítulos (ADR 0051).

Em vez de: `implementacoes/<interface>/<tecnologia>/`, a decisão de
2026-10-14; o nome diz o que a pasta guarda, mas o entorno ficaria ao
lado das tecnologias analisadas, e as implementações do núcleo só se
diriam por exclusão (falha o terceiro critério).
Em vez de: `benchmark-de-notacao/interfaces-graficas/`, com
`analisadas/<interface>/` e `de-contraste/<interface>/` (o entorno,
com o nome de então) separadas no topo (proposta do autor em
2026-10-25); liga a pasta ao termo do
método, mas o domínio, as cenas e o teste ficariam numa das metades
(falha o segundo).
Em vez de: o código que sai da análise congelado em `fora-da-analise/`
(decisão de 2026-10-13); seria lido sem o git, mas eram 640 arquivos
que nenhum comando percorre, renomeados a cada mudança de estrutura
(falha o quarto).
Em vez de: `analisadas/`, o nome de 2026-10-25 a 2026-10-31; diz o que
a análise lê, mas não o nome que o delineamento dá a esse grupo, o núcleo, de que o entorno é o entorno
(falha o terceiro).
Em vez de: a terceira irmã `fora/`, sempre presente, a decisão de
2026-10-31, com o Web Component com *signals* guardado, testado e
capturado; guardava o código que o autor mandou guardar, mas ficou
vazia quando ele saiu do repositório, por decisão do autor de
2026-11-10, e o nome dizia onde o código não está, e não o que o grupo
é (falha o primeiro).
Em vez de: `tcc.tex` na raiz; muda menos os scripts, mas o `latexdiff
--flatten` não acharia os capítulos (falha o quinto).
Custo: caminhos, *workspaces*, scripts e notas mudam; o nome da
tecnologia não se repete entre as irmãs, porque as capturas da
interface ficam numa pasta só; a `reserva/`, quando tem código, mantém,
com os testes, código que nenhum texto lê;
o código do Android, do *desktop* e do Qt só se lê no `git log`; o
`bin/gerar-versao.sh` e o `bin/anotar-latexdiff.py` carregam as
estruturas de pastas do LaTeX dos marcos antigos (o `latex/` e a raiz)
enquanto houver marco antigo a compilar.

Fontes: `latexdiff --flatten` e `latexmk -cd` testados no host em
2026-10-05 (latexmk 4.87); `GLOSSARY.md`, verbetes *Benchmark* de
notação, Núcleo e Código autoral; tarefa
tcc-qteq.
