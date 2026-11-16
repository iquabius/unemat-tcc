# JavaScript: os recursos usados por edição da ECMA-262

Referência. Em que edição da ECMA-262 entrou cada recurso do JavaScript
que as listagens de `texto/codigo/` e as implementações de
`interfaces-graficas/` usam, para o texto citar a edição certa e o `tsc`
das listagens ter a `lib` que o recurso pede. Levantamento de
2026-11-15.

**Conclusão (2026-11-15).** O código de hoje exige no máximo a 13.ª
edição (ES2022), a do `target` e da `lib` de
`interfaces-graficas/tsconfig.base.json`. O texto cita a edição em que o
recurso entrou, e não a mais recente (decisão do autor de 2026-11-15):
a `ecma2015` do `texto/refs.bib` para a seta, a `class` e os *jobs*, e
a `ecma2023`, da 14.ª edição (ES2023), para o `toSorted` da listagem
que compara o `sort` com ele (`texto/codigo/precos-ordenados.ts`),
cuja cópia está em `acervo/ecma2023-ecmascript-2023-spec.pdf`. O `tsc`
dessa listagem roda
com `target` ES2022 e `lib` `["ES2023", "DOM"]`, porque o TypeScript
6.0.3 de `interfaces-graficas/` só declara o `Array.prototype.toSorted`
em `lib.es2023.array.d.ts`; o `tsconfig.base.json` das interfaces não
muda, porque elas não usam nada de 2023.

## As edições

Levantadas em 2026-11-15: da 6.ª à 17.ª, uma por ano, aprovadas em junho pela Assembleia Geral da
Ecma. Os PDFs seguem o padrão
`https://ecma-international.org/wp-content/uploads/ECMA-262_<N>th_edition_june_<ano>.pdf`,
e o HTML, `https://262.ecma-international.org/<N>.0/`. O que cada
edição trouxe vem da tabela "Finished Proposals" do TC39
(<https://github.com/tc39/proposals/blob/main/finished-proposals.md>),
que começa em 2016, e, para 2015, da própria especificação, pelo
levantamento do Codex; fora o `toSorted`, a tabela não foi conferida na
fonte.

| Edição | Nome | O que trouxe de relevante ao TCC |
|---|---|---|
| 6.ª | ES2015 | seta, `class`, `let`/`const`, módulos, `Promise`, `Map`/`Set`, `Symbol`, iteradores e `for...of`, geradores, desestruturação, *template literals*, parâmetros padrão e *rest*, *spread* em *arrays*, `Proxy`/`Reflect` |
| 7.ª | ES2016 | `Array.prototype.includes`, `**` |
| 8.ª | ES2017 | `async`/`await`, `Object.entries`/`values`, `padStart`/`padEnd`, vírgula final em parâmetros |
| 9.ª | ES2018 | `for await` e geradores assíncronos, *spread* e *rest* em objetos, `Promise.prototype.finally` |
| 10.ª | ES2019 | `flat`/`flatMap`, `Object.fromEntries`, `catch` sem variável, `sort` estável |
| 11.ª | ES2020 | `?.`, `??`, `import()`, `import.meta`, `globalThis`, `Promise.allSettled` |
| 12.ª | ES2021 | `??=`, `\|\|=`, `&&=`, separador numérico, `replaceAll`, `Promise.any` |
| 13.ª | ES2022 | campos de classe, `#privados`, `await` no nível do módulo, `.at()`, `Object.hasOwn` |
| 14.ª | ES2023 | `toSorted`, `toReversed`, `with`, `toSpliced`, `findLast` |
| 15.ª | ES2024 | `Object.groupBy`, `Promise.withResolvers` |
| 16.ª | ES2025 | auxiliares de iteradores, métodos novos de `Set`, `Promise.try` |
| 17.ª | ES2026 | aprovada em 30/06/2026; `Array.fromAsync`, `Map.getOrInsert`, `Iterator.concat`, entre outros |

## Os recursos usados

A contagem de 2026-11-15, do levantamento do Codex, é por padrão de
texto, sem análise sintática, e não conta `texto/codigo/vendor/`; fora
a ausência do `toSorted`, ela não foi conferida.

| Recurso | Edição | Onde |
|---|---|---|
| seta, `const`/`let`, módulos | 6.ª (2015) | quase todo arquivo; `texto/codigo/precos-map.ts` |
| `class` | 6.ª (2015) | as implementações do Lit e do Web Component |
| geradores (`function*`, `yield*`) | 6.ª (2015) | só `texto/codigo/cronometro-sequencial-effect.html` |
| `map`, `filter`, `reduce` de *Array* | 5.ª (2009) | `texto/codigo/precos-map.ts` e as implementações |
| `sort` | 1.ª (1997), estável desde a 10.ª (2019) | `interfaces-graficas/capturar.mts`; `texto/codigo/precos-ordenados.ts`, desde 2026-11-16 |
| `async`/`await` | 8.ª (2017) | só nas implementações e nos scripts |
| `for await` | 9.ª (2018) | só `texto/codigo/cronometro-sequencial.html` |
| `?.` e `??` | 11.ª (2020) | só nas implementações e nos scripts |
| campos de classe e `#privados` | 13.ª (2022) | as implementações; `#privados` só em `interfaces-graficas/conformidade/tela.ts` |
| `await` no nível do módulo | 13.ª (2022) | `texto/codigo/cronometro-sequencial.html` e `interfaces-graficas/conformidade.mts` |
| `toSorted` | 14.ª (2023) | `texto/codigo/precos-ordenados.ts`, que o compara com o `sort`, e `texto/codigo/precos-cadeia.ts`, desde 2026-11-16 |

Ficam fora da ECMA-262: o `setTimeout`, o `addEventListener`, o
`customElements` e o `EventSource`, que são do HTML e do DOM; o JSX; e
os *decorators* do Lit, que são os `experimentalDecorators` do
TypeScript, e não os do TC39.

## As seções citadas

As seções lidas em 2026-11-15, na edição que o texto cita e na mais
recente:

| Assunto | 6.ª (2015), a da `ecma2015` | 17.ª (2026) |
|---|---|---|
| objetos, protótipos e a sintaxe de classes | 4.2.1 "Objects", p. 3-4 | 4.3.1 "Objects" |
| *jobs*, que executam até o fim | 8.4 "Jobs and Job Queues", p. 76 | 9.5 "Jobs and Host Operations to Enqueue Jobs" |
| `toSorted` | não existe | 23.1.3.34 na 14.ª (2023), p. 616 |

A ECMA-262 não fala do laço de eventos (*event loop*), que nenhuma das
duas edições menciona: o laço e as tarefas do navegador são do HTML
Standard, seção 8.1.7 "Event loops" (`whatwg2026a`).

## Fontes

- ECMA-262, 6.ª edição, PDF em `acervo/ecma2015-ecmascript-2015-spec.pdf`:
  seções 4.2.1 e 8.4 lidas em 2026-11-15.
- ECMA-262, 14.ª edição, PDF em
  `acervo/ecma2023-ecmascript-2023-spec.pdf`:
  seções 23.1.3.30 (`sort`, p. 611) e 23.1.3.34 (`toSorted`, p. 616)
  lidas em 2026-11-15.
- ECMA-262, 13.ª edição, HTML em <https://262.ecma-international.org/13.0/>:
  sem `toSorted`, conferido em 2026-11-15.
- ECMA-262, 17.ª edição, HTML em <https://262.ecma-international.org/17.0/>:
  seções 4.3.1 e 9.5 lidas em 2026-11-15; aprovação em
  <https://ecma-international.org/news/ecma-international-approves-new-standards-14/>.
- O que cada edição trouxe e os recursos usados: levantamento do Codex
  de 2026-11-15, pela tabela do TC39 e por uma varredura do repositório;
  a edição do `toSorted` e as seções acima foram conferidas na fonte, e
  o resto não.

## Histórico

Criada em 2026-11-15, com o levantamento das edições, a decisão do autor
de citar a edição em que entrou o recurso e a `lib` do `tsc` da listagem
do `toSorted`. Em 2026-11-16, a listagem entrou no texto como
`texto/codigo/precos-ordenados.ts`, a `ecma2023` no `refs.bib`, e a
cópia da 14.ª edição subiu à raiz do acervo. No mesmo dia, o `toSorted`
entrou também na cadeia de `texto/codigo/precos-cadeia.ts`, conferida
com o `tsc` na mesma `lib`.
