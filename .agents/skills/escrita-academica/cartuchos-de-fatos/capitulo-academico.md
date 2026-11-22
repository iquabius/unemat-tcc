# Checagem adversarial: fatos e lógica do capítulo inteiro

Cartucho do registro "capítulo acadêmico em português" da skill
`checagem-de-fatos`: o `SKILL.md` dela diz o método sem registro
(postura, extração, vereditos, lotes, auditoria da cadeia, relatório,
passadas); este arquivo é a instância completa para o capítulo, com o que
só vale contra os PDFs das fontes, e se lê inteiro, sem o `SKILL.md`,
quando a tarefa é o capítulo. Mora em `cartuchos-de-fatos/` da
`escrita-academica`, que continua a dona do Modo 1 (feedback de
escrita), do Modo 4 (perguntas antes da frase), de
`perguntas-por-parte.md`, de `abnt.md` e de `estrutura-academica.md`,
citados abaixo. Até 2026-10-17 era `references/checagem-adversarial.md`
da `escrita-academica`, e até 2026-10-29,
`references/academic-chapter.md` da `fact-check`.

Base para ler um capítulo inteiro como quem procura o ponto fraco, antes
de um marco (versão entregue ao orientador, `v0.N`, depósito). A revisão
pelo `git diff` confere só as frases que mudaram; esta checagem lê também as que
ninguém tocou. O alvo são fatos, enquadramento e lógica: número errado,
página errada, atribuição trocada, fonte que não diz o que o texto diz,
contradição entre seções, salto causal, ressalva que falta. Estilo,
tom e escolha de palavras ficam com o Modo 1 da `escrita-academica` e as
outras referências dela.

Origem: a skill `fact-check` de `akitaonrails/my-skills`
(`fact-check/SKILL.md` e `fact-check/references/checker-prompt.md`
daquele repositório, homônima desta), lida em 2026-10-06. O repositório
não tem licença: daqui se aproveita o método, com redação própria. De lá
vêm a extração das afirmações com o trecho literal, os vereditos, a
escada de fontes, o mapa do argumento com a auditoria lógica, a fila do
que o autor decide e as duas passadas em sequência. O que muda está na
seção 10.

## Sumário
1. Postura
2. Extrair as afirmações
3. Escada de fontes
4. Vereditos
5. Subagentes por lote
6. Mapa do argumento e auditoria lógica
7. Perguntas e correções
8. Relatório
9. Duas passadas
10. O que não se trouxe do original

## 1. Postura

- **Nenhuma afirmação vale de saída**: ela só passa quando a fonte
  primária a confirma. A leitura é a de quem procura, na banca, o ponto
  fraco do trabalho.
- **Opinião, decisão e conclusão são do autor**, e a checagem não as
  muda. O fato que derruba a base de uma conclusão vai para ele, com a
  tensão dita, e a checagem para ali (seção 7).
- **Estilo fica de fora.** Frase longa, jargão e voz passiva só contam
  quando atrapalham o argumento, e aí como achado de lógica.
- **Nunca preencha de memória.** Fonte que ninguém leu não prova nada,
  nem a favor nem contra (“Nunca invente fontes”, `SKILL.md` da
  `escrita-academica`).

## 2. Extrair as afirmações

Quem extrai é o agente principal, sem subagente, lendo o capítulo inteiro
uma vez. Cada afirmação checável vira uma linha:

```json
{"id": "A01", "linha": "intro.org:42", "trecho": "trecho literal da frase",
 "categoria": "atribuição", "onde": "edwards2009, p. 926; acervo/edwards2009-coherent-reaction.pdf"}
```

Categorias:

- **número**: contagem, porcentagem, tamanho de amostra, resultado de
  medição;
- **data** e **nome**: ano, versão, grafia de autor, de ferramenta, de
  evento;
- **atribuição**: “X disse”, “X mostrou”, “segundo X”, citação direta ou
  paráfrase de uma fonte;
- **comparação**: “mais que”, “o primeiro”, “o único”, “ao contrário de”;
- **histórico**: sequência de acontecimentos, quem fez o quê antes;
- **técnico**: comportamento de linguagem, API, ferramenta, padrão;
- **generalização**: “é comum”, “a maioria”, “sempre”, “a literatura”,
  apresentadas como fato;
- **próprio trabalho**: o que o texto diz do próprio trabalho e se
  confere no repositório (quantos casos, quais tecnologias, que versão).

O campo `onde` diz por onde começar a conferência: a chave e a página
que o texto cita, o PDF da fonte, a entrada da matriz de fontes do
projeto, a documentação oficial, o arquivo do repositório. Ele orienta o
verificador e não prova nada.

Regras:

- Extraia **todas**: um capítulo de 2.500 palavras costuma dar de 20 a 50.
  Acima disso, agrupe os detalhes miúdos, sem perder o que a banca poderia
  usar contra o texto.
- Ordene por fonte e por tema, para que um lote leia o mesmo PDF.
- Grave a extração num arquivo, uma linha por afirmação, e conte por
  script (`wc -l`, `jq -s length`), nunca à mão: numa checagem, a conta à
  mão deu 73 e a extração tinha 81. O número do relatório e os lotes saem
  dessa conta.
- Da frase com opinião e fato, só o fato entra.
- Ficam de fora a decisão de método do autor, a opinião declarada como
  tal e a frase que anuncia a estrutura do texto.
- Afirmação que já está na matriz de fontes entra também. A matriz conta
  como pista: o verificador confere se a frase do texto ainda diz o que a
  matriz registra e se o trecho registrado a sustenta. Frase mudada desde
  a conferência se confere de novo.
- Junto, escreva o mapa do argumento (seção 6).

## 3. Escada de fontes

**Primária, a primeira a procurar:**

- o texto completo da fonte citada, em PDF, na página que o texto dá (a
  página da publicação, `abnt.md`);
- para fato sobre ferramenta ou linguagem: a especificação, a
  documentação oficial, as notas de versão, o código do repositório;
- para o próprio trabalho: o repositório e o histórico do git.

**Corroboração**, aceita quando a primária confirma ou quando falta a
primária para uma afirmação que não sustenta conclusão:

- outra publicação revisada por pares que traz o mesmo dado, com página;
- o resumo da fonte (campo `abstract` do `.bib`, `buscar_literatura.py
  doi`), só para o que o resumo afirma, nunca para página ou número que
  está no corpo;
- o que o mantenedor de um projeto publica sobre ele, em blog ou
  documentação.

**Não decidem sozinhas**: Wikipédia (o que serve são as citações dela,
lidas na primária), blog sem autoria reconhecida, fórum, Stack Overflow,
resumo gerado por IA. Quando só há isso para um fato, o veredito é **sem
fonte**. A memória do verificador não é degrau: a evidência de memória dá
**sem acesso**, como no motor.

Casos especiais:

- **“X disse” ou “X mostrou”**: confere-se no texto de X, e o de quem
  cita X não serve de prova; se só esse foi lido, a citação é de segunda
  mão (*apud*), e o texto diz isso.
- **Número**: confere-se na tabela ou na seção que o produziu; o artigo
  que o repete não basta.
- **Histórico**: o relato da época pesa mais que o escrito depois.
- **PDF que falta**: diga que falta. `buscar_literatura.py pdf <doi>`
  procura uma cópia aberta; sem ela, o veredito é **sem acesso**, com a
  nota “PDF ausente”, e nunca uma conferência fingida. A frase não ganha
  o marcador de **sem fonte** e fica nas Pendências até o PDF chegar.
- **Afirmação que sustenta uma conclusão**: pede duas fontes
  independentes, ou a primária lida pelo agente principal.

## 4. Vereditos

- **falso**: a primária diz outra coisa, ou não traz o que o texto
  atribui a ela.
- **impreciso**: o sentido se mantém, e um detalhe falha: página, ano,
  número, grafia, versão; o verbo diz mais que a fonte (“confirmaram” por
  “sugeriram”); a fonte fala de um grupo, e o texto, de todos.
- **enganoso**: as partes são verdadeiras, e o conjunto induz a erro: o
  texto deixa de fora a ressalva da própria fonte (amostra pequena, sem
  significância, outro contexto), trata um estudo como representativo ou
  escolhe o dado por conveniência.
- **sem fonte**: a busca foi feita, e nenhuma fonte aceitável sustenta a
  afirmação; ou a frase afirma um fato sem citar nada. A dúvida não vira
  **correto**.
- **sem acesso**: a fonte que decide é nomeada (o PDF citado, uma página
  que não abriu) e o verificador não a leu. Diz qual faltou e por quê.
  Não é **sem fonte**: não pede correção nem marcador e, numa
  divergência, não conta como veredito (SKILL.md do motor, etapa 3).
- **correto**: a primária confirma, ou a corroboração, onde a seção 3 a
  aceita.
- **fora do escopo**: a afirmação não se pode conferir; a extração já
  tira quase todas assim.

O trecho literal que decide acompanha o veredito, com a página ou a URL;
só **fora do escopo** dispensa o trecho.

## 5. Subagentes por lote

O agente principal extrai, audita a lógica e escreve o relatório; a
conferência de fonte vai para subagentes, cada um sem o histórico da
sessão.

- **Lote** de 4 a 8 afirmações que partilham a fonte ou o tema. Um
  subagente por lote, todos lançados na mesma mensagem para rodarem em
  paralelo.
- O subagente lê, não edita: nenhum arquivo do texto, da matriz ou do
  `.bib` muda pela mão dele.
- Na revisão conduzida pelo Codex, o leitor de cada lote é o Claude Opus
  em esforço alto, pela chamada da skill `revisao-de-texto`. Se faltar
  trecho ou o formato vier errado, repita o pedido ao mesmo revisor.
  Um subagente nativo do Codex recebe o mesmo lote de forma independente;
  o coordenador reconfere os achados no PDF.
- No fluxo conduzido pelo Claude, o perfil `revisor-de-texto` lê o lote
  em Opus com esforço alto e recebe de novo o pedido que ficou incompleto.
  Cada lote vai também ao Codex, na mesma mensagem, com o
  pedido abaixo depois do preâmbulo do motor (SKILL.md, "O segundo
  provedor: Codex"). A pasta dos PDFs costuma não ser repositório git:
  o comando leva `--skip-git-repo-check`. A divergência entre os dois
  se decide no PDF, e o que o PDF não decide vai para o autor.

Pedido ao subagente, a adaptar ao projeto (caminhos absolutos):

~~~markdown
Você confere os fatos de um trabalho acadêmico em português, com os olhos
do avaliador que procura descuido ou distorção das fontes. Nenhuma
afirmação vale até a fonte primária a confirmar. Estilo e opinião não
entram: o que se avalia é fato, enquadramento e lógica.

As {{N}} afirmações, cada uma com o trecho literal, a linha, a categoria
e por onde começar a procurar, o que não prova nada:
{{AFIRMACOES}}

Fontes: os PDFs estão em {{DIR_FONTES}}. Abra o arquivo e as páginas
indicadas pelo Read. Se o seu ambiente de leitura for o shell, use
`pdftotext -layout` e `pdfgrep -n`.
A página que vale é a impressa na publicação; diga também a do PDF quando
diferem. Procure primeiro no PDF da fonte citada, na documentação oficial
ou no repositório; depois, em outra publicação revisada ou no resumo, este
só para o que ele mesmo diz. Wikipédia, blog, fórum e resumo de IA não
decidem sozinhos: se só houver isso, o veredito é "sem fonte". Se a fonte
que decide não estiver ao seu alcance (o PDF falta ou não abre), o
veredito é "sem acesso", com a fonte nomeada, sem correção e sem o "sem
fonte"; não finja ter lido. O que você lembra de uma fonte que não abriu não é evidência: dá
"sem acesso".

Nunca envie a serviço externo (API, busca, formulário) o e-mail, o nome
ou outro dado pessoal do autor, mesmo que os ache no ambiente. Serviço
que exige e-mail não se usa: a API do Unpaywall, por exemplo.

Vereditos: falso, impreciso, enganoso, sem fonte, sem acesso, correto,
fora do escopo.

Saída: um bloco ```json com uma lista, um objeto por id, e depois dele
uma seção "## Leituras" com cada comando que você rodou e cada arquivo
que abriu, um por linha. O bloco:
{"id", "veredito", "trecho_afirmacao", "achado" (em português: o erro e o
que o prova), "evidencia": [{"fonte" (chave ou URL), "pagina", "nivel"
(primária|corroboração), "trecho" (literal, na língua da fonte)}],
"sustenta_conclusao" (true se o argumento depende dela),
"correcao_minima"}.

A correcao_minima traz só o dado certo (número, página, verbo, ressalva),
sem mudar a voz do autor. Quando o dado certo derruba uma premissa ou uma
conclusão, ela diz "DISCUTIR COM O AUTOR", o achado explica a tensão, e
não se propõe frase nova. Só "fora do escopo" vai sem evidência.
~~~

## 6. Mapa do argumento e auditoria lógica

O agente principal faz esta parte sem web e sem subagente, enquanto os
lotes rodam.

**Mapa.** Escreva a cadeia que o capítulo sustenta numa linha. Na
introdução: problema → justificativa (porquê, relevância, originalidade)
→ pergunta → objetivos → método → limitações. Em outro capítulo: a parte
da pergunta a que ele serve → as afirmações → a conclusão parcial; no
trabalho todo, a cadeia de `estrutura-academica.md`. Para cada elo, os ids
das afirmações em que se apoia e as premissas que o texto não diz.

**Auditoria**, de quem procura a falha:

- **contradição**: duas seções, ou dois capítulos, afirmam coisas
  incompatíveis (um número de casos, uma data, um termo em dois sentidos,
  contra o glossário do projeto);
- **dado escolhido por conveniência**: a evidência sustenta só parte da
  conclusão, ou um estudo responde por uma área inteira;
- **salto causal**: “A, portanto B”, e falta o passo entre um e outro;
- **ressalva que falta**: a afirmação verdadeira muda de sentido sem a
  condição que a acompanha, inclusive a dita pela própria fonte;
- **premissa não dita**: o que o leitor precisa aceitar para seguir; se
  ela for checável, vira afirmação extraída;
- **elo sem apoio**: um elo da cadeia que nenhuma afirmação sustenta, um
  objetivo sem etapa de método, uma limitação que desmente um objetivo.

Salto causal, premissa não dita e elo sem apoio não viram correção do
agente: a frase que falta é um elo do argumento, e quem a escreve é o
autor, depois de uma pergunta socrática (seção 7). Contradição vira
pergunta de decisão; dado escolhido por conveniência e ressalva que
falta, quando a fonte os mostra, viram correção de sentido com o trecho
dela.

**Cruzamento.** O mapa e o `sustenta_conclusao` dos lotes mostram de que
afirmações as conclusões dependem; a que não saiu **correto** entra na
fila “Para o autor decidir” do relatório.

## 7. Perguntas e correções

As perguntas vêm antes das correções. O que o autor escreve ou decide
respondendo entra no texto primeiro, e as correções do agente vão por
cima, para o `git diff` separar uma coisa da outra.

**Socráticas, nas duas passadas**, para salto causal, premissa não dita
e elo sem apoio. Seguem o Modo 4 da `escrita-academica` e
`perguntas-por-parte.md`, sem que o autor precise pedir o modo, e só
para esses achados: uma pergunta por mensagem, numerada (“Lógica, 1/3”),
com o princípio e a fonte dele, e as palavras do texto a que se refere,
com a linha. Nenhuma frase proposta, nenhuma pergunta que traga a
resposta. O autor escreve o elo; a frase dele, se cita fonte, passa pela
conferência da regra de revisão. Exemplo:

> Lógica, 1/2 (Booth et al.: a pergunta responde ao problema). O
> problema, na linha 12, diz que a coordenação por *callbacks* é difícil
> de manter; a pergunta, na linha 40, compara três notações. O que liga
> uma coisa à outra para quem lê só essas duas frases?

**De informação e de decisão, só na passada 2** (seção 9), uma por uma
ou em grupos relacionados (as do mesmo parágrafo ou do mesmo elo da
cadeia), e não numa mensagem só, com todas numeradas. Cada opção vai com
o texto inteiro que ela deixa e a troca marcada, no formato de
alternativas do projeto quando ele tiver um:

- **informação**, para a afirmação sem fonte: de onde ela veio (uma
  fonte lida, a documentação de uma ferramenta, a experiência do autor),
  antes do marcador. Fonte lida se confere no PDF; experiência vira
  posição do autor, dita como tal; nada, o marcador;
- **decisão**, com as alternativas e o que cada uma pede, para o
  enganoso, a contradição e o achado que reabre uma correção aprovada na
  passada 1. “Manter como está” é sempre uma das alternativas, porque o
  autor já aprovou esse texto uma vez. Exemplo, uma decisão sozinha
  (~~riscado~~ sai; **[+ texto]** entra):

> Decisão, §3, linha 18. A frase diz que a análise “concluiu”; o trecho
> da fonte diz *indicated* e remete a outra referência: a citação é de
> segunda mão.
>
> > A análise de Lima (2019, p. 7) concluiu que a coordenação por
> > *callbacks* dobra o tempo de manutenção.
>
> **Opção A: manter a fonte, com *apud*.**
>
> > A análise de ~~Lima (2019, p. 7)~~ **[+ Ramos (2015 *apud* Lima,
> > 2019, p. 7)]** concluiu que a coordenação por *callbacks* dobra o
> > tempo de manutenção.
>
> Não pede fonte nova; o texto diz que não leu Ramos.
>
> **Opção B: citar a referência original direto.**
>
> > A análise de ~~Lima (2019, p. 7)~~ **[+ Ramos (2015, p. N)]**
> > concluiu que a coordenação por *callbacks* dobra o tempo de
> > manutenção.
>
> Pede o PDF de Ramos, o verbo e a página conferidos nele; até lá, `p. N`
> fica como marcador.
>
> **Opção C: manter a fonte e trocar o verbo.**
>
> > A análise de Lima (2019, p. 7) ~~concluiu~~ **[+ indicou]** que a
> > coordenação por *callbacks* dobra o tempo de manutenção.
>
> Não pede fonte nova; o verbo fica com a força da fonte, e a citação
> segue de segunda mão sem o *apud*.
>
> **Opção D: manter como está.**
>
> > A análise de Lima (2019, p. 7) concluiu que a coordenação por
> > *callbacks* dobra o tempo de manutenção.
>
> Não pede nada; fica o texto que o autor aprovou na passada 1, com a
> citação de segunda mão sem o *apud* e o verbo mais forte que a fonte.

Correção da passada 2 que desfaz ou refaz uma correção da passada 1
nunca entra direto no `git diff`: o texto está oscilando, e quem para a
oscilação é o autor.

As correções seguem a regra de revisão do projeto. Onde o projeto revisa
as correções do agente no `git diff` (porta aberta), elas entram por cima do
texto, nas duas classes de lá. Onde ele commita a passada por grupo de
correções (as do mesmo parágrafo, do mesmo elo ou do grupo de perguntas
em que o autor as decidiu), elas entram de uma vez dentro de cada grupo,
e o grupo seguinte só depois do commit do anterior; onde não, de uma vez
na passada inteira. As duas classes:

- **mecânicas**: página, ano, grafia, chave, link, uma linha cada;
- **de sentido**: verbo de força, ressalva, fonte trocada, contradição
  desfeita, frase reescrita; cada uma com o motivo, o veredito e o trecho
  da fonte.

Onde o projeto não diz, o relatório lista as correções e oferece aplicar
(Modo 1 da `escrita-academica`, passo 6).

Em qualquer caso:

- **Conferir antes de entrar.** Correção que só o subagente leu não entra:
  o agente principal abre o PDF, acha o trecho e a página e só então
  aplica, registrando a conferência onde o projeto registra as fontes.
- **Sem fonte não some.** A frase ganha o marcador (`p. N`, “precisa de
  fonte”) e o aviso ao autor; cortar ou manter é decisão dele.
- **O autor decide antes** a afirmação que sustenta uma conclusão e caiu,
  a correção que derruba uma premissa e a que tira um elo da cadeia: uma
  por mensagem, com a tensão e as alternativas, sem frase nova pronta.
- **Correção mínima.** Só o fato muda; a voz e a posição do autor ficam.
  A correção que mexe numa conclusão vai para a fila do autor.

## 8. Relatório

Escreva-o num arquivo fora do git (no projeto, onde ele guarda anotações
de trabalho) e mostre o resumo na conversa. Trechos na língua do texto.

```markdown
# Checagem adversarial: <capítulo>, passada <1|2>

Commit lido: <hash>. Data: AAAA-MM-DD. Afirmações: N, em L lotes.
Vereditos: falso n, impreciso n, enganoso n, sem fonte n, sem acesso n,
correto n.
Lógica: n achados.

## Para o autor decidir
Afirmação que sustenta conclusão e caiu, ou correção que derruba premissa
ou tira elo. Por item: linha, trecho, veredito, evidência, o elo afetado,
a tensão e as alternativas. Nenhuma frase nova.

## Correções
Ordem: falso, impreciso, enganoso, lógica. Por item:
- `arquivo:linha` — “trecho” → veredito
  Evidência: chave, p. N, “trecho da fonte” (primária|corroboração),
  conferido pelo agente principal: sim|não
  Correção: a mínima, e a classe (mecânica|de sentido)

## Perguntas
As socráticas feitas e o que o autor escreveu, com a linha; na passada 2,
as de informação e de decisão, com a resposta de cada uma.

## Sem fonte
Por item: linha, trecho, o que se buscou, o marcador posto.

## Mapa do argumento
A cadeia, os ids por elo, as premissas não ditas.

## Pendências
PDF ausente e cada afirmação sem acesso, com a fonte que faltou; lote
que falhou; o que ficou para a passada seguinte.
```

Na segunda passada, o relatório abre com a seção “Correções da passada 1”:
cada correção aprovada e se ela está no texto lido.

## 9. Duas passadas

Duas passadas, uma depois da outra:

1. **Passada 1**: extração, lotes, auditoria, relatório, correções.
2. O autor revisa as correções e aprova (no projeto que commita só depois
   da aprovação, os commits da passada marcam esse ponto: um só, ou um
   por grupo de correções). A fila “Para o autor decidir”
   precisa estar resolvida: a passada 2 lê o texto corrigido, e uma
   decisão pendente deixa esse texto indefinido. Reserve tempo para
   isso no plano: a decisão do autor e a resposta à pergunta de lógica
   podem pedir fonte nova, a buscar, ler e conferir no PDF, como a
   alternativa (b) do exemplo da seção 7. Numa checagem, oito decisões e
   três perguntas de lógica levaram cerca de 19 horas.
3. **Passada 2**, sem o histórico da primeira: a extração se refaz sobre
   o texto corrigido (os trechos mudaram), com ids novos, e os subagentes são
   novos e não recebem o relatório da primeira, para não herdarem os
   pontos cegos dela. Se puder, rode-a noutra sessão. Em cada lote, um
   novo leitor do Claude em Opus com esforço alto e um novo leitor do
   Codex seguem a distribuição da seção 5. O agente principal usa a lista
   das correções aprovadas só para conferir se elas estão no texto.

A passada 2 procura o que escapou à primeira e os defeitos que as
correções trouxeram. As correções mecânicas e os achados factuais novos
seguem a seção 7, como na primeira. Antes de aplicar, porém, ela pergunta (seção 7):
a afirmação sem fonte, o enganoso, a contradição e o que reabre a
passada 1. Ali perguntar compensa e na primeira não: os fatos grosseiros
já saíram, o que sobra é pouco e é julgamento, onde o verificador mais
erra, e cada correção de sentido reabre um texto que o autor já
aprovou.

Sobre o texto ainda sem as correções, a segunda só repetiria achados da
primeira.

## 10. O que não se trouxe do original

- **Aplicar sozinho e cortar.** No original, a primeira passada aplica
  sem aprovação as correções que não tocam as conclusões e pode cortar a
  frase que não acha fonte. Aqui, a frase sem fonte ganha o marcador, a
  correção se confere no PDF antes de entrar e tudo passa pela aprovação
  do autor.
- **A web como primária.** O original confere textos de opinião contra a
  web. Num trabalho acadêmico, a primária é o texto completo da fonte
  citada, e a web serve para fato sobre ferramenta ou para achar o PDF.
- **Os scripts multi-CLI**, a escolha entre agentes de linha de comando
  de vários fornecedores e o relatório de custo por lote. A distribuição
  dos lotes segue a seção 5: cada provedor faz uma leitura independente.
  O Cursor Agent, que o original não cobre, e o relatório
  de custo ficam de fora até haver uso para eles.
- **A segunda passada que pergunta antes de tudo.** No original, a
  primeira passada aplica sem aprovação o que não toca as conclusões e
  segue direto para a segunda, que entrega o relatório e só corrige o
  que o autor confirmar. Aqui, a segunda só começa depois da aprovação
  da primeira, aplica no `git diff` o que é fato e pergunta antes só o que é
  julgamento (seção 9). A pergunta socrática sobre a lógica, nas duas
  passadas, não vem do original.
