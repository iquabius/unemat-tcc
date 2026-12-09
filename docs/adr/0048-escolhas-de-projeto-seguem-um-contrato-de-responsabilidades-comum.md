# 0048. As escolhas de projeto seguem um contrato de responsabilidades comum

07/11/2026. O leitor da análise pode tomar por diferença entre o Lit e
o React, a mesma célula no passo de controle (ADR 0013), o que vem de
uma escolha de projeto que nenhuma regra iguala. O ADR 0040 diz que a
escolha que qualquer tecnologia aceita fica igual em todas, mas o aplica
só ao desfazer do Desenhador de Círculos. Em 06/11/2026, nenhum
documento do repositório o aplicava ao número de campos do estado, à
união contra campos separados, ao `Map` contra o `Record` nem aos
dependentes guardados contra a varredura, e o
`interfaces-graficas/AGENTS.md` mandava o Lit esconder com `?hidden` o
que o Web Component esconde, sem regra igual no React, que tira o
elemento da árvore pela condição. O Lit segue o Web Component em tudo
menos a ligação e a cópia, e o Solid se lê a partir do React (o mesmo
arquivo).

Critérios:

- a escolha que qualquer tecnologia aceita fica igual em todas (ADR
  0040);
- o código de cada tecnologia segue o uso que a documentação dela
  descreve;
- a regra decide antes da leitura, e não pelo resultado dela;
- o que se compara fica nas implementações, e não num código comum.

As escolhas de projeto seguem um contrato de responsabilidades comum,
fixado antes da leitura e mantido em cada coluna nova que se constrói
da de origem (ADR 0029). Em cada interface, o contrato diz quem guarda
cada estado, onde fica o derivado, quem recebe o evento e altera o
estado, de que forma o estado chega à tela e quanto cada componente
abrange. Não leva sigla de arquitetura: Ollila et al. (2022, p. 794)
põem como variantes do MVVM todos os *frameworks* que examinam, com o
componente no lugar do *ViewModel*, e uma sigla que cobre tecnologias
de escolhas diferentes não fixa as escolhas a igualar. A forma comum é
a que a documentação de uma das tecnologias descreve, se a outra a
escreve sem API a mais; se nenhuma documentação decide, vale a do passo
anterior. A aplicação, decidida pelo autor em 06/11/2026, antes de
mudar o código:

- na Busca, no Login e no Placar ao Vivo, o Lit passa à estrutura do
  estado do React, que segue o que a documentação dele recomenda,
  agrupar o estado que muda junto e evitar estados que se contradizem
  (react.dev, *Choosing the State Structure*);
- o que some da tela, o Lit passa à condição, que as duas documentações
  mostram (react.dev, *Conditional Rendering*; lit.dev, *Conditionals*),
  no lugar do `?hidden`, e a região de status fica sempre montada,
  vazia enquanto não há mensagem e sem `hidden`, em todas (a decisão
  de 06/11/2026 a deixava com `hidden`, que só a Busca com Sugestões
  usava e que saiu com ela em 10/11/2026; corrigido em 08/12/2026);
- na Planilha, o React passa ao `Map` e aos dependentes guardados, e o
  Solid, que se lê a partir dele, passa pela mesma regra;
- a cópia do dado segue o ADR 0040 (tcc-f50c);
- o `createResource` da Busca no Solid passa pela mesma regra e, se a
  documentação do Solid o recomendar, fica declarado.

A conexão do Placar ao Vivo, que o Lit guarda como estado e o React
como `pausado`, se decide pela mesma regra antes da leitura.

Em vez de: só declarar as escolhas, com o código como cada implementação
saiu; não muda nada antes da leitura, mas o passo de controle
compararia escolhas diferentes, e o texto teria de separar, em cada DC,
a escolha de projeto da tecnologia (falha o primeiro).
Em vez de: um *Presentation Model* comum em TypeScript nas quatro
tecnologias (Fowler 2004, página da web, lida em 06/11/2026); igualaria
por construção o que fosse para o objeto comum, mas o derivado e a
coordenação que fossem para ele sairiam das implementações, que é o que
se compara, e cada tecnologia ganharia uma ponte até ele (falha o
quarto).
Em vez de: uma arquitetura só no Lit, MVC, MVP ou MVVM, para controlar
mais variáveis com uma forma um pouco diferente da do React (pedido do
autor em 06/11/2026, antes da revisão das arquiteturas); aproximaria o
Lit de um padrão conhecido, mas acrescentaria uma variável ao passo de
controle, e a sigla, sem um contrato, não fixa as escolhas que se
queria igualar (falha o primeiro).

Custo: o código escrito antes do contrato muda antes da leitura na
Busca, no Login, no Placar ao Vivo, na Reserva de Passagem e na
Planilha, e as escolhas que o contrato impõe se declaram no texto do
TCC; onde nenhuma documentação decide, a forma do passo anterior passa
adiante, do Web Component ao Lit e do Lit ao React; a regra se aplica
caso a caso, e a conexão do Placar ao Vivo ainda não tem decisão; e a
busca de 06/11/2026 não confirmou fonte que use uma arquitetura ou um
contrato como controle numa comparação entre bibliotecas, sem ter
coberto por inteiro o Google Scholar, a BDTD, a ACM e a IEEE.

Fontes: `tmp/revisao/2026-11-05-elos-da-cadeia/elo-6.md` (fora do git),
decisão 4 de 06/11/2026, e
`tmp/revisao/2026-11-05-elos-da-cadeia/buscas/elo6/arquiteturas/` (fora
do git), a revisão das arquiteturas; Ollila et al. (2022, p. 794), em
`acervo/artigos/ollila2022-rendering-performance.pdf`; Fowler (2004),
*Presentation Model*, página da web; react.dev, *Choosing the State
Structure* e *Conditional Rendering*, e lit.dev, *Conditionals*, lidas
em 06/11/2026; ADR 0013 e ADR 0040.
