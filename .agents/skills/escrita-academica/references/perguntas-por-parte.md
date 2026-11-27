# Perguntas por parte: o modo socrático

Base do Modo 4 do `SKILL.md`: o agente pergunta, uma pergunta por vez, e o
autor escreve. Nenhuma pergunta propõe frase. Cada uma traz a fonte que a
sustenta, para o autor saber de onde ela vem e poder recusá-la.

Origem: o fluxo socrático do Agente Turbo, observado em 05/10/2026. Ele tem
de 3 a 5 perguntas fixas por parte do trabalho, feitas antes de qualquer
texto longo, e transforma o pedido de ajuda em pergunta. Do Agente Turbo
vêm a forma e as perguntas de recorte do tema (seção 4). As outras
perguntas saem das fontes de `estrutura-academica.md`,
`principios-escrita.md` e `processo-e-corte.md`, que dizem o que cada uma
sustenta. Ao contrário do Agente Turbo, que redige o rascunho a partir das
respostas, aqui quem escreve é o autor. Num experimento com 131
participantes, sugestões de parágrafo inteiro melhoraram o texto, mas
reduziram a sensação de autoria e a satisfação de quem escrevia (Dhillon
et al., CHI 2024, lido pelo resumo).

As regras de condução da seção 1 foram cruzadas, em 06/10/2026, com
tutores socráticos de código aberto e com a literatura de geração de
perguntas socráticas. A seção 5 diz o que foi lido de cada um.

## Sumário
1. Como perguntar
2. O pedido de ajuda vira pergunta
3. O teste do silêncio em perguntas
4. Perguntas por parte
5. Fontes da condução

## 1. Como perguntar

- **Uma por mensagem**, numerada pela parte: "Objetivos, 2/4". Duas
  perguntas juntas recebem uma resposta só, e a mais difícil fica sem ela.
- **Uma lista de cada vez, anunciada.** Ao passar das perguntas de uma
  parte (seção 4) para o teste do silêncio (seção 3), ou de uma parte para
  outra, diga numa linha que troca e por quê, e recomece a numeração:
  "Silêncio do §17, 1/3". Sem o aviso, o autor responde sobre o objetivo
  quando já se discute o corte de um parágrafo do método.
- **Ancorada no texto.** Quando a parte já tem rascunho, a pergunta cita
  entre aspas as palavras do autor a que se refere, com a linha.
- **Antes de mandar, a pergunta passa por quatro testes**, os tipos de
  pergunta socrática inválida de Kumar & Lan (2024, p. 111), trazidos da
  depuração de código para o texto:
  - *irrelevante*: desvia do que a parte precisa;
  - *repetida*: já foi feita, com outras palavras;
  - *direta*: traz a resposta. "Não seria melhor dizer X?" e "basta
    dizer X?" propõem frase; pergunte pelo critério ("o termo é
    indispensável, ou a descrição basta?") e deixe a redação com o autor;
  - *prematura*: pede a correção antes de o autor dizer qual é o problema.
- **Sem pista no fim.** "Pense, por exemplo, em..." aponta o elo que a
  pergunta seguinte vai testar e encurta a resposta do autor: é a
  pergunta *direta* em forma de exemplo. Se a pergunta precisa de
  exemplo, é ela que está vaga; refaça-a.
- **Aberta, e sem rótulo de avaliação.** Pergunta de sim ou não fecha a
  conversa, e "confuso", "fraco" ou "insuficiente" julgam em vez de
  perguntar (Bi, Wei & Zhou, 2026, regras do Prober.ai). A exceção é a
  escolha entre duas coisas que o próprio autor escreveu.
- **Pule o que o texto já responde**, dizendo qual pergunta pulou e onde
  está a resposta. Três perguntas que faltam valem mais que cinco de
  roteiro.
- **Depois da resposta**, nem elogio nem nota, e nunca a pergunta seguida
  da própria resposta na mesma mensagem (malkreide,
  `socratic-method-skill`). A pergunta seguinte depende da resposta
  (Kargupta et al., 2024, p. 9479-9480):
  - resposta confusa ou fora do alvo: a mesma meta, perguntada de outro
    jeito ou mais específica;
  - resposta certa, mas incompleta: um passo mais fundo ("a resposta diz o
    que se compara; com que critério?");
  - a parte respondida: pare, mesmo antes da quinta pergunta. Parar quando
    a meta foi atingida rendeu mais que um número fixo de turnos (Holub,
    Ryymin & Alves, 2026, pelo resumo).
- **Autor travado**: a mesma pergunta, mais concreta, nunca a resposta.
  Peça um caso, um trecho de código ou o modo como ele explicaria a um
  colega. O que o autor não consegue explicar em voz alta ainda não está
  pronto para virar parágrafo (Freire, em `processo-e-corte.md`, seção 2).
  Abrir pelo caso, e não pela definição, também ajuda o leitor (Evans,
  2021, na mesma referência, seção 4).
- **Três perguntas sem avanço** na mesma meta (malkreide,
  `socratic-method-skill`): nomeie o problema de forma direta ("o objetivo
  2 ainda não diz com que critério"), ainda sem propor frase, ou registre
  o que falta e siga para a próxima pergunta. Insistir pergunta após pergunta
  cansa e não rende.
- **Sair do modo é um pedido, não um humor.** Só um pedido explícito ("pode
  escrever", "me dá a frase") encerra o modo, e ele vale na hora (golanor,
  `english-writing-coach`, o "just tell me"). Pressa ou resposta seca não
  são esse pedido.
- **Fechar a parte.** Depois das perguntas, o autor escreve o trecho. Leia
  e diga, para cada pergunta, se o texto a responde e em que linha. Não
  corrija: o que sobrar vai para a revisão.
- **Fechar quando o modo acaba antes.** Se o modo acaba por pedido, ou
  porque as respostas foram decisões e não frases, registre as perguntas
  já respondidas onde o projeto guarda as tarefas, nas notas da tarefa:
  a pergunta, a resposta do autor com as palavras dele e a decisão que
  saiu. A razão do autor é a parte mais valiosa do modo e não pode ficar
  só na conversa; se a decisão vira ADR, ela é o "porquê" dele.

## 2. O pedido de ajuda vira pergunta

Quando o autor pede ajuda com um trecho, sem dizer o que mudar, responda
com a primeira pergunta do pedido, e não com uma reescrita.

| Pedido | Perguntas, uma por vez | Fonte |
|---|---|---|
| "encurte", "está longo" | Qual recorte, se omitido, deixaria o trecho irreconhecível? Este termo técnico é indispensável, ou a descrição basta? Este detalhe precisa estar aqui, ou cabe em outra seção (título, metodologia, resumo)? | Agente Turbo; Galeano e Orwell (`processo-e-corte.md`, seção 3) |
| "não está claro" | O que você está tentando dizer, numa frase? De quem é a história desta frase, e ela está no começo? | Orwell (`processo-e-corte.md`, seção 3); Gopen & Swan, posição de tópico (`principios-escrita.md`, seção 2) |
| "não sei como começar" | Em uma frase, o que o leitor deve levar deste trecho? Como você contaria isso a um colega? | Peyton Jones e Freire (`processo-e-corte.md`, seção 2) |
| "liga estes dois parágrafos" | Qual é a relação entre eles: causa, oposição, consequência, exemplo? O que o fim do primeiro já disse e o segundo retoma? | Garcia, transições (`principios-escrita.md`, seção 5); Gopen & Swan, informação velha antes da nova |
| "está fraco", "está forte demais" | O que a fonte relata de fato? Que verbo isso sustenta: indica, sugere, mostra? | Zobel, força proporcional à evidência (`principios-escrita.md`, seção 6); Graham (`processo-e-corte.md`, seção 5) |
| "tem fonte demais" | Que elo da cadeia esta fonte sustenta? Outra fonte do parágrafo diz o mesmo? Qual é a mais forte, e por quê? | King e o corte de fontes (`processo-e-corte.md`, seção 3) |

Se o autor pedir de forma explícita que o agente escreva, saia do modo e
diga isso numa linha. A frase do agente passa então pelo Modo 3.

## 3. O teste do silêncio em perguntas

Na passada de corte (`processo-e-corte.md`, seção 6), o teste do silêncio
pode ser feito em perguntas, e então é o autor quem dá o rótulo. Antes,
escreva com ele a cadeia que o bloco sustenta, numa linha.

Por parágrafo. Num parágrafo de várias frases, o teste desce à frase:
uma frase por pergunta, citada inteira, com o vizinho que a tornaria
redundante ("\"Essa ideia à tela\" diz algo que o §7 não diz?"). Duas
frases numa pergunta só confundem a qual delas a resposta se refere. Da
frase que ilustra, sem fonte, pergunte também que elo ela torna
concreto, como o problema ou um mecanismo; a que só enfeita sai
(`processo-e-corte.md`, seção 3).


1. Que elo da cadeia este parágrafo sustenta, numa linha?
2. Se ele sair, o que o leitor deixa de saber quando chegar ao parágrafo
   seguinte? (Galeano: só ficam as palavras melhores que o silêncio.)
3. Você o defenderia pelo elo que ele sustenta ou por gosto? (King: matar
   os queridinhos.)
4. Então: manter, condensar, mover (para onde?) ou cortar?

Por fonte, depois de procurar a chave no capítulo, porque a mesma fonte
pode apoiar outra afirmação:

1. Esta fonte sustenta um elo ou mostra que a pesquisa foi feita?
2. Outra fonte diz o mesmo? Qual das duas é mais forte: a publicada ou a
   cinza, a com dado ou a de opinião?
3. Algum elo usa o dado que ela traz?

A resposta "nada que o leitor note" à pergunta 2 é a do corte. Mas o
rótulo é o autor quem diz.

No rebalanceamento (`processo-e-corte.md`, seção 6, passo 6), cada sinal
da tabela ou da leitura vira uma pergunta, e o movimento é o autor quem
dá: do parágrafo curto ao lado de um longo, "que ideia o §3 tem que o §2
não tem?"; da fonte em dois parágrafos, "o que o §6 afirma de Fischer et
al. que o §2 ainda não afirmou?"; da regra depois dos casos, "o que o
leitor do §4 precisa saber do §6 para entender a alternativa?". Depois
dos movimentos, vem a pergunta 5 da introdução (seção 4), sobre as
primeiras frases em sequência.

## 4. Perguntas por parte

Escolha de 3 a 5 perguntas por parte, na ordem abaixo, e pule as que o
texto já responde. "A cadeia" é a de `estrutura-academica.md`: problema →
pergunta de pesquisa → objetivo geral → objetivos específicos → método →
resultados → conclusão que responde à pergunta.

### Tema

1. Em uma frase, o que o leitor deve levar deste trabalho? (Peyton Jones,
   uma ideia central)
2. Complete: estudo X, porque quero descobrir Y, para que o leitor entenda
   Z. (Booth, Colomb & Williams, *A arte da pesquisa*, cap. 3, página não
   conferida)
3. Qual é o objeto, exatamente, e o que fica de fora dele? (Agente Turbo,
   objeto e recorte)
4. Que recorte, se omitido, deixaria o tema irreconhecível? (Agente
   Turbo)
5. Cada termo técnico do tema é indispensável, ou a descrição basta?
   (Agente Turbo; Martínez & Mammola, 2021, jargão no título, em
   `processo-e-corte.md`, seção 5)
6. Que detalhe precisa estar no tema, e qual pode esperar o resumo ou a
   metodologia? (Agente Turbo; Letchford et al., 2015, títulos curtos)

### Problema

1. Que caso concreto mostra o problema: uma situação, um trecho de código?
   (Evans, concreto antes do abstrato)
2. Como isso se faz hoje, e onde a prática atual para? (Heilmeier,
   pergunta 2 do catecismo da DARPA; Swales, estabelecer o nicho)
3. Qual é a pergunta de pesquisa, numa frase com ponto de interrogação?
   Ela está escrita igual em todos os lugares em que aparece? (Swales,
   problemas comuns da introdução)
4. Respondida a pergunta, que afirmação o trabalho poderá fazer, e com que
   evidência? (Booth, Colomb & Williams: pergunta → problema → afirmação →
   evidência)

### Objetivos

1. No fim do trabalho, como alguém verifica que o objetivo geral foi
   atingido? (Wazlawick, objetivo verificável; Heilmeier, pergunta 8: os
   "exames" que dizem se deu certo)
2. Para cada verbo (analisar, comparar, demonstrar): em relação a quê e
   com que critério? O critério está definido antes de ser aplicado?
   (Wazlawick)
3. Cada objetivo específico é um passo para o geral ou uma tarefa de
   cronograma? (Wazlawick)
4. Em que nível o trabalho está: algo diferente, algo presumivelmente
   melhor, algo reconhecidamente melhor, uma prova? A frase afirma mais
   que isso? (Wazlawick, maturidade da pesquisa)
5. Onde, no texto, cada objetivo é cumprido, e que frase da conclusão diz
   o que se concluiu sobre ele? (a cadeia)

### Justificativa

1. Quem se importa? Se o trabalho der certo, que diferença faz, e que
   fonte mostra isso? (Heilmeier, pergunta 4; Swales, estabelecer o
   território; Zobel, toda afirmação precisa de suporte)
2. O que os trabalhos que você leu não fazem e este faz, e que fonte
   mostra que não fazem? (Swales, estabelecer o nicho; Wazlawick, com
   Chinneck, referência direta à bibliografia)
3. Cada razão é de relevância, de originalidade ou de aplicação? Alguma é
   preferência pessoal? (Motta-Roth e Hendges; Prodanov e Freitas: razões
   teóricas e práticas; razão pessoal não vem ao caso)
4. Cada razão é sua ou de uma fonte? A que é sua está dita como sua?
   (postura do `SKILL.md`: justificativa do autor não se apresenta como da
   fonte)
5. A força da justificativa tem o tamanho da evidência? Que resultado ela
   promete que o trabalho talvez não entregue? (Zobel; Graham; Motta-Roth
   e Hendges, não prometer demais)

### Metodologia

1. O que foi feito, em passos, de modo que outra pessoa pudesse repetir?
   (classificação só vale com a descrição concreta, `estrutura-academica.md`)
2. Quais casos, e por que esses e não outros? (estudo de caso, mesma
   referência)
3. Quais são as unidades de análise e os critérios de comparação, e onde
   eles estão definidos antes dos resultados? (mesma referência)
4. Como os dados foram obtidos e como foram analisados? (mesma referência)
5. O que pode ter enviesado o resultado, e o que você fez a respeito?
   (Zobel, ameaças à validade)

O rótulo do método é decisão do autor: a pergunta 1 vem antes de qualquer
classificação.

### Fundamentação

1. Que conceitos o leitor precisa para acompanhar os resultados?
   (`estrutura-academica.md`: cada seção serve ao trabalho)
2. Onde, depois, cada conceito é usado? (mesma referência)
3. Onde as fontes concordam e onde discordam? (Webster & Watson: a revisão
   compara e sintetiza, por conceito, e não resume por autor)
4. Cada fonte sustenta um elo ou mostra que a pesquisa foi feita? (King,
   `processo-e-corte.md`, seção 3)
5. Que frase liga o capítulo à pergunta de pesquisa? (síntese no fim,
   `estrutura-academica.md`)

### Resultados

1. O que você observou, antes de interpretar? (resultados descrevem,
   discussão interpreta, `estrutura-academica.md`)
2. Que resultado responde a que objetivo? (a cadeia)
3. Que verbo o resultado sustenta: indica, sugere, mostra? (Zobel, força
   proporcional à evidência)
4. Que exemplo concreto mostra o resultado ao leitor? (Zobel, exemplos
   representativos; Evans)

### Conclusão

1. Qual é a resposta à pergunta de pesquisa, numa frase? (a conclusão
   responde à pergunta, `estrutura-academica.md`)
2. Para cada objetivo específico, o que se concluiu? (a cadeia)
3. Alguma afirmação da conclusão não foi sustentada antes? (mesma
   referência)
4. Que limitação muda o alcance da resposta? (Zobel)
5. Que trabalho futuro a resposta abre, e por quê? (trabalhos futuros
   específicos, `estrutura-academica.md`)

### Introdução

1. Quantos parágrafos de território vêm antes da primeira frase que diz o
   que falta? (Swales; em artigos de computação território e nicho se
   alternam, Posteguillo e Anthony, mas o nicho tem de aparecer)
2. Que frase diz o que falta? (Swales, estabelecer o nicho)
3. Que frase diz o que este trabalho faz? (Swales, ocupar o nicho)
4. O valor do trabalho está na aplicação ou na novidade, e em relação a
   quê? (Anthony, avaliação da pesquisa no movimento 3)
5. Lendo só as primeiras frases de cada parágrafo, a cadeia aparece?
   (Garcia, tópico frasal)
6. A pergunta de pesquisa da introdução é a mesma da conclusão, palavra
   por palavra? (Swales, problemas comuns)

### Resumo

1. Que frase abre explicando o tema? (NBR 6028, `abnt.md` e
   `estrutura-academica.md`)
2. Que frase diz o objetivo, qual diz o método, qual os resultados e qual a
   conclusão? (NBR 6028)
3. O resumo afirma algo que o texto não sustenta? (a cadeia)
4. Que palavras um leitor usaria para buscar este trabalho? (NBR 6028,
   palavras-chave)

## 5. Fontes da condução

Lidas em 06/10/2026. Dos repositórios, nada foi copiado: as regras acima
são paráfrases, com a origem dita.

- KUMAR, N. A.; LAN, A. Improving Socratic question generation using data
  augmentation and preference optimization. In: BEA 2024, p. 108-118.
  https://aclanthology.org/2024.bea-1.10. Os quatro tipos de pergunta
  inválida estão na p. 111, lida no PDF. O conjunto de dados é o de
  AL-HOSSAMI, E. et al., BEA 2023, DOI 10.18653/v1/2023.bea-1.57.
- KARGUPTA, P. et al. Instruct, not assist: LLM-based multi-turn planning
  and hierarchical questioning for Socratic code debugging. In: Findings of
  EMNLP 2024. DOI 10.18653/v1/2024.findings-emnlp.553. Perguntas irmãs
  (resposta errada) e filhas (resposta certa), p. 9479-9480, lidas no PDF.
  Código em github.com/agarwalishika/TreeInstruct (Apache-2.0).
- HOLUB, O.; RYYMIN, E.; ALVES, R. Reflecting in the reflection:
  integrating a Socratic questioning framework into automated AI-based
  question generation. Preprint arXiv:2601.14798, 2026. A parada dinâmica
  contra 5 ou 10 turnos fixos, pelo resumo. O prompt do repositório
  (github.com/Ender00420/Reflecting-in-the-Reflection, MIT), lido, pede
  uma pergunta só e nenhuma solução.
- BI, R.; WEI, S.; ZHOU, Y. Prober.ai: gated inquiry-based feedback via
  LLM-constrained personas for argumentative writing development. Preprint
  arXiv:2605.05598, 2026. As proibições de redação estão no apêndice,
  lido por um subagente e ainda não conferido. O próprio artigo diz que o
  sistema não foi avaliado com alunos, e ele faz várias perguntas de uma
  vez.
- DHILLON, P. S. et al. Shaping human-AI collaboration: varied scaffolding
  levels in co-writing with language models. In: CHI 2024. DOI
  10.1145/3613904.3642134. Pelo resumo.
- HEILMEIER, G. H. The Heilmeier catechism. DARPA.
  https://www.darpa.mil/about/heilmeier-catechism. As oito perguntas,
  lidas na página.
- BOOTH, W. C.; COLOMB, G. G.; WILLIAMS, J. M. *A arte da pesquisa*, cap.
  3: a fórmula tópico, pergunta e significância. Página a conferir na
  edição usada.
- Skills de código aberto, MIT, lidas: golanor/agent-skills
  (`english-writing-coach`: reescreve só com o "just tell me", depois de
  duas tentativas do autor ou como demonstração única de um princípio
  novo); malkreide/socratic-method-skill (o limiar de três perguntas sem
  avanço e a proibição de perguntar e responder na mesma mensagem).
