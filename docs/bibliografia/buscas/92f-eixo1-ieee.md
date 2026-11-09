# Busca direta na IEEE Xplore, 2026-11-05

Feita pelo agente no navegador interno, sem verificação anti-robô, com o filtro
de 2013 a 2026. A busca é pelos metadados, e as frases entre aspas não se
respeitam estritamente. Consultas longas devolvem pouco ou nada, e por isso L3 e
L5 foram refeitas curtas. Títulos e resumos, sem texto completo.

| Consulta | Resultados | O que trouxe |
|---|---|---|
| L1: `"cognitive dimensions" AND (React OR Angular OR Vue OR Svelte OR SolidJS OR "web components")` | 7 | ruído |
| L2: `"cognitive dimensions" AND ("reactive programming" OR "user interface" OR "GUI framework")` | 6 | Holwerda e Hermans (2018, VL/HCC): DCs em editores por blocos, fora da web |
| L3, longa | 0 | refeita curta |
| L3 curta: `declarative AND imperative AND (UI OR GUI OR "user interface" OR "user interfaces")` | 5 | nenhuma comparação de notação de interface |
| L4 | 4 | Kaur e Tiwari (2023, ICESC); Jact (Nakajima et al., APSEC 2019) |
| L5, longa | 1 | ruído; refeita curta |
| L5 curta: `"state management" AND React` | 39 | controle positivo: Droń e Szandała; Qianqian e Dai (2023, ICAPC); Donvir et al. (2024, UEMCON) |
| L6 | 1 | sem relação |
| `"cognitive dimensions"` | 390 | do assunto, no topo: Bhaskar et al. (2016), Holwerda e Hermans (2018), trabalhos de API e de ensino; nenhum em tecnologia web de interface; ruído depois |
| `React AND (Angular OR Vue OR Svelte) AND (comparison OR comparative)` | 19 | Borze et al. (2025), Novac et al. (2021 e 2024), Sianandar e Manuaba (2022), Shatnawi et al. (2026), Uygur e Yalçin (2024), Ollila et al. (2022), Tong et al. (2023) |
| `"reactive programming"` | 114 | Salvaneschi 2017, Salvaneschi e Mezini 2016, Banken 2018, Zimmerle 2022, já conhecidos; Kormaník et al. (2025); análise de propagação de eventos no Android; Declarative Reactive Robot Behaviors |
| `React AND ("Web Components" OR "vanilla JavaScript" OR "native JavaScript")` | 5 | ruído |
| `React AND Svelte AND usability` | não anotado | Borze et al. (2025); *Svelte.js: The Most Loved Framework Today* |
| C4: `("reactive programming" OR "declarative UI" OR React) AND (debugging OR "hidden dependencies" OR pitfalls OR misconceptions)` | 111 | a depuração de PR já conhecida; *Hot Topics and Common Challenges* (2025); HookLens (2026), já no quinto ciclo; o resto é livro ou ruído |

## Conclusão desta base

Nenhum resultado aplica as DCs a uma tecnologia web de interface, e nenhum compara
a notação de modelos de programação sobre as mesmas interfaces, pelos títulos e
resumos vistos.

Três títulos pedem olhar:

- Borze et al. (2025), *Comparative Study Between React and Svelte: Performance and
  Usability*, EMES, https://ieeexplore.ieee.org/document/11045600/. Pelo resumo,
  avalia desempenho, facilidade de uso, experiência de quem programa e paradigmas
  de arquitetura, com benchmarks e aplicações comparadas; o resumo não cita DCs.
  Já estava em `docs/bibliografia/buscas/88f-eixo2-consultas-pendentes.txt`, sem
  leitura registrada neste trabalho. O que "usabilidade" quer dizer ali só o texto
  completo responde.
- *Hot Topics and Common Challenges: An Empirical Study of React Discussions on
  Stack Overflow* (2025), International Conference on Information Technology. Não
  aparece em nenhuma saída registrada dos cinco ciclos.
- Kormaník et al. (2025), SAMI, *Simplifying Education of Reactive Programming
  Concepts Using Comparative Application*. Já em
  `docs/bibliografia/buscas/90n-eixo4-busca-rp-usability.txt`.

A C1 (8 resultados) e a C2 (3) rodaram exatas em 2026-11-05: nada novo sobre o
assunto. A primeira página da `"reactive programming"` e a segunda (14 títulos) foram
vistas por título.

As nove páginas da IEEE salvas pelo autor são o HTML antes do JavaScript, sem a lista,
e não entram como registro. As consultas valem pelo que está nesta nota.
