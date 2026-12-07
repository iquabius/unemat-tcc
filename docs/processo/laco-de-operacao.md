# Cartucho do laço de operação: TCC

Referência. Lido pela skill pessoal `laco-de-operacao` (dotfiles), que
fixa as etapas de quem muda código e deixa a este arquivo os comandos,
o formato dos cenários e a força do TDD. As regras que outros arquivos
já descrevem se apontam aqui, com o comando de uso diário ao lado.
Escrito em 06/12/2026, com as decisões do autor de 05/12/2026 e
06/12/2026 (tcc-978p); os comandos, os scripts e a saída da `unittest`
que ele descreve foram conferidos na mesma data. As seções seguem a
ordem do modelo da skill.

## Comandos de teste

- Os scripts de `bin/`: a suíte inteira,
  `python3 bin/testes-paralelos.py`, da raiz, que reparte as classes
  (ou o módulo com `setUpModule` ou `tearDownModule`) entre processos;
  um arquivo, `python3 -m unittest discover -s bin -p 'test_<nome>.py'`,
  a forma que o docstring do `test_listagens_org.py` dá com o nome dele;
  um caso, o mesmo com `-k <padrão>`, que filtra pelo nome qualificado
  do caso. Os scripts da skill `escrita-academica`, com
  `-s .agents/skills/escrita-academica/tests`. O comando da suíte e o
  dos testes da skill estão em
  `docs/processo/ramo-revisao-e-commits.md`, seção "Commits", último
  parágrafo; o `readme.org` dá o do
  `test_listagens_org.py` e cita os testes de outros scripts de `bin/`.
  Os de `docs/`, pelo comando que o docstring de cada um dá, como o
  `python3 -m unittest discover -s docs/plataformas/scripts-da-medida`
  do `test_medida.py`.
- As interfaces, de `interfaces-graficas/`:
  `npm run conformidade -- [--por-pasta] <interface>[/<pasta>] ...`,
  que sem filtro roda todas e com filtros as interfaces e as versões que
  eles nomeiam, e as
  capturas, `npm run capturas -- --conferir <interface>`
  (`interfaces-graficas/AGENTS.md`, seções "Teste de conformidade na
  web" e "Conferir as capturas a cada alteração").

## Comandos de verificação

- O portão de revisão: `git revisao pronto` roda antes de marcar a ponta
  o `bin/testes-da-revisao.py` (a linha `teste:` do `.config/revisao`),
  que escolhe pelos arquivos que o ramo muda o que roda; a escolha está
  no docstring dele e no passo 5 de
  `docs/processo/ramo-revisao-e-commits.md`. À mão, antes do commit:
  `GIT_REVISAO_BASE=$(git merge-base main HEAD)
  bin/testes-da-revisao.py`, com `--mostrar` para só ver o plano
  (mesmo arquivo, passo 2).
- As interfaces, à mão, de `interfaces-graficas/`: `npm run lint` e
  `npm run conferir-formatacao` (`interfaces-graficas/AGENTS.md`, seção
  "Formatação"); a montagem e os tipos, pelo `npm run build` da pasta de
  cada versão, como o `tsc -p . && vite build` de
  `placar-ao-vivo/nucleo/react/`.

## Formato dos cenários

- Em `bin/`, nos scripts das skills e nos de `docs/`: nenhum formato de
  especificação, e nenhum cenário, termo que o glossário guarda para o
  exemplo de um requisito da especificação das interfaces. O teste é um
  método `test_<o caso em palavras>` da `unittest`, num `test_*.py` da
  pasta, em geral o `test_<script>.py` (nas skills, em `tests/`, ao lado
  de `scripts/`), que testa pela costura de fora: o script
  chamado como comando, num repositório git descartável quando ele lê o
  git, ou a função que o teste importa, pelo `import` ou, como o
  `bin/test_testes_da_revisao.py`, pelo `importlib`. O critério de
  aceite vai em prosa no corpo da tarefa.
- Nas interfaces: os cenários da especificação do OpenSpec, que o teste
  de conformidade escreve no Vitest dentro do `requisito`, com o nome
  do cenário no `it` e, quando o cenário tem o caminho de antes a
  escrever, o DADO, o QUANDO e o E em `dado`, `quando` e `e`
  (`interfaces-graficas/AGENTS.md`, seções "Especificação: OpenSpec" e
  "Teste de conformidade na web"). A tcc-gkn1 decide se o Gherkin com o
  vitest-cucumber muda esse formato.

## TDD

- Estado: ligado.
- Mudança de comportamento, aqui: o que um script de `bin/`, um script
  de skill do projeto ou outra ferramenta do TCC aceita, faz ou devolve,
  incluído o conserto de defeito, no script com teste próprio, o teste
  que exercita o que ele faz (em geral o `test_<nome>.py` da pasta); o
  script ou a configuração sem teste próprio fica fora, e a mensagem
  diz por quê. A exceção é o script novo em `bin/`, que nasce com teste
  próprio, pelo commit do teste vermelho e o do código que o deixa verde
  (seção "A força"), e só fica sem ele com o motivo dito na mensagem do
  commit que o cria (decisão do autor de 06/12/2026).
- Desliga com o motivo na mensagem de commit: o commit só de
  documentação ou de configuração que não muda comportamento que um
  teste observe, que diz que não traz teste e por quê, e a refatoração,
  que termina o corpo com a linha "No functional change.", a última
  antes dos trailers, e começa por testes que passam antes e depois.
- Fora do TDD: a pasta `interfaces-graficas/` inteira, com as
  implementações das interfaces medidas pelas DCs, porque, na mudança
  comparada e nos passos da rodada da refatoração, o `README.org` da
  pasta registra os erros que o `tsc` ou o teste pegaram no meio e se o
  teste rodava com o código incompleto (`interfaces-graficas/AGENTS.md`,
  seção "O registro por pasta: `README.org`"), e o TDD mudaria a ordem
  desse trabalho; até o ADR da tcc-7gei.

## A prova do vermelho

- Conta: o caso que falha numa asserção sobre o comportamento que ainda
  falta, que a `unittest` escreve como `FAIL:` seguido da descrição do
  caso, com a linha do `AssertionError` que diz o esperado e o obtido,
  como o `AssertionError: 1 != 0` do `assertEqual`. A linha que não diz
  os dois, como o `AssertionError: False is not true` do
  `assertTrue(a == b)` sem `msg`, não prova a divergência: a asserção
  passa a compará-los, ou ganha a `msg` que os diz.
- Na mensagem do commit do teste vão o nome do método do caso
  (`test_<o caso>`), em prosa, e a linha do `AssertionError`, copiada da
  saída e recuada em 4 espaços. O cabeçalho `FAIL:`, com o nome
  qualificado do caso, passa em geral das 72 colunas, e o
  `bin/conferir-commit.py` recusa a linha do corpo mais larga que isso
  quando ela tem espaço e não tem URL: o cabeçalho não vai, e a linha da
  asserção mais larga se quebra nos espaços, em linhas recuadas, sem
  trocar nenhum caractere.
- O mesmo script confere como citação o sha da mensagem (de 7 a 40
  hexadecimais, com letra e dígito), na história do HEAD ou do ramo
  principal, e o caminho com extensão que começa numa pasta da raiz, e
  recusa o que não acha (o docstring dele dá a regra inteira). Na
  linha da asserção com o sha de um repositório descartável, como nos
  testes de `bin/` que leem o git, cada sha se troca por
  `<sha1>`, `<sha2>` e assim por diante, um número por valor distinto,
  para a linha ainda mostrar onde o esperado e o obtido divergem, e o
  caminho nessas condições, do mesmo jeito, por `<caminho1>`; o resto
  da linha não muda, e a mensagem diz que trocou.
- Não conta: o erro de montagem, que a `unittest` escreve como
  `ERROR:`, como o `NameError` de um símbolo que ainda não existe,
  e o arquivo que não carrega, com o `ImportError` ou o `SyntaxError`
  (`Failed to import test module`). O esqueleto mínimo que o resolve (a
  função que existe e devolve o valor errado) vai no commit do teste.
- A prova roda o teste no commit dele e no seguinte, também no par
  novo do conserto sob o TDD (`docs/processo/ramo-revisao-e-commits.md`,
  passo 4). Se ele não falha por asserção no commit dele (passa, ou
  falha por montagem), o caso vai ao autor antes do merge.

## A força

- Nível: só a regra, a primeira força da skill, conferida na leitura do
  eixo História da `revisao-rigorosa`, por decisão do autor de
  06/12/2026. A História aceita o commit vermelho de propósito quando
  ele só muda os testes: acrescenta o teste novo (com o esqueleto
  mínimo, se houver) e muda as expectativas dos testes que já cobriam o
  comportamento, que falham com ele (decisão do autor de 07/12/2026); a
  mensagem dele o declara vermelho de propósito, com a linha da falha
  de asserção copiada da saída (com o sha e o caminho marcados, quando
  houver, e a mensagem dizendo que trocou: seção "A prova do
  vermelho"), e o commit seguinte o deixa verde, e aponta o commit
  vermelho fora dessas condições. Aceita também o commit consertado
  pelo par novo do conserto sob o TDD, que fica com o defeito
  (`docs/processo/ramo-revisao-e-commits.md`, passo 4).
  Nenhuma conferência mecânica acusa a falta do commit do teste antes
  do código: a História julga o commit vermelho que existe. O
  `bin/testes-da-revisao.py` não roda o teste no commit pai.
- Fase: sem portão, não há fase. A conferência mecânica no
  `bin/testes-da-revisao.py`, que começaria avisando (decisão do autor
  de 05/12/2026), é a tcc-1a7r, aberta; a força do portão só volta a
  este cartucho depois que ela passar na revisão.
- O teste vai num commit próprio assim que falha por asserção, antes de
  escrever o código, e o código que o faz passar, no commit seguinte. As
  expectativas dos testes antigos que o novo comportamento muda vão no
  commit do teste, e não no do código: o commit do teste falha nelas
  também, e o do código as deixa verdes (decisão do autor de
  07/12/2026). A
  skill reserva esse commit à força do portão (etapas 3, 7 e 8); aqui
  ele vale também na força da regra, por decisão do autor. A mensagem
  do commit do teste diz que ele é vermelho de propósito, com a falha
  copiada da saída (seção "A prova do vermelho"), e a do código, o caso
  que falhava no commit pai, com a mesma falha, e o resumo verde. Quem
  roda `git bisect` pula o commit do teste (`git bisect skip`). Ao
  condensar o ramo, ele não se funde no do código, e nenhum commit entra
  entre os dois (`docs/processo/ramo-revisao-e-commits.md`, passo 5 e
  seção "Commits"). O conserto da revisão que pede teste novo segue o
  passo 4 do mesmo arquivo.

## A sabotagem

- Nas interfaces: a conferência de `interfaces-graficas/AGENTS.md`,
  seção "Teste de conformidade na web", último item: pôr na
  implementação um defeito de cada regra e ver o cenário certo falhar
  no `npm run conformidade`. O `README.org` registra os defeitos
  introduzidos e o resultado, na pasta que a regra do mesmo arquivo dá
  ao registro completo (seção "O registro por pasta: `README.org`", com
  a seção curta que aponta para ele). Como as interfaces ficam fora do
  TDD (seção "TDD"), é ela que prova que o teste pega a regressão.
- Em `bin/`: o autor não decidiu exigi-la. Quando se faz, é à mão: pôr
  na cópia de trabalho do script, com o teste verde, o defeito que o
  teste deve pegar (no conserto, desfazê-lo), rodar o teste, que deve
  falhar no caso certo, voltar o script e ver o teste verde de novo. A
  skill a dá como a prova do teste que não teve vermelho: o escrito
  depois do código e o que já passava.

## Revisão e merge

`AGENTS.md`, seção "Código: ramo, revisão, merge", e os passos de
`docs/processo/ramo-revisao-e-commits.md`: o que dispara a revisão (os
caminhos do `.config/revisao`), a `revisao-rigorosa` sobre o ramo
inteiro, a condensação, o `git revisao pronto` que marca a ponta e o
fast-forward no ramo principal. O push é do autor.
