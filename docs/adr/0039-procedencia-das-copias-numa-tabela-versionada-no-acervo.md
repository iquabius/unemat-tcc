# 0039. A procedência das cópias numa tabela versionada no acervo

06/11/2026. O autor, que em 15/10/2026 decidiu imprimir "Disponível em"
e "Acesso em" em toda referência lida online, não sabia de onde vinham
as cópias do acervo (ADR 0038): em 17/10/2026, dos 276 PDFs, 177 sem
chave, o link estava às vezes numa `annotation` do `refs.bib`, numa nota
de `docs/`, na matriz de fontes (em 6 dos 69 arquivos) ou só na conversa
que baixou o arquivo. As cópias completas da NBR 14724:2024 que o autor
achou são exemplares de uso exclusivo de outras instituições, e o link
delas na tabela divulgaria esses exemplares no repositório público. Em
06/11/2026, a regra de uma linha por arquivo não valia na prática, com 122
`.txt` sem linha e 11 com ela, e nada conferia a tabela contra as cópias.

Critérios:

- toda cópia, com chave ou sem, diz de onde veio e quando, numa linha que
  não repete a de outra cópia;
- a procedência sobrevive à perda da pasta, com histórico;
- a falta do registro se distingue de uma origem conhecida;
- a referência impressa leva o leitor à publicação, e não à cópia lida;
- o repositório público não divulga exemplar de uso exclusivo de outra
  instituição.

A procedência fica numa tabela versionada no acervo,
`acervo/procedencia.tsv`, por negação no `.gitignore`
(`!/acervo/procedencia.tsv`), com uma linha por cópia e quatro
colunas: `arquivo`, o caminho relativo a `acervo/`; `link`, de onde a
cópia veio; `data`, a do download; e `observacao` ("versão dos
autores", "Internet Archive"). Toda cópia tem a sua linha, mesmo quando
o link repete o `url` do `refs.bib`: o `url` diz aonde a referência leva
o leitor, e a tabela, de onde veio o arquivo lido. O texto que se extrai
aqui de uma cópia segue a linha dela e não tem linha própria; o que veio de
fora, como a transcrição de outro autor, tem. A linha vai no commit
do trabalho que baixou a cópia; na sessão do texto, num commit próprio,
que não espera o aprovo do texto. Quem escreve a linha, a troca do
caminho e a cópia sem link, que só se cita depois de perguntar ao
autor, estão no `AGENTS.md`. O hook do commit recusa a linha nova sem a
cópia no disco, com o nome fora da forma ou em pasta de `candidatas/` sem
data e assunto, e o `bin/conferir-acervo.py` lista o que falta em
`candidatas/`.

O exemplar de uso exclusivo de outra instituição tem na tabela a linha
com o `link` vazio e a observação que aponta para
`acervo/procedencia-local.tsv`, com as mesmas colunas, fora do git do
TCC (no repositório privado do acervo, ADR 0052), onde
ficam o link e o titular da licença. A fonte aberta que sustenta o mesmo
conteúdo tem linha própria e é a que o repositório aponta.

Em vez de: pôr o link desse exemplar na tabela versionada; o registro
ficaria inteiro e com histórico, mas o repositório público divulgaria o
exemplar (falha o quinto critério).
Em vez de: os campos `copia` e `copiadata` no `refs.bib`, que o biber
descarta como descarta o `peso`; se revisariam com a entrada, mas os
177 PDFs sem chave ficariam sem lugar, e cada variante pediria outro
campo (falha o primeiro critério).
Em vez de: só o `url` do `refs.bib`; seguiria a letra da NBR 6023 (o
endereço consultado) com um campo só, mas a referência impressa poderia
levar ao preprint, com outra paginação (falha o quarto).
Em vez de: a linha "Lido em" da matriz de fontes; já guardava o link em
6 dos 69 arquivos, mas cobriria só as fontes com afirmação citada
(falha o primeiro).
Em vez de: um `<nome>.origem` ao lado de cada cópia, ou a tabela inteira
fora do git; o download não pediria commit, mas o registro sumiria com a
pasta, sem histórico (falha o segundo).
Em vez de: registrar só a cópia que não veio da publicação; nada se
repetiria, mas a falta da linha não distinguiria "veio da publicação" de
"ninguém registrou" (falha o terceiro).
Em vez de: uma linha também para o texto extraído aqui, a letra de "uma
linha por arquivo" até 06/11/2026; a regra não teria exceção, mas a linha
só repetiria o link do PDF (falha o primeiro).
Em vez de: a tabela sem conferência, como até 06/11/2026; não haveria o
que manter, mas a linha de uma cópia que não existe e a cópia sem linha
passariam em silêncio, e a falta do registro não se distinguiria (falha o
terceiro).
Custo: cada download vira uma linha num commit; o texto extraído se
distingue do que veio de fora só pela cópia de mesmo nome ao lado; a
tabela e as cópias da raiz e das pastas do tipo podem divergir, porque o
hook do commit só confere as linhas novas e o `bin/conferir-acervo.py` só
olha `candidatas/`; mover uma cópia antiga fora da forma faz uma linha
nova, e o hook pede o nome na forma; a negação só funciona com `/acervo/*`, e não com
`/acervo/`; as worktrees têm a tabela e não as cópias; a rodada nas cópias
baixadas antes fica para a tarefa da Bibliografia que imprime a URL e o
acesso; o link do exemplar de uso exclusivo some com a pasta, sem
histórico.

Fontes: guia da NBR 6023:2025 da Unicamp em
`acervo/normas/brasil/unemat/abnt/nbr6023-2025-unicamp-referencias.pdf`, "Conteúdos
disponíveis na internet"; commit `672cf078`.
