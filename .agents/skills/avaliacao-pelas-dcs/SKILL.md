---
name: avaliacao-pelas-dcs
description: Planeja a leitura de cada interface pelas Dimensões Cognitivas, prepara o guia de leitura das implementações antes da análise do autor e revisa as posições que ele ditou. Use para pré-análise, leitura por dimensão, tabela-síntese e o quadrado do React e do Solid.
---

# Avaliação pelas DCs: plano, guia de leitura e revisão

Planeja, pré-analisa e revisa a avaliação do TCC pelas 14 Dimensões Cognitivas (DCs), numa leitura só, interface por interface — o plano da leitura de uma interface, o guia de leitura do código por DC, factual e sem conclusão, que o agente entrega antes de o autor ler, e a revisão da análise que o autor ditou (Wispr Flow), conferida contra os trechos e as armadilhas, com a origem de cada posição registrada. Use sempre que for avaliar, analisar, pré-analisar ou ler pelas DCs uma implementação de interfaces-graficas/ como código pronto, preparar a leitura de uma tecnologia que o autor conhece pouco (o Web Component), revisar uma posição por DC, preencher a tabela-síntese ou dizer se a diferença entre o React e o Solid fica mantida, ampliada, reduzida, anulada, invertida ou surgida de um lado a outro do quadrado — mesmo que o pedido não diga "DC", como "vamos ler a Reserva de Passagem no Web Component", "o que olhar na viscosidade do Placar ao Vivo" ou "confere minha análise da Reserva". Não use para escrever ou revisar a frase do texto (revisao-de-texto) nem para implementar uma das interfaces.

Por que existe: desde 11/10/2026, a avaliação percorre as 14 DCs (ADR
0017), e, desde 06/12/2026, numa leitura só, sem rodadas: as 26
implementações do núcleo (ADR 0013) se leem como código pronto, por
interface (ADR 0029). O autor conhece pouco o Web Component, a ponta do
núcleo sem biblioteca. A avaliação é
analítica, feita pelo autor
(`GLOSSARY.md`, verbete Avaliação): a conclusão é dele. O agente prepara a
leitura e revisa depois, em duas etapas (decisão do autor de 13/10/2026,
tcc-4a9): o guia de leitura vem antes e não toma posição, para não
ancorar a conclusão; a revisão vem depois e confere o que o autor disse.

Leia antes o `GLOSSARY.md` (modelo de programação, notação, sinal
escrito, montagem da tela, modelo de componente, interface,
implementação, núcleo, passo, posição, adequação à atividade) e use os
termos dele. As fontes do procedimento, com trecho e página, estão em
`docs/metodo-da-avaliacao.md`, seções "As 14 DCs canônicas" e "Como as
fontes aplicaram as DCs a código, e as armadilhas". O histórico do
procedimento, com o desenho anterior a 06/12/2026, fica nessa nota, em
`docs/duas-comparacoes.md` e nos ADRs 0017, 0029 e 0050; esta skill
diz só o que vale.

Referências desta skill:

- `references/dcs.md`: as 14 DCs, uma ficha cada: a pergunta ou a
  definição, o sinal escrito a procurar, o balde em que ele costuma
  estar, as armadilhas; a atividade, numa seção própria.
  Leia a ficha de cada DC antes de escrever a seção dela.
- `references/tecnologias.md`: o mapa de partida de onde cada
  tecnologia escreve o estado, o derivado, o evento, a tela e a limpeza;
  nas colunas novas, a forma do passo, a conferir no código. Leia a
  seção de cada tecnologia da interface antes do guia.
- `references/formatos.md`: os modelos do plano, do guia e da revisão.

Onde uma delas divergir desta página, vale esta.

## As regras que valem em todos os passos

1. **A conclusão é do autor.** O guia descreve o que o código faz e onde;
   não diz se a notação facilita ou dificulta, nem qual tecnologia se sai
   melhor. A revisão aponta e pergunta; não reescreve a conclusão. Assim o
   autor não lê a conclusão do agente antes da própria (ancoragem), e a
   declaração de uso de IA (tcc-gjw) pode dizer que a avaliação é dele.
   Vale para as duas camadas da síntese (`texto/comparacao.org`, "Por
   isso, a síntese tem duas camadas"): a posição de cada modelo de
   programação em cada DC, que vai à tabela-síntese, e a adequação à
   atividade, o que essa posição facilita ou dificulta numa atividade,
   fora dela. O guia não antecipa nenhuma das duas.
2. **Sinal escrito.** Uma diferença entre modelos de programação só conta
   numa DC quando se aponta o sinal escrito na notação, com `arquivo:linha`
   (ADR 0021, a partir de Green e Petre 1996, p. 150). Diferença de
   comportamento, de desempenho ou de mecanismo interno sem marca no código
   não é sinal.
3. **Tudo com o commit lido.** Plano, guia e revisão dizem o sha de
   `interfaces-graficas/` que leram; trecho sem `arquivo:linha` não entra.
4. **O que não vem do código vem da documentação ou da execução.** A
   semântica de uma API, da documentação oficial, com a página e a data da
   leitura; o que o compilador, o teste ou a tela mostram, com o comando e
   a saída (o `tsc` ou o compilador da tecnologia numa cópia fora de
   `interfaces-graficas/`, no `tmp/` ou no diretório temporário da sessão,
   um esquecimento por vez; nunca no código de `interfaces-graficas/`). O
   resto fica marcado "a conferir". Não explique uma API de memória ao
   autor.
5. **Registro versionado em `docs/avaliacao/<interface>/`**, com o
   nome da pasta da interface em `interfaces-graficas/`
   (`reserva-de-passagem`, `placar-ao-vivo`): `plano.md`, `guia.md`,
   `revisao.md` (decisão do autor de 13/10/2026; a pasta por interface,
   de 07/12/2026). Cada um entra num commit
   próprio no ramo principal, no checkout principal, assim que é entregue: o
   guia antes do ditado do autor, a revisão depois, para que o histórico
   mostre o que o agente entregou antes da leitura do autor. São notas de
   `docs/`, e não código, e o commit nomeia os arquivos
   (`git commit -- <arquivos>`). O que vai para o texto passa pela porta
   fechada e pela `revisao-de-texto`; o achado de implementação segue
   `interfaces-graficas/AGENTS.md`, seção "O registro por pasta:
   `README.org`": o que vale para mais de uma pasta vai a
   `docs/achados-das-implementacoes.md`, com a data e o commit, e o
   `README.org` de cada pasta aponta para a entrada; o resto, ao
   `README.org` da pasta.
6. **Interface fora da análise**, usada para calibrar a leitura: os
   mesmos passos, com os arquivos em
   `tmp/pesquisas/AAAA-MM-DD-calibracao-<interface>/`, sem commit e sem
   ir para o texto. São dois grupos, pelo commit que as tirou:
   - a Lista, o Carrinho, o Quadro e o conversor de moedas, que
     saíram do repositório em 25/10/2026, com a pasta
     `fora-da-analise/`: o código está no commit anterior ao que a
     tirou (o comando que o acha está em `interfaces-graficas/AGENTS.md`,
     seção "Autorais e o que sai da análise"), e para executar (regra 4) use o commit anterior ao
     movimento de cada pasta, pelo `README.org` de lá, "Rodar". A
     especificação é o `README.org` da interface, e, no Quadro e no
     conversor, o `spec.md` ao lado dele;
   - a Busca com Sugestões e o Desenhador de Círculos, que saíram da
     análise em 09/11/2026 e do repositório em 10/11/2026: o código, o
     `README.org` e a especificação em `openspec/specs/<interface>/`
     estão no commit anterior a f69051e3d ("Tira do repositório a
     Busca com Sugestões e o Desenhador de Círculos"), e para executar
     use os comandos de `interfaces-graficas/AGENTS.md` desse commit.
7. **Celular.** O autor lê o guia e dita no celular: títulos curtos, uma
   DC por seção, listas em vez de tabelas largas, trechos de código curtos
   (até umas 8 linhas, com a linha de começo).

## 1. Plano da leitura

Entrada: a interface. Saída: `plano.md` (modelo em
`references/formatos.md`).

1. `bd ready` e a tarefa do bd da leitura da interface; o sha do ramo
   principal que se lê.
2. **Implementações.** Todas as do núcleo (ADRs 0013 e 0029), em
   `interfaces-graficas/<interface>/nucleo/`, como código pronto: o Web
   Component, o Lit, o React e o Solid, com a orquestração por
   atribuição, nas quatro interfaces; e, na Reserva de Passagem e no
   Placar ao Vivo, as cinco colunas novas, o React com `useReducer`
   (`react-reducer/`), o React com RxJS (`react-rxjs/`), o Solid com
   mensagem (`solid-reducer/`), o Solid com RxJS (`solid-rxjs/`) e o
   React com derivados no RxJS (`react-rxjs-derivados/`): quatro
   implementações no Contador e na Planilha, nove em cada uma das outras
   duas, 26 ao todo. Se o prazo apertar, sai o Solid por atribuição nas
   quatro interfaces, corte fixado antes da análise (ADR 0029): o plano
   diz se o corte vale, e o texto declara até onde cada leitura foi, com
   a célula atribuição × granular sem código e o quadrado sem o lado da
   atribuição. Cada coluna nova se lê inteira, como as outras, e não
   pela saída do `git diff` contra a de origem: o passo é o jeito de
   construí-la, e não o que a análise lê (ADR 0029;
   `docs/duas-comparacoes.md`, seção "Como cada comparação se mostra no
   texto"). O trabalho fica no núcleo, sem entorno: o Cycle.js, que
   partiria do React com derivados no RxJS, foi aos trabalhos futuros
   (ADR 0042). O que está em `reserva/`, quando houver, não se lê. Para
   cada uma, os arquivos da notação e os que ficam fora (domínio,
   estilo, testes, configuração), pelo `references/tecnologias.md`, e o
   `README.org` da pasta, quando houver, que fica fora da notação e o
   guia lê (passo 2). As escolhas de projeto que qualquer tecnologia
   aceita ficam iguais antes da leitura, pelo contrato de
   responsabilidades da interface
   (`interfaces-graficas/openspec/specs/<interface>/contrato.md`, ADR
   0048), mantido nos passos que construíram as colunas novas. O plano
   lista a seção "Declarado", quando houver, a diferença que o contrato
   deixa entre as tecnologias e que o texto declara, e o guia a cita
   como fato de outro lugar na DC em que ela aparece.
3. **Atividade** (Blackwell e Green 2003, tabela 5.1, p. 113), que
   nunca diz quais DCs ler: as 14 DCs se percorrem em toda
   implementação, sem seleção prévia por perfil de atividade (ADR 0017,
   decisão do autor de 24/10/2026), e a atividade serve só à adequação
   à atividade (`references/dcs.md`, "Atividade"). As três
   atividades, a procura de um ponto determinado, a compreensão
   exploratória e a modificação, se leem todas no código pronto, sem
   mudança feita nele (ADRs 0014 e 0029). Só a modificação tem perfil publicado
   (Green e Blackwell 1998, fig. 19, p. 42, que Blackwell e Green 2003,
   p. 118, chamam de "tentative"), com a viscosidade só na face de
   repetição (ADRs 0014 e 0050); na procura e na compreensão, o
   critério é do trabalho, declarado no plano e só em três DCs, as
   dependências ocultas, a visibilidade e a expressividade de papel. O
   plano diz de onde vem o perfil ou o critério de cada atividade, que
   a adequação à atividade cita. O leitor procura onde o código escreve
   cada exigência de coordenação da interface (especificação em
   `interfaces-graficas/openspec/specs/<interface>/spec.md`) e entende
   como as partes se ligam.
   - **Viscosidade**: se conta pela repetição no código pronto, em
     quantos lugares uma mesma decisão aparece no código escrito de cada
     implementação, só na face de repetição; o efeito dominó fica sem
     leitura, declarado, e vai aos trabalhos futuros (ADR 0050). O plano
     fixa, antes da leitura, o que conta como uma mesma decisão na
     interface, a mesma em todas as implementações dela, e o padrão do
     ast-grep que a acha, quando ela é uma forma do código (passo 2, "A
     contagem de uma forma do código"): a mesma decisão em todas deixa
     as contagens comparáveis, e o padrão fixado antes não se escolhe
     pelo resultado (decisão do autor de 07/12/2026; o ADR 0050 fixa a
     decisão no plano, antes da leitura, mas não diz que ela é a mesma
     em todas nem fixa o padrão). A base é fixa: o código de cada
     implementação, com o contrato de responsabilidades, no uso que a
     documentação da tecnologia recomenda, e nenhum se reescreve para
     mudar a contagem; nas três colunas com forma de controle (item 5),
     essa forma fica como o passo a fixou. O que a contagem não separa
     da forma escolhida por quem implementou se declara sempre, junto da
     contagem, com "nada a declarar" quando não há o que declarar (ADR
     0050; o "sempre" e o "nada a declarar", decisão do autor de
     07/12/2026).
4. **Perguntas de leitura**, uma por exigência de coordenação da interface:
   onde a notação escreve o evento que muda o estado, o derivado, a tela,
   a assincronia e a limpeza ao sair da tela, as mesmas em cada
   implementação, as colunas novas inteiras inclusive; e, na
   viscosidade, em quantos lugares aparece a mesma decisão fixada no
   item 3. As perguntas ficam
   fixadas no plano, antes da leitura, e não mudam depois de ver o código. Na DC
   6, cada exigência ganha as três perguntas adaptadas de Courtney (2003,
   p. 119), com o evento no lugar do botão e a parte no lugar do
   componente: o que um evento faz ao estado, que partes alteram um
   estado e como uma parte afeta outra (`references/dcs.md`, DC 6). Do
   Courtney fica só a pergunta, e não o veredito dele sobre o imperativo.
5. **Comparações da leitura**: as células do modelo de programação, a
   combinação de um modo da propagação e um da orquestração (ADR 0021),
   e os passos do núcleo, cada um com o modo que muda (ADR 0013). Nas
   implementações por atribuição, três passos: o do Web Component ao Lit
   muda a propagação, de manual a re-renderização, com a cópia do estado
   na Planilha, e também a montagem das partes repetidas, que o texto
   declara; o do Lit ao React não muda eixo, e é o passo de
   controle, que acrescenta uma tecnologia sem mudar de célula; o do
   React ao Solid muda a propagação, de re-renderização a granular, e
   sai com o corte (ADR 0029). Atribua cada diferença pelo sinal
   escrito (ADR 0021): o balde em que ele está (a orquestração, a propagação, a montagem da tela ou o
   modelo de componente) é o lugar do sinal, e o contraste
   nos dois passos do Web Component ao React decide a causa. A diferença
   com o sinal num dos dois eixos que aparece no passo ao Lit e fica no
   React vai ao modelo de programação; a que aparece só no passo do Lit
   ao React, à tecnologia;
   a que aparece no passo ao Lit e some ou se inverte no React, a nenhum
   dos dois, e a análise diz por quê. No passo ao Lit, o contraste não
   separa a propagação da montagem das partes repetidas, porque o React
   mantém as duas, e a análise as separa só pelo lugar do sinal; a cópia
   do estado na Planilha vai à propagação, com o sinal no lugar da
   orquestração. Quando o lugar e o contraste discordam, a análise
   declara a discordância. Na
   Reserva de Passagem e no Placar ao Vivo, as nove implementações
   (oito com o corte) se leem em três grupos pela orquestração:
   atribuição (o Web Component, o Lit, o React e o Solid, que sai
   com o corte), mensagem (o React com `useReducer` e o Solid com
   mensagem) e acumulação (o React com RxJS, o Solid com RxJS
   e o React com derivados no RxJS). Duas leituras atravessam a
   propagação sem código novo, cada uma dentro do grupo dela, com as
   listagens lado a lado: o React com `useReducer` contra o Solid com
   mensagem, e o React com RxJS contra o Solid com RxJS. Com o React
   contra o Solid, na atribuição, elas fecham o quadrado do React e do
   Solid nas três orquestrações: a diferença de propagação se lê nos
   três lados do quadrado (com o corte, nos dois da mensagem e da
   acumulação), para ver se depende do modo da orquestração (ADRs 0013
   e 0029). Três formas das colunas novas são formas de
   controle, que a
   documentação da tecnologia não mostra e que se escolheram para os
   passos que chegam a elas e saem delas mudarem uma coisa só: o
   *reducer* que alimenta um *store* sem `reconcile`, no Solid com
   mensagem, o mesmo *reducer* no `scan`, no
   React e no Solid, e os derivados no corpo do componente, no React
   com RxJS. O contrário é a forma
   recomendada, como o `useReducer` (`GLOSSARY.md`, verbete Passo de
   controle, forma de controle e forma recomendada).
6. **Apoio medido**: linhas por implementação, com o script do ADR 0017
   (tcc-hlh7) quando existir, que conta as linhas não vazias e sem
   comentários, sem o domínio e o estilo; senão, uma contagem marcada
   como provisória, com a unidade dita (o `wc -l` conta também as linhas
   vazias e os comentários).

Mostre o plano ao autor antes do guia; ele pode tirar ou acrescentar
pergunta.

## 2. Guia de leitura, antes do autor

Saída: `guia.md`, uma seção por DC, na ordem canônica (`references/dcs.md`),
agrupada por sinal (decisão do autor de 13/10/2026), dividida em
subseções com blocos de código de várias linhas (14/10/2026) e acertada
pela revisão de design de 14/10/2026 (tcc-4a9; modelo em
`references/formatos.md`). O guia abre com:

- **o índice das 14 DCs**, numa linha de links, logo abaixo do título,
  para chegar à DC com um toque; as 14 têm seção em todo guia,
  inclusive as que o perfil de atividade não lista, que se leem com a
  mesma ficha (ADR 0017);
- **a legenda dos arquivos**, um nome curto por arquivo, que diga a
  tecnologia e a linguagem (`WC.ts`, `React.tsx`, `ReactReducer.tsx`), sem
  usar o nome da tecnologia sozinho para o arquivo;
- o quadro das tecnologias pouco familiares (abaixo).

Cada DC segue esta ordem, porque o autor precisa saber o que procurar
antes de ler o código:

1. **A pergunta da DC**, da ficha, numa linha.
2. **Para ditar** (`### DC N · Para ditar`): uma ou duas perguntas
   presas aos blocos que vêm abaixo, sem resposta embutida, e a
   armadilha da ficha que os trechos convidam a cometer.
3. **Um ponto por subseção** (`###`), com um título curto que nomeia o
   sinal e as tecnologias que o têm ("O valor vai à tela: WC, em um lugar").
   As tecnologias que escrevem a mesma coisa do mesmo jeito ficam na
   mesma subseção. Uma lista que compara as tecnologias e é o sinal da
   DC (as linhas que citam um campo, o que cada uma pede antes da
   primeira tela) ganha subseção com título próprio, e não vai para
   "Também".
4. **Também** (`### DC N · Também`), por último e só quando há ponto
   menor: em lista, cada um com `arquivo:linha` e o trecho em linha.

**Bloco de código de várias linhas** nos pontos que pedem contexto:
quando o sinal se espalha por linhas distantes (o estado declarado num
lugar e lido noutro, o tratador e a escrita na tela, a abertura e a
limpeza de um recurso), quando a tecnologia é pouco familiar ao autor,
ou quando a pergunta da DC se refere ao trecho. O bloco traz as linhas
que o leitor precisa, além da linha do sinal: a declaração do que ela
usa, o lugar que a chama, o fecho. De um a três blocos por DC, de até
umas 15 linhas cada; o resto vai em linha.

- **Largura: cada linha do bloco, com o número, em até 41 colunas**, o
  que cabe sem rolar de lado num celular de 375 px (medido em
  14/10/2026). O recuo do bloco é refeito com 2 espaços por nível,
  relativo às linhas mostradas, e não o do arquivo; a linha mais longa
  quebra num ponto da sintaxe (depois de um operador, de uma vírgula, de
  `(`, `[` ou `{`, antes do `.` de uma chamada encadeada, entre
  atributos de HTML ou de JSX), e a continuação fica sem número, recuada. O sinal que dá título à
  subseção nunca fica depois da coluna 41.
- Cada linha leva o número dela à esquerda; as linhas puladas e os
  comentários da implementação viram `⋮` (armadilha geral 8).
- O bloco abre com o nome curto do arquivo da legenda, no comentário da
  linguagem (`// WC.ts`, `// React.tsx`); dois arquivos lidos
  juntos (o `dominio.ts` e a implementação que o chama) podem ir no
  mesmo bloco, cada um com o seu cabeçalho e a sua numeração.
- **O que faz**, embaixo do bloco: o mecanismo em frase descritiva,
  verificável no código ou na documentação (regra 4), com o balde do
  sinal, um dos quatro do ADR 0021: orquestração, propagação, montagem
  da tela ou modelo de componente.

Um trecho sai em bloco na **primeira** DC que o usa; nas seguintes, a
remissão traz o trecho curto em linha, para que voltar seja opcional:
"(`WC.ts` l. 94, `disconnectedCallback() {`; bloco na DC 5)", no Web
Component do Placar ao Vivo. Não
remeta a uma DC que ainda não veio.

**Sem resposta embutida.** O "O que faz", o "Também" e a armadilha dizem
fatos e contagens, e não classificam o que a pergunta da DC pede ao
autor: nada de "escolha de quem implementou", "X não diz quem o chama"
ou "a resposta esperada é". Se o fato que a pergunta pede está na
subseção, a pergunta muda, ou o fato sai.

**Fatos citados de outro lugar** (um achado de `docs/`, a execução de
outro guia) vêm com a conclusão da fonte, sem paráfrase que a inverta, e
com o caminho e a data. Uma função tem uma faixa de linhas só; a parte
dela, quando citada, leva o nome da parte. O erro do compilador vem com
o código e a primeira frase da mensagem, copiada da saída; a frase que
passa de uma linha do celular se corta no meio com "…". "A conferir"
diz o que falta, onde o dado vai aparecer (a tarefa do bd ou a página
da documentação, com o endereço) e o que já existe, sem decidir pelo
autor se ele dita a célula.

**O `README.org` de cada pasta lida.** Antes de escrever o guia, leia o
`README.org` de cada pasta de implementação da interface, o
registro que os agentes que a fizeram ou mudaram escreveram
(`interfaces-graficas/AGENTS.md`, seção "O registro por pasta:
`README.org`"): a receita e o desvio dela, os passos que o agente fez,
as APIs escolhidas e recusadas, as fontes da forma e o que o teste
pegou; a seção curta que aponta para o registro de outra pasta se lê
junto com ele. Esses fatos entram no
guia como fatos citados de outro lugar (parágrafo acima), com o caminho
do `README.org`, na DC que os usa, como achado, e não como o sinal
escrito da regra 2: o caminho do agente não decide o rótulo de uma DC
(`interfaces-graficas/AGENTS.md`, seção "O que se mede e o que é
achado"). O juízo que o agente tenha escrito
ali não entra, pela regra 1. A pasta sem `README.org` (em 07/12/2026,
o Lit, o React e o Web Component do Contador e da Planilha, feitos antes
de 10/11/2026) se diz no cabeçalho do guia.

Código em linha até umas 35 colunas, porque o trecho em linha não quebra
no celular e empurra a frase para fora da tela (medido em 14/10/2026); o
mais longo vai em bloco, e o caminho de arquivo, pelo nome curto da
legenda. Cada subseção deve caber numa tela do celular. Os títulos repetidos levam
a DC ("DC 3 · Também"), para que o autor saiba onde está ao voltar de
outro aplicativo.

O guia não tem frase de juízo. Antes de salvar, procure nele as palavras
de avaliação ou de comparação de qualidade (fácil, difícil, simples,
complexo, claro, confuso, melhor, pior, mais/menos legível, verboso,
elegante, limpo, enxuto, propenso, frágil, robusto, vantagem, desvantagem,
"facilita", "dificulta", "sofre", "ganha") e reescreva a frase como fato:
"escreve o valor na tela em dois lugares (l. 12 e 33)", e não "repete a
escrita na tela". Contagem é fato: quantos lugares, quantas linhas,
quantos arquivos. Comparação de contagem entre tecnologias também é fato,
mas fica numa linha própria, sem adjetivo.

**A contagem de uma forma do código sai do ast-grep**, fixado no
`package.json` de `interfaces-graficas/` (decisão do autor de
10/11/2026, tcc-kyqf), e não do `grep`, que conta também o comentário
e o texto numa string. O padrão é a forma escrita, com `$NOME` no lugar
do que varia; de `interfaces-graficas/`, os `createElement` do Web
Component do Placar ao Vivo, cada um com o `arquivo:linha`:

```sh
npx ast-grep run --lang ts -p 'document.createElement($TAG)' \
    placar-ao-vivo/nucleo/web-component
```

Com `--json=stream | wc -l`, sai só o número. O ast-grep pula o que o
`.gitignore` deixa de fora (`dist/`, `node_modules/`), lê o JSX com
`--lang tsx` e não lê o HTML dentro de uma string: o esqueleto do Web
Component, no texto marcado `/* HTML */` que vai ao `innerHTML`, e o
*template* do Lit não
entram na contagem, e o guia que conta elementos nessas tecnologias diz
isso ao lado do número. Ele só lê: não reescreve o código das
interfaces.

DC sem trecho que a mostre nessa interface: diga "nenhum trecho achado" e o
que se procurou. Não force um trecho para preencher a seção: as fontes
pedem que se pergunte por todas as dimensões, e "sem diferença" também é
resultado (ADR 0017).

Nas tecnologias pouco familiares (o Web Component, e as que o autor
disser), o guia abre, antes da DC 1, com um quadro de três a
cinco linhas por tecnologia sobre como ela escreve o estado, o evento e
a tela, a partir de `references/tecnologias.md` e da documentação.
Nenhum termo do guia usa "modelo" sozinho (`GLOSSARY.md`): o formato do
guia é o formato, e a constante do código se cita pelo nome.

Entregue o guia no chat por DC, uma ou duas por mensagem quando o autor
estiver lendo no celular, ou o arquivo inteiro quando ele pedir.

## 3. Leitura e ditado do autor

O autor lê o código com o guia e dita a análise pelo Wispr Flow, por DC.

- O ditado entra **letra por letra** no `texto/*.org` da análise, pela
  porta fechada (`texto/AGENTS.md`; `revisao-de-texto`, "Porta
  fechada"): no checkout principal, na seção da DC, sem corrigir nada.
  Erro provável de transcrição (palavra trocada, termo técnico
  deformado, como "use state" por `useState`) vai numa linha à parte da
  resposta, com a linha do `.org`, e não se corrige sem o autor pedir.
- O autor dita também a célula: a posição do modelo de programação na DC
  (ADR 0017; `GLOSSARY.md`, verbete Posição). Na Reserva de Passagem e
  no Placar ao Vivo, dita também a linha do quadrado: se a diferença
  entre o React e o Solid, de um lado a outro do quadrado com a mesma
  orquestração (por atribuição, salvo com o corte; por mensagem, no
  React com `useReducer` e no Solid com mensagem; e por acumulação, nos
  dois com RxJS), fica mantida, ampliada, reduzida, anulada, invertida
  ou surgida (ADR 0017). Dos dois lados de cada comparação, o
  comportamento especificado é o mesmo. Quando o sinal está na montagem
  da tela ou no modelo de componente, a célula leva, ao lado da posição,
  a marca "montagem" ou "modelo de componente", e essa diferença fica
  fora dos rótulos dos modelos; sem marca, o sinal está num dos dois
  eixos e conta para o modelo de programação (ADRs 0017 e 0021). A
  viscosidade ocupa uma linha, a da repetição, e a célula leva a
  posição, como nas outras DCs; a contagem dos lugares da decisão fixada
  no plano e a declaração do que a contagem não separa da forma
  escolhida por quem implementou, ou "nada a declarar", vão à seção da
  DC no `.org`, e não à célula (decisão do autor de 07/12/2026); o
  efeito dominó fica sem leitura (ADRs 0017 e 0050).
- Em cada DC, o registro diz a exigência de coordenação em que a
  diferença aparece, entre que implementações ela aparece e o balde em
  que está o sinal escrito (orquestração, propagação, montagem da tela
  ou modelo de componente), como o `texto/comparacao.org` pede ("Em cada
  DC, a análise aponta entre que implementações e em que exigência"); é
  por ele que se monta a segunda tabela, por tipo de exigência (ADR
  0017). Nas implementações por atribuição, a causa vem do contraste nos
  dois passos do Web Component ao React, ou só do lugar onde o passo 1,
  item 5, o diz, e a discordância entre o lugar e o contraste se
  registra declarada.
- A adequação à atividade, quando o autor a dita, vai à parte da
  posição, DC a DC, com a atividade e de onde vem o perfil ou o
  critério.
- Se o autor pedir a opinião do agente numa DC, dê-a marcada como do
  agente, depois de ele ter ditado a dele, e registre a origem (passo 4).

## 4. Revisão, depois do ditado

Saída: `revisao.md` e o resumo no chat, com as DCs na ordem canônica,
mesmo que o ditado siga outra. Sem guia anterior (o autor ditou antes de
pedir o guia), a revisão lê o código direto e diz isso no cabeçalho. Para
cada DC do texto ditado:

1. **Sinal escrito**: a posição ditada aponta um trecho? Se não, qual
   trecho do guia a sustentaria ou a contradiria (regra 2).
2. **Armadilhas**: passe a lista da ficha da DC e as gerais de
   `references/dcs.md`; cada uma em que a posição ditada cai vira um
   apontamento com o trecho do ditado, a linha do `.org`, o trecho do
   código e a fonte da armadilha.
3. **Contradição**: os outros lados do quadrado (o mesmo contraste
   entre dois modos de um eixo, repetido sob os outros modos do outro
   eixo), outra implementação lida ou outra interface contradizem a
   posição? (ADRs 0013, 0017 e 0029.) Nas
   implementações por atribuição, a atribuição segue o contraste nos dois
   passos do Web Component ao React, ou só o lugar do sinal onde o passo
   1, item 5, o diz, e a discordância entre o contraste e o lugar está
   declarada? (ADR 0021.)
4. **Lacunas**: DC sem posição ditada, implementação da interface sem
   menção, célula sem a posição, diferença sem a exigência e as
   implementações em que aparece, célula sem a marca
   "montagem" ou "modelo de componente" quando o sinal está num desses
   baldes, viscosidade sem a contagem dos lugares da decisão fixada no
   plano ou sem a declaração do que a contagem não separa da forma
   escolhida por quem implementou, nem que seja "nada a declarar", e,
   na Reserva de Passagem e no Placar ao Vivo, linha do quadrado sem
   um dos seis valores.
5. **Camadas**: a adequação à atividade nomeia a atividade e a fonte do
   perfil (Blackwell e Green 2003, p. 118, ao lado de Green e Blackwell
   1998, fig. 19, p. 42, na modificação) ou o critério do trabalho (na
   procura e na compreensão, só nas três DCs dele), e não entra na
   célula nem faz saldo entre DCs. Na modificação, a viscosidade entra
   só pela face de repetição (ADR 0050). Quando duas interfaces apontam
   em sentidos opostos para o mesmo modelo na mesma DC, a célula leva a
   marca "dividida" no lugar da posição, e as duas posições vão à
   segunda tabela, cada uma com a interface; "sem diferença" numa
   interface não conta como sentido oposto. O tipo de exigência que só
   uma interface traz leva "uma interface"; nas colunas que só a Reserva
   de Passagem e o Placar ao Vivo têm, o tipo que as duas não trazem,
   "fora das duas interfaces" (ADR 0017; `texto/comparacao.org`, a
   tabela-síntese e a segunda tabela).
6. **Termos**: palavras que o `GLOSSARY.md` manda evitar ("paradigma"
   para o que se compara, "expressividade" sozinha, "reativo" no nome de
   um modelo de programação).

Cada apontamento é uma pergunta ou uma observação, nunca a frase
reescrita. O autor responde e reescreve no `.org` (porta fechada); o que
ele acatar fica registrado com a origem.

**Origem de cada posição.** A revisão termina com a lista das posições
da interface, uma por DC e modelo de programação, com a origem: "autor"
quando veio do ditado sem mudança, "autor, depois da revisão (apontamento
N)" quando ele mudou por um apontamento, "agente, aceito pelo autor"
quando o autor adotou uma opinião pedida ao agente. A lista vai para o
`revisao.md`, e o resumo, para a mensagem do commit do texto, numa linha
`Origem das posições:`, ao lado da `Fontes conferidas:` da
`revisao-de-texto` (decisão do autor de 13/10/2026; o nome e a unidade,
DC e modelo de programação, são de 15/10/2026). Ela alimenta a
declaração de uso de IA (tcc-gjw).

## 5. Encadeamento com o texto

1. Ditado copiado letra por letra (passo 3, porta fechada).
2. Revisão pelas DCs (passo 4); o autor reescreve no `.org`.
3. Passada de corte da `revisao-de-texto` (ADR 0023), sem meta de
   palavras: a seção de cada DC perde o que não sustenta a conclusão.
4. Porta aberta da `revisao-de-texto` (ADR 0023): a versão do autor no índice,
   as correções por cima, cada afirmação apoiada numa fonte conferida no
   PDF, com o trecho citado em `texto/fontes/<chave>.org`, o aprovo e o
   commit, com
   a linha `Origem das posições:`.

A skill não edita o texto por conta própria em nenhum passo: a frase é
do autor ou passa pela porta aberta.

