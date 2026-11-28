# 0023. O texto não aprovado fica na árvore de trabalho até a revisão

07/10/2026. O autor via entrar no ramo principal frase sem revisão, ou pagava
por um número de página o mesmo aprovo que por uma frase reescrita: a
metodologia de 27/09/2026 entrou com afirmações de memória sobre Yin e
o 7GUIs, uma errada; de 04/10/2026 a 06/10/2026, cada correção vinha no
chat, uma decisão por mensagem. E a revisão com fonte cobria parágrafos
que podiam sair inteiros: a introdução tinha 3.941 palavras e 56 fontes
(commit `ff37bad`, pelo `metricas_texto.py`).

Critérios:

- nenhuma frase nova ou alterada no ramo principal sem a fonte lida e o
  aprovo do autor;
- o autor escreve solto, e o git mostra o que ele escreveu;
- cada correção custa o que ela muda, à parte do que o autor escreveu;
- a frase que vai sair não passa pela revisão com fonte;
- o corte simplifica a leitura sem tirar um elo da cadeia.

O texto não aprovado fica na árvore de trabalho do `texto/*.org` no
checkout principal, onde o autor escreve, até a revisão: o HEAD é o
texto aprovado, e só a passada sobre o `git diff` e o aprovo do autor
levam uma frase ao commit (decisões do autor em 04/10/2026 e, para a
revisão no `git diff`, em 06/10/2026; o nome, em 01/11/2026). A versão
do autor vai para o índice, o agente aplica por cima, de uma vez, as
correções da passada, a mecânica numa linha e a de sentido com o
motivo e a fonte lida no PDF, e o autor lê o `git diff` inteiro e
desfaz o hunk que recusar. Antes vem a passada de corte, aplicada e
revisada do mesmo modo e, desde 07/10/2026, sem meta de palavras. Antes
de aplicar, pergunta-se só a decisão do autor (método, rótulo, recorte,
critério), a correção que derruba uma conclusão e o movimento que tira
ou enfraquece um elo. O procedimento está em `texto/AGENTS.md` e na
skill `revisao-de-texto`.

Em vez de: cada correção e cada movimento do corte no chat, uma decisão
por mensagem (decisão de 04/10/2026); nada passa sem aprovo explícito,
mas a correção mecânica custava o mesmo que a de sentido, e o corte de
um bloco, dezenas de mensagens (falha o terceiro critério).
Em vez de: a frase proposta em `tmp/` e aprovada no chat antes de
chegar ao `.org`, como de 29/09/2026 a 04/10/2026; o texto nunca teria
frase não revisada, mas a proposta ficava fora do git (falha o
segundo).
Em vez de: revisar depois do commit, como em 27/09/2026; mais rápido,
mas deixou a metodologia passar (falha o primeiro).
Em vez de: um ramo por bloco; separaria o autor do agente, mas o Emacs
e o latexdiff ao vivo trocariam de ramo a cada bloco, e o ramo principal receberia
commits não revisados ou um squash que apagaria a separação (falha o
primeiro e o terceiro).
Em vez de: um orçamento de 2.500 palavras na introdução (decisão de
04/10/2026, `e6a2e4c0`); levou-a de 3.941 a 2.564 palavras (v0.10) em
três passadas, mas não tinha norma nem fonte (o regimento do curso, Anexo
II, X, p. 15, diz o que a introdução contém, e não o tamanho dela), e as
últimas palavras custavam um elo (falha o quinto).
Em vez de: cortar dentro da passada da frase; nada sairia sem o autor
ver, mas a frase que sai seria revisada com fonte (falha o quarto).
Custo: a correção de sentido que o autor não notar no `git diff` entra; o
checkout principal guarda texto não aprovado por dias, e os commits ali
nomeiam os arquivos; se um movimento enfraquece um elo é julgamento do
agente, que só o `git diff` mostra; sem meta, o bloco pode crescer de novo
com as ilustrações, e cada fonte que sai pode deixar outra afirmação
sem apoio.

Fontes: `bin/latexdiff-ao-vivo.sh` (commits `b846bfd` e `858d488`, com o
nome antigo); tarefas
tcc-8m2k, tcc-0b4 e tcc-pkw; tcc-5t5 (as métricas da introdução em
04/10/2026 e 07/10/2026).
