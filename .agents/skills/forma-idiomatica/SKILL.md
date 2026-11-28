---
name: forma-idiomatica
description: Investiga a forma idiomática de implementar uma interface nas fontes da tecnologia e revisa o código pela lente de um especialista. Use para buscar exemplos oficiais ou decidir como uma construção costuma ser escrita em cada tecnologia.
---

# Forma idiomática: as fontes em ordem fixa e a lente do especialista

Busca, para cada tecnologia de interfaces-graficas/, a forma idiomática de uma implementação ou de uma versão nova nas fontes numa ordem fixa (documentação oficial da versão fixada; exemplos oficiais, 7GUIs, TodoMVC e Component Party; texto do time da tecnologia; autor reconhecido, com o motivo), registra cada achado com o link, a data, a licença e o que ele valida, e revisa o código pela lente de um especialista na tecnologia, devolvendo ao autor o que se afasta da forma idiomática para ele decidir. Use sempre que for implementar ou mudar uma interface e precisar saber como a tecnologia escreve aquilo, perguntar "isto é o jeito do React (do Solid, do Lit, do Web Component, do Effect, do RxJS)?", procurar uma implementação de referência, conferir se o código do agente segue a documentação ou revisar uma implementação ou uma versão nova da rodada "como um especialista" — mesmo que o pedido não diga "idiomático", como "o Solid faria assim?", "acha um exemplo oficial disso" ou "passa a lente no Placar do React". Não use para avaliar o código pelas Dimensões Cognitivas (avaliacao-pelas-dcs), para revisar a saída do `git diff` de um ramo (revisao-rigorosa) nem para escrever a frase do texto (revisao-de-texto).

Por que existe: o código das implementações comparadas é escrito por
agentes de IA (o do autor fica congelado em `autorais/`), e o
caminho de um agente não é o de um programador humano. Sem freio, ele
escreve o que o modelo de linguagem acha provável, e não o que a
tecnologia ensina; a comparação pelas DCs mediria então o agente, e não
a notação. Em 10/11/2026, o autor decidiu quatro camadas contra esse
viés:

1. a viscosidade se mede na mesma mudança feita dos dois lados
   (ADR 0050): a de repetição, na saída do `git diff`, e a de efeito
   dominó, no registro das edições na ordem em que se fizeram; o resto
   do caminho do agente fica como achado, e não como medida;
2. a receita escrita antes de cada mudança, igual em todas as
   tecnologias (Green e Petre 1996, p. 162), regra de
   `interfaces-graficas/AGENTS.md`;
3. **esta skill**: as fontes da forma idiomática numa ordem fixa, a
   busca nelas e a lente do especialista;
4. a reimplementação do autor, sem ver o código do agente, numa amostra
   (tarefa tcc-dnl1).

Leia antes o `GLOSSARY.md` (tecnologia, modelo de programação, notação,
núcleo, rodada) e use os termos dele, e o
`interfaces-graficas/AGENTS.md`, que diz quais tecnologias estão no
núcleo e a forma de cada implementação e, depois da
tarefa tcc-q6zr, a receita e o registro por pasta.

Referência desta skill:

- `references/fontes-por-tecnologia.md`: por tecnologia, onde começa
  cada nível da ordem e o que conferir na versão. Leia a seção da
  tecnologia antes da busca.

## A ordem das fontes

A forma idiomática de uma construção vem da primeira fonte da lista que
a mostra; uma fonte de nível mais baixo só entra quando as de cima
calam, e nunca contra elas.

1. **A documentação oficial da versão fixada** no `package.json` da
   implementação (a versão resolvida está no
   `interfaces-graficas/package-lock.json`): react.dev,
   docs.solidjs.com, lit.dev, o MDN e a especificação HTML para o Web
   Component, effect.website, rxjs.dev. A página tem de valer para a
   versão maior instalada; se o site já documenta outra, use a
   documentação daquela versão ou diga que ela não existe.
2. **Os exemplos oficiais e os repositórios dos mantenedores**, e as
   implementações públicas das tarefas adaptadas: o 7GUIs
   (eugenkiss.github.io/7guis), o TodoMVC (todomvc.com) e o Component
   Party (component-party.dev). Os três projetos não são de uma
   tecnologia só, e o exemplo é de quem o mandou ao projeto, do time
   da tecnologia ou não: diga quem o escreveu e para que versão.
3. **O texto de alguém do time da tecnologia**: o blog oficial, a
   palestra, a resposta numa *issue* ou numa discussão do repositório.
   No Web Component, o time é o da plataforma: os editores das
   especificações do WHATWG e os engenheiros dos navegadores que
   discutem nos repositórios delas, como os do Chromium na whatwg/html.
4. **Na falta das três, um autor reconhecido pela comunidade da
   tecnologia**, com o motivo do reconhecimento dito no registro
   (mantém uma biblioteca do ecossistema, escreveu o livro de
   referência). A posição no Google, as estrelas e os votos não são
   critério, porque medem a popularidade, e não a correção.

O código-fonte da biblioteca em `node_modules/` diz o que a API faz, e
não como se escreve com ela: serve para conferir a semântica, com
`arquivo:linha`, e não para dizer a forma idiomática.

Uma pergunta de modelo de linguagem, deste agente ou de outro, não é
fonte. O que o agente "sabe" da tecnologia é justamente o viés que a
skill combate: toda forma que ele propuser precisa de uma fonte da
lista, ou fica marcada "sem fonte".

## 1. A pergunta e a versão

Escreva a pergunta concreta antes de buscar: a construção (o estado, o
derivado, o evento, a limpeza ao sair da tela, a montagem, a
orquestração de uma tarefa assíncrona), a interface e a tecnologia. "Como
o Solid cancela a requisição anterior quando chega uma nova?" se busca;
"como fazer o Login no Solid" não.

Anote a versão fixada (o `package.json` da pasta) e a resolvida (o
`package-lock.json`). Biblioteca ainda sem pasta, como o Effect e o
RxJS da terceira rodada antes da implementação: a versão que a tarefa
ou o protótipo fixou, e o aviso de que ela pode mudar.

## 2. A busca, nível por nível

Percorra os níveis em ordem e pare no primeiro que responde. Para cada
fonte lida, guarde:

- o link exato (a página e a âncora, ou o arquivo e a linha no
  repositório, num *permalink* com o sha);
- a data da leitura;
- a licença do exemplo ou do texto (a do repositório, ou "sem licença
  declarada"), porque decide se o trecho pode ir ao repositório ou só
  o link; no MDN, a prosa está em CC-BY-SA 2.5 ou posterior, e o
  exemplo de código, em CC0 ou MIT, sem como saber qual (página de
  atribuição do MDN), e a entrada que valida uma forma tirada de um
  exemplo dá as duas;
- o que ela valida, numa frase: a construção e a forma que ela mostra;
- a versão para a qual foi escrita, quando a fonte a diz.

Leia a fonte, e não o resumo de um buscador ou de outro agente. O
levantamento dos candidatos pode ir a um subagente ou ao segundo
provedor (a regra de onde vão as tarefas secundárias é das instruções
globais do agente), mas cada achado se confere na própria fonte antes
de entrar no registro.

Quando as fontes divergem entre si no mesmo nível (dois exemplos
oficiais com formas diferentes), registre as duas e devolva a escolha ao
autor; não escolha pela que se parece com o código já escrito.

## 3. O registro

Cada achado vai ao `README.org` da pasta da implementação ou da versão
que ele valida, ao lado do código, na forma que o
`interfaces-graficas/AGENTS.md` dá ao registro por pasta. Se a regra
ainda não estiver lá, ou a pasta ainda não existir, não invente a
forma: guarde os achados num arquivo em
`tmp/pesquisas/AAAA-MM-DD-forma-idiomatica-<interface>/` e diga ao autor
onde estão.

O `README.org` de cada pasta é o registro, e o cruzamento entre as
pastas (que pasta segue qual exemplo) sai das fontes dele, de duas
formas. A mesma URL nas fontes de duas pastas diz que as duas têm uma
fonte em comum, e o que cada uma segue dela está no que a fonte valida
ali. A remissão pelo caminho às fontes de outra pasta diz o
mesmo sem repetir a URL: a fonte fica com o link no `README.org` da
outra pasta, e a remissão nomeia as fontes que valem, como "As fontes
do MDN do =../web-component/README.org= (o =tabindex=, o
=KeyboardEvent.key=, o =aria-hidden= e o =focus()=) valem aqui", no Lit
e no Solid do Placar ao Vivo. Quem cruza as pastas busca a URL e também
o caminho do `README.org` da outra pasta. A busca pelo caminho dá
candidatas, porque o caminho aparece também em remissões que não são
de fontes, como a do registro de uma mudança feita antes na outra pasta
ou a do que ficou para o autor confirmar; só conta como cruzamento o
item que nomeia fontes da outra pasta, também quando o nome da fonte
fica numa linha antes da do caminho.
Nenhuma nota à parte repete esse cruzamento; a
`docs/implementacoes-de-referencia.md` guarda só o quadro da seleção do
jogo no Placar ao Vivo (tcc-n2nx) e não recebe entradas novas.

O registro descreve a fonte; não diz se o código está certo. Isso é da
seção "A lente do especialista".

## 4. A lente do especialista

A lente lê a implementação ou a versão nova como um especialista na
tecnologia leria, contra os achados do registro, e aponta onde o código
se afasta da forma idiomática. Uma tecnologia por vez, porque a forma
de uma não é a régua da outra.

Cada achado da lente é um cartão:

```
### <tecnologia>: <a construção, em poucas palavras>

- Código: `<arquivo>:<linha>`, no commit <sha>
- Fonte: <link>, nível <1 a 4>, lida em <DD/MM/AAAA>
- O que a fonte mostra: <a forma, numa frase>
- O que o código faz: <a forma, numa frase>
- Efeito na comparação: <o que muda se o código seguir a fonte: o
  tamanho, o lugar da coordenação, o teste; ou "nenhum">
- Para o autor decidir: <a pergunta>
```

A lente não corrige o código nem escolhe por ele: o autor decide, e a
mudança, se houver, segue a receita e o ciclo do
`interfaces-graficas/AGENTS.md`. A fonte não passa por cima do contrato
de responsabilidades comum (ADRs 0048 e 0050): onde a forma da fonte o
quebraria, vale o contrato, e o cartão diz a forma recusada. Um
afastamento pode também ser de propósito, como a forma que um ADR ou o
`interfaces-graficas/AGENTS.md` fixou para uma tecnologia (o
`createElement` das partes repetidas no Web Component, ADR 0037; a
ponte do React e do Solid ao RxJS e a do Web Component ao Effect, no
`interfaces-graficas/AGENTS.md`): nesse caso, o cartão cita a decisão e
pergunta só se ela ainda vale.

A lente fala de forma idiomática, e não das Dimensões Cognitivas. Ela
não diz se a notação facilita ou dificulta, nem qual tecnologia se sai
melhor: a avaliação é do autor (skill `avaliacao-pelas-dcs`), e o
cartão que antecipasse uma posição por DC ancoraria a leitura dele.
Também não mede a viscosidade: a medida é a saída do `git diff`, na
de repetição, e o registro das edições, na de efeito dominó (ADR
0050), e o que a lente achar sobre o caminho do agente é achado.

A lente roda sobre o código commitado e diz o sha; o código ainda na
árvore de trabalho não tem sha para citar.

## Ressalva: a lente é de IA

A lente é de um agente de IA, e não do especialista humano por
tecnologia, uma das alternativas que a pauta da orientação listava
contra o avaliador único (Nanz et al. 2013); em 19/11/2026, o autor
deixou a limitação como está, sem revisão externa (tcc-y4q, nota da
data). Ela não mitiga o avaliador único e vai à declaração de uso de
IA, o Apêndice B (tcc-r05g). A única camada com
um programador humano é a reimplementação do autor (tcc-dnl1). Diga
isso no relatório da lente, numa linha, para que nenhum leitor do
registro a tome por revisão de especialista.

## O que a skill entrega

- Busca: os achados, nível por nível, gravados no registro da seção "O
  registro", e a lista do que ficou sem fonte.
- Lente: os cartões, agrupados por tecnologia, com o sha
  lido, a linha da ressalva e a lista das construções em que o código
  segue a fonte (sem cartão, uma linha cada), para o autor ver que a
  lente as olhou.

Nenhum dos dois decide pelo autor. O que ele decidir vira mudança pela
receita, ADR pela skill `adr` ou tarefa no `bd`.
