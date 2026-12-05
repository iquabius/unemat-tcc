# 0021. O modelo de programação é a célula da propagação e da orquestração

07/11/2026, revisto em 15/11/2026, em 20/11/2026, em 21/11/2026, em
29/11/2026 e em 05/12/2026. O leitor do texto precisa saber o que a tabela-síntese
compara: as
tecnologias web se escrevem na mesma linguagem, o TypeScript, e diferem
no modo de coordenar evento, estado e tela. Os três modelos de
25/10/2026 se nomeavam só pelo caminho do estado à tela, e o adjetivo
enganava no outro caminho: o Solid, declarativo na tela, altera o
estado por *setters* chamados nos *callbacks* dos eventos, como os
*frameworks* que Bahr (2025, preprint, p. 25) chama de imperativos, e o
React com RxJS, declarativo nos dois caminhos, não tinha coluna. Nas
DCs, a notação é "the language itself" (Green e Blackwell 1998, p. 8),
e "paradigma" é a "imprecise notion" que o modelo de computação torna
precisa (Van Roy e Haridi 2004, p. xiii).

Critérios:

- um termo para o que se compara e outro para o que as DCs avaliam;
- o termo usado no sentido de uma definição numa fonte;
- cada diferença atribuída a uma causa, com o sinal escrito que a mostra;
- cada implementação num lugar só, pelo que se escreve, e não pelo que
  o ambiente de execução faz, salvo a fronteira entre a re-renderização
  e o granular (ADR 0049);
- o espectro imperativo-declarativo à vista em cada caminho.

O modelo de programação é a célula da propagação e da orquestração.
Modelo de programação são "the programming techniques and design
principles made possible by the computation model" (Van Roy e Haridi
2004, p. xiii), e o modelo de computação é o mesmo nas tecnologias web.
A célula combina um modo de cada eixo (decisões do autor em 30/10/2026
e 31/10/2026, `GLOSSARY.md`, Propagação e Orquestração):

- a propagação, do estado à tela, diz como se escreve a dependência dos
  derivados e da tela: manual, em que o programador escreve a
  atualização, o imperativo; por re-renderização, em que o componente
  inteiro é a expressão do estado e o código em que se escreve o
  derivado roda de novo a cada renderização; granular, em que esse
  código não roda de novo a cada renderização: o derivado pede uma
  marca própria (`createMemo`, `computed`, `$derived`), que acompanha
  a dependência, ou se escreve numa função, que roda quando é lida, e
  uma constante solta no código do componente não acompanha o estado
  (ADR 0049); e por combinadores, em que a dependência se escreve com
  operadores sobre fluxos que nomeiam as fontes. É a *change
  propagation* da PR (Bainomugisha et al. 2013);
- a orquestração, do evento ao estado, diz como se escreve a alteração
  de estado: sequencial, o código que espera o próximo evento e segue
  em ordem, e por atribuição, o *callback* que atribui ou chama o
  *setter*, os dois imperativos; por mensagem, tratada por uma função
  `update` pura, e por acumulação, o estado definido sobre o fluxo de
  eventos, sem *setter*, os dois declarativos.

Cada modo tem um grau entre o imperativo e o declarativo, que Van Roy e
Haridi (2004, p. 406) tratam como questão de grau, e a célula diz os
dois: o Web Component é imperativo nos dois eixos (atribuição ×
manual); o React, só na orquestração (atribuição × re-renderização); o
React com derivados no RxJS, em nenhum (acumulação × combinadores). A
re-renderização e o granular têm o mesmo grau e diferem no tipo: a
coluna se decide pela releitura do derivado, e a família de sinais
(`const` contra `createMemo`, `&&` e `.map` contra `<Show>` e `<For>`)
é o que ela deixa à vista no código, na fronteira entre as duas, do
React ao Solid (ADR 0049); no passo do Web Component ao Lit, o `.map`
que toma o lugar do laço de `createElement` é sinal da montagem
(decisão do autor de 21/11/2026). A marca da leitura (a
chamada, o `.value` ou nenhuma) é traço dentro da célula, efeito da
linguagem hospedeira e de a tecnologia ser biblioteca ou compilador
(ADR 0049), e não o que a define: o Solid, o Angular com
*signals*, o Vue e o Svelte ficam todos em atribuição × granular
(decisões do autor de 29/10/2026 e 07/11/2026). Os nomes são os das
documentações ("re-render", "fine-grained"; decisões do autor em
30/10/2026 e 31/10/2026). A
tecnologia não impõe a célula: o React escreve a orquestração por
atribuição (`useState`) ou por mensagem (`useReducer`), e a
implementação se nomeia então também pelo modo (`GLOSSARY.md`,
Tecnologia). Os nomes dos três modelos antigos saem do texto, do
glossário, das figuras e das macros do `texto/latex/tcc.tex`.

Notação fica no sentido das DCs, a forma escrita de um modelo numa
tecnologia, que muda com as abstrações dela, porque uma abstração
"changes the notation" (Green e Blackwell 1998, p. 24). Uma diferença
entre modelos só se atribui a uma DC pelo sinal escrito, critério que
Green e Petre (1996, p. 150) dão às operações mentais difíceis, "at the
notational level", e que o trabalho estende a todas as DCs. O registro
por DC diz em que balde está o sinal: a orquestração, a propagação, a
montagem da tela ou o modelo de componente (decisão do autor em
06/11/2026). Entre o modelo de programação e a tecnologia, a causa sai
do contraste nos dois passos do Web Component ao React (ADR 0013): a
diferença com o sinal num dos dois eixos que aparece no passo ao Lit e
fica no React vai ao modelo de programação; a que aparece só no passo
do Lit ao React, à tecnologia; a que aparece no passo ao Lit e some ou
se inverte no React, a nenhum dos dois, e o texto diz por quê. O
contraste não separa as mudanças de um mesmo passo, e o passo ao Lit
muda, além da propagação, a montagem das partes repetidas, que o código
do React mantém. Para onde vai a diferença de cada mudança dos dois
passos:

| Mudança do passo | Lugar do sinal | Para onde vai |
|---|---|---|
| a propagação, no passo ao Lit | o derivado e a tela | o modelo de programação, pelo contraste |
| a montagem das partes repetidas, no passo ao Lit: o `.map` no lugar do laço de `createElement` | o *template* | a montagem, com marca na célula, o que o texto declara nas limitações (decisões do autor de 20/11/2026 e 21/11/2026) |
| a cópia do estado, na Planilha, no passo ao Lit, onde o Web Component altera no lugar | o código que altera o estado, o lugar da orquestração, cujo modo não muda no passo | a propagação, que conta para o modelo pelo contraste, porque o React também copia; a discordância entre o lugar e a causa se declara (decisão do autor de 21/11/2026, que revê em parte a de 20/11/2026) |
| a montagem e o modelo de componente, no passo do Lit ao React | o JSX e a função | a tecnologia, com marca na célula |

A cópia vai à propagação porque alterar os mapas no lugar não agenda a
atualização do Lit, e, sem a cópia, a atualização se pediria no código,
com o `requestUpdate()`, como na propagação manual. Só o sinal dos dois
eixos conta para o modelo; o de montagem ou de modelo de componente
leva uma marca na célula da tabela-síntese (ADR 0017). O contraste
separa o que vai ao modelo do que vai à tecnologia, e o lugar do sinal
não o decide; no passo ao Lit, o lugar só separa a montagem das partes
repetidas da propagação, e a discordância entre o lugar e a causa se
declara. Kiss (2014, p. 56) diz caso a
caso o que pesou, o *toolkit*, a linguagem ou o paradigma, e no quinto
caso a parte do *layout* pesou pela linguagem e pelo paradigma: a parte
do código não decide a causa sozinha, e por isso, onde houver os dois
passos, a causa entre o modelo e a tecnologia sai do contraste, e o
lugar diz onde está o sinal. "Paradigma" fica para PF, PR e POO,
e "reativo", para os termos das fontes revisadas por pares e das
dissertações, como a PR.
O programa que responde às ações do usuário se chama aplicação
interativa, como a norma de projeto centrado no ser humano chama de
sistema interativo aquele com que os usuários interagem (ABNT NBR ISO
9241-210:2024, 3.8, p. 3), e não reativa, para que a palavra não se
confunda com a PR; o texto diz ao lado que, para Berry (1989, p. 3),
interativo é o programa que interage no próprio ritmo, como o sistema
de tempo compartilhado (decisão do autor de 15/11/2026, com a razão
revista em 29/11/2026). As células
que a análise lê estão no ADR 0013 e no ADR 0042.

Em vez de: três modelos nomeados pela propagação, o imperativo por
atualização manual, o declarativo por re-renderização e o declarativo
por atualização granular (decisão de 25/10/2026); seguiam o eixo em que
Sperber e Schlegel (2025, p. 28 e 32) separam o MVC, o React e o
Angular, mas o Solid ficava declarativo num caminho em que se escreve
como o Web Component, e o React com RxJS e o React com `useReducer`
ficavam sem lugar (falha o quarto e o quinto critério).
Em vez de: uma coluna declarativa só na propagação, sem a fronteira
entre a re-renderização e o granular (proposta de 31/10/2026); mais
simples, e o núcleo não passa pela coluna granular, mas o Solid
dividiria a célula com o React, e a diferença que as DCs acham entre os
dois, a leitura marcada e o derivado como função, ficaria sem eixo que
a explique (falha o quarto).
Em vez de: o granular pela marca, com cada derivado e cada trecho da
tela numa função à parte e a leitura do estado marcada por uma chamada
(definição de 31/10/2026); era o sinal mais fácil de apontar, mas o
Svelte, que lê o estado sem marca e deriva com `$derived`, e o Vue na
tela não teriam célula (falha o quarto).
Em vez de: o sinal na coordenação, na montagem da tela ou na ligação
entre as duas, pelo lugar só (desenho de 31/10/2026); dispensava o
segundo passo, mas a coordenação junta os dois eixos, a ligação não tinha
verbete, e o lugar, sem o contraste, não separa o modelo de programação
da tecnologia (falha o terceiro).
Em vez de: a causa de toda diferença do passo ao Lit tirada do
contraste com o passo do Lit ao React (desenho de 07/11/2026); era uma
regra só para o passo inteiro, mas o código do React mantém a
propagação e a montagem das partes repetidas do Lit, e o contraste não
diz a qual das duas mudanças vai a diferença (falha o terceiro).
Em vez de: no passo ao Lit, só o lugar de cada sinal, sem dar a causa a
uma das mudanças do passo (proposta de 20/11/2026); não pede juízo além
do contraste, mas a análise perderia a resposta entre a propagação e a
montagem, e a rodada que o corte deixar sem o Lit, que atribui pelo
lugar (o custo, abaixo), seguiria outra regra (falha o terceiro).
Em vez de: no passo ao Lit, o `.map` dividido pelo que ele escreve, a
atualização da lista à propagação e a criação do elemento à montagem
(proposta de 21/11/2026); daria à propagação a parte dela no laço, mas
a separação pediria um juízo caso a caso, sem um sinal que a mostre
(falha o terceiro).
Em vez de: o `.map` com as duas marcas, a da propagação e a da
montagem (proposta de 21/11/2026); não escolheria entre as duas, mas
pediria ao ADR 0017 uma marca nova (decisão do autor de 21/11/2026).
Em vez de: na Planilha, a cópia do estado separada da propagação pelo
lugar do sinal, como a montagem das partes repetidas (decisão de
20/11/2026); era uma regra só para as mudanças do passo ao Lit, mas o
lugar da cópia é a orquestração, que conta para o modelo, e a cópia
ficaria sem balde fora dela (falha o terceiro).
Em vez de: um balde do estado, com marca na célula, só para a cópia
(proposta de 21/11/2026); a separaria da propagação sem contá-la, mas
o balde do estado se confundiria com a orquestração (decisão do autor
de 21/11/2026).
Em vez de: a cópia como traço da orquestração, sem contar para o
modelo (proposta de 21/11/2026); descreveria a cópia sem dar a causa,
mas tiraria da atribuição a diferença entre alterar no lugar e copiar,
que o ADR 0010 deixa em cada implementação para a análise ler (falha o
terceiro).
Em vez de: o Web Component também copiando, pelo contrato de
responsabilidades do ADR 0048 (proposta de 21/11/2026); a cópia
deixaria de mudar no passo, mas a análise perderia a diferença entre
alterar no lugar e copiar, e a alteração do estado deixaria de seguir
o idioma de cada tecnologia (ADR 0010).
Em vez de: o nome apoiado nas linguagens síncronas, para que a palavra
não se confundisse com a PR "nem com esse sentido estrito" (decisão do
autor de 15/11/2026); dispensava outra fonte, mas Berry (1989, p. 3)
chama de interativa a classe oposta à reativa e põe as interfaces entre
os reativos, e o nome caía na categoria a que a fonte não atribui a
interface (checagem adversarial da v0.13, decisão do autor de
29/11/2026).
Em vez de: notação como o que se compara, com três notações (decisão de
06/10/2026); seguia a letra das DCs, mas fazia uma notação só de
tecnologias que escrevem a tela com marcas diferentes, e "notação" no
sentido de linguagem, que Van Roy (2009, p. 10) não tem (falha o
primeiro).
Em vez de: paradigmas, com Grolaux et al. (2026, p. 7), Sperber e
Schlegel (2025, p. 32) e Kiss (2014); é a palavra que o leitor conhece,
mas troca a definição de Van Roy por usos frouxos, de um conceito
"ill-defined" (Krishnamurthi e Fisler 2019, rascunho, p. 1) (falha o
segundo).
Em vez de: uma coluna por tecnologia, a forma usual das DCs (Green e
Petre 1996, p. 139; Kiss 2014); responderia qual tecnologia, e não qual
modelo, e o React ocuparia quatro células numa coluna só (falha o
quarto).

Custo: a célula é uma categoria, e não um artefato que se lê, contra a
forma usual das DCs, que "have little to say about these high-level
choices" (Green e Petre 1996, p. 139); a grade tem 16 células, e a
análise lê oito (nove até 05/12/2026), todas no núcleo, com a
conclusão de cada uma tirada de uma implementação, salvo a de
atribuição × re-renderização, que tem o Lit e o React (ADR 0013); o contraste pede os dois passos, e a rodada
sem o Lit, se o corte o tirar, atribui só pelo lugar, o que o texto
declara; a parte da propagação manual que a lista do Web Component
escreve no laço de `createElement` leva só a marca de montagem, a
mudança que as limitações declaram; "manual", "sequencial", "por
atribuição", "por mensagem" e "por acumulação" são nomes do trabalho,
"re-renderização" e "granular" traduzem os das documentações, e só a
*change propagation* e "por combinadores" vêm das fontes revisadas, a
segunda da interface de combinadores das bibliotecas de PR, em que o
derivado se escreve com funções como `map` e `lift` (Mogk 2015, seção
2; Lima 2024, p. 28-30, que põe o Rx entre os combinadores de
eventos); a fronteira
entre a re-renderização e o granular se decide pela execução, que o
código não mostra sozinho (ADR 0049); o imperativo descreve o que as implementações escrevem, e
não tudo o que a plataforma oferece; Van Roy (2009, p. 14) exige que a
linguagem núcleo suporte o paradigma, e os modelos do trabalho, salvo
o de atribuição × manual, se constroem em bibliotecas; "modelo de
programação" não é termo corrente
nas documentações, que dizem *mental model*, *reactivity model* ou
*paradigm*, e o texto o apresenta na primeira menção; a base de
"notação" é uma frase do tutorial de 1998, que na p. 8 diz que, numa
linguagem de programação, "the notation is the language itself"; e o
React implementa princípios da PR (Salvaneschi et al. 2014, p. 564) e
toma conceitos da PFR (Lee, Ahn e Yi 2025, p. 289:24) sem que o código
escreva a dependência entre os valores, de modo que "reativo" fica fora
do nome do modelo sem que o React fique fora da PR (decisão do autor de
05/11/2026); e "aplicação interativa" se afasta da PR e de parte da
IHC, que chamam de reativo o software de interface
(`docs/paradigma-modelo-e-notacao.md`, seção "Aplicação interativa e
aplicação reativa").

Fontes: `docs/paradigma-modelo-e-notacao.md`, com as definições e os
trechos com página; Van Roy e Haridi (2004, p. xiii e 406); Van Roy
(2009, p. 10 e 14); Green e Blackwell (1998, p. 8 e 24); Green e Petre
(1996, p. 139 e 150); Kiss (2014, p. 56); Sperber e Schlegel (2025, p.
28 e 32); Krishnamurthi e Fisler (2019, rascunho, p. 1); Salvaneschi et
al. (2014, p. 564); Lee, Ahn e Yi (2025, p. 289:24 e 289:38); Bahr (2025,
preprint arXiv, v3 de 04/08/2026, p. 25), conferido no PDF em 29/10/2026; Bainomugisha et al. (2013);
Berry (1989) e Halbwachs et al. (1991, p. 1305), conferidos nos PDFs
(`texto/fontes/berry1989.org` e `texto/fontes/halbwachs1991.org`);
a documentação do Svelte, `$derived`,
e a do Solid, *derived signals*, copiadas em `acervo/paginas-web/`;
`tmp/revisao/2026-11-05-elos-da-cadeia/elo-6.md` (fora do git), com as
decisões de 06/11/2026 e 07/11/2026; o ADR 0049, com o critério da
fronteira entre a re-renderização e o granular;
`tmp/pesquisas/2026-10-28-dois-declarativos/` (fora do git), com os
sinais em cada interface do conjunto de 28/10/2026; tarefas tcc-0ba,
tcc-t1a, tcc-6gg, tcc-uji5, tcc-brbp e tcc-t0k5.
