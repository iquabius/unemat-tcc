# Busca direta na ACM DL, 2026-11-05

Feita no Chrome do autor (Ungoogled Chromium, extensão Claude in Chrome), com o login
dele, uma consulta por vez na mesma aba, a pedido dele. A busca é no campo "All" e no
ACM Guide (4,1 milhões de registros), com muito ruído, porque pega o texto inteiro.

## Como continuar

- Aba: a do grupo da extensão (`tabs_context_mcp`; era a 502238925). Não abrir outra.
- Links: `92j-eixo1-links-manuais.md`, com `&sortBy=relevancy` no fim.
- Esperar 8 s, porque a lista entra depois do carregamento.
- A ferramenta corta cada leitura em cerca de mil caracteres: guardar a lista em
  `window.__s` (título até 95 caracteres, ano e DOI de cada `.issue-item--search`,
  título em `.issue-item__title a`, ano em `.bookPubDate`) e ler com `slice`, de 950
  em 950, em várias chamadas do `browser_batch`.
- A aba pode cair na tela de login: quem entra é o autor.

## Consultas

| Consulta | Resultados | Situação |
|---|---|---|
| L1 | 1.037 | títulos da primeira página (50), por relevância; o 50 é ruído |
| L2 | 400 | títulos da primeira página (50) |
| L3 (resumo) | 4 | todos |
| L4 (resumo) | 11 | todos |
| L5 (resumo) | 5 | todos |
| L6 | 34 | todos |
| C1 (resumo) | 185 | títulos da primeira página (50) |
| C2 (resumo) | 36 | todos |
| C4 (resumo) | 281 | títulos da primeira página (50) |
| L7, acrescentada ao ver o artigo de 2014 | 177 | títulos da primeira página (50) |

L7: `"cognitive dimensions" AND declarative AND imperative AND (callback OR callbacks OR
"event handlers")`, em todos os campos. Na primeira página, além do artigo de 2014 e de
Bluefish: *Empirical analysis of GUI programming concerns* (2014, IJHCS),
10.1016/j.ijhcs.2014.04.002, classificação de preocupações da programação de interfaces, sem DCs
no trecho lido do resumo, e *Imperative versus declarative constraint specification languages*
(2021), 10.1007/s10270-020-00796-4, fora de interface pelo título.

O filtro `Abstract:` da ACM devolve pouco: L3, L4 e L5 trazem livros e ruído, e não acham
Droń e Szandała nem os da L5 do OpenAlex. Serve de amostra, não de varredura.

`l1-dcs-em-tecnologias-web-acm.pdf`, salvo pelo autor, é a mesma L1 por recência (52
páginas, 50 resultados). As nove páginas `*-acm.html` são a verificação da Cloudflare, sem
dados.

## L1: o que interessa, pelos títulos

Nenhum título fala de tecnologia web de interface com as DCs. Sem ler os resumos:

- *Evaluating the moLICC notation using the cognitive dimensions of notations framework*
  (2015, IHC), 10.1145/3148456.3148474: DCs numa notação de interação, no evento
  brasileiro.
- *Lessons from API Usability Analyses Using an LLM* (2026, CHI EA), 10.1145/3772363.3798454.
- *Programming Languages for the Future of Design Computation* (2024),
  10.1145/3689492.3689812.
- *The MNL: A Block-Based Functional Programming Language with Reactive Blocks* (2025),
  10.1145/3759534.3762684.
- *Evaluating different modeling languages based on a user study* (2016),
  10.5555/2962374.2962392.
- *Designing an API at an appropriate abstraction level for programming social robot
  applications* (2017), 10.1016/j.jvlc.2016.07.005.
- *NaturalEdit* (2026), 10.1145/3830398.3830631.

Já conhecidos: Verma et al. (2026, SuperProvenanceWidgets), Bucchiarone et al. (2026), Wijayarathna
e Arachchilage (2019). O resto é ruído: psicologia, LLM, robôs, ensino. O título 50 também.

## L2 a C4: o que interessa, com o resumo lido na página da ACM

- *Declarative interaction design for data visualization* (2014, UIST),
  10.1145/2642918.2647360. Extensões à gramática Vega: eventos como fluxos que se compõem
  em sinais, com métodos da PR, no lugar de tratadores de evento imperativos. O resumo não
  fala das DCs; a lista de referências traz Blackwell et al. sobre elas. Sem cópia aberta
  conhecida (OpenAlex). Os ciclos anteriores já o viram como citante de Bainomugisha et al. e
  outros (`docs/bibliografia/buscas/70`, `71`, `72`, `80`), não de `green1996`. Falta ler no
  texto completo o que ele faz com as DCs e se compara com a escrita imperativa.
- *Async/await is an Effective Paradigm for Event Management of User Interfaces* (2026),
  10.1145/3807968.3810928. Prova de conceito: tratar evento de interface como entrada e
  saída, e comparar com laços de evento, *callbacks* e PR. Resumo sem DCs. Serve mais ao elo 2.
- *AngularJS in the wild: a survey with 460 developers* (2016), 10.1145/3001878.3001881.
  Levantamento com desenvolvedores: recursos mais apreciados e aspectos mais problemáticos.
  Não compara notações.
- *Constraints as a design pattern* (2015, Onward!), 10.1145/2814228.2814244. Meio-termo
  entre o imperativo e a programação por restrições; contrapõe "o quê" e "o como". Sem DCs
  no resumo.
- *Reactive Programming with Swift Combine* (2023, SBES), 10.1145/3613372.3613381. Problemas
  de desenvolvedores no Stack Overflow, fora da web.
- *Functional Reactive GUI Programming with Modal Types* (2025), 10.1007/978-3-031-99751-8_5.
  Async Rattus para interface. Resumo lido só até a metade, sem comparação pelas DCs nesse trecho.
- *Escaping the DAG Dogma* (2026), 10.1145/3840586.3843206. Ciclos em PR; arquitetura, sem
  avaliação de notação no trecho lido.
- *What You See Is What It Does* (2025, Onward!), 10.1145/3759429.3762628. Padrão de estrutura
  com conceitos e sincronizações; sem DCs no trecho lido.
- Sem relação com a lacuna, pelo resumo: *Beyond Procedure Calls as Component Glue* (2024),
  *Framework for the declarative implementation of native mobile applications* (2014).
- Por olhar se a decisão pedir: *Belidor* (2026), *Hiphop.js* (2018), *Synchronous-reactive web
  programming* (2016), *The Essence of Reactivity* (2023), *Maintainability of functional
  reactive programs in a telecom server software* (2016), *Mining the usage of reactive
  programming APIs* (2022), *Debugging of RxJS-based applications* (2020).

Títulos que parecem já conhecidos, a conferir no protocolo antes de dizer que já entraram:
*On the Positive Effect of Reactive Programming on Software Comprehension* (2017), *An empirical
study on program comprehension with reactive programming* (2014), *A survey on reactive
programming* (2013), *Bluefish* (2024), *Debugging data flows in reactive programs* (2018),
*Debugging for reactive programming* (2016).
