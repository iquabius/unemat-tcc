# Instruções para agentes: implementações do TCC (`interfaces-graficas/`)

Cada interface do *benchmark* de notação é implementada em várias
tecnologias, para comparação no TCC. As decisões de escopo (interfaces,
tecnologias) estão em `docs/adr/`; os termos, em `GLOSSARY.md` na
raiz; instalação e uso, em `interfaces-graficas/README.org`. O código que
o autor escreveu à mão fica congelado em `autorais/`, e o que sai da
análise sai do repositório, salvo o que o autor manda guardar em
`reserva/` (última seção).

A pasta de cada interface guarda o que vale para todas as tecnologias
dela (o `dominio.ts`, que o Contador não tem, o `estilo.css`, o
`cenas.mts`, as capturas, o teste de conformidade e o `README.org`) e
uma subpasta por tecnologia em
até três grupos (ADR 0025): `nucleo/`, com as implementações do
núcleo, as que a análise lê (ADR 0013), o Web Component, o Lit, o React
e o Solid nas quatro interfaces e, na rodada da refatoração, as cinco
colunas dela, todas com pasta na Reserva de Passagem e no Placar ao
Vivo (ADR 0029); e, opcional, `entorno/`, a do entorno
do núcleo, que nenhuma interface tem desde 09/11/2026, quando o Lit e o
Solid passaram a `nucleo/`; o Cycle.js, que iria para lá, foi aos
trabalhos futuros (ADR 0042). O terceiro grupo, `reserva/`, também é
opcional: guarda o código que sai da análise e do entorno e que o autor
mandar guardar. Com o nome antigo, `fora/`, ele guardou o Web Component
com *signals*, que saiu da análise e do entorno (ADR 0042) e do
repositório por decisão do autor de 10/11/2026 (última seção); desde
então, nenhuma interface tem a pasta. Os comandos daqui percorrem
`nucleo/` e `entorno/`, com o mesmo teste e as mesmas cenas, como em
`reserva-de-passagem/nucleo/react/` (o `GRUPOS` do
`implementacoes-web.mts` e os *workspaces* do `package.json`); a
`reserva/` entra nos dois no commit que lhe der código (decisão do
autor de 16/11/2026). O nome da tecnologia
não se repete entre os grupos, porque as capturas de uma interface
ficam numa pasta só, `capturas/<pasta>-<cena>.png`, e o
`implementacoes-web.mts` recusa o nome que está em dois.

No código, a variável de uma interface se chama `gui` (`guis` no
plural): `interface` é palavra reservada do TypeScript, e `pasta` já
nomeia outras pastas nos scripts (a servida no `implementacoes-web.mts`,
a das capturas no `capturar.mts`).

## Conferir as capturas a cada alteração

Toda alteração que possa mudar a tela ou o comportamento de uma
implementação exige conferir as capturas antes de dar o trabalho por pronto
ou commitar. Isso inclui o código de
`interfaces-graficas/<interface>/<grupo>/<tecnologia>/`, o
`estilo.css`, o `dominio.ts` e o `cenas.mts` de cada interface, o
`interfaces-graficas/capturar.mts`, o `interfaces-graficas/fonts.conf`,
o `interfaces-graficas/implementacoes-web.mts`, que lista, constrói e
serve as implementações, e as dependências (`package.json` e
`package-lock.json`).

1. Rode, de `interfaces-graficas/`, onde está o `package.json` dos
   *workspaces*:

   ```sh
   npm run capturas -- --conferir <interface>
   ```

   Sem `<interface>`, confere todas. O comando não grava nada: compara as
   imagens geradas agora com as versionadas em
   `interfaces-graficas/<interface>/capturas/` e sai com erro se alguma
   mudou, é nova ou sumiu.
2. Se o comando avisar que uma cena difere entre versões com as mesmas
   mudanças, alguma implementação foge da especificação da interface.
   Corrija antes de seguir: essas versões devem gerar imagens idênticas.
   Na mudança dentro de uma rodada, feita num commit por
   tecnologia (seção "Mudança numa especificação"), o aviso é esperado
   nos commits do meio da série, pela diferença entre as tecnologias que
   já têm a mudança e as que ainda não a têm, e a regra vale no commit da
   última.
3. Se alguma captura mudou:
   - **mudança intencional:** abra as imagens da pasta temporária que o
     comando indica, confirme que mostram o esperado, rode
     `npm run capturas -- <interface>` e inclua as imagens no mesmo commit
     do código;
   - **mudança não intencional:** é regressão. Corrija o código, não as
     imagens.
4. Relate o resultado da conferência ao usuário.

## Especificação: OpenSpec

A especificação de cada interface é
`interfaces-graficas/openspec/specs/<interface>/spec.md`, no esquema
*spec-driven* do OpenSpec 1.14.1, fixado em `package.json` (ADR 0030).
`<interface>` é o nome da pasta da interface em `interfaces-graficas/`
(`reserva-de-passagem`, `placar-ao-vivo`), a "capacidade" do OpenSpec. O
`README.org` da interface fica com a apresentação (a origem, onde está o
domínio, como rodar os testes) e aponta para o `spec.md`, sem repetir regra
nem mensagem. O fluxo de agente do OpenSpec fica de fora: nada de
`/opsx:*`, e `openspec init` ou `update` só com `--tools none`. Rode o CLI
pelo `npm run openspec -- <comando>`, que desliga a telemetria; o
`openspec` direto a envia.

### Formato

- Os cabeçalhos que o OpenSpec lê ficam em inglês, e todo o resto em
  português: `## Purpose`, `## Requirements`, `### Requirement: <nome>`,
  `#### Scenario: <nome>`, as seções `## ADDED Requirements` (e
  `MODIFIED`, `REMOVED`, `RENAMED`), `**Reason**` e `**Migration**` no
  delta, e `## Why`, `## What Changes`, `## Capabilities` e `## Impact` no
  `proposal.md`.
- Requisito: um parágrafo de até 500 caracteres, com "deve", e as
  mensagens da tela entre aspas, letra por letra. O `openspec validate`
  avisa que falta SHALL ou MUST; o `npm run conferir-especificacao`
  esconde só esse aviso.
- Cenário: `**DADO**` quando o estado anterior importa, `**QUANDO**`,
  `**ENTÃO**` e `**E**`, com os dados que o teste usa.
- **O nome do cenário é o nome de um `it`** do teste de conformidade,
  letra por letra, dentro do `requisito(...)` com o nome do requisito:
  `#### Scenario: 2 data inexistente` é o `it("2 data inexistente",
  ...)` do teste. Um cenário por `it`, sem sobra dos dois lados; o
  número do nome é o passo em que o teste o conferia até 10/11/2026,
  quando era uma jornada só, e não o do requisito. Regra que nenhum
  cenário confere (uma latência, um termo do domínio) entra no texto do
  requisito que a usa, ou ganha cenário.
- Cenário não é cena: a cena é um estado a capturar (`cenas.mts`).

`npm run conferir-especificacao`, de `interfaces-graficas/`, roda o
`openspec validate --all` e confere, em todo arquivo de
`interfaces-graficas/<interface>/` que chama `requisito(...)`, que os
requisitos e os `it` correspondem à especificação do módulo de cenários
ou à especificação viva nos demais arquivos. Cada cenário fica no seu
requisito. O comando exclui `autorais/`.
Rode-o antes de cada commit que mexa numa especificação ou num teste de
conformidade.

As chamadas de `requisito` e de `it`, com os nomes, vêm das regras do
ast-grep 0.51.1 (`@ast-grep/cli`, fixado no `package.json`), em
`ast-grep/regras/`, com a configuração no `sgconfig.yml`; o
TypeScript do conferidor compara os achados com a especificação (decisão do
autor de 10/11/2026, tcc-kyqf). A mesma pasta tem as regras dos termos
nos comentários (seção "Termos nos comentários"). Cada regra tem os
casos `valid` e `invalid` em `ast-grep/testes/`, e o `__snapshots__`
de lá guarda o trecho que cada caso acha, como o requisito que
contém o `it`. Mudou
uma regra, `npm run testar-regras` confere os casos; o caso novo pede
`npm run testar-regras -- -U`, que grava o *snapshot*, conferido à mão
antes do commit. A regra acha só a chamada escrita como `it("<nome>",
...)`: o `it.only`, o `it.skip`, o `it.each(...)("x")`, o `(it)("x")`, o
`it!("x")`, o `it<T>("x")` e o `it("x")` sem função não contam, e o
cenário sai como faltando, sem forma nova na regra (seção "Teste de
conformidade na web"). O ast-grep não reescreve o código das
interfaces.

### Contrato de responsabilidades

O contrato de cada interface (ADR 0048) fica em
`interfaces-graficas/openspec/specs/<interface>/contrato.md`, ao lado do
`spec.md`. O OpenSpec não o lê: o `openspec validate` e o `archive` o
deixam como está (conferido em 09/11/2026, com o arquivamento de um
delta numa cópia), e por isso ele não entra no `spec.md`, onde uma seção
a mais dependeria de o `archive` a manter. A forma segue a do `spec.md`
onde as duas se parecem:

- o título é o da especificação, seguido de ": contrato de
  responsabilidades", e o parágrafo de abertura, no papel do
  `## Purpose`, diz o que o arquivo fixa;
- uma seção por pergunta do ADR, nesta ordem e com estes cabeçalhos:
  `## Estado`, `## Derivado`, `## Eventos`, `## Tela` e `## Componentes`,
  e, quando há, `## Declarado`, com a diferença que a regra deixa entre
  as tecnologias e que o texto do TCC declara;
- cada seção abre com a regra comum, um parágrafo com "deve", como o
  requisito, e segue, onde a forma muda, numa lista com a tecnologia em
  negrito, como as palavras dos cenários: `- **Lit**: ...`; a seção
  Declarado, que não tem forma comum, é só a lista;
- a fonte da forma comum vai entre parênteses, como no ADR: a página da
  documentação (react.dev, *Choosing the State Structure*) ou o ADR.

A mudança de uma especificação que muda o contrato edita o
`contrato.md` no commit do teste de conformidade, sem delta, e o código
de cada tecnologia o segue no commit dela.

### Interface nova

A interface nova entra como *delta spec*, pelos passos abaixo, que
adaptam os de "Mudança numa especificação", para a especificação ser
revisada antes do código:

1. `npm run openspec -- new change especificar-<interface>`. O delta, em
   `specs/<interface>/spec.md`, tem o `## Purpose` (uma ou duas frases, com
   50 caracteres ou mais) e só `## ADDED Requirements`; o `proposal.md`
   põe a interface em `### New Capabilities`; o `tasks.md` lista o
   teste de conformidade, os arquivos comuns da interface e o
   arquivamento, com a conferência de cada item, e deixa as tecnologias
   na seção `## Workflow follow-up`.
2. `npm run conferir-especificacao` e commit da proposta, que o autor
   revisa antes do resto.
3. Um commit com o `dominio.ts`, quando a interface tem regras comuns
   às implementações (o Contador não tem), o teste de conformidade da
   web (o `conformidade.test.ts` e o `cenarios/base.ts`, com um `it` por
   cenário), o `README.org` e o `contrato.md` da interface e o
   arquivamento,
   que cria `interfaces-graficas/openspec/specs/<interface>/spec.md`;
   troque o título que o `archive` escreve (`# <interface> Specification`)
   pelo nome da interface.
4. Um commit por tecnologia, com as capturas dela (seção acima) e o
   `README.org` da pasta (seção "Receita, fontes e registro de cada
   mudança"); o `cenas.mts` e o `estilo.css` da interface entram no
   commit da primeira.

### Mudança numa especificação

Nenhuma interface tem uma mudança no OpenSpec feita em pastas próprias
desde o commit "Tira das interfaces as versões com a volta e com o
filtro". A mudança comparada (a volta empurrada pela ida da Reserva
de Passagem e o filtro do Placar ao Vivo, e, até 05/12/2026, a
quarentena do Login) saiu da análise em 06/12/2026 (ADRs 0029 e
0050), e as 14 pastas dela saíram do repositório nesse commit, com os
`.diff`, os módulos de cenários e de cenas, a especificação em
`versoes/` e os deltas arquivados; o commit anterior a ele os tem. A rodada do código que cresce, que saiu da avaliação em
02/12/2026, fazia 12 mudanças nas cinco interfaces, a quarentena e o
filtro entre elas, sobre o código que crescia; a tag v0.13 guarda as
pastas, os deltas e os testes delas. Os comandos daqui ainda compõem
as versões pelo nome da pasta, e as regras abaixo valem para a
mudança que entrar assim: ela entra como *delta spec*, pelos passos
abaixo, e o delta arquivado é o que o texto cita como a mudança (ADR
0030).

Cada versão, um nó do grafo das versões, é uma pasta, com o teste
dela, e a saída de cada comparação vem do `git diff --no-index` entre
duas pastas e se grava num `.diff`, sem commit nem ramo por versão.
Desde o commit "Tira das interfaces as versões com a volta e com o
filtro", as únicas comparações gravadas são as dos passos da refatoração
(seção "Rodada da refatoração e entorno do núcleo: uma pasta por
versão"). As regras abaixo seguem as decisões do autor de 10/11/2026
(tcc-q8bi).

- **A pasta.** A versão fica ao lado da pasta da tecnologia, no mesmo
  grupo, com as mudanças que ela tem depois de "+", como
  `nucleo/<tecnologia>+<mudança>/`; a refatoração fica numa pasta da
  coluna nova, como `nucleo/react-reducer/`. O primeiro passo de cada
  tecnologia parte de `nucleo/<tecnologia>/`, e os outros, da coluna
  do passo anterior (seção "Rodada da refatoração e entorno do núcleo:
  uma pasta por versão"). Na mesma profundidade, os caminhos
  relativos ao `dominio.ts`, ao `estilo.css` e à `pagina.ts` não
  mudam, e a saída do `git diff` mostra só a mudança. O nome curto de
  cada mudança é uma palavra sem acento.
- **O que fica na interface.** O `dominio.ts` e o `estilo.css` são um
  por interface e crescem com as mudanças: a regra que uma mudança
  altera ganha um nome novo, e o antigo fica enquanto uma pasta o usar;
  o nome que só as pastas removidas usavam sai depois da remoção (seção
  "Autorais e o que sai da análise").
- **O teste de cada versão.** O `conformidade.test.ts` monta a suíte do
  Vitest com `cenarios/base.ts` e os módulos `cenarios/<mudança>.ts`,
  na ordem do nome da pasta. Cada módulo exporta por padrão uma
  função que registra os cenários e recebe a tela e a função
  `requisito`. Use `requisito("Nome", (it) => { ... })`: o `it` recebido
  registra os cenários que ainda valem. O Vitest dirige o Chromium
  pelo Playwright.
  Rode `npm run conformidade -- <interface>/<pasta>` para uma versão.
- **A especificação por mudança.** Junto do módulo de cenários, grave
  os requisitos e cenários que a mudança acrescenta ou altera em
  `openspec/specs/<interface>/versoes/<mudança>.md`, com os títulos
  `Requirement` e `Scenario`. Um cenário com os mesmos nomes de
  requisito e cenário substitui o anterior. Use `#### Remove Scenario:
  <nome>` sob o requisito para retirar um cenário. Use
  `### Remove Requirement: <nome>` para retirar um requisito inteiro.
  Para renomear, retire o nome anterior e registre o novo. Ao arquivar a
  primeira extensão, preserve a especificação anterior em
  `versoes/base.md`. Liste as mudanças arquivadas em `versoes/ordem.txt`,
  uma por linha na ordem de composição que reproduz a especificação
  viva. O conferidor compara as duas nos nomes dos requisitos e cenários.
- **As capturas.** `capturas/<pasta>-<cena>.png`, e o aviso de captura
  diferente compara só as pastas com as mesmas mudanças. Um módulo
  `cenas/<mudança>.mts` exporta `cenas` e acrescenta ou substitui
  cenas pelo nome.
- **Os `.diff`.** `<interface>/comparacoes/<origem>..<destino>.diff`
  (`react..react-reducer.diff`), gravados por um script a partir da
  lista das arestas do grafo, só com os arquivos versionados (sem
  `dist/` nem `node_modules/`) e sem o `README.org` da pasta (seção
  "Receita, fontes e registro de cada mudança"), e conferidos por um
  `--conferir`, como as capturas. Em `comparacoes/arestas.txt`, escreva
  uma aresta `origem..destino` por linha. Inclua os arquivos da versão
  no índice do Git e rode `npm run comparacoes -- <interface>`. O
  comando lê os arquivos de trabalho que constam do índice. Rode
  `npm run comparacoes -- --conferir <interface>` para conferir. Cada
  saída entra no commit da pasta de destino.

A mudança dentro de uma rodada (correção, redação, as regras e os
controles novos da primeira rodada, como o envio que ignora o reenvio)
edita o `spec.md` direto, sem proposta nem
arquivamento: um commit que muda a especificação, o teste de conformidade
e os arquivos da interface que citam a regra, com `npm run
conferir-especificacao` antes, e depois um commit por tecnologia, na mesma
ordem em todas (ADR 0029). O nome novo do domínio entra no commit da
especificação, que vem antes de todas as tecnologias que o importam, como
o `CanalDaSessao` e o `AVISO_DE_SAIDA` do Login em 10/11/2026. O estilo
do controle novo, no `estilo.css`, entra no commit da primeira
tecnologia que o mostra, como foi o do Exibir do Login, no do Web
Component: o `--conferir` desse commit diz se ele mudou as capturas das
outras. A troca de um nome do domínio vai num commit só, com todas as
tecnologias, porque um commit por tecnologia quebraria a construção das
outras. O nome que sai do domínio quebra a construção do mesmo jeito:
sai no commit da última tecnologia da análise que o usa, e não no da
especificação, como o `ESPERA_MS` da Busca em 17/10/2026. O `cenas.mts`
que muda com a regra nova, com nome que sai ou sem ele, vai no commit
da última tecnologia, porque, num commit anterior, as cenas novas
mudariam as capturas das tecnologias que ainda seguem a regra antiga. O
porquê de cada commit vai na mensagem dele.

Passos do *delta spec*:

1. `npm run openspec -- new change <nome>`, com o nome em português, em
   *kebab-case*, verbo e objeto (`empurrar-volta-pela-ida`). Na
   pasta `interfaces-graficas/openspec/changes/<nome>/`:
   - `proposal.md`: o porquê, com o ADR de origem; o que muda; a interface
     modificada, em `### Modified Capabilities`; o impacto, com as
     tecnologias, os arquivos da interface que citam a regra (como o
     `README.org`) e a tarefa do bd;
   - `specs/<interface>/spec.md`, o delta. Uma regra que muda várias
     interfaces é uma mudança só, com um delta por interface:
     - `ADDED` com requisito e cenários inteiros;
     - `MODIFIED` com o requisito inteiro copiado da especificação viva e
       editado: o texto do requisito e o de um cenário mudam, e um cenário
       novo entra, mas nenhum cenário da especificação viva fica de fora.
       O OpenSpec 1.14.1 recusa o `MODIFIED` que omite um cenário, no
       `validate` e no `archive`;
     - renomear ou tirar um cenário: o requisito sai em `REMOVED` e volta
       em `ADDED`, com outro nome. O mesmo nome nos dois o `validate`
       recusa, e o `RENAMED` não ajuda, porque o `MODIFIED` com o nome
       novo é comparado aos cenários do requisito antigo. O `archive` põe
       o `ADDED` no fim da especificação viva, e o commit do arquivamento
       o devolve à ordem à mão (a mudança `trocar-cotacoes-por-placares`
       fez assim com três requisitos do Placar ao Vivo);
     - `REMOVED` só com o nome, `**Reason**` e `**Migration**`;
     - `RENAMED` com `FROM:`/`TO:`, só para o nome do requisito;
   - `tasks.md`: só o teste de conformidade, os arquivos da interface que
     citam a regra (como o `README.org`) e o arquivamento, com a
     conferência de cada item; as tecnologias ficam na tarefa do bd e na
     seção `## Workflow follow-up`;
   - sem `design.md`: decisão de método vai para um ADR.
2. `npm run conferir-especificacao` e commit da proposta, que o autor
   revisa antes do resto.
3. Um commit com o módulo de cenários da mudança
   (`<interface>/cenarios/<mudança>.ts`), a especificação por mudança,
   as cenas dela e os arquivos
   da interface que citam a regra, que arquiva a mudança:
   `npm run openspec -- archive <nome> --yes` funde o delta em `specs/` e
   move a pasta para `changes/archive/AAAA-MM-DD-<nome>/`. A especificação
   viva já inclui a mudança. As versões anteriores continuam a executar os
   cenários que correspondem às mudanças nos nomes das suas pastas.
4. Um commit por tecnologia, na mesma ordem em todas (ADR 0029), que
   copia a pasta da versão anterior para a da nova, faz a mudança nela
   pela receita, escreve o `README.org` da pasta (seção seguinte) e
   grava o `.diff` da aresta, com o teste de conformidade passando e
   as capturas conferidas; a pasta anterior fica como estava.

A mudança não se porta para o código de `autorais/`, que é registro.

## Receita, fontes e registro de cada mudança

O código das interfaces é escrito por agentes de IA, e o caminho de um
agente não é o de um programador humano. Por isso, todo agente que
implementa uma interface ou faz nela uma mudança, a refatoração e o
passo da rodada da refatoração inclusive, fixa antes o que vai fazer, busca a
forma numa ordem fixa de fontes e registra o caminho ao lado do código,
para a análise da fase 2 ter os detalhes de cada mudança (decisões do
autor de 10/11/2026, tcc-q6zr).

### O que se mede e o que é achado

A viscosidade se conta pela repetição no código pronto, em quantos
lugares uma mesma decisão aparece no código escrito, e o efeito
dominó fica sem leitura (ADR 0050, revisto em 06/12/2026, quando a
mudança comparada saiu). A base é fixa: o código de cada
implementação, com o contrato de responsabilidades, no uso que a
documentação da tecnologia recomenda, e nenhum se reescreve para mudar
a contagem; nas colunas com forma de controle, que a documentação não
mostra, essa forma fica como o passo a fixou. O que conta como uma
mesma decisão se fixa no plano da leitura, antes dela.

O resto do caminho do agente (o que ele leu, as rotas que
abandonou, as tentativas) é achado, e não medida: vai ao `README.org`
da pasta e pode entrar na análise como observação, mas não decide o
rótulo de uma DC.

### A receita, antes da mudança

Antes de editar, o agente escreve a receita da mudança: o objetivo, os
cenários do teste de conformidade que a conferem, pelo nome do `it`, e
a ordem dos passos. A receita é a mesma em todas as tecnologias que
fazem a mudança: escrita antes da primeira e copiada igual no
`README.org` de cada pasta da mudança. É como Green e Petre (1996, p.
162) separaram o tempo de resolver a mudança do de editá-la: um autor
construiu a modificação antes, e o usuário experiente cronometrado
recebeu o programa original e o resultado pronto. O desvio da receita
vai ao `README.org`, com o motivo, e a receita escrita antes não se
reescreve, salvo o erro de fato, a frase que diz da mudança o que
nenhuma pasta dela faz: esse se conserta no lugar, em todas as cópias,
e na especificação, se ela tiver o mesmo erro (decisão do autor de
11/11/2026, tcc-j2qd).

### A ordem das fontes da forma idiomática

A forma de cada implementação e de cada mudança se busca nesta ordem, a
mesma da tcc-gnw9:

1. a documentação oficial da versão fixada no `package.json`
   (react.dev, docs.solidjs.com, lit.dev, o MDN para o Web Component,
   rxjs.dev);
2. os exemplos oficiais e os repositórios dos mantenedores, e as
   implementações públicas das tarefas adaptadas: o 7GUIs
   (eugenkiss.github.io/7guis), o TodoMVC e o Component Party
   (component-party.dev);
3. o texto de alguém do time da tecnologia;
4. na falta das três, um autor reconhecido pela comunidade da
   tecnologia, com o motivo dito; a posição no Google não é critério,
   porque mede a popularidade, e não a correção.

A skill do projeto `forma-idiomatica` aplica essa ordem, com a busca e
a lente de especialista. Cada fonte usada vai ao `README.org` da
pasta, com o link, a data, a licença e o que ela valida, ou, quando a
fonte já está assim no `README.org` de outra pasta, numa remissão pelo
caminho a ele que nomeia as fontes que valem. A fonte não
passa por cima do contrato de responsabilidades, que continua valendo
depois da mudança (ADR 0048): onde a forma da fonte o
quebraria, vale o contrato, e o `README.org` diz a forma recusada.

### O registro por pasta: `README.org`

Cada pasta de implementação ou de versão
(`reserva-de-passagem/nucleo/react/`, `nucleo/react-reducer/`) tem um `README.org` ao lado do código,
no git, que entra no commit da pasta; ainda não o têm o Lit, o React e
o Web Component do Contador e da Planilha. O nome segue a convenção dos
arquivos de nome padronizado (`README.org`, `AGENTS.md`), e as
minúsculas ficam para os nomes que o projeto inventa. A nota da tarefa
do `bd` só aponta para ele. É outro arquivo que o `README.org` da
interface, que fica com a apresentação (seção "Especificação:
OpenSpec").

Na pasta copiada da versão anterior, por um passo da rodada da
refatoração ou por uma mudança em pasta própria, o `README.org` registra o que a criou,
e não o da anterior: ele começa um arquivo novo, que aponta para o da
anterior. Na primeira rodada, a pasta se edita no lugar, e o
`README.org` ganha uma seção por mudança dentro da rodada, na ordem dos
commits, com o título "Mudança: <o que muda>", e não "Passo", que no
`GLOSSARY.md` é a passagem de uma implementação a outra. A mudança
dentro da rodada que alcança também as pastas de versão as edita no
lugar: a seção completa fica no `README.org` da primeira pasta que tem o
código mudado, e o de cada pasta de versão ganha uma seção curta, com o
mesmo título, que diz o que mudou ali e aponta para ela (decisão do
autor de 17/11/2026). A seção curta não repete a receita, as fontes nem
o resto do registro, que valem pela completa: é a exceção à cópia da
receita em cada pasta da mudança (acima) e à lista do que o registro
leva em toda pasta (abaixo). O arquivo não é notação: o script dos
`.diff` das comparações (`npm run comparacoes`) o deixa de fora, e a
contagem de linhas da prolixidade (ADR 0017, tcc-hlh7), quando for
escrita, também. As pastas feitas antes de 10/11/2026 nasceram sem ele,
e a mudança seguinte que parte de uma delas o escreve na pasta dele.

O que ele registra, em toda pasta:

- a receita e o desvio dela, com o motivo (acima);
- os passos que o agente fez, na ordem, com as rotas exploradas e
  abandonadas e o motivo;
- as decisões e as APIs, a escolhida e a recusada, com o
  `arquivo:linha` da biblioteca e a versão;
- as fontes da forma, com o link, a data, a licença e o que validam,
  ou a remissão pelo caminho às de outra pasta (acima);
- o que o teste pegou, e os defeitos introduzidos de propósito (seção
  "Teste de conformidade na web", último item) com o resultado;
- o que ficou para o autor confirmar.

Nos passos da rodada da refatoração e na mudança em pasta própria,
para as DCs da modificação, também:

- cada edição, na ordem, com o arquivo e se ela faz a mudança ou só
  restaura a consistência que outra quebrou, a de efeito dominó
  (Blackwell e Green 2003, p. 115), e, nesta, a condição que ficou
  falsa e o que a acusou, o `tsc` ou o cenário; desde 06/12/2026, o
  efeito dominó fica sem leitura (ADR 0050), e o registro dele é
  achado, como o resto do caminho do agente;
- as repetições da mesma edição;
- o que o agente leu ou buscou antes de editar (dependências ocultas e
  visibilidade);
- os erros que o `tsc` ou o teste pegaram no meio (propensão a erros);
- a ordem que a mudança forçou, e se o teste rodava com o código
  incompleto (compromisso prematuro e avaliação progressiva).

A citação do código da pasta é literal, para se achar por busca no
código: a declaração ou a chamada como está escrita
(`private tratarEnvio(evento: SubmitEvent)`,
`this.controlador?.abort();`,
`@state() private tipo: TipoDeViagem = TIPOS_DE_VIAGEM.ida;`), com
reticências no trecho cortado (`addEventListener("click", ...)`), e,
onde a frase só nomeia a função, a variável ou o componente, o
identificador sem parênteses nem atributos (`tratarEnvio`,
`erroDaVolta`).
Vale também na receita, onde
a forma da citação não muda o plano. O código de antes da mudança e o
defeito introduzido de propósito se citam como estavam, ou se
descrevem; a rota recusada, na forma que teria no código da pasta; a API de uma biblioteca e a forma que uma
fonte valida, como a documentação as escreve (`HTMLElement.focus()`,
`<Show>`); o comando do shell, como se digita, com um marcador no
lugar do que varia (`npm run conformidade --
reserva-de-passagem/<tecnologia>`); e o elemento do HTML, pela
etiqueta (`<tr>`) (decisão do autor de 11/11/2026, tcc-j2qd).

O que vale para mais de uma pasta vai a
`docs/achados-das-implementacoes.md`, com a data e o commit, e o
`README.org` de cada pasta aponta para a entrada; o resto fica no
`README.org` da pasta. O caso que motivou a regra: os detalhes da
ponte do Web Component ao Effect (tcc-rlxs) ficaram na nota da
tarefa e num protótipo fora do git, com só um resumo neste arquivo
até 05/12/2026 (a seção "Rodada da refatoração e entorno do núcleo:
uma pasta por versão" hoje só aponta o commit anterior à remoção), e
as pastas da coluna `web-component-effect` os registraram de novo no
`README.org` delas, até a coluna sair, em 05/12/2026.

## Interface ou implementação nova

- Cada interface tem a especificação em
  `interfaces-graficas/openspec/specs/<interface>/` (seção acima) e um
  `README.org` com a apresentação. Regras de domínio compartilhadas pelas
  implementações web ficam num `dominio.ts` da interface.
- O derivado sai da regra do domínio por um caminho que se escreve no
  componente (ADR 0010, decisões do autor de 16/11/2026 e 17/11/2026). O
  domínio guarda as funções e as tabelas de valores fixos; as que
  nomeiam valores, como as mensagens, o rótulo que muda com o estado e
  os tipos de viagem da Reserva, vão em objeto literal com `as const`, e
  não em `enum` (TypeScript Handbook, *Enums*, "Objects vs Enums").
  Entra no domínio, numa função, a regra que a especificação dá, para se
  escrever num lugar só, como o requisito "Campo desabilitado não
  conta" da Reserva; a
  função que só daria nome a um `!`, a um `===` ou a um `.some(Boolean)`
  não entra. A escolha entre os valores pelo estado
  (`pausado ? ROTULOS.retomar : ROTULOS.pausar`, no Placar), a
  conversão do resultado para a tela (o `disabled={!idaEVolta}` da
  Reserva) e a junção de resultados já calculados se escrevem
  no componente, e o rótulo fixo de um controle fica na marcação. O
  `contrato.md` do Placar ao Vivo e da Reserva de Passagem
  diz, no Derivado, de que regra sai cada derivado.
- As escolhas de projeto seguem um contrato de responsabilidades comum
  às tecnologias da interface, fixado antes da leitura da primeira
  rodada e mantido nos passos da refatoração (ADR 0048): quem
  guarda cada estado, onde fica o derivado, quem recebe o evento e
  altera o estado, de que forma o estado chega à tela e quanto cada
  componente abrange. A forma comum é a que a documentação de uma das
  tecnologias descreve, se a outra a escreve sem API a mais; se nenhuma
  documentação decide, vale a do passo anterior. O contrato de cada
  interface está no `contrato.md` da especificação (seção "Contrato de
  responsabilidades", acima), e o código das quatro tecnologias o segue;
  os itens do Lit e do Solid, abaixo, dizem onde o contrato os afasta do
  passo anterior.
- O valor fixo do domínio que imita um dado do mundo, como uma cotação
  ou uma taxa, vem de uma fonte real, de qualquer data, com a cópia em
  `acervo/` e a linha em `acervo/procedencia.tsv`, e não de um número
  escolhido para o teste (decisão do autor de 19/10/2026, quando a
  cotação do conversor de moedas passou a ser a PTAX do Banco Central de
  16/10/2026). A fonte se busca antes da proposta, e os cenários se
  conferem com o valor real.
- O domínio levado a outra linguagem fica o mais limpo possível: a
  diferença numa entrada-limite que vem de uma peculiaridade do
  JavaScript (o `Date` que lê os anos 0 a 99 como 19xx, o `\s` e o
  `trim()` com os espaços Unicode) não se imita. O agente a relata e
  propõe registrá-la em `docs/achados-das-implementacoes.md` (decisão do
  autor de 26/09/2026, quando o código a mais para igualar um porte não
  compensou).
- Cada exigência de coordenação que se descreve de uma interface, no
  `README.org`, na especificação ou no texto do TCC, vem com o que ela dá
  ao usuário final, no papel do **ENTÃO** que os cenários já usam
  (*Given-When-Then*, do BDD): a exigência técnica e, em seguida, "para o
  usuário ...", como em "cancela a inscrição ao sair da tela, para o
  usuário não gastar rede e bateria com um painel que não vê". A frase
  técnica diz o que o programa faz, e a ilustrativa, por que a aplicação
  real o pede; a passada de revisão do texto confere as duas (skill
  `revisao-de-texto`).
- A página que hospeda a interface é `interfaces-graficas/pagina.ts`,
  comum às tecnologias e importada por caminho relativo, como o
  `dominio.ts` (ADR 0043): um roteador de hash sem visual, que monta a
  interface no contêiner `#raiz` em qualquer rota, inclusive sem hash, e a
  tira da página em `#/`. O `main` de cada implementação termina em
  `hospedar(montar)`, com o par montar e desmontar no idioma da
  tecnologia: no Web Component e no Lit, o `createElement` e o
  `append` do elemento, e o `remove()`, que dispara o
  `disconnectedCallback`; no React, o
  `createRoot(conteiner).render(...)` e o `unmount()` da raiz; no Solid,
  o `render(...)`, que já devolve o `dispose`. O `index.html` traz o
  contêiner, `<main id="raiz" class="<classe do layout>">`. A limpeza ao
  sair da tela (o `disconnectedCallback`, o retorno do `useEffect`, o
  retorno da função do `onSettled` ou do efeito) fica na
  implementação: é o que se compara. O Contador e a Planilha, que nada
  abrem (ADR 0029), montam direto no `index.html`, sem a página.
- Crie o `cenas.mts` da interface (estados a capturar), gere as capturas com
  `npm run capturas -- <interface>` e versione-as no mesmo commit.
- Implementações web em TypeScript, sem bibliotecas além do que cada
  tecnologia traz (ADR 0029): o RxJS só nas implementações da
  rodada da refatoração que o nomeiam, e as bibliotecas do entorno do núcleo só
  nele (seção seguinte).
- No Web Component, o esqueleto da tela se escreve em HTML num texto
  (marcado `/* HTML */`), atribuído ao `innerHTML` uma vez, e as partes
  repetidas (itens de lista, linhas de tabela) se criam com
  `createElement` e `append`, como a própria ilha, que o gancho de
  montagem cria e põe no contêiner da página comum (item acima). A tela
  muda por `textContent`,
  atributos e `hidden` nos nós já montados, e a coleção que muda se
  altera no lugar: a linha nova entra por `append`, a que sai, por
  `remove()`, e a que só sai da vista ganha `hidden`, como as linhas
  que o filtro do Placar ao Vivo escondia no Web Component até
  05/12/2026;
  quando uma regra de `display` do `estilo.css` venceria o `hidden`, o
  mesmo arquivo traz a regra `[hidden]` com
  `display: none !important`, como o do Placar ao Vivo trazia até o
  commit "Tira do domínio e do estilo o que só a volta e o filtro
  usavam". Nenhum dado
  entra no `innerHTML`: o texto vai por `textContent` ou pelo `append`
  de um texto, que também cria um nó de texto, e o tratador de
  um item, por `addEventListener` no elemento criado, e não por
  delegação com `data-*`. Nas amostras de programas reais sem
  biblioteca lidas em 15/10/2026 e 21/10/2026
  (`docs/plataformas/web.md`, seção "Como Web Components sem
  biblioteca montam a tela"), o HTML num texto é uma das formas de
  escrever o esqueleto em HTML, ao lado do `<template>` clonado e do
  HTML que o servidor envia, e a atualização muda `textContent` e
  atributos em nós guardados; na de 15/10/2026, o laço com
  `createElement`, ou que cria um elemento personalizado, monta a
  maior parte das coleções, com os números na subseção "Contagens" da
  mesma seção. Na conclusão da seção, porém, a coleção que muda se
  esvazia e se remonta (`replaceChildren`, `textContent = ""`), com
  as exceções na tabela dela. A nota diz que nenhum levantamento
  sistemático classifica a forma de montagem, e o ADR 0037 diz as
  alternativas e o custo. A constante `as const` do domínio, que não
  vem do usuário nem do servidor, não é dado, e entra de um de dois
  modos, conforme o que o esqueleto escreve (decisões do autor de
  17/11/2026):
  - o que o esqueleto já escreve, como o rótulo de um controle que
    muda com o estado, que por isso vem do domínio (o rótulo fixo,
    como o "Reservar" da Reserva, fica na marcação), ou o `value` de uma
    opção, entra por `${...}`:
    `<button type="button" class="pausa">${ROTULOS.pausar}</button>`,
    no Placar, e `<option value="${TIPOS_DE_VIAGEM.ida}">...`, na
    Reserva;
  - o que fica vazio no esqueleto, como a mensagem da região de
    status, entra pelo `textContent` que o `connectedCallback` escreve
    ou chama, como as que os tratadores escrevem depois:
    `this.situacao.textContent = MENSAGENS.aguardando;`, no Placar.

  As partes repetidas seguem a regra do começo deste item.
- No Lit (`<interface>/nucleo/lit/`), a implementação é a do Web
  Component da interface em tudo que não é a ligação do estado com a tela
  e a cópia do dado (decisões do autor em 25/10/2026, tcc-cp6c e
  tcc-f50c) e, no Placar ao Vivo, a estrutura do
  estado, que é a do React, como a documentação dele recomenda (ADR
  0048): a mesma classe, registrada
  com `customElements.define`, a mesma orquestração e o mesmo gancho de
  montagem da página comum, ou a montagem direta no `index.html` no
  Contador e na Planilha. A forma de cada parte,
  abaixo, vem das sete
  implementações (25/10/2026):
  - sem *shadow DOM*: `createRenderRoot()` devolve o próprio elemento,
    para o `estilo.css` comum valer;
  - o estado que a tela mostra é `@state()`, inclusive o que o Web
    Component guarda como estado da coordenação, como a `chegada` do
    último lote do Placar, com o porquê num comentário; a conexão do Placar, não: a tela
    mostra a pausa, que o Lit guarda em `pausado`, como o React, e o
    tratador abre e fecha a conexão, como no Web Component; o
    tratador o altera e o `render()` descreve a tela num *template* do
    `html` do Lit, com o mesmo HTML e as mesmas classes do esqueleto do
    Web Component, menos os atributos que ele só usa para achar o nó,
    como o `data-erro` da Reserva, porque o *template* já liga o nó; o
    que some da tela sai pela condição no *template*, como no React
    (lit.dev, *Conditionals*), e a região de status fica com `hidden`
    em todas as tecnologias (ADR 0048);
  - as partes repetidas saem de um `map` no *template*, no lugar do laço
    de `createElement`, porque é isso que a re-renderização muda na
    montagem; o `repeat` do Lit, que guarda cada item pela chave, só
    onde a identidade do nó de cada item importa: onde os itens se
    reordenam, ou entram e saem do meio da lista, em que o `map`
    reaproveitaria o nó da linha removida para a seguinte; nenhuma das
    quatro o pede;
  - o campo de texto leva o estado pelo `.value` quando o programa troca
    o texto dele depois de o usuário o editar, como o Esc da Planilha e,
    até 09/11/2026, a escolha da Busca, porque, depois da edição, o
    atributo `value` já não muda o texto mostrado; a Reserva, que na
    primeira rodada só escreve a data de hoje ao abrir, usa o mesmo
    `.value`. O Lit só
    escreve no campo o valor que mudou desde o último `render()`, e por
    isso o tratador do `@input` copia cada tecla para o estado; o campo
    em que o programa nunca escrevesse, nem ao abrir, só copiaria, sem
    `.value`, e nenhum Lit das quatro interfaces tem um assim;
  - a orquestração (a requisição, o relógio, a conexão, o ouvinte) se
    escreve como no Web Component, no tratador, no `connectedCallback`
    e no `disconnectedCallback`, que chamam o `super`, e não como no
    Solid;
  - o elemento que um tratador chama (o `showModal()` de um diálogo) vem
    de `@query`, e o que o *template* não monta, como o desenho no
    canvas, se faz no `updated()`;
  - o que o Web Component altera no lugar, como os mapas da Planilha e,
    até 09/11/2026, a lista do Desenhador de Círculos, se troca por uma
    cópia, como no React, porque o Lit compara o `@state()` por
    referência e a documentação dele recomenda os dados imutáveis: o
    passo do Web Component ao Lit muda a propagação com o dado copiado,
    e o texto o declara (ADR 0013; decisão do autor em 25/10/2026,
    tcc-f50c). As arestas da Planilha, que a tela não mostra, não são
    `@state()` e se alteram no lugar, como no Web Component.

  Os decoradores são os do TypeScript (`experimentalDecorators` e
  `useDefineForClassFields: false` no `tsconfig.json` da
  implementação), como no modelo `lit-ts` do create-vite, sem Babel. O
  Lit com `@lit-labs/signals` fica fora: o `render()` continua a
  executar, o que poria a re-renderização contra um híbrido, e o pacote
  é experimental (`docs/plataformas/web.md`).
- O Solid (`<interface>/nucleo/solid/`) se lê como um passo a partir do
  React da interface, que muda a propagação, de re-renderização a
  granular, com o JSX num dialeto um pouco diferente (ADR 0013): o
  derivado num `createMemo` ou numa função, a leitura do estado por
  chamada, as partes repetidas em `<For>`. O código veio da cadeia de
  pares (até 30/10/2026), em que o Solid partia do Web Component com
  *signals*, e a orquestração dele é a daquele passo, como era o
  `createResource` da Busca, que o React não tem, até ela sair em
  09/11/2026; a diferença de orquestração que o passo trouxer se declara
  (ADR 0013). O contrato vale também aqui (ADR 0048): na Planilha, as
  fórmulas e os memos ficam em `Map`, como os mapas do React, e os
  dependentes ficam com os memos, que o Solid mantém, e se declaram (o
  `contrato.md` de cada interface). Desde 03/12/2026, o Solid é o
  `solid-js` 2, com a forma que a documentação dele recomenda: o
  `createEffect` em duas funções, a que lê os *signals* e a que age e
  devolve a limpeza; a abertura que vive com a tela na função do
  `onSettled`, que devolve a limpeza, e não no `onCleanup`, que a
  `solid-js` 2 reserva à limpeza dentro das computações; a classe
  condicional no `class` com objeto, sem o `classList`; e o `aria-*` de
  valor booleano com `"true"` e `"false"`, porque o `false` tira o
  atributo. A escrita num *signal* só aparece
  na leitura depois da microtarefa ou do `flush()`, e o tratador que
  lê o valor que acabou de escrever o passa por variável; o que precisa
  da tela já com a escrita, como o `focus()` num botão que ela
  habilita (o Próximo do Placar com filtro, até 04/12/2026), chama o
  `flush()` antes
  (`docs/achados-das-implementacoes.md`, entrada de 03/12/2026).

## Rodada da refatoração e entorno do núcleo: uma pasta por versão

A rodada da refatoração, a segunda, refatora o código da primeira da
Reserva de Passagem e do Placar ao Vivo, um modo de um eixo por passo, sem mudar o comportamento: cada
passo chega a uma implementação nova, numa subpasta própria ao lado da
de que parte, porque a análise lê cada coluna inteira, e não pela
saída do `git diff` contra a de origem: o React e o Solid nas três
orquestrações e o React com derivados no RxJS (ADRs 0013 e
0029; os nomes, decisões do autor em 31/10/2026 e 08/11/2026). Cada
passo dá uma pasta por interface, dez nos cinco passos das duas
interfaces, e cada uma passa no mesmo teste de conformidade e nas
mesmas cenas da pasta de que parte. Até 06/12/2026, cada passo dava
a mudança comparada feita na notação nova, como
`react-reducer+volta/`, pasta que saiu do repositório com o commit
"Tira das interfaces as versões com a volta e com o filtro" (ADRs
0029 e 0050; seção
"Mudança numa especificação"). O nome da coluna
(`react-reducer`) entra no `TECNOLOGIAS` do `implementacoes-web.mts`
no commit da primeira pasta dela; os *workspaces* do `package.json` já
cobrem cada pasta logo abaixo de `nucleo/` e de `entorno/`. As colunas, em
`nucleo/`:

- `react-reducer/`, a partir do React: a orquestração, de atribuição a
  mensagem, pela receita de três passos da documentação do React
  ("Extracting State Logic into a Reducer"): o tratador despacha uma
  ação, e um *reducer* puro devolve o estado novo, a forma recomendada;
- `react-rxjs/`, a partir do React com `useReducer`: a orquestração, de
  mensagem a acumulação, com o mesmo *reducer* no `scan` de um fluxo de
  ações e os derivados no corpo do componente, como no React, duas
  formas de controle, que nenhuma documentação mostra, para que cada
  passo mude uma coisa só e o seguinte mude só os derivados
  (`GLOSSARY.md`, verbete Passo de controle, forma de controle e forma
  recomendada);
- `solid-reducer/`, a partir do Solid: a orquestração, de atribuição a
  mensagem, com o tratador que despacha uma ação e o *reducer* puro do
  React com `useReducer`, uma forma de controle. O `solid-js` não tem
  primitiva como o `useReducer`, e o estado fica num *store* sem
  `reconcile` (decisão do autor em 10/11/2026, no protótipo da
  tcc-9pzo, ADR 0029), que, no `solid-js` 2, recebe o objeto inteiro:
  `const despachar = (acao: Acao) => setEstado(() =>
  reducer(snapshot(estado), acao))` (decisão do autor de 03/12/2026).
  O *setter* troca o primeiro nível e notifica só a chave que mudou,
  como os *signals* do Solid de origem, mas apaga a chave que o objeto
  novo omite, e por isso o *reducer* devolve sempre todas as chaves
  (`docs/achados-das-implementacoes.md`, entrada de 03/12/2026);
- `solid-rxjs/`, a partir do Solid com mensagem: a orquestração, de
  mensagem a acumulação, com o mesmo *reducer* no `scan` de um fluxo de
  ações, a mesma forma de controle do `scan` no React com RxJS;
- `react-rxjs-derivados/`, a partir do React com RxJS: a propagação dos
  derivados, do corpo do componente aos combinadores do RxJS, o
  declarativo nos dois eixos.

Duas leituras atravessam a propagação sem pasta nova, com as listagens
lado a lado (`docs/duas-comparacoes.md`): `react-reducer/` contra
`solid-reducer/`, e `react-rxjs/` contra `solid-rxjs/`. Com `react/`
contra `solid/`, que vem da primeira rodada, elas fecham o quadrado do
React e do Solid nas três orquestrações (ADR 0029).

A ponte do React ao RxJS se escreve com o `useSyncExternalStore`, que
vem no React e a deixa no código, como o `subscribe` do Web Component,
com o estado num `BehaviorSubject`, e não com o `@react-rxjs/core`, que
a esconde no `bind`; e a do Solid, com o `from` que vem no `solid-js`.
O protótipo do Login testou em 10/11/2026 a do React, com a limpeza ao
sair da tela (ADR 0029). Em 03/12/2026, o autor decidiu as formas
abaixo: as três primeiras no começo da rodada (notas da tcc-e0ef e da
tcc-prmz), e a última no meio dela, com o registro no `README.org` da
pasta `login-com-quarentena/nucleo/solid-rxjs/`, que saiu com o Login
em 05/12/2026 (o commit anterior ao da remoção a tem), e no de
`reserva-de-passagem/nucleo/solid-rxjs/`:

- a ponte do React ao RxJS é a loja preguiçosa do protótipo da
  tcc-uhhg, escrita no `src/main.tsx` ao lado do *reducer*, sem
  `useEffect`;
- a inscrição do RxJS se conta à parte do `contarConexoes()` e do
  `contarRelogios()` do Placar ao Vivo e do `contarAbertos()` da Reserva
  de Passagem, pelo `registrarInscricao()` e o `contarInscricoes()` do
  `dominio.ts` das duas, e o teste confere zero nos cenários da limpeza ao sair da tela;
  somada às outras contagens, ela mudaria os números que a base confere
  com a tela aberta;
- no React com derivados no RxJS, um `map` depois do `scan` devolve a
  vista, o estado com os derivados, guardada no `BehaviorSubject`, e o
  `scan` recomeça dela;
- a ponte do Solid ao RxJS, no `solid-js` 2, é o *store* derivado da
  fonte, `createStore<Estado>(() => from(loja.estado$), inicial, {`,
  no Placar, com `shallow: true,`, que notifica só a chave que mudou, e não o
  `createMemo(() => from(src))` do `CHEATSHEET.md` do `solid-js` 2.0.4,
  que guarda o estado inteiro num valor só. O `shallow` troca os valores
  por referência, como o *setter* do Solid com *reducer*: sem ele, o
  *store* derivado encaixa os objetos aninhados que chegam do fluxo nos
  que já guarda, e, no Placar ao Vivo, o lote anterior passava a
  mostrar o atual.

O XState, o `Observable`
do WICG, o Effection, o Effect e as bibliotecas do
ecossistema não entram: vão aos trabalhos futuros da conclusão (ADRs
0013, 0029 e 0042). O Web Component com Effect, a orquestração
sequencial, foi uma coluna da rodada até 05/12/2026, quando saiu, a
primeira da ordem de corte do ADR 0029; o commit anterior ao da
remoção tem as pastas `<interface>/nucleo/web-component-effect/`, com
o registro da ponte pelo `Stream.fromEventListener`, do agendador por
microtarefa que o relógio falso pede e do teclado da linha do Placar.

No entorno do núcleo, em `entorno/`, a tecnologia parte de uma
implementação do núcleo num passo só, numa pasta própria, e o passo que
muda mais de uma coisa se declara. O Lit e o Solid são do núcleo (ADR
0013), em `nucleo/`, e, das colunas da rodada da refatoração (acima),
nenhuma parte do Lit. Nenhuma interface tem `entorno/`: o ADR 0042
levou aos trabalhos futuros, em 10/11/2026, o `cycle/`, que, no
Login e no Placar ao Vivo, as interfaces da rodada da refatoração de
então, partiria do React com derivados no RxJS,
com o Cycle.js (`@cycle/run` 5.7.0, `@cycle/dom` 23.1.0, `xstream`
11.14.0). O passo mudaria de uma vez a biblioteca de fluxos, o modelo
de componente, os efeitos, que iriam a *drivers*, e a montagem da
tela, e o Placar ao Vivo levaria um *driver* escrito à mão, porque o
Cycle.js não tem um oficial para ele.

## Teste de conformidade na web

O teste de conformidade da interface é o `<interface>/conformidade.test.ts`,
em TypeScript, no Vitest (decisões do autor de 10/11/2026). Ele roda no
Node e dirige o Chromium pela biblioteca do Playwright, sobre o build de
cada versão, e só age pela página, sem importar o código de uma
tecnologia, para o mesmo arquivo servir a todas. A base comum, com os
passos que leem e mexem na página, fica em
`interfaces-graficas/conformidade/tela.ts`, e cada interface estende a
classe `Tela` com os dela.

Os cenários se escrevem em *Given-When-Then*, com os blocos do Vitest e
sem biblioteca de BDD:

- `requisito("<nome>", ...)` é o `### Requirement` da especificação, um
  `describe`;
- `dado`, `quando` e `e` são `describe` aninhados, com a descrição do
  **DADO**, do **QUANDO** e do **E** e o passo no `beforeEach`, que o
  Vitest roda antes de cada `it` de dentro, de fora para dentro: o
  caminho comum a vários cenários se escreve uma vez;
- `it("<nome>", ...)` é o `#### Scenario`, com o **ENTÃO** nos `expect`,
  sobre uma página nova: cada cenário fica isolado dos outros. O
  cenário cujos valores só fecham com as mudanças de antes, como os de
  "Só as dependentes" da Planilha, se encadeia num `e` dentro do
  anterior: o **DADO** dele na especificação resume o caminho dos
  `describe` de fora, e o `e` leva o **QUANDO** do cenário;
- `test(...)` fica para a verificação técnica avulsa, como uma função
  pura do domínio, e não para um cenário. Ele se escreve fora do
  `emCadaImplementacao`: dentro dele, a conferência da execução (abaixo)
  o reprova como fora da especificação.

O cenário não se foca nem se pula, e nada muda o que conta como
aprovado. O `it.only`, o `it.skip`, o `it("x", { only: true }, fn)` e o
`it` sem função reprovam já no `npm run lint` (seção "Formatação"),
pelas regras do Vitest e pelas restrições sobre o `it` recebido pelo
módulo de cenários. O
lint lê a sintaxe e deixa passar formas como o `it.todo`, o `skipIf` e
as opções numa variável. A garantia vem da execução, que vê o que o
Vitest de fato rodou, em qualquer forma escrita:

- o `allowOnly: false` do `interfaces-graficas/vitest.config.mts` faz
  falhar o cenário focado;
- o `conformidade.mts` compara o que rodou com a especificação composta: em cada
  versão escolhida, cada cenário (o requisito e o nome) tem de
  rodar uma vez e terminar aprovado. Isso reprova o cenário pulado
  (`skip`, `todo`, `skipIf`, `runIf`, o `ctx.skip()`), o que não
  chegou a rodar e o que nunca se registrou, como o `it` num `if`; o
  que roda duas vezes, como no `it.for` e no `describe.each`, que não
  marcam as opções do teste; e o teste que a especificação não tem,
  como o de nome formatado em cada linha. Reprova também o que leva
  `fails`, que aprova o que falha, `retry`, que o deixa tentar de novo,
  `repeats`, que o repete, `each`, que marca o teste que o `it.each`
  gera, ou `concurrent`, que rodaria os cenários ao mesmo tempo sobre a
  única página da `Tela`.

A execução não distingue o cenário escrito como `function*`, que o
Vitest aprova sem rodar o corpo: esse fica só com o lint, por um
`no-restricted-syntax` nos testes de conformidade e em `conformidade/`,
de onde o teste pode tirar a função que passa ao `it`; a que vem de
outro arquivo escapa. O `npm run conferir-especificacao` não olha nada
disso, só a ligação entre os nomes na sintaxe (seção "Formato").

De `interfaces-graficas/`, o teste roda por um comando, com os filtros
do `npm run capturas`:

```sh
npm run conformidade -- [--por-pasta] <interface>[/<pasta>] ...
```

Sem filtro, roda todas as interfaces. O comando passa os filtros ao
Vitest (`conformidade.mts`), que constrói e serve cada versão uma
vez e abre, antes de cada cenário, uma página nova em pt-BR, com o
relógio falso; sai com erro se um cenário falhar, faltar ou ficar
fora da forma numa versão escolhida (os parágrafos acima) ou se a
interface escolhida não tiver teste ou `spec.md`. O teste não se cola
mais no console. Rode-o antes de cada commit que mude uma implementação, o
`dominio.ts` ou o teste da interface. No commit do módulo de cenários
de uma mudança (passo 3 do *delta spec*), nenhuma pasta tem a mudança,
e todas passam.

Com `--por-pasta`, em qualquer posição entre os filtros (`npm run
conformidade -- --por-pasta placar-ao-vivo`), o comando imprime no fim
uma linha por pasta escolhida, com os cenários aprovados e os da
especificação dela, como `placar-ao-vivo/react-reducer: 17 de 17`, e,
com problema, em quantos cenários apareceu cada motivo, como `37 de 38,
1 falhou`, numa ordem fixa. A linha conta cenários, e não execuções: o
cenário que roda duas vezes não conta como aprovado, e a falha de uma
execução repetida ou de um teste fora da especificação entra junto do
motivo da conferência. O teste avulso reprovado, que não entra em pasta
nenhuma, e o erro não tratado, que o Vitest acusa à parte do resultado
dos testes, ganham uma linha própria (`fora das pastas: ...`), e a
execução que reprova sem nenhum problema nas linhas, como pelo erro num
`afterAll`, também, para o resumo não sair limpo quando o comando já
reprovou ao montá-lo; o erro que interrompe o comando antes do resumo,
como o da leitura da especificação de uma versão (um arquivo que falta,
um cenário sem requisito), o deixa sem resumo. A
pasta cuja interface não tem teste ou `spec.md` diz isso na linha
dela. A contagem sai da mesma execução do Vitest e da mesma
conferência, sem rodar o teste uma vez por pasta. É a contagem que o
`README.org` de uma pasta registra, como o de
`placar-ao-vivo/nucleo/react-reducer/` ("Conformidade desta pasta: 17
de 17"), e que a mensagem do commit da pasta cita.

O `bin/testes-da-revisao.py` o roda nas interfaces que o ramo muda.

- **Relógio falso.** O teste não espera em tempo real a latência de um
  servidor simulado nem os tiques de um relógio: o
  `conformidade/relogio-falso.ts` vai à página antes dos scripts dela
  (`page.addInitScript`) e troca `setTimeout`, `setInterval`,
  `clearTimeout` e `clearInterval` por um relógio que só anda com
  `avancar(ms)`. Com o `inicio` das opções, troca também o `Date.now`,
  como no Placar ao Vivo, que lê a hora. O relógio é o do teste, que
  escoa antes de cada disparo (item seguinte), e não o `page.clock` do
  Playwright, cuja espera entre os disparos não se mediu com o React, nem
  o `vi.useFakeTimers` do Vitest, que troca os temporizadores do Node, e
  não os da página (decisões do autor de 12/10/2026 e de 10/11/2026).
- **Escoar.** O React faz a tela e roda os efeitos em mensagens de
  `MessageChannel`, fora do relógio falso: depois de cada clique ou
  digitação, e antes de cada disparo do relógio, o teste espera quatro
  voltas do `MessageChannel`. Com o React 19.3, o teste falha com duas e
  passa com três (medido em 12/10/2026). Se uma versão nova do React
  falhar só em cenários logo depois de um efeito, meça de novo.
- **Região de status.** A mensagem de status (a falha, a confirmação da
  reserva) fica num mesmo elemento com `role="status"`,
  presente desde a abertura, vazio ou escondido com `hidden` enquanto
  não há mensagem, que só muda de texto: o leitor de tela anuncia o texto que
  muda numa região que já existe, e não uma região que nasce já com o
  texto (WCAG 2.2, critério 4.1.3). No JSX, isso proíbe a montagem
  condicional (`{mensagem && <p role="status">}`, `<Show>`): o `<p>`
  fica sempre montado, com `hidden={!mensagem}`. O cenário guarda o
  elemento na abertura (`tela.guardar`), muda a mensagem e confere que
  o seletor ainda dá nele (`tela.mesmo`) e que ele tem o papel.
- **Limpeza ao sair da tela.** Na interface que abre requisições, relógios
  ou inscrições (o Placar ao Vivo e a Reserva de Passagem; o
  Contador e a Planilha nada abrem, ADR 0029), o
  `dominio.ts` conta o que está aberto numa função em `globalThis`, como o
  `contarAbertos()` da Reserva, e a página que hospeda a interface
  (`interfaces-graficas/pagina.ts`) a tira da página na rota `#/` e a põe
  de volta sem hash. O teste sai da tela, trocando `location.hash` e
  esperando o `hashchange`, e confere zero **antes** de avançar o
  relógio: uma requisição esquecida terminaria sozinha na latência, e a
  conferência depois dela passaria (achado da revisão do Login,
  12/10/2026). Pelo mesmo motivo, confira a contagem logo depois da ação
  que deve cancelar.
- Confira que o teste pega erros: introduza na implementação um defeito
  de cada regra (sem o `abort()`, sem a limpeza do efeito, sem o
  `disconnectedCallback`) e veja o cenário certo falhar no `npm run
  conformidade`.

## Formatação

Todo o código de `interfaces-graficas/`, menos o que a lista de exclusões
abaixo deixa de fora, passa pelo Prettier 3.9.10, fixado em
`interfaces-graficas/package.json`, com 80 colunas
(`interfaces-graficas/.editorconfig`) e o resto no padrão dele (tcc-6wha,
12/10/2026), menos as duas opções de `interfaces-graficas/.prettierrc.json`.
Duas razões: a contagem de linhas da prolixidade (ADR 0017) e a saída
do `git diff` dos passos da refatoração, em `comparacoes/`, não podem
depender de como o código foi quebrado à mão, e 80 colunas cabem na
largura do texto do PDF numa listagem inteira, no tamanho do código que
`texto/latex/src_code.sty` fixa; no par lado a lado, a linha longa pode
quebrar.

- O Prettier formata TS, TSX, JS, HTML, CSS, JSON e YAML. O HTML do Web
  Component, num *template literal*, leva o comentário `/* HTML */` antes
  da crase, a marca com que o Prettier o reconhece e formata; o
  *template* aninhado num `${...}` leva a marca dele, porque a de fora
  não o alcança. O Prettier formata, mas não quebra
  pela largura, a chamada, a conta ou a condição de um `${...}` escrita
  numa linha só, mesmo além de 80 colunas, salvo algumas formas, que ele
  quebra mesmo numa linha só, como o bloco de uma função de seta que tem
  instruções e a cadeia de três chamadas de método ou mais com uma função
  escrita num dos argumentos. A que vem em mais de uma linha ele formata
  pelas regras dele, com 80 colunas de alvo, como o resto do código. Se a
  expressão de uma linha passar de 80 colunas, quebre-a uma vez dentro do
  `${...}` e confira a saída.
- Ficam de fora `autorais/`, os documentos em Markdown, as capturas, as
  saídas de *build*, as dependências e o `package-lock.json`
  (`interfaces-graficas/.prettierignore`), e os arquivos para os quais o
  Prettier não tem *parser*, como os `README.org` e os `.diff` e o
  `arestas.txt` de `comparacoes/`, que o `prettier --check .` pula.

As duas opções de `interfaces-graficas/.prettierrc.json` encurtam o
código das interfaces, e com ele as listagens que o mostram, sem mudar
a lógica (decisão do autor de 07/12/2026). Medidas em 07/12/2026 nos 26
`src/main.ts(x)` do núcleo e nos 3 `dominio.ts` de então, elas tiraram
79 das 3.917 linhas:

- `"objectWrap": "collapse"` põe o objeto literal numa linha só quando
  ele cabe, mesmo que haja uma quebra depois do `{`;
- `"bracketSameLine": true` põe o `>` da tag JSX ou HTML de várias
  linhas no fim da última linha de atributos; no JSX, o `/>` da tag
  que se fecha sozinha fica na linha dele, e no HTML do Lit e do Web
  Component ele sobe também.

As duas opções têm exceções no Prettier, que esta seção não lista: o
objeto pode ficar aberto, e o `>` fora da última linha de atributos,
mesmo quando caberiam na linha. A forma exata de um caso se confere na
saída do Prettier.

A chave de fechamento na linha da última instrução ficou de fora. O
Prettier não tem essa opção e não aceita mais pedidos de opção, e o
dprint e o Biome também não a têm. Um filtro depois do Prettier faria a
listagem deixar de ser o código do repositório.

De `interfaces-graficas/`, `npm run formatar` formata tudo, e `npm run
conferir-formatacao` falha se algum arquivo estiver fora do padrão. Rode o
`formatar` antes de cada commit de código. A reformatação que muda tantos
arquivos que a saída do `git diff` não deixa ver a outra mudança vai num
commit à parte, sem lógica, com as capturas conferidas; a que muda poucos
pode ir no commit da mudança que a pede, como a configuração nova do
Prettier e a seção que a documenta, porque o commit à parte só serve para
deixar ver a mudança (decisão do autor de 07/12/2026). Só o commit à
parte entra no `.git-blame-ignore-revs`, também quando cria a configuração
do formatador junto da saída que ela gera (`readme.org`).

O lint é o ESLint 10.14.0, com o `typescript-eslint` 8.72.2 e o
`@vitest/eslint-plugin` 1.6.28, fixados em
`interfaces-graficas/package.json` (decisões do autor de 10/11/2026,
tcc-fnov). A configuração, `interfaces-graficas/eslint.config.mjs`,
liga:

- o `recommendedTypeChecked` do `typescript-eslint`, as regras que leem
  os tipos, nos testes de conformidade, em `conformidade/` e nos scripts
  `.mts` da raiz, pelo `interfaces-graficas/tsconfig.json`, que só
  existe para eles e pede o `@types/node` 24.19.2, também fixado no
  `package.json`; as implementações ficam de fora, porque são o
  código que a análise lê, e a regra mudaria o que se compara, e o
  `dist/` e `autorais/` também; o comentário `eslint-disable` que não
  desliga nada é erro (`reportUnusedDisableDirectives`);
- as regras `no-focused-tests` e `no-disabled-tests` do Vitest, como
  erro, nos `<interface>/conformidade.test.ts` e em
  `<interface>/cenarios/*.ts` (seção "Teste de
  conformidade na web");
- um `no-restricted-syntax` contra a `function*`, nos testes de
  conformidade e em `conformidade/` (a mesma seção).

De `interfaces-graficas/`, `npm run lint` falha em qualquer erro ou
aviso. Rode-o antes de cada commit de código, com o `formatar`. O
`bin/testes-da-revisao.py` o roda sempre que roda a formatação, no
ramo que muda o código de `interfaces-graficas/` fora de `autorais/`,
porque a configuração e as dependências também mudam o resultado dele.

## Termos nos comentários

Os comentários do código de `interfaces-graficas/`, fora de
`autorais/`, não dizem "mandar" (`GLOSSARY.md`, verbete "Fluxo de
eventos": "a fonte envia") nem "sinal" para o
*signal* do Solid (verbete "Sinal escrito"). Quatro regras do ast-grep,
`ast-grep/regras/termos-nos-comentarios-*.yml`, uma por linguagem
(TypeScript, TSX, CSS e HTML), leem os nós de comentário e, no
TypeScript e no TSX, o texto inteiro de um *template* que tem um
comentário do HTML (`<!--`), como o do `html` do Lit e o do
`/* HTML */` do Web Component, com os `${...}` e com o texto da tela
que vier junto. O nome `sinal` do `AbortSignal` e o da fórmula da
Planilha não é comentário. O código dentro de um `<script>` de um
`.html` não se lê; os `<script>` dos `.html` das interfaces só trazem o
`src`.

- "Mandar" não tem exceção: no sentido de ordenar, o comentário diz
  "pede" ou "exige" (decisão do autor de 17/11/2026, depois de a
  exceção por aproximação deixar escapar um caso novo a cada rodada da
  revisão).
- Escapa o comentário com "sinal" que fala do `AbortSignal` ("abort"
  em qualquer forma) ou que diz "sinal de mais", "sinal de menos", com
  espaço ou quebra de linha no meio do mesmo comentário de bloco, ou
  "1 | -1"; duas linhas `//` são dois comentários. A exceção vale para o
  comentário inteiro, e o que tem também o "sinal" do Solid escapa
  junto; no *template*, para o texto inteiro dele, mas não para o
  comentário dentro de um `${...}`, que se lê sozinho.
- A exceção vai na regra, e não num comentário `ast-grep-ignore` no
  código, que a análise lê.
- O ast-grep não lê os `.diff` das comparações, que saem das pastas;
  as pastas de versão ele lê, uma a uma, porque a troca vai a todas
  (seção "O registro por pasta: `README.org`").

De `interfaces-graficas/`, `npm run conferir-termos` falha no comentário
acusado, e o `bin/testes-da-revisao.py` o roda com o lint. Quem muda
uma das quatro regras muda as outras e roda `npm run testar-regras`,
com os casos de `ast-grep/testes/` (seção "Formato"). O `npm run
conferir-especificacao` passa ao ast-grep só as regras das chamadas
(`--filter`), para o achado num teste não virar problema da
especificação.

## Ambiente

- Node pelo asdf, na versão do `.tool-versions` da raiz. Se `node` não
  estiver no `PATH`, use `~/.asdf/shims`.
- Na primeira vez, `npx playwright install chromium-headless-shell`.
- As capturas pedem a DejaVu Sans e a DejaVu Sans Mono instaladas: o
  `capturar.mts` aponta ao Chromium o `interfaces-graficas/fonts.conf`,
  que troca por elas os nomes genéricos do `estilo.css`, e a imagem sai
  igual no distrobox e no host sem variável de ambiente (medido em
  04/11/2026). Antes de abrir o navegador, o `capturar.mts` confere pelo
  `fc-match`, com o mesmo arquivo, que cada nome genérico da lista
  `FAMILIAS` dá a fonte que ela diz, e senão para, dizendo qual instalar
  e que o erro do fontconfig, se houver, sai logo acima; sem o
  `fc-match`, para dizendo que ele falta. A fonte que um
  `estilo.css` novo pedir por nome genérico entra nesse arquivo e na
  lista `FAMILIAS`.
  A regra do `ui-monospace` mudou as 25 capturas da Planilha, cuja barra
  de fórmula passou à DejaVu Sans Mono; sem ela, as imagens de antes
  também saíam iguais no distrobox e no host, e a fonte que elas
  mostravam não se identificou (medido em 04/11/2026, sem investigação
  depois, por decisão do autor de 12/11/2026).
- A pasta de destino de um `git mv` pode já existir com os restos não
  versionados de outra árvore (`dist/`, `node_modules/`), como depois de
  um `git reset --hard`, e então o `git mv a/lit b/lit` põe o projeto em
  `b/lit/lit/` (31/10/2026). Antes do movimento, confira com `git
  ls-files <destino>` que o destino não tem nada versionado e apague-o
  se só tiver restos; depois, confira que nenhum `package.json` ficou um
  nível abaixo do esperado.

## Autorais e o que sai da análise

`autorais/` guarda o código que o autor escreveu à mão no CodeSandbox,
antes das implementações, uma pasta por *sandbox*, com o nome dele. É
registro congelado: não se edita, não compila, não se testa, não se
formata nem se captura. Os *workspaces*, o `npm run capturas`, o `npm
run conformidade`, o `npm run conferir-especificacao` e o `npm run
lint` não o alcançam, e a contagem de linhas da prolixidade (ADR 0017),
quando for escrita, também o deixa de fora. O `README.org` de lá diz
de onde veio cada pasta.

Código que sai da análise sai do repositório, com `git rm`, num commit
de remoção, que cita o ADR que o tirou (decisão do autor em
25/10/2026). Ele apaga as pastas, as capturas e as saídas das
comparações das versões que saem e, da mudança que nenhuma pasta que
fica tem, os módulos de cenários e de cenas, a especificação dela em
`versoes/` e o delta arquivado. Além do que apaga, muda o que
dependia disso, como o `spec.md` e o `versoes/ordem.txt` sem a mudança (sem
mudança que sobre, o `spec.md` fica sem os requisitos e os cenários
delas, e a pasta `versoes/` sai), o `package-lock.json` e o
`comparacoes/arestas.txt`
sem as arestas delas (sem aresta que sobre, ele sai com a pasta
`comparacoes/`).
Os nomes do domínio e do estilo que só as pastas removidas usavam, os
contratos e os textos que as citam se alinham em commits próprios
(decisão do autor de 02/12/2026). Fica só o que o autor mandar guardar
em `reserva/` (abertura deste arquivo). O Web Component com *signals*, que o
autor mandou guardar em `fora/` com o código mantido nos comandos daqui
(decisão de 31/10/2026), saiu do repositório em 10/11/2026, no dia da
decisão do autor, com as capturas; o commit anterior ao da remoção o tem, com
as pastas `<interface>/fora/web-component-signals/`. O Login com
Quarentena saiu do delineamento e do repositório em 05/12/2026 (ADR
0002), com as pastas, a especificação e os deltas arquivados; o commit
anterior ao da remoção tem a pasta `login-com-quarentena/`. As 14
pastas da mudança comparada, `<pasta>+volta/` na Reserva de
Passagem e `<pasta>+filtro/` no Placar ao Vivo, saíram com o commit
"Tira das interfaces as versões com a volta e com o filtro" (ADRs
0029 e 0050), com os `.diff`, as capturas, a especificação em
`versoes/` e os deltas arquivados; o commit anterior a ele as tem. Até 25/10/2026, o
código que saía ia para uma pasta
`fora-da-analise/`, congelado; a pasta saiu inteira, com a Lista
filtrável, o Carrinho, o Quadro de tarefas, o conversor de moedas, o
jQuery, o Angular, o Lit do conjunto antigo, o JavaFX, o Qt, o Android
e o desktop (ADRs 0001, 0002 e 0013). O commit anterior ao que a
tirou tem tudo, com o `README.org` de lá, que diz como rodar cada pasta.
Para lê-lo sem mexer no checkout principal, onde o índice pode guardar
o texto não aprovado, abra-o numa worktree à parte, em `tmp/copias/`
(o `AGENTS.md` da raiz, tabela "Onde cada coisa vive"), ou leia um
arquivo só com `git show <commit>:<caminho>`:

```sh
antes="$(git log -1 --format=%H -- ':/interfaces-graficas/fora-da-analise')~1"
raiz="$(dirname "$(git rev-parse --path-format=absolute --git-common-dir)")"
git worktree add --detach "$raiz/tmp/copias/AAAA-MM-DD-fora-da-analise" "$antes"
```
