# Busca no Google Acadêmico, 05/11/2026

Feita no navegador interno, com o autor passando a verificação. A cada uma ou duas
consultas navegadas pelo agente, o Acadêmico devolve de novo o HTTP 429 e a
verificação (três vezes em 05/11/2026, mesmo com intervalo de 10 a 14 s). O agente
parou de navegar ali: o autor digita a consulta na aba, e o agente só lê a página.

| Consulta (desde 2013) | Resultados | O que trouxe |
|---|---|---|
| L1: `"cognitive dimensions" (React OR Angular OR Vue OR Svelte OR SolidJS OR "web components")` | ≈ 21.800 | Leandersson (2022) em primeiro; o resto é psicologia, pelo termo amplo |
| L1b: `"cognitive dimensions of notations" (React OR Angular OR Vue OR Svelte OR SolidJS OR "web components")` | ≈ 349 | ver abaixo; só a primeira página (20) |
| L1c: `"cognitive dimensions" notation (SwiftUI OR "React Native" OR Flutter OR "Jetpack Compose" OR "UI framework")` | ≈ 132 | Leandersson e Loor de novo; Pollock et al. (2024, UIST, Bluefish) e Pollock (2022, MIT): DCs numa linguagem declarativa de diagramas; Beaudouin-Lafon et al. (2026, Belidor); Bandt (2019, SSRN): F# e C# com Xamarin, com as DCs; Albarracín (2024): descreve Leandersson, DCs e levantamento com seis desenvolvedores (fonte secundária); Zimmerle e Gama (2025), já conhecido |

| L2, com `notation programming` a mais, para tirar a psicologia: `"cognitive dimensions" ("reactive programming" OR "user interface" OR "GUI framework") notation programming` | ≈ 1.550 | Zimmerle e Gama (2025), Holwerda e Hermans (2018) e Bhaskar et al. (2016), já conhecidos; Fagerholm et al. (2022, ACM CSUR) e Jakubovic et al. (2023, arXiv), de enquadramento; Wijayarathna et al. (2021) e Bellingham e Holland (2014, PPIG), DCs fora de interface web; nada novo sobre tecnologia web |

| L3: `declarative imperative "user interface" (comprehension OR usability OR maintainability)` | ≈ 5.900 | nenhuma comparação de notação de interface; Mehlhorn e Hanenberg (2022, ICSE), experimento de laços contra a API de fluxos em Java, fora de interface; Kużelewska e Kobeszko (2026), declarativo e imperativo no Android, pelo desempenho; Furjan et al. (2025), iOS; Adelsberger et al. (2018), GUIs declarativas verificadas |

As nove consultas de `92j-eixo1-links-manuais.md`, salvas pelo autor em 05/11/2026 (primeira
página, 20 títulos cada), estão extraídas em `92i-eixo1-academico-listas.md`: 180 resultados, 102
marcados como novos contra as saídas dos ciclos. A marca compara títulos e erra para os
dois lados; quem decide é a leitura.

As páginas salvas da ACM são a verificação da Cloudflare (as 9) e não têm resultados. As da
IEEE são a casca da página (as 9), sem a lista, que entra por JavaScript; a busca da IEEE
está em `92f-eixo1-ieee.md`.

## O que a L1b trouxe de novo

Aplicam as DCs a um framework de interface, e nenhuma saída dos cinco ciclos os
tinha (nem o repositório os cita):

- Leandersson (2022), *Evaluating two cross-platform frameworks using Cognitive
  Dimensions*, https://www.diva-portal.org/smash/get/diva2:1711514/FULLTEXT01.pdf.
  Só o trecho do buscador: compara a usabilidade de Flutter e React Native pelas DCs,
  com o questionário delas. Autor pelo Acadêmico e por outra monografia do DiVA que
  o cita.
- Loor (2021), *Evaluating Cognitive Dimensions when applied to the user interface
  framework SwiftUI*, https://www.diva-portal.org/smash/get/diva2:1632735/FULLTEXT01.pdf.
  Só o trecho do buscador: possibilidades e limites das DCs para avaliar o SwiftUI,
  depois de escrever nele um aplicativo iOS. Estocolmo, 2021; autor pelo Acadêmico.

Também sem registro nas saídas:

- Mohebali Zadeh e Prodan (2022), *Evaluation of an Iterative Prototyping Notation
  for Novice Programming of Full-stack Interactive Applications*, registro sem link.

Já nas saídas de ciclos anteriores: Bucchiarone et al. (2026), *When Layout Matters*
(terceiro ciclo), e Kruchten et al. (2023), *Metrics-based evaluation and comparison
of visualization notations* (`85-lacuna-texto-completo.txt`).

Já conhecidos: Verma et al. (2026), Holwerda e Hermans (2018).

## Cópias

O DiVA não abre por aqui: o navegador interno não chegou à página, e a busca direta
recebeu ECONNREFUSED (130.238.7.110:443). O autor também recebeu tempo esgotado nos
dois links, em 05/11/2026. Leandersson e Loor ficam só neste registro, não obtidos e
não lidos: nada do que dizem foi conferido além do trecho do buscador.
