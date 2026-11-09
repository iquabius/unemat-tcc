# 0038. O acervo, com as cópias das fontes pela chave do refs.bib

2026-11-06. O autor abre as cópias à mão e não sabia, pelo nome, de que
trata cada uma: `salvaneschi2014.pdf` e `salvaneschi2014a.pdf` só dizem
autor e ano, e o `grep` pelo assunto não as acha. Antes, em 2026-10-17,
quem procurava a cópia de uma fonte não sabia o nome dela, e quem a movia
quebrava a matriz de fontes sem ver: as cópias estavam em `tmp/fontes/`
(335 arquivos, com a chave do `refs.bib` no nome ou o título por extenso),
nas pastas de duas pesquisas (78 PDFs) e em `tmp/unemat/` (as normas),
fora do git, e a matriz (ADR 0035) as cita pelo caminho, com a página do
PDF, em 63 dos 69 arquivos. Em 2026-11-05, as cópias que o autor baixou
para `candidatas/` ficaram com o nome do download, e ficou difícil
identificá-las: a regra falava só da obra lida e não dizia quem renomeia.

Critérios:

- a cópia de toda fonte citada se acha pela chave, sem índice;
- o nome é curto e distingue a obra desde que a cópia entra, e o `grep`
  por uma palavra do assunto a acha;
- o que o texto cita não fica num nome de material temporário;
- a obra sem chave se acha pelo tipo, sem se misturar às citadas;
- o caminho não muda com o tipo da obra, nem com a entrada no `refs.bib`
  antes de a matriz a citar.

O acervo guarda as cópias das fontes pela chave do `refs.bib`, seguida do
mínimo de palavras que distingue a obra: elas ficam em `acervo/`, na raiz
do repositório, fora do git do TCC (`/acervo/*` no `.gitignore`), à parte do
`tmp/`, porque são o que o texto cita, e não material de trabalho. A obra
com entrada no `refs.bib` que a matriz cita fica na raiz como
`<chave>-<palavras>[.<variante>].<ext>`: de uma a três palavras, em geral
do título, no idioma dele e sem acento, como em
`salvaneschi2014-comprehension.pdf`. A variante, outra versão ou parte da
mesma obra (como `.preprint`, `.publicada`, `.transcricao` e `.cap1`), vem
depois do ponto, para `ls
acervo/salvaneschi2014-*` não pegar a `salvaneschi2014a`, e o texto
extraído (`.txt`, `.raw.txt`, `.notes.md`) acompanha o nome do PDF. Toda
cópia, lida ou só baixada, entra com esse nome: quem escreve a linha da
procedência a renomeia antes dela, no mesmo passo, porque até ali nada
versionado cita o nome do download e renomear não custa nada. A lida
sem chave leva o mesmo nome, com autor e ano no lugar da chave, e vai para
a pasta do tipo, no modelo dos dotfiles (`artigos/`, `teses/`, `normas/` e
as outras; os TCCs em `tccs/`, por língua), com o grau da NBR 14724
conferido na folha de rosto. A não lida fica em
`candidatas/AAAA-MM-DD-<assunto>/`, e a sem chave sai dali ao ser lida:
a pasta guarda o que ninguém leu e a obra com chave que espera a matriz.
A obra que ganha chave sobe para a raiz no commit do
primeiro arquivo da matriz que a cita; até lá, fica onde está, com a
chave no nome. A variante de uma obra que já está na raiz vai logo para
lá, para `ls acervo/<chave>-*` achar todas. De onde veio cada cópia fica em
`acervo/procedencia.tsv`, a única coisa da pasta versionada no
repositório do TCC (ADR 0039); o resto, menos os PDFs, vai a um
repositório privado (ADR 0052).

Em vez de: o nome só com a chave, como de 2026-10-17 a 2026-11-03; o
caminho saía da chave sem nem precisar procurar, mas o nome não dizia a
obra (falha o segundo critério).
Em vez de: o nome na forma só depois de lida a obra, como até 2026-11-06;
quem baixa não escolhe palavras para o que talvez nem leia, mas a cópia
fica com o nome do download, que nem sempre diz a obra, e renomear depois
troca a linha já commitada (falha o segundo critério).
Em vez de: o título inteiro no nome; o `grep` acharia qualquer palavra
dele, mas o nome deixaria de ser curto, e os títulos longos foram o que a
passagem ao acervo tirou (falha o segundo critério).
Em vez de: as cópias em `tmp/fontes/`, como de 2026-10-16 a 2026-10-17;
nenhum caminho mudava, mas o "tmp" dizia "temporário" do que o texto
cita, e `fontes/` era a única pasta de `tmp/` sem a data no nome
(falha o terceiro critério).
Em vez de: o modelo dos dotfiles para todo o acervo, igual nos dois
repositórios; o tipo se veria na pasta, mas o caminho mudaria com o
tipo, do preprint ao artigo publicado, e pediria um índice chave →
caminho (falha o primeiro e o quinto).
Em vez de: o acervo plano; uma regra só, mas as cerca de 80 obras sem
chave ficariam misturadas às citadas (falha o quarto).
Em vez de: a obra com chave logo na raiz, como o `AGENTS.md` dizia até
2026-11-06; a regra seria uma só, mas a cópia mudaria de caminho ao ganhar
a entrada, antes de a matriz a citar (falha o quinto).
Em vez de: também a variante esperar a matriz; a regra da subida seria uma
só, mas a `.publicada` de uma obra citada ficaria fora do `ls` pela chave
(falha o primeiro).
Em vez de: a candidata lida ficar em `candidatas/` até ganhar chave; o
caminho mudaria só uma vez, mas a obra sem chave não se acharia pelo tipo
(falha o quarto).
Custo: o caminho já não se escreve de cor a partir da chave: pede `ls`,
`grep` ou o completar do editor; duas obras sem chave do mesmo autor e ano
dividem o prefixo, e só as palavras as separam; a cópia nova pede a
escolha das palavras; duas regras convivem no acervo, a chave na raiz e o
tipo nas pastas; a obra com chave pode ficar fora da raiz até a matriz a
citar, e o `ls` pela chave não a acha; ela muda de caminho nesse commit, e
a nota de `docs/` que a citou antes muda junto; a candidata lida também
muda de caminho, com a linha da tabela, e pode mudar outra vez ao ganhar
chave. A renomeação de 2026-11-03 moveu 491
arquivos e trocou 387 menções em 95 arquivos e 35 tarefas, 21 delas
fechadas; dois motivos de fechamento ficam com os nomes de antes, porque o
`bd update` não tem opção para esse campo.

Fontes: tabela antigo → novo em `tmp/pesquisas/2026-11-03-nomes-do-acervo/`;
análise e tabela da passagem ao acervo em
`tmp/pesquisas/2026-10-16-organizacao-do-tmp/`; modelo em
`~/.dotfiles-private/tmp/fontes/`; commit `e556aad9`.
