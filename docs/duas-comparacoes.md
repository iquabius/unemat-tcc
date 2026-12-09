# As duas comparações: com o mesmo comportamento e com a mesma mudança

Fontes. Diz o que separa a comparação de duas notações com o mesmo
comportamento da comparação de uma mesma mudança feita em cada notação, com
código, saídas do `git diff` e amostras de registro pelas DCs, e como cada
comparação se mostra no texto. Os trechos de outras fontes sobre a
viscosidade e o crescimento do código estão em `docs/metodo-da-avaliacao.md`,
seção "Precedentes do desenho em rodadas e do crescimento do código".

**Conclusão.** Há duas formas de comparar implementações, que respondem a
perguntas diferentes, e o que as separa é o que fica fixo; desde 06/12/2026,
a avaliação se faz numa leitura só, sem rodadas, e só a primeira fica na
análise (ADR 0029):

- a **comparação com o mesmo comportamento** fixa a especificação e põe duas
  notações lado a lado: diz quanto o texto de uma difere do da outra. É a das
  duas leituras que atravessam a propagação, que, com o React contra o
  Solid na atribuição, fecham o quadrado do React e do Solid nas três
  orquestrações (ADR 0029); as outras
  implementações, as colunas novas inclusive, se leem cada uma inteira, por
  interface (ADR 0017), e o passo que constrói uma coluna nova da de origem
  preserva o comportamento, mas não é o que se lê;
- a **comparação com a mesma mudança** fixa um objetivo e o cumpre em cada
  notação: é o teste de viscosidade de Green e Petre (1996, p. 162), com o
  `git diff` no lugar do tempo de edição. Foi a da mudança comparada, a volta
  empurrada pela ida na Reserva de Passagem e o filtro dos jogos no Placar ao
  Vivo, que saiu da análise em 06/12/2026 (ADRs 0029 e 0050); os
  dois lances que se repetem nas escadas das colunas novas, comparados entre
  si, têm a mesma forma (seção "Um passo de uma coluna nova: ilustração").

Só a segunda apoiava a viscosidade, e mesmo ela contava a de repetição e deixava de
fora a de efeito dominó, que depende da ordem das ações, que o `git diff` apaga
(Roast e Siddiqi 1996, p. 5 e 8; a ligação com o `git diff` é leitura nossa). O
registro da viscosidade, por isso, pedia também a ordem ou os objetivos que a
primeira ação deixou falsos.

Sem a mudança comparada, a avaliação não faz mudança no código: desde
06/12/2026, a viscosidade se conta pela repetição no código pronto, em quantos
lugares uma mesma decisão aparece, e o efeito dominó vai aos trabalhos futuros
(ADR 0050).

**Os exemplos são ilustração do instrumento.** A avaliação do autor não começou,
e nenhum trecho aqui dá posição a um modelo de programação. Os pares foram
escolhidos para ficar longe da leitura: um passo que o núcleo não lê, uma
refatoração fora da mudança comparada, numa interface e numa tecnologia que saíram
da análise, e um passo que não existe no repositório. O histórico guarda também
a retirada da espera de 300 ms da Busca, o inverso da espera que, de 09/11/2026
a 06/12/2026, o filtro dos jogos do Placar ao Vivo teve na mudança comparada;
ela ficou de fora enquanto o filtro era a mudança comparada dessa interface,
porque anteciparia a leitura da viscosidade.

**Fontes centrais.** Green e Petre 1996 (`green1996d`), a mesma mudança em cada
notação; Blackwell e Green 2003 (`blackwell2003`), as duas viscosidades; Roast e
Siddiqi 1996 (`roast1996`), a mudança definida por objetivos; Green e Blackwell
1998 (`green1998`), o nível da mudança; e, sem entrada no `refs.bib`, Kruchten,
McNutt e McGuffin 2023, a distância entre especificações como viscosidade.

## O que cada comparação fixa

Com o mesmo comportamento:

- o que fica fixo: a especificação;
- os dois lados: a origem e o destino, em notações diferentes;
- quantas saídas do `git diff`: uma, para cada par de notações, ou nenhuma,
  quando a leitura é pelas listagens;
- o que responde: quanto o texto de uma notação difere do da outra;
- na avaliação: mostra onde as notações diferem, e não o que custa mudar cada
  uma.

Com a mesma mudança:

- o que fica fixo: um objetivo que começa falso, termina verdadeiro e se diz
  sem nomear a notação; o comportamento mudava na mudança comparada, que saiu
  em 06/12/2026 (ADRs 0029 e 0050), e pode ficar igual, como no exemplo abaixo;
- os dois lados: o antes e o depois, na mesma notação;
- quantas saídas do `git diff`: uma por notação, e a comparação é entre elas;
- o que responde: uma aproximação de quantas ações aquela mudança pede naquela
  notação, na unidade que se declarar (linhas, lugares);
- na avaliação: apoiava a viscosidade até sair com a mudança comparada; desde
  06/12/2026, a viscosidade se conta no código pronto (ADR 0050).

A forma das duas, com A e B no lugar das notações e M no da mudança:

```text
mesmo comportamento   A ──▶ B

mesma mudança         A ──▶ A+M
                      B ──▶ B+M
```

A medida não separa as duas, e sim o que está nos lados. Kruchten, McNutt e
McGuffin (2023, PDF p. 5) definem a viscosidade como a distância entre
especificações, e essa distância liga duas especificações da mesma notação, que
desenham gráficos diferentes; a comparação entre notações vem depois, pela
mediana dessas distâncias em cada uma. Nos nomes desta nota, ela fica do lado
da mesma mudança, apesar da palavra (leitura nossa). Eles a tratam como
aproximação e deixam para trabalho futuro a relação com o esforço cognitivo
(PDF p. 9).

## Como cada comparação se mostra no texto

A forma segue o que cada comparação fixa (decisão do autor em
08/11/2026):

- a **comparação com a mesma mudança** mostra cada lado pela saída do
  `git diff`, com o `+`, o `−` e as cores: o antes e o depois são o mesmo
  código, na mesma notação, e as saídas das notações se comparam entre si;
- a **comparação com o mesmo comportamento** põe as duas listagens lado a
  lado, sem `+`, `−` nem cores: o que se lê é cada notação, e não a edição
  que leva de uma à outra, e os sinais poriam a leitura na edição. Os
  blocos ficam um em frente ao outro, pelas
  responsabilidades do contrato (ADR 0048), como o estado, o derivado,
  quem recebe o evento e altera o estado, e o caminho do estado à tela.

Até 06/12/2026, no grafo de uma interface, a regra se lia nas arestas:
a mudança, em linha cheia, ia pela saída do `git diff`; a refatoração,
tracejada, e todo par de colunas, lado a lado (decisões do autor em
08/11/2026). Com a mudança comparada fora da análise (ADRs 0029
e 0050), cada implementação se lê inteira, como código pronto, e as
duas leituras que atravessam a propagação põem as listagens lado a lado
(ADR 0029); o grafo do Placar ao Vivo, com o filtro dos jogos, saiu da
nota.

O exemplo do Contador, na seção seguinte, e a ilustração do passo de uma
coluna nova, adiante, usam a saída do `git diff` para contar as
linhas; se fossem ao texto, os dois pares iriam lado a lado. A largura, a fonte, a
quebra das linhas e a numeração das listagens lado a lado ficam na tarefa
"Experimentar a forma das listagens lado a lado no PDF" (tcc-k0jn).

## Com o mesmo comportamento: o Contador com e sem *signals*

Um par real, fora do que o núcleo lê: o ADR 0013 registra que o passo do
imperativo ao granular com a mesma montagem fica sem leitura, e o Web Component
com *signals* ficou em `fora/` até sair do repositório, em 10/11/2026, no
dia da decisão do autor. O par se
lê no último commit que o tem, d578d298:

```sh
git diff \
  d578d298:interfaces-graficas/contador/nucleo/web-component/src/main.ts \
  d578d298:interfaces-graficas/contador/fora/web-component-signals/src/main.ts
```

Saída em 06/11/2026, sem os comentários, que viram `⋮`:

```diff
+import { createEffect, createRoot, createSignal } from "solid-js";
 ⋮
-  private contador = 0;
   private caixaDoValor!: HTMLOutputElement;
+  private descartar?: () => void;

   connectedCallback() {
-    this.contador = Number(this.getAttribute("valor-inicial") ?? 0);
+    const [contador, setContador] = createSignal(
+      Number(this.getAttribute("valor-inicial") ?? 0),
+    );
     this.innerHTML = modelo;
     this.caixaDoValor = this.querySelector("output")!;
 ⋮
     this.querySelector("button")!.addEventListener("click", () =>
-      this.tratarClique(),
+      setContador(contador() + 1),
     );
 ⋮
-    this.renderizar();
-  }
-
-  private tratarClique() {
-    this.contador = this.contador + 1;
-    this.renderizar();
+    this.descartar = createRoot((descartar) => {
+      createEffect(() => (this.caixaDoValor.textContent = String(contador())));
+      return descartar;
+    });
   }

-  private renderizar() {
-    this.caixaDoValor.textContent = String(this.contador);
+  disconnectedCallback() {
+    this.descartar?.();
   }
```

O `--stat` dá 16 inserções e 13 remoções, ou 12 e 11 sem os comentários. Os dois
arquivos seguem a mesma especificação
(`interfaces-graficas/openspec/specs/contador/spec.md`) e passam pelo mesmo
teste de conformidade (`interfaces-graficas/AGENTS.md`, seção "Teste de
conformidade na web"; o teste
não se rodou para esta nota).

Na definição de Roast e Siddiqi (1996, p. 4), uma mudança parte de um estado em
que a condição inicial é verdadeira e a final, falsa, e a sequência de entradas
torna a final verdadeira. Aqui, a condição de comportamento, o clique soma um
ao valor mostrado, é verdadeira nos dois lados. Pela condição de comportamento,
não há mudança nesse sentido, e as linhas da saída dizem quanto as duas notações
diferem, sem dizer o que uma mudança custaria em cada uma (leitura nossa).

A objeção cabe: "o estado passa a ser um *signal*" também é um objetivo, e começa
falso. Para Roast e Siddiqi, um objetivo é só uma condição a atingir (p. 3), e
eles têm objetivos sobre as convenções do programa, como todas as contagens
estarem inicializadas (p. 7), dentro de uma modificação que muda o
comportamento; o artigo não trata de refatoração. Assim lida, é uma mudança, a
refatoração, e a contagem mede a resistência dela. Só que o objetivo se escreve
na notação de destino, e o resultado diz o que custou sair de A para chegar a
B, e não o que custa mudar B (leitura nossa).

## Com a mesma mudança: o termo da Busca no Solid e no Angular

Um par real, fora da mudança comparada. O commit 1cb5200e, de 17/10/2026, faz o mesmo
em duas implementações da Busca: a função `buscar` passa a receber o termo já
sem os espaços das pontas. Em 10/11/2026, o Solid está em
`interfaces-graficas/busca-com-sugestoes/nucleo/solid/src/main.tsx:43` e `:86`,
que sai do repositório com a Busca (ADR 0002), e o Angular com *signals* saiu
no commit 836c6115.

Os objetivos, à maneira de Roast e Siddiqi (1996, p. 4):

- condição que vale antes e tem de continuar valendo: o termo é o texto do campo
  sem espaços nas pontas
  (`f69051e3d^:interfaces-graficas/openspec/specs/busca-com-sugestoes/spec.md:22`,
  no commit anterior ao que tirou a Busca);
- condição que começa falsa e termina verdadeira: `buscar` não apara o texto,
  e quem a chama passa o termo pronto.

O comportamento fica igual neste par, e a mudança é da organização do código:
uma refatoração, e não a mudança comparada. O que a faz a mesma mudança é o
objetivo que começa falso e que se diz com as mesmas palavras nas duas notações
(leitura nossa).

No Solid (`git show 1cb5200e -- implementacoes/busca-com-sugestoes/solid/src/main.tsx`;
na versão anterior, l. 32-33 e l. 76):

```diff
-  function buscar(valor: string) {
-    const novo = valor.trim();
+  function buscar(novo: string) {
 ⋮
-            buscar(e.currentTarget.value);
+            buscar(e.currentTarget.value.trim());
```

No Angular com *signals* (mesmo commit,
`implementacoes/busca-com-sugestoes/angular-signals/src/app/busca.ts`; na versão
anterior, l. 21 e l. 63-64):

```diff
-          (input)="texto.set($event.target.value); buscar($event.target.value)"
+          (input)="
+            texto.set($event.target.value); buscar($event.target.value.trim())
+          "
 ⋮
-  protected buscar(valor: string) {
-    const novo = valor.trim();
+  protected buscar(novo: string) {
```

A contagem:

- lugares tocados: 2 no Solid, 2 no Angular;
- linhas: +2/−3 no Solid, +4/−3 no Angular; as duas a mais vêm da quebra que o
  formatador faz em 80 colunas. A ficha da DC 9 conta à parte a reindentação do
  JSX, e a da DC 4 avisa das linhas que a formatação cria (`references/dcs.md`
  da skill `avaliacao-pelas-dcs`); aqui se aplica o mesmo cuidado.

As duas saídas têm a forma que Green e Petre (1996, p. 162) descrevem: "we made
the same change to each version". Lá, a mudança foi preparada antes, um usuário
experiente editou e se mediu o tempo: 508,3 s, 193,6 s e 63,3 s nas três
linguagens. O `git diff` troca o tempo pelo que ficou escrito, e perde com isso
as idas e vindas da edição e o que o editor faria, porque só o sistema inteiro é
viscoso, e não a notação sozinha (Green e Blackwell 1998, p. 8).

Um limite vale para este par e para qualquer outro: a viscosidade pode variar
muito de uma operação a outra, o que dificulta um número geral, e a mudança de
nível baixo dá uma impressão enganosa de pouca viscosidade (Green e Blackwell
1998, p. 12). A pergunta do registro é se a mudança é do nível do plano, e uma
mudança de nível baixo como esta, em que o `trim()` passa de dentro da função
para a chamada, serve para mostrar a forma, não para dar posição.

## O que o `git diff` apaga: a ordem

As duas viscosidades (Blackwell e Green 2003, p. 115; Roast e Siddiqi 1996, p.
2): a de repetição são muitas ações iguais para uma meta; a de efeito dominó são
as ações que a primeira obriga, porque quebrou o que precisava continuar
valendo.

O `git diff` mostra as ações que sobraram, sem a ordem em que se fizeram. No
Solid, as duas linhas chegam a esse resultado por dois caminhos:

- apagar primeiro o `trim()` de dentro de `buscar`: a condição das pontas fica
  falsa até a linha da chamada mudar. O cenário `5 termo repetido não busca`
  digita `"rio "` e espera que nada aconteça
  (`f69051e3d^:interfaces-graficas/busca-com-sugestoes/teste-de-conformidade.js:103-109`), e
  `buscar` receberia `"rio "` como um termo novo;
- pôr primeiro o `trim()` na chamada: aparar duas vezes dá o mesmo termo, e a
  condição continua verdadeira quando o de dentro sai.

O primeiro caminho tem uma ação que restaura a consistência, e o segundo, não, e
a saída final é a mesma. A descrição dos dois caminhos vem da leitura do código:
nenhum deles se rodou.

Roast e Siddiqi (1996, p. 5) dão o nome formal a isso: um objetivo perturba outro
quando a entrada que atinge o primeiro nega o segundo; a relação é definida para
a entrada, e pode indicar a ordem em que convém trabalhar, sem dar a ótima. O
exemplo deles é o incremento condicional inserido no programa em BASIC: a linha
deixa falsos os objetivos "todas as contagens inicializadas" e "todas as
contagens usadas", e as outras duas linhas vêm por isso (p. 8). No fim, são três
linhas inseridas (p. 7), e a contagem não separa a linha que se quis das que ela
obrigou.

Daí, para quem lê uma comparação com a mesma mudança (leitura nossa):

- o `git diff` conta a repetição, como Roast e Siddiqi fazem quando contam as
  inserções e as trocas de linha (p. 7), porque a definição formal pediria
  analisar os objetivos a fundo; a unidade, porém, é o trecho que repete a
  mesma edição, e não a linha, como em Blackwell e Green (2003, p. 115: "one
  action per heading"), porque uma edição pode ocupar várias linhas (decisão do
  autor de 01/12/2026, no ADR 0050 de então);
- o efeito dominó se registraria à parte: a ordem em que as ações se fizeram,
  ou os objetivos que a primeira deixou falsos, com o que os conferiu (o `tsc`,
  o cenário do teste); desde 06/12/2026, ele fica sem leitura, nos trabalhos
  futuros (ADR 0050);
- as duas se relatam em separado, porque podem andar em sentidos opostos: no
  exemplo deles, o BASIC tem pouca repetição e mais efeito dominó, e o Prolog, o
  contrário (p. 9). Um rótulo como "ampliada" precisa dizer de qual das duas
  fala.

A amostra também pesa: dentro do Prolog, outro desenho do programa muda a conta
de 13 para 9, e os autores dizem que esse representa melhor a linguagem (p. 7). A
contagem é da forma escrita, e não só da notação.

## Um passo de uma coluna nova: ilustração

Esta saída **não existe no repositório**: as colunas novas ficam só na Reserva
de Passagem e no Placar ao Vivo, e o Contador não entra nelas (ADR 0029). O exemplo parte de
`interfaces-graficas/contador/nucleo/react/src/main.tsx:1-13` e se escreveu à
parte, para mostrar a forma do passo do React ao React com `useReducer`; passou
no `tsc` estrito numa cópia temporária em 06/11/2026, sem rodar na tela nem no
teste.

```diff
-import { useState } from "react";
+import { useReducer } from "react";
 import { createRoot } from "react-dom/client";
 import "../../../estilo.css";

+type Acao = { tipo: "incrementar" };
+
+function reducer(contador: number, acao: Acao) {
+  switch (acao.tipo) {
+    case "incrementar":
+      return contador + 1;
+  }
+}
+
 function Contador({ valorInicial }: { valorInicial: number }) {
-  const [contador, setContador] = useState(valorInicial);
+  const [contador, dispatch] = useReducer(reducer, valorInicial);
 ⋮
       <button
         aria-label="Incrementar"
-        onClick={() => setContador(contador + 1)}>
+        onClick={() => dispatch({ tipo: "incrementar" })}>
```

São 12 inserções e 3 remoções. O passo preserva o comportamento, como todo
passo que constrói uma coluna nova (ADR 0029), e os dois lados estão em
notações diferentes: é uma comparação com o mesmo comportamento, com a mesma objeção feita ao Contador
sobre o objetivo escrito na notação de destino.

O redesenho de 06/11/2026 traz a exceção. Dois lances se repetem nas duas
escadas, de atribuição a mensagem e de mensagem a acumulação, no React e no Solid
(ADR 0029). É a mesma refatoração em duas origens, e por isso uma comparação com
a mesma mudança: as duas saídas podem se comparar à maneira de Green e Petre. O
que ela diz é a resistência das origens àquela refatoração; das colunas de
chegada, ela não diz o que custa mudar o código depois (leitura nossa).

A comparação que falaria das colunas de chegada é outra: uma mudança preparada
antes, feita no React e feita no React com `useReducer`. Foi a da viscosidade
na segunda rodada até 06/12/2026: a volta empurrada pela ida na Reserva de
Passagem e o filtro dos jogos no Placar ao Vivo, em cada coluna nova e na de
origem, que saíram da análise com a mudança comparada (ADRs 0029 e 0050).

## Amostras de registro pelas DCs

Só a amostra 1 tem posição, e é a dos autores dela, sobre linguagens fora do TCC.
As outras duas param onde a posição começaria.

### Amostra 1: viscosidade em Roast e Siddiqi (1996)

Publicada, em BASIC e Prolog, sem interface gráfica:

- mudança: de um programa que calcula a média a um que calcula também a média sem
  os zeros (p. 5 e 7);
- repetição, em inserções e trocas de linha: BASIC 3, Prolog 13, Prolog modular 9
  (p. 7);
- efeito dominó, ao acumular a contagem filtrada: o BASIC nega a inicialização e
  o uso; o Prolog, só o uso; o Prolog modular, nenhum (p. 8 e 9);
- posição, dos autores: nesses exemplos, as duas viscosidades não se correlacionam
  (p. 9), e eles são cenários individuais, que não indicam com segurança a
  qualidade das modificações (p. 8 e 9).

### Amostra 2: viscosidade na comparação com a mesma mudança

Ilustração do instrumento, sem posição, sobre o commit 1cb5200e:

- mudança: `buscar` recebe o termo pronto, com as duas condições acima;
- nível: baixo, o `trim()` passa de dentro da função para a chamada, fora
  da mudança comparada;
- repetição: 2 lugares no Solid, 2 no Angular com *signals*; as 2 linhas a mais do
  Angular são da formatação;
- efeito dominó: depende da ordem; com o `trim()` de dentro apagado primeiro, a
  condição das pontas fica falsa até a chamada mudar; com a chamada mudada
  primeiro, continua verdadeira;
- com o que se confere: o cenário `5 termo repetido não busca`;
- posição: não se registra.

### Amostra 3: outras DCs na comparação com o mesmo comportamento

Ilustração do instrumento, sem posição, sobre o Contador com e sem *signals*. Só
fatos e a pergunta, como no guia de leitura:

- **Viscosidade.** Pelo ADR 0050, conta-se em quantos lugares uma mesma decisão
  aparece em cada lado; o que conta como uma mesma decisão se fixa no plano da
  leitura, e a amostra para antes dele.
- **Dependências ocultas.** Pergunta da ficha: cada dependência está indicada nos
  dois sentidos? Nos arquivos: na origem, o campo `contador` se escreve em
  `web-component/src/main.ts:29` e se lê em `:34`, com a chamada a `renderizar()`
  em `:30`; no destino, o `setContador` está em
  `web-component-signals/src/main.ts:24`, e a leitura `contador()`, dentro do
  `createEffect`, em `:31`.
- **Prolixidade.** Pergunta da ficha: quantos símbolos a notação pede para dizer algo?
  O `git diff` dá 12 inserções e 11 remoções sem comentários, e não separa as
  linhas pelos quatro baldes, o que a ficha pede; a contagem da
  DC é por implementação, e não pela saída do `git diff`.

O que essa comparação traz a essas DCs é o lugar onde olhar. A posição vem da
leitura de cada implementação.

## O que cada fonte sustenta

Lidas nas páginas citadas em 06/11/2026, salvo a versão publicada de Kölling e
McKay, conferida em 07/11/2026. Página impressa, salvo onde se diz PDF.

| Fonte | O que sustenta | Onde | Estado |
|---|---|---|---|
| Green e Petre 1996 (`green1996d`) | a viscosidade como resistência à mudança local, que depende da mudança; a primeira impressão pode enganar | p. 161 | conferido |
| Green e Petre 1996 | o teste: a mesma mudança preparada antes, um usuário experiente, o tempo | p. 162 | conferido |
| Blackwell e Green 2003 (`blackwell2003`) | muitas ações para uma meta; repetição e efeito dominó | p. 115 | conferido no capítulo; a cópia sem paginação traz o trecho na p. 9 do PDF |
| Blackwell e Green 2003 | a modificação da estrutura pede pouca viscosidade | p. 108-109 | conferido no capítulo |
| Green e Blackwell 1998 (`green1998`) | só um sistema é viscoso, e não a notação sozinha | p. 8 | conferido |
| Green e Blackwell 1998 | a modificação muda uma estrutura, possivelmente sem conteúdo novo | p. 10 | conferido |
| Green e Blackwell 1998 | a mudança no nível do plano; a impressão enganosa da mudança de nível baixo; a variação por operação | p. 12 | conferido |
| Roast e Siddiqi 1996 (`roast1996`) | repetição e efeito dominó; notação e ferramenta | p. 2 | conferido |
| Roast e Siddiqi 1996 | o objetivo como condição a atingir | p. 3 | conferido |
| Roast e Siddiqi 1996 | a mudança por objetivos, com a condição final falsa no começo; a linguagem mínima | p. 4 | conferido |
| Roast e Siddiqi 1996 | um objetivo perturba outro; a ordem, sem a ótima | p. 5 | conferido |
| Roast e Siddiqi 1996 | a definição não se aplica como está; a contagem 3, 13 e 9; os objetivos sobre as convenções do programa | p. 7 | conferido |
| Roast e Siddiqi 1996 | as perturbações; cenários individuais; nesses exemplos, as duas viscosidades não se correlacionam | p. 8-9 | conferido |
| Kölling e McKay 2016 (sem entrada) | renomear um objeto ou um método como viscosidade de efeito dominó; a função de refatoração dos ambientes maiores | p. 12:15 | conferido na versão publicada em 07/11/2026 |
| Kruchten, McNutt e McGuffin 2023 (sem entrada) | a viscosidade como distância entre especificações da mesma notação, por compressão | PDF p. 5 | conferido |
| Kruchten, McNutt e McGuffin 2023 | a medida é aproximação, e a relação com o esforço cognitivo fica para trabalho futuro | PDF p. 9 | conferido |

Cuidados:

- **Roast e Siddiqi (1996).** Workshop BCS-FACS, DOI 10.14236/ewic/FAC1996.12;
  cópia em
  `acervo/roast1996-formally-assessing-modifiability.pdf`,
  em que a página impressa é a do PDF menos 1. A cópia não diz se houve revisão
  por pares: não conferido. Uma tarefa por linguagem, sem participantes, sem
  interface gráfica, e só a viscosidade entre as DCs. Na p. 7, o começo da frase
  que comenta a tabela diz o contrário da tabela, e o fim concorda com ela:
  cita-se a tabela. A palavra *refactoring* não aparece no artigo.
- **Kölling e McKay (2016).** Cópia em
  `acervo/artigos/kolling2016-novice-heuristics.publicada.pdf`, a versão
  publicada, na p. 12:15 (no manuscrito aceito, na mesma pasta, é a 39:16);
  heurísticas para sistemas de programação de iniciantes. O renomear é
  exemplo, sem medida.
- **Kruchten, McNutt e McGuffin (2023).** Cópia em
  `acervo/artigos/kruchten2023-visualization-notations.pdf`, a versão v1 do arXiv,
  sem a paginação da revista (a versão publicada:
  https://ieeexplore.ieee.org/document/10294197, não lida, cuja compra o
  agente oferece ao autor antes de o artigo entrar numa frase de
  `texto/*.org`, a pedido dele em 06/11/2026); notações de
  visualização, sem interface gráfica. Eles atribuem a Pu e Kay a ligação entre a
  viscosidade e a distância de edição (PDF p. 3), e Pu e Kay não se leram.
- **"Mudança".** O termo geral (decisão do autor em 06/11/2026): um objetivo que
  começa falso e termina verdadeiro, no código ou na especificação; o código novo
  é o que se escreve em cada tecnologia para cumpri-lo. Os casos têm nome: a
  mudança que edita a especificação direto; a mudança no OpenSpec, a da interface
  nova; a refatoração, em que o comportamento fica igual; e a mudança comparada, que saiu em 06/12/2026
  (ADRs 0029 e 0050). A mudança entre rodadas, as 12 da rodada do código que
  cresce, saiu antes dela, em 02/12/2026. A mudança comparada e as 10 refatorações
  não tinham a mesma unidade: a mudança era um objetivo, feito em cada coluna,
  e as refatorações são 5 passos em 2 interfaces, desde a saída do Web
  Component com Effect em 05/12/2026.
  Em 06/11/2026, o verbete do `GLOSSARY.md` ainda abre pela mudança do
  OpenSpec.
- **A refatoração como mudança.** Roast e Siddiqi não a tratam. O apoio é indireto:
  a modificação pode mudar a estrutura sem conteúdo novo (Green e Blackwell 1998,
  p. 10), a da estrutura pede pouca viscosidade (Blackwell e Green 2003, p.
  108-109), e renomear um objeto ou um método é o exemplo de efeito dominó de
  Kölling e McKay (2016, p. 12:15), que citam a função de refatoração
  dos ambientes maiores. Que tudo isso valha para as refatorações daqui é leitura
  nossa.
- **Os nomes.** Nenhuma fonte lida separa as duas comparações por esses nomes, que
  são deste trabalho. "Diff" fica só para o comando `git diff`, o formato
  `.diff` e o nome do `latexdiff` (decisões do autor em 06/11/2026 e
  07/11/2026).

## Histórico

Escrita em 06/11/2026, a partir do achado Q3 de
`tmp/revisao/2026-11-05-cadeia-da-pesquisa/analise-e-conclusao.md` e do fichamento
de Roast e Siddiqi em
`tmp/revisao/2026-11-05-elos-da-cadeia/fichamento-roast-bhardwaz-courtney.md`,
ambos fora do git.

Em 10/11/2026, a nota passou às cinco interfaces do ADR 0002 e às rodadas
do ADR 0029 de 10/11/2026: 12 mudanças na segunda rodada (a do código que
cresce) e 12 refatorações na terceira, em duas interfaces, e o grafo das
versões, da Busca ao Placar ao Vivo, com o filtro dos jogos como a mudança
comparada (ADR 0050). O par do termo da Busca fica como ilustração.

Em 02/12/2026, a nota passou às duas rodadas do ADR 0029 revisto: a rodada
do código que cresce saiu da avaliação, a da refatoração passou a segunda,
e a mudança comparada, a viscosidade e o grafo do Placar ao Vivo ficaram só
entre a coluna de origem e a coluna nova, sem os dois tamanhos (ADR 0050).

Em 06/12/2026, a nota passou ao ADR 0029 da leitura só e ao ADR 0050 da
repetição no código pronto: a mudança comparada saiu da análise, com o
filtro dos jogos e a volta empurrada, e com ela o procedimento da
viscosidade e o grafo do Placar ao Vivo; o efeito dominó e a viscosidade
da amostra 3 passaram à regra do ADR 0050.

Em 07/12/2026, as rodadas saíram da conclusão e da ilustração, que passou
a mostrar o passo de uma coluna nova; ficam nos parágrafos que contam o
desenho anterior e no título de seção de `docs/metodo-da-avaliacao.md`
que a abertura cita.
