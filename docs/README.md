# Notas de `docs/`: por onde começar

Ponto de entrada. Diz que notas existem, em qual está cada elo do
argumento do TCC, quais fontes pesam mais, onde guardar um trecho novo e
o que quer dizer a legenda das notas de fontes. Nota nova entra aqui.

**Conclusão.** As fontes do TCC ficam nas notas do tipo Fontes, uma
por assunto, marcadas com "(Fontes)" na seção "As notas", e o trecho
que o texto já cita fica em `texto/fontes/<chave>.org` (ADR 0035). As
notas que seguram o argumento ficam na raiz de `docs/`, e as de apoio
em `bibliografia/`, `plataformas/` e `processo/` (`docs/AGENTS.md`;
aqui, seção "As notas"). Para achar o
que sustenta um elo, comece pela tabela "Os elos do argumento"; para
achar as fontes que mais pesam, pela tabela "Fontes centrais".

## Os elos do argumento

| Elo | No texto | Onde estão as fontes |
|---|---|---|
| Problema: coordenar evento, estado e tela torna a interface difícil | `texto/intro.org` | `docs/estado-eventos-e-complexidade.md`, seções "Estado", "Eventos" e "Uma peça possível para o problema da introdução" |
| Justificativa: o custo do *callback* e da complexidade acidental | `texto/intro.org` | `docs/estado-eventos-e-complexidade.md`, seções "*Callbacks*, eventos e *promises*: fontes da justificativa" e "Complexidade: Moseley e Marks, e Brooks" |
| O contrapeso: os custos dos modelos declarativos | `texto/intro.org`, `texto/modelos.org` | `docs/contras-dos-modelos-declarativos.md` |
| Lacuna | `texto/intro.org`, trabalhos relacionados | `docs/trabalhos-relacionados-e-lacuna.md`, seção "A lacuna" |
| Pergunta e objetivos | `texto/intro.org` | ADR 0014; o tipo da pergunta, em `texto/fontes/easterbrook2008.org` |
| O que se compara: modelo de programação e notação | `texto/intro.org`, `texto/modelos.org` | `docs/paradigma-modelo-e-notacao.md`; os termos, no `GLOSSARY.md` |
| Método: o rótulo, as DCs, a avaliação numa leitura só, o tamanho das interfaces | `texto/intro.org`, metodologia | `docs/metodo-da-avaliacao.md`; o que se controla, em `docs/delineamento.md`; o que cada interface exige e cada par cobre, em `docs/exigencias-de-coordenacao.md`; as duas comparações e o que apoiava a viscosidade até 06/12/2026, em `docs/duas-comparacoes.md` |
| Análise por DC | `texto/comparacao.org` | `docs/metodo-da-avaliacao.md`, seção "Como as fontes aplicaram as DCs a código, e as armadilhas"; `docs/achados-das-implementacoes.md`; `docs/exigencias-de-coordenacao.md`, seção "Mapa por interface"; a skill `avaliacao-pelas-dcs` |
| Capítulo de programação | `texto/modelos.org` | os termos do que se compara, em `docs/paradigma-modelo-e-notacao.md`; as definições de PF e PR, em `docs/bibliografia/programacao-funcional-e-reativa.md`; o *behavior*, o *signal* e o evento de cada tecnologia, com o tempo e o nome, em `docs/bibliografia/abstracoes-da-pr-e-da-pfr.md`; o estado e os eventos, em `docs/estado-eventos-e-complexidade.md` |
| Tecnologias e plataformas | ADRs 0001, 0013 e 0042 | `docs/plataformas/README.md`, e dali `web.md`, `bibliotecas-de-formulario.md`, `bibliotecas-de-inscricao-e-reconexao.md` e `medida-das-bibliotecas.md`; o Android e o *desktop*, fora da análise, em `android.md` e `desktop.md` |
| Forma da introdução | `texto/intro.org` | `docs/bibliografia/escrita-da-introducao.md` |
| Como a busca foi feita | Apêndice da revisão | `docs/bibliografia/protocolo-da-revisao.md` |

## Fontes centrais

As 19 entradas com `peso = {central}` no `refs.bib` em 06/11/2026, pelo
elo que sustentam. A lista do dia sai de
`grep -B1 'peso = {central}' texto/refs.bib | grep '^@'`; quando o peso
de uma fonte mudar, esta tabela muda junto.

| Elo | Fonte | O que sustenta | Onde |
|---|---|---|---|
| Problema | Moseley e Marks 2006 (`moseley2006`) | o estado como maior causa da complexidade acidental | `docs/estado-eventos-e-complexidade.md`, seção "Moseley e Marks (2006)" |
| Problema | Banken, Meijer e Gousios 2018 (`banken2018`) | a combinação de fluxos de eventos, um dos dois eixos da coordenação | só `texto/fontes/banken2018.org` e a `annotation` |
| Problema | Bainomugisha et al. 2013 (`bainomugisha2013`) | o gerenciamento de estado, o outro eixo, e a PR como solução para coordenar *callbacks* | `docs/estado-eventos-e-complexidade.md`, seções "Estado" e "Coordenação, orquestração e estado nas fontes" |
| Pergunta | Easterbrook et al. 2008 (`easterbrook2008`) | a pergunta descritivo-comparativa | só `texto/fontes/easterbrook2008.org` e a `annotation` |
| Lacuna | Kiss 2014 (`kiss2014`) | as DCs já aplicadas a *signals*, na JVM e no Elm | `docs/trabalhos-relacionados-e-lacuna.md`, seção "Trechos dos trabalhos mais próximos"; o método dele, em `docs/metodo-da-avaliacao.md` |
| Lacuna | Zimmerle e Gama 2025 (`zimmerle2025`) | as DCs por questionário em bibliotecas de PR, sem interface gráfica | `docs/trabalhos-relacionados-e-lacuna.md`, seção "Zimmerle e Gama 2025 (`zimmerle2025`)" |
| Lacuna | Grolaux et al. 2026 (`grolaux2026`) | a comparação conceitual de notações de eventos, sem DCs | `docs/trabalhos-relacionados-e-lacuna.md`, seção "Trechos dos trabalhos mais próximos" |
| Lacuna e método | Mernik et al. 2009 (`mernik2009`) | XAML contra C# Forms pelas DCs, com 36 programadores | `docs/trabalhos-relacionados-e-lacuna.md` e `docs/metodo-da-avaliacao.md`, seção "Expressividade e operações mentais difíceis nas fontes" |
| O que se compara | Van Roy 2009 (`vanroy2009`) | paradigma, conceito e linguagem núcleo | `docs/paradigma-modelo-e-notacao.md`, seção "Van Roy: conceito, paradigma, modelo" |
| O que se compara | Van Roy e Haridi 2004 (`vanroy2004`) | modelo de computação e modelo de programação | `docs/paradigma-modelo-e-notacao.md`, seção "Van Roy: conceito, paradigma, modelo" |
| O que se compara | Lee, Ahn e Yi 2025 (`lee2025`) | o componente do React que reexecuta | `docs/paradigma-modelo-e-notacao.md`, seção "Re-renderização e propagação granular" |
| O que se compara | MDN 2026 (`mozilla2026`) | o mecanismo do Web Component | só `texto/fontes/mozilla2026.org` e a `annotation` |
| O que se compara | Solid 2026 (`solidjs2026`) | os *signals* do Solid | só `texto/fontes/solidjs2026.org` e a `annotation` |
| Método | Sim, Easterbrook e Holt 2003 (`sim2003`) | o *benchmark* e os três componentes | `docs/metodo-da-avaliacao.md`, seção "O rótulo do método: avaliação de um conjunto de interfaces, não estudo de caso" |
| Método | Runeson e Höst 2009 (`runeson2009`) | por que não é estudo de caso | idem |
| Método | Green 1989 (`green1989`) | as DCs e a notação como estrutura de informação | `docs/metodo-da-avaliacao.md`, seção "Expressividade e operações mentais difíceis nas fontes" |
| Método | Green e Petre 1996 (`green1996d`) | as DCs, o teste de viscosidade e o precedente do delineamento | `docs/metodo-da-avaliacao.md`, seções "Precedentes do desenho em rodadas e do crescimento do código" e "Armadilhas declaradas pelas fontes" |
| Método | Blackwell et al. 2001 (`blackwell2001`) | as 14 DCs, e não um subconjunto escolhido antes | `docs/metodo-da-avaliacao.md`, seção "As 14 DCs canônicas" |
| Método | Blackwell e Green 2003 (`blackwell2003`) | os passos da avaliação e as atividades | `docs/metodo-da-avaliacao.md`, seção "Procedimento" |

## Onde guardar um trecho novo

A primeira regra que valer decide:

1. **O texto cita o trecho**: `texto/fontes/<chave>.org`, com o link
   para o parágrafo (ADR 0035). Se uma nota guardava o mesmo trecho, ela
   passa a apontar para o arquivo da chave, e o trecho fica só lá. A
   exceção é a tabela que compara as fontes trecho a trecho, como a de
   `docs/bibliografia/abstracoes-da-pr-e-da-pfr.md`, seção "As
   abstrações por tecnologia": ela guarda o trecho literal ao lado dos
   outros, e o arquivo da chave continua o canônico (decisão do autor
   de 29/11/2026).
2. **O texto ainda não o cita**: a nota do assunto, na seção do elo que
   ele sustenta. Se nenhuma seção servir, uma nova, com um título que
   diga o assunto, sem número e sem data; a data vai na primeira frase.
3. **Por que a fonte entra e onde**: a `annotation` da entrada no
   `refs.bib`, curta.
4. **Observação feita ao implementar**:
   `docs/achados-das-implementacoes.md`.
5. **Fato de ferramenta, versão ou uso**: a nota da plataforma da
   tecnologia, em `docs/plataformas/`.

Assunto que não cabe em nenhuma nota ganha nota própria, com entrada nas
tabelas acima e em "As notas".

## As notas

Na raiz ficam as notas que seguram um elo do argumento ou se leem em
toda a análise; em três subpastas, as de apoio, uma por tipo de material.

Na raiz:

- `docs/estado-eventos-e-complexidade.md` (Fontes): estado, eventos,
  *callbacks*, coordenação e complexidade (Moseley e Marks, Brooks);
- `docs/trabalhos-relacionados-e-lacuna.md` (Fontes): os candidatos, dos
  mais próximos aos mais distantes, e a lacuna;
- `docs/paradigma-modelo-e-notacao.md` (Fontes): os termos do que se
  compara, o declarativo e o imperativo, o interativo e o reativo;
- `docs/metodo-da-avaliacao.md` (Fontes): o rótulo do método, as DCs e
  como aplicá-las a código, com o histórico das rodadas;
- `docs/duas-comparacoes.md` (Fontes): a comparação de duas notações com o
  mesmo comportamento e a comparação da mesma mudança feita em cada uma, com
  código, saídas do `git diff` e amostras de registro pelas DCs;
- `docs/delineamento.md` (Referência): o que se controla, o que os pares
  isolam e o que fica sem controle;
- `docs/exigencias-de-coordenacao.md` (Referência): as exigências de
  coordenação de cada interface, agrupadas em tipos, e os tipos que cada
  par cobre;
- `docs/contras-dos-modelos-declarativos.md` (Fontes): o que a
  literatura registra contra a PR, os *signals*, a re-renderização e a
  PF, do quarto ciclo de busca;
- `docs/achados-das-implementacoes.md` (Achados): o que se observou ao
  implementar, à espera da análise;
- `docs/implementacoes-de-referencia.md` (Referência): que fonte da
  forma idiomática cada pasta seguiu na seleção do jogo do Placar ao
  Vivo (tcc-n2nx); a seleção saiu em 04/12/2026, e a nota não recebe
  entradas novas, porque o registro de cada pasta é o `README.org` dela.

Em `docs/bibliografia/`, as fontes de apoio e a busca:

- `programacao-funcional-e-reativa.md` (Fontes): PF e PR, os
  complementares, o contraponto de Zampetti et al. (2025) e o vocabulário
  de composição e de canal;
- `abstracoes-da-pr-e-da-pfr.md` (Fontes): como cada tecnologia da PR e
  da PFR nomeia e modela o *behavior* e o evento, do Fran ao Widget Rattus, nas
  distinções do tempo contínuo e do discreto, do *signal* só de leitura
  e do gravável, da linguagem e da biblioteca, e do nome contra o que a
  abstração é;
- `diagramas-de-fluxos-e-derivados.md` (Fontes): as formas de ilustrar
  os combinadores sobre fluxos de eventos e os valores derivados, do
  diagrama de bolinhas ao grafo de dependência, com o que cada uma
  mostra e esconde e os esboços em TikZ;
- `escrita-da-introducao.md` (Fontes): a forma da introdução e os ciclos
  de lacuna;
- `protocolo-da-revisao.md` (Fontes): as bases, os critérios e os
  números de cada ciclo da busca;
- `buscas/`: as saídas brutas das buscas e os scripts do terceiro
  ciclo.

Em `docs/plataformas/`, as tecnologias, com a data de cada observação:

- `README.md` (Referência): o índice das notas de plataformas, com as
  quatro tecnologias da análise por modelo de programação e a cadeia de
  pares;
- `web.md` (Referência): as tecnologias web, a notação de cada uma e a
  literatura cinzenta sobre elas;
- `javascript-por-edicao.md` (Referência): a edição da ECMA-262 de cada
  recurso do JavaScript usado nas listagens e nas implementações, a
  edição que o texto cita e a `lib` do `tsc` das listagens;
- `bibliotecas-de-formulario.md` (Referência): a biblioteca de
  formulário de cada tecnologia na Reserva de Passagem, na vertente do
  ecossistema da terceira rodada de então, que saiu da avaliação, e as
  medidas das tecnologias que saíram da análise;
- `bibliotecas-de-inscricao-e-reconexao.md` (Referência): a biblioteca
  que trata a inscrição e a reconexão no Placar ao Vivo, por tecnologia,
  na mesma vertente;
- `medida-das-bibliotecas.md` (Referência): como se mede o uso de cada
  candidata a forma de uma vertente da terceira rodada de então, os eixos além dos
  downloads, a janela de cada eixo, o filtro de depreciação e manutenção
  e as variantes de regra, com a sensibilidade da escolha por interface e
  tecnologia e as medidas das vertentes sem nota própria;
- `scripts-da-medida/` (Referência): o código que mediu o uso das
  candidatas, com o registro das consultas e as tabelas de onde as notas
  copiaram os números;
- `websocket-e-sse.md` (Referência): o WebSocket e os Server-Sent Events
  pelas fontes primárias, característica por característica, e o que
  cada um atende de nascença nas exigências do Placar ao Vivo; a
  reconexão é do programador no primeiro e do navegador no segundo;
- `alternativas.md` (Fontes): as tecnologias web fora do TCC que contam
  no estado da arte (o Astro, o Elm, o Svelte, o Preact, o Qwik, o Vue,
  o Angular e o Foldkit), com a célula de cada uma, as fontes do acervo
  com a página e o que falta para entrar;
- `ides.md` (Referência): as IDEs mais usadas por quem programa em
  JavaScript, com o VS Code como padrão dos rótulos e dos atalhos, e as
  ações que editam vários lugares numa ação só, que atenuam a
  viscosidade;
- `android.md` e `desktop.md` (Referência): as plataformas que saíram
  da análise em 17/10/2026 (ADR 0001), como referência para os
  trabalhos futuros; no Android, também a escolha do Kotlin, com o
  script que refaz a conta da JetBrains (`android-jetbrains-2025.py`).

Em `docs/processo/`, o projeto e as ferramentas:

- `versoes.md` (Referência): o marco, a mensagem e os PDFs de uma versão;
- [Ramo, revisão e commits no TCC](processo/ramo-revisao-e-commits.md) (Referência):
  como abrir a worktree, revisar a série, marcar a ponta e conferir cada commit;
- [Cartucho do laço de operação](processo/laco-de-operacao.md) (Referência):
  os comandos de teste, o formato dos cenários, o TDD e a força dele,
  para a skill `laco-de-operacao`;
- `casos-raros-do-merge.md` (Referência): o conflito no merge, o ramo
  com commits a mais e a reescrita de mensagem no ramo principal;
- `projeto-de-2017.md` (Referência): o projeto de 2017 e o que mudou;
- `implementacoes-no-codesandbox.md` (Referência): as implementações do
  autor no CodeSandbox, anteriores às de `interfaces-graficas/`;
- `tarefas-no-beads.md` (Referência): onde ficam as tarefas, como
  recuperá-las e a rotina da pauta de cada orientação, quando a reunião
  é remarcada e depois dela;
- `estimativa-de-paginas.md` (Referência): as páginas do PDF sem o
  anexo de código, da análise, do anexo e do PDF com o anexo, com a
  conta e a data; o bloco "Resumo" que o chat mostra ao tratar do
  delineamento, o "Resumo curto" para a skill `i-have-adhd` e o "Resumo,
  detalhes", com o delineamento e as decisões em aberto;
- `historico-dos-adrs.md` (Referência): os ADRs que saíram de
  `docs/adr/`, com o commit e o ADR que absorveu cada um;
- `web-component-com-signals.md` (Referência): como se escreve o Web
  Component com *signals*, que ficou em `fora/` até sair do repositório,
  por decisão do autor de 10/11/2026, e as decisões por trás
  das regras;
- `origem-da-classe-latex.md` (Referência): de onde veio a classe
  LaTeX do documento, a `inf-ufg` da UFG, copiada de
  https://gitlab.com/fernandodsf/TCC, e os ajustes à ABNT de 2026;
- `decisoes-dos-filtros-do-latexdiff.md` (Referência): que decisões dos
  filtros do latexdiff em `bin/` saem do `.tex` velho ou do novo, e
  como se casa a posição da saída com a da fonte;
- `tempo-da-compilacao.md` (Referência): onde vai o tempo da primeira
  compilação numa worktree e do PDF do latexdiff ao vivo, etapa por
  etapa, e o que se escolheu para encurtá-lo.

Registros da avaliação: `docs/avaliacao/<interface>/`.
Decisões: `docs/adr/`.

## Legenda das notas de fontes

- **conferido**: trecho lido no PDF pelo agente principal, ou pelo
  autor, com a data quando a nota a diz; vale também para o trecho que
  um subagente achou e o agente principal leu;
- **subagente**: trecho lido só por um subagente; conferir no PDF antes
  de citar;
- **TC**, **R** e **só título**: o que se leu da fonte, o texto
  completo, o resumo ou só o título;
- **cópia**: a página é a da versão do autor ou da pré-publicação, e não
  a da publicada;
- **sem PDF**: a fonte não está em `acervo/`, e nada dela foi lido;
- **leitura nossa**: a fonte não diz isso com essas palavras; é
  aplicação do TCC;
- **sem entrada** e **fora do `refs.bib`**: a fonte não tem entrada;
  ganha uma, conferida pelo DOI, se o texto a citar.

A página citada é a impressa, salvo onde a nota diz outra; a relação com
a página do PDF, quando difere, vem no começo da seção. As cópias das
fontes ficam em `acervo/` do checkout principal, fora do git do TCC
(ADR 0038), e de onde veio cada uma, com o link e a data do download,
em `acervo/procedencia.tsv`, a única coisa do acervo versionada no git
do TCC; o resto, menos os PDFs, vai ao repositório privado do próprio
acervo, com o git em `acervo/.git` (ADR 0052). O ADR 0039 diz quando a cópia sem procedência se
cita.

## Convenções

- Cada nota abre pelo tipo, numa linha, pela conclusão e pelas fontes
  centrais, e fecha pela seção "Histórico", com a origem e as mudanças
  de lugar.
- A nota nova fica na raiz se segurar um elo do argumento ou se ler em
  toda a análise; senão, na pasta do material dela: `bibliografia/`,
  `plataformas/` ou `processo/`; o plano, o guia de leitura e a revisão
  da avaliação pelas DCs ficam em `avaliacao/<interface>/`.
- As seções não têm número, salvo as das DCs no guia de leitura da
  avaliação, numeradas de 1 a 14 na ordem delas. A referência cita o
  título: `docs/x.md`, seção "Título".
- A data da busca ou da leitura vai na primeira frase da seção, e não no
  título.
