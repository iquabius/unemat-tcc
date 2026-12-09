# As 14 DCs: uma ficha por dimensão

Ordem canônica do trabalho (`GLOSSARY.md`, verbete DC; ADR 0017). Cada
ficha dá a pergunta da fonte (na provisoriedade, a definição), o sinal
escrito a procurar no código, o balde em que ele costuma estar e as
armadilhas próprias da dimensão; a atividade fica numa seção própria,
antes das fichas. As perguntas são de Green e Petre (1996, p. 138-139),
e as definições curtas, de Blackwell e Green (2003, p. 115-118), versões
publicadas; os trechos estão conferidos em
`docs/metodo-da-avaliacao.md`, seções "As 14 DCs canônicas" e "Como as
fontes aplicaram as DCs a código, e as armadilhas". Os exemplos são de
interface gráfica e servem de ponto de partida: o guia aponta o trecho
da implementação, não o exemplo.

## Armadilhas que valem para todas

1. **Sem sinal escrito, não há DC.** A diferença de mecanismo
   (reconciliação, rastreamento de dependências) só entra quando aparece
   numa marca do código, com `arquivo:linha` (ADR 0021; Green e Petre
   1996, p. 150).
2. **Nenhuma dimensão é boa ou má sozinha**: "None of these dimensions is
   evaluative when considered on its own" (Blackwell e Green 2003,
   p. 115). O guia descreve; a revisão pergunta, diante de uma conclusão
   com "bom" ou "ruim", para que atividade.
3. **Não é *checklist* nem métrica**: "simply as a checklist" e "rough and
   sketchy evaluation" (Blackwell e Green 2003, p. 109). Linhas e
   contagens são apoio, não a conclusão.
4. **Medir o que a interface exige em vez da notação.** O que a
   especificação impõe a todas as tecnologias (três campos, dois
   relógios, uma requisição) não diferencia notações. Conte o que muda
   de uma notação para outra.
5. **Atribuir ao modelo de programação o que é da tecnologia**: "tiny
   programs are dominated by the toolkit" (Kiss 2014, p. 56). Diga em
   que balde está o sinal, a orquestração, a propagação, a montagem da
   tela ou o modelo de componente, e tire a causa do contraste nos dois
   passos, do Web Component ao Lit e do Lit ao React: o que tem o sinal
   num dos dois eixos, aparece no primeiro e fica no React é do modelo
   de programação; o que aparece só
   no segundo, da tecnologia; o que aparece no primeiro e some ou se
   inverte no React, de nenhum dos dois. O balde é o lugar do sinal, e
   não decide a causa: Kiss diz caso a caso o que pesou, e a
   discordância entre o balde e o contraste se declara (ADR 0021). No
   passo ao Lit, que muda também a montagem das partes repetidas, o
   contraste não separa essa mudança da propagação, e a análise a separa
   só pelo lugar; a cópia do estado na Planilha vai à propagação, com o
   sinal no lugar da orquestração (ADR 0021).
6. **Nas colunas com RxJS, misturar a biblioteca com o modo de
   orquestração.** Os passos que chegam ao React com RxJS e ao Solid
   com RxJS mudam a orquestração, e o que chega ao React com derivados
   no RxJS muda só a propagação dos derivados (ADR 0029); entre o
   React com RxJS e o Solid com RxJS, o que muda é a propagação: o
   sinal que vem da API do RxJS (o nome de um operador) é da
   biblioteca, e o da ponte pelo `useSyncExternalStore`, do React; o
   que vale para o modo se confere nos outros lados do quadrado: no
   Solid com RxJS, onde a biblioteca é a mesma e muda a propagação, e
   nas outras orquestrações, sem o RxJS.
7. **Contar o mesmo fato em várias dimensões.** Kiss conta a lista do
   `createXBinding` nas dependências ocultas (p. 28) e na viscosidade
   (p. 29). Pode valer em duas, mas diga que é o mesmo trecho.
8. **Comentários das implementações não são sinal.** São notação
   secundária de quem implementou, não da tecnologia, e o código de
   `interfaces-graficas/` foi escrito com agentes. Na especificação
   TRIO≠ que Kutar, Britton e Wilson (2000, p. ix da cópia) examinam, a
   expressividade de papel depende em geral de como quem escreve usa a
   notação, e não da notação.
9. **"Sem diferença" é resultado.** Dito, com o que se procurou; não
   omitido nem forçado (ADR 0017; Kiss 2014, p. 12, omite sem dizer).
10. **Familiaridade desigual.** A análise "requires close familiarity with
    the device or notation" (Green e Blackwell 1998, p. 46), e Mernik et
    al. (2009, p. 184) registram o risco do conhecimento desigual. Nas
    tecnologias pouco familiares, o guia explica a construção pela
    documentação antes da pergunta.

## Atividade

O perfil de atividade nunca seleciona quais DCs ler: as 14 se percorrem
em toda implementação, sem seleção prévia por perfil, porque a leitura
dirigida deixaria sem resposta as DCs fora do perfil (ADR 0017,
decisão do autor de 24/10/2026). O perfil serve só à adequação à
atividade, a segunda camada da síntese. A DC sem linha na tabela se lê
com a mesma ficha e fica sem perfil publicado na adequação. As três
atividades se leem todas no código pronto, sem mudança feita nele
(ADRs 0014 e 0029).

- **Procura e compreensão exploratória** (Blackwell e Green 2003, tabela
  5.1, p. 113): "hunting for a known target, such as where a function is
  called" e "discovering structure or algorithm". O trabalho não adota
  perfil publicado para essas duas atividades: a figura 19 de Green e
  Blackwell (1998, p. 42) cobre transcrição, incrementação, modificação
  e exploração. Por isso, nelas, a adequação à atividade não compara com
  perfil publicado: segue um critério do trabalho, declarado no plano,
  que vale só em três DCs. Nas dependências ocultas e na visibilidade, a
  trilha longa e ramificada custa mais (Green e Petre 1996, p. 155 e
  162; Green e Blackwell 1998, p. 17); na expressividade de papel, conta
  quão fácil é dizer para que serve cada parte (Green e Petre 1996,
  p. 158); e a compreensão depende de a estrutura da notação combinar
  com a pergunta (p. 136).
- **Modificação.** Na figura 19 (p. 42), para a modificação,
  viscosidade e dependências ocultas são "harmful", compromisso
  prematuro "harmful", barreira de abstração "harmful", fome de
  abstração "useful", visibilidade "important" e notação secundária "v.
  useful". São sete linhas e seis DCs, porque a barreira e a fome são o
  nível de abstração; as outras oito DCs não têm linha. Os autores chamam
  a tabulação de "tentative" (Blackwell e Green 2003, p. 118), e o
  tutorial não é revisado por pares: cite-o ao lado de Blackwell e
  Green (2003). A viscosidade entra só pela face de repetição, contada
  no código pronto, e a de efeito dominó fica sem leitura (ADR 0050;
  ficha 9).

A posição, em cada DC, sai da listagem inteira de cada implementação,
as colunas novas inclusive, e não da saída do `git diff` contra a
coluna de origem; na Reserva de Passagem e no Placar ao Vivo, também
das duas leituras sem código novo, o React com `useReducer` contra o
Solid com mensagem e o React com RxJS contra o Solid com RxJS, lidas
lado a lado (ADRs 0017 e 0029; `docs/duas-comparacoes.md`).

## 1. Nível de abstração

- Pergunta: "What are the minimum and maximum levels of abstraction? Can
  fragments be encapsulated?" (Green e Petre 1996, p. 138). Definição:
  "types and availability of abstraction mechanisms" (Blackwell e Green
  2003, p. 116).
- Sinal: as abstrações que a notação exige antes de implementar a
  interface (classe com ciclo de vida, *hook*, *signal*, efeito,
  `createRoot`) e as que ela permite criar (componente, *hook* próprio,
  função que cria um efeito). Liste-as com a linha em que aparecem.
- Balde: orquestração ou propagação, ou modelo de componente quando a
  abstração é o próprio componente (a classe com ciclo de vida, a
  função que devolve a tela).
- Armadilhas: ler "nível baixo" como bom (Kiss 2014, p. 19, "low resp.
  good"); a dimensão diz quantas e quais abstrações, e o custo depende da
  atividade. Contar abstrações do domínio compartilhado.

## 2. Proximidade de descrição

- Pergunta: "What 'programming games' need to be learned?" (Green e
  Petre 1996, p. 138). Definição: "closeness of representation to
  domain" (Blackwell e Green 2003, p. 117).
- Sinal: a distância entre o que a especificação diz ("o total é a soma
  das cotações", "a mensagem aparece depois de três falhas") e o que o
  código escreve para isso; as peças que só existem para a tecnologia
  (`useEffect` para sincronizar, o `querySelector` que acha o nó, o
  `createRoot` que cria a raiz em que o React monta o componente, a
  lista de dependências).
- Balde: orquestração e propagação; a montagem da tela quando a
  hierarquia do código espelha (ou não) a da tela (Kiss 2014, p. 19).
- Armadilhas: confundir com prolixidade, que se mede "independently of
  closeness-of-mapping" (Green e Petre 1996, p. 148); confundir o
  conceito com a notação concreta: "the verboseness of the binding
  approach unfortunately obfuscates its good conceptual mapping" (Kiss
  2014, p. 28).

## 3. Consistência

- Pergunta: "When some of the language has been learnt, how much of the
  rest can be inferred?" (Green e Petre 1996, p. 138). Definição:
  "similar semantics are expressed in similar syntactic forms"
  (Blackwell e Green 2003, p. 117).
- Sinal: a mesma intenção escrita de formas diferentes na mesma notação
  (ler o *signal* com `()` e o *store* sem; `class` e `className`; o
  atributo ora no HTML do esqueleto, ora num `setAttribute`).
- Balde: qualquer um dos quatro.
- Armadilhas: "At present we have little alternative but to rely on
  introspection" (Green e Petre 1996, p. 148): marque como leitura do
  autor; não trazer a dimensão por outra porta, como Kiss, que a deixa
  de fora e depois julga uma solução "more consistent" (p. 76).

## 4. Prolixidade

- Pergunta: "How many symbols or graphic entities are required to express
  a meaning?" (Green e Petre 1996, p. 138). Definição: "verbosity of
  language" (Blackwell e Green 2003, p. 117).
- Sinal: linhas não vazias e sem comentários por implementação, sem
  domínio, estilo e testes (ADR 0017; script da tcc-hlh7), e o trecho que
  concentra a diferença.
- Balde: separe as linhas pelos quatro baldes; os protótipos de
  12/10/2026 (`docs/metodo-da-avaliacao.md`, seção "*Benchmark* de
  notação e requisitos do código que cresce") as separaram em montagem da
  tela, coordenação e ligação, a divisão que o autor recusou em
  06/11/2026 (ADR 0021).
- Armadilhas: tomar terseza por virtude, "scanning becomes difficult"
  quando programas diferentes quase não diferem à vista (Green e Petre
  1996, p. 148); contar linhas que a formatação de 80 colunas criou.

## 5. Operações mentais difíceis

- Pergunta: "Are there places where the user needs to resort to fingers
  or pencilled annotation to keep track of what's happening?" (Green e
  Petre 1996, p. 138). Definição: "high demand on cognitive resources"
  (Blackwell e Green 2003, p. 117).
- Sinal: construções que, combinadas, ficam difíceis de seguir: o
  *closure* que captura um valor antigo, a ordem das respostas
  assíncronas, a condição que junta três estados, o efeito que dispara
  outro efeito.
- Balde: orquestração e propagação.
- Armadilhas: a dificuldade tem de estar "at the notational level, not
  solely at the semantic level", e o teste é combinar "two or three of
  the offending objects" (Green e Petre 1996, p. 150): se a dificuldade
  é do problema (a especificação), é igual em todas. Cresce com o tamanho
  (Green et al. 2006, p. 334): nas implementações pequenas, como as do
  Contador, pode não aparecer.

## 6. Dependências ocultas

- Pergunta: "Is every dependency overtly indicated in both directions? Is
  the indication perceptual or only symbolic?" (Green e Petre 1996,
  p. 139). Definição: "important links between entities are not visible"
  (Blackwell e Green 2003, p. 116).
- Sinal: o valor que muda num lugar e é lido noutro sem marca entre os
  dois (o campo escrito no tratador e lido no `renderizar`); a dependência
  escrita só num sentido, como a planilha, que "does not tell which other
  cells take their value from it" (p. 154); a ligação só por nome (a
  classe ou o atributo do esqueleto HTML que o `querySelector` procura);
  a lista de dependências escrita à mão (no React, a do `useEffect`,
  como o `[pausado]` do Placar ao Vivo).
- Trilha: por exigência, as três perguntas do plano, adaptadas de
  Courtney (2003, p. 119): o que um evento faz ao estado (para a
  frente), que partes alteram um estado (para trás) e como uma parte
  afeta outra. A resposta é a trilha de linhas que o leitor segue, com
  o comprimento (quantas linhas e arquivos) e as ramificações, porque
  "Search cost is a function of the length of the trail, the amount of
  branching, and the effort required to follow each link" (Green e
  Blackwell 1998, p. 17). O trecho em que a trilha passa pelo que a
  tecnologia executa sem estar escrito (a re-renderização, o
  agendamento) conta como dependência oculta e se aponta entre as duas
  linhas escritas que o cercam. Na coluna nova, a trilha se faz na
  listagem inteira dela, como nas outras, e não na saída do `git diff`
  contra a de origem.
- Balde: propagação, onde o estado chega ao derivado e à tela, e
  orquestração, do evento ao estado.
- Armadilhas: confundir com visibilidade: "Visibility measures the number
  of steps needed to make a given item visible, hidden dependencies
  describes whether relationships are manifest" (Green e Petre 1996,
  p. 162); contar dependências que a interface impõe (armadilha geral 4);
  levar das perguntas de Courtney o veredito dele, de que no imperativo
  o raciocínio "is simply not tractable" (p. 119), tirado do diagrama da
  especificação, e não do código.

## 7. Expressividade de papel

- Pergunta: "Can the reader see how each component of a program relates
  to the whole?" (Green e Petre 1996, p. 139); "what is this bit for?"
  (p. 158). Definição: "the purpose of an entity is readily inferred"
  (Blackwell e Green 2003, p. 116).
- Sinal: se a forma do trecho diz o papel dele (o efeito que se declara
  efeito, o derivado que se declara derivado, o tratador que se nomeia
  pelo evento), sem depender do nome escolhido por quem implementou.
- Balde: qualquer um dos quatro; costuma estar na propagação.
- Armadilhas: tomar por poder de expressão da linguagem, a "restricted
  expressivity" de Kiss (2014, p. 98); nunca "expressividade" sozinha
  (`GLOSSARY.md`); creditar à notação o nome bom que quem implementou deu
  (armadilha geral 8). Avaliá-la "requires a reasonable conjecture about
  cognitive representations" (Blackwell e Green 2003, p. 116): é leitura
  do autor.

## 8. Notação secundária

- Pergunta: "Can programmers use layout, colour, other cues to convey
  extra meaning, above and beyond the 'official' semantics of the
  language?" (Green e Petre 1996, p. 139). Definição: "extra information
  in means other than formal syntax" (Blackwell e Green 2003, p. 117).
- Sinal: o que a notação deixa livre para agrupar e comentar (a ordem dos
  membros de uma classe, o aninhamento do JSX, o comentário no HTML do
  esqueleto, o agrupamento de *signals*) e o que ela fixa (a ordem dos
  *hooks* no React, o formatador).
- Balde: qualquer um dos quatro.
- Armadilhas: tomar os comentários das implementações por traço da
  tecnologia (armadilha geral 8): a pergunta é o que a notação permite,
  não o que foi escrito.

## 9. Viscosidade

- Pergunta: "How much effort is required to perform a single change?"
  (Green e Petre 1996, p. 139). Definição: "resistance to change"; a de
  repetição, muitas ações iguais, e a de efeito dominó, "where further
  actions are required to restore consistency" (Blackwell e Green 2003,
  p. 115).
- Sinal: só a face de repetição, contada no código pronto: em quantos
  lugares do código escrito de cada implementação aparece a mesma
  decisão, fixada no plano antes da leitura, com o `arquivo:linha` de
  cada lugar (SKILL.md, passo 2, "A contagem de uma forma do código"),
  e, junto da contagem, a declaração do que a contagem não separa da
  forma escolhida por quem implementou, ou "nada a declarar" (SKILL.md,
  passo 1, item 3). A contagem e a declaração vão à seção da DC, e não à
  célula. O efeito dominó (o que muda para manter a consistência) fica
  sem leitura, declarado (ADR 0050).
- Balde: separe os lugares contados pelos quatro baldes.
- Armadilhas: só o sistema é viscoso, "only a system, comprising all
  three, can be viscous" (Green e Blackwell 1998, p. 8): diga que a
  medida é da notação, sem ferramenta de refatoração; a primeira
  impressão engana, "That is not so" (Green e Petre 1996, p. 161), e a
  mudança de baixo nível dá "a misleading impression of low viscosity"
  (Green e Blackwell 1998, p. 12); a contagem é uma aproximação da
  repetição numa mudança que não se faz, e a edição imaginada, que
  Kiss (2014, p. 47) descreve sem fazê-la, não entra no lugar da
  contagem (ADR 0050).

## 10. Propensão a erros

- Pergunta: "Does the design of the notation induce 'careless
  mistakes'?" (Green e Petre 1996, p. 138). Definição: "the notation
  invites mistakes and the system gives little protection" (Blackwell e
  Green 2003, p. 116).
- Sinal: o esquecimento que compila e passa no teste (a dependência fora
  da lista, o `bind` esquecido, o *signal* lido uma
  vez numa constante, `const dobro = n() * 2`, que nunca atualiza
  (`docs/paradigma-modelo-e-notacao.md`, seção "As tecnologias por
  modelo de programação"), a *prop* desestruturada no Solid), e o que
  o compilador ou o `tsc` estrito pega: o *signal* sem `()` numa conta
  não compila. Antes de dizer que um esquecimento passa calado, confira
  com o `tsc`. Um erro real visto ao implementar está em
  `docs/achados-das-implementacoes.md`, com commit.
- Balde: orquestração e propagação.
- Armadilhas: o sistema agrava ou protege (o `tsc`, o *lint*); diga
  qual camada pegou o erro. Não conte como da notação o erro que o
  agente que implementou cometeu por desconhecer a API.

## 11. Compromisso prematuro (face notacional)

- Pergunta: "Do programmers have to make decisions before they have the
  information they need?" (Green e Petre 1996, p. 139). Definição:
  "constraints on the order of doing things" (Blackwell e Green 2003,
  p. 116).
- Face notacional: a escolha de construção que obriga a decidir antes,
  como o *while* que "should be changed to" *for* (Green e Petre 1996,
  p. 157): escolher entre estado e derivado, entre `useState` e
  `useReducer`, entre `createSignal` e `createStore`, onde guardar o estado
  compartilhado.
- Balde: orquestração e propagação (o estado contra o derivado).
- Armadilhas: tratar a ordem que o editor impõe, que não está no código;
  confundir com viscosidade: o compromisso é restrição de ordem, a
  viscosidade é custo de mudança, e as duas juntas são a pior combinação
  (Green e Blackwell 1998, p. 13). O compromisso que o passo que
  construiu uma coluna nova custou desfazer, quando o `README.org` da
  pasta o registra, entra como achado (SKILL.md, passo 2).

## 12. Avaliação progressiva (face notacional)

- Pergunta: "Can a partially-complete program be executed to obtain
  feedback on 'How am I doing'?" (Green e Petre 1996, p. 139). Definição:
  "work-to-date can be checked at any time" (Blackwell e Green 2003,
  p. 118).
- Face notacional: a regra da notação que "prohibits any testing until
  the program is completely ready" (Green e Petre 1996, p. 157): o que o
  compilador exige antes de empacotar (o `tsc` que o `build` roda antes
  da Vite: o tipo de cada *prop* no JSX, o elemento que o
  `querySelector` devolve), embora o `dev` rode a Vite sem ele.
- Balde: montagem da tela e propagação.
- Armadilhas: o ambiente de edição (*hot reload*, o servidor da Vite) fica
  fora da notação; diga quando o sinal é do ambiente.

## 13. Visibilidade (face notacional)

- Pergunta: "Is every part of the code simultaneously visible [...], or
  it it [*sic*] at least possible to juxtapose any two parts side-by-side at
  will?" (Green e Petre 1996, p. 139). Definição: "ability to view
  components easily" (Blackwell e Green 2003, p. 116).
- Face notacional: a dispersão do código (p. 162): em quantos arquivos e
  lugares está o que se lê junto (o esqueleto HTML no texto e o
  `createElement` que o completa; o tratador longe da tela que ele muda;
  o `createEffect` longe do *signal* que ele lê).
- Balde: montagem da tela e propagação.
- Armadilhas: confundir com dependências ocultas (ficha 6); contar
  arquivos que a convenção do trabalho criou (`estilo.css`, `dominio.ts`).

## 14. Provisoriedade (face notacional)

- Definição: "degree of commitment to actions or marks", útil para
  "playing 'what-if' games" (Blackwell e Green 2003, p. 117-118); não
  está nas 13 de Green e Petre (1996), entra pelo tutorial de 1998
  (`docs/metodo-da-avaliacao.md`, seção "As 14 DCs canônicas").
- Face notacional: a marca de provisório na própria notação (Green et al.
  2006, p. 332): o que a notação deixa escrever pela metade e ainda rodar
  (o valor fixo no lugar do derivado, o tratador vazio, o componente sem
  *props*), e o que ela recusa.
- Balde: qualquer um dos quatro.
- Armadilhas: Kiss (2014, p. 15) a deixou de fora, e diz que ela
  provavelmente serviria a um estudo das ferramentas e do processo, e
  não do resultado;
  "nenhum trecho achado" também conta como resposta (ADR 0017).
