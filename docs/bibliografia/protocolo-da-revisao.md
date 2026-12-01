# Protocolo da revisão: bases, critérios e ciclos

Fontes. Diz como a revisão bibliográfica do TCC foi feita, em cada
ciclo de busca, com os números de cada etapa e os incluídos; serve à
metodologia da revisão, que o apêndice da revisão
(`texto/latex/apendices/revisao.tex`) resume. A lacuna que a revisão sustenta está em
`docs/trabalhos-relacionados-e-lacuna.md`. Cada afirmação sobre
ferramenta leva a data em que foi observada.

**Conclusão.** Em 09/10/2026, depois do terceiro ciclo, nenhum trabalho
encontrado avalia pelas DCs a notação do React, do Solid ou do Angular
com *signals*, nem compara os três modelos de programação nas mesmas
interfaces: a lacuna se mantém
(`docs/trabalhos-relacionados-e-lacuna.md`, seção "A lacuna"). O
*snowballing* para a frente saturou no segundo ciclo (seção "Segundo
ciclo"), e o terceiro fechou o laço sem trabalho novo na segunda
iteração; no Google Acadêmico, consultado em 13/10/2026, os citantes de
Kiss (2014) e do 7GUIs não trouxeram incluído (seção "Terceiro ciclo").
O quarto ciclo, de 26/10/2026, não toca a lacuna: busca os contras dos
modelos declarativos, que a problematização dos *callbacks* não dizia, e
achou 36 trabalhos (seção "Quarto ciclo"). O quinto, de 05/11/2026 e
06/11/2026, buscou à mão na ACM DL, na IEEE Xplore e no Google Acadêmico
e incluiu 30 trabalhos; os mais próximos avaliam pelas DCs uma notação
própria para a interação na web, contra a prática corrente, e a lacuna
se mantém (seção "Quinto ciclo").

**Fontes centrais.** Nenhuma: o protocolo se apoia em Wohlin (2014,
`wohlin2014`, `apoio`), para o *snowballing*. As centrais que a busca
achou estão em `docs/README.md`, seção "Fontes centrais".

Origem: revisão bibliográfica de 24/09/2026 (Modo 2 da skill
`escrita-academica`, OpenAlex e Crossref), com as 41 saídas brutas em
`docs/bibliografia/buscas/` (resumos retirados; título, autores, DOI e
contagem de citações ficaram; para reler um resumo,
`buscar_literatura.py doi`). Os 30 DOIs citados na primeira versão de
`docs/literatura.md` foram conferidos no Crossref e no `doi.org`. O
segundo ciclo, de 02/10/2026, tem as saídas nos arquivos 69 a 79 da
mesma pasta (seção "Segundo ciclo"), o terceiro, de 09/10/2026, nos
arquivos 80 a 86 (seção "Terceiro ciclo"), e o quarto, de
26/10/2026, nos arquivos 87a a 91i (seção "Quarto ciclo"), e o quinto,
de 05/11/2026 e 06/11/2026, nos arquivos 92a a 96c (seção "Quinto
ciclo"). As ações que a revisão pediu
estão nas tarefas do `bd`.

## Protocolo e primeiro ciclo

Primeiro ciclo em 24/09/2026.

- **Perguntas.** (QP1) Que abordagens de PR/PFR foram propostas ou
  consolidadas para GUIs desde 2016? (QP2) Que evidência empírica existe sobre
  compreensão e usabilidade de PR/PF em comparação com *callbacks*/Observer?
  (QP3) Como as DCs têm sido aplicadas a APIs e linguagens?
- **Bases.** OpenAlex e Crossref via `buscar_literatura.py`; ACM DL, IEEE
  Xplore, SBC-OpenLib e BDTD à mão (`bdtd` e `buscar --sbc` desde
  25/09/2026).
- **Termos.** "functional reactive programming", "reactive programming",
  "graphical user interface"/"GUI", "user interface", "observer pattern",
  "callback", "cognitive dimensions", "usability", "empirical study", "RxJS",
  "Elm", "React", "signals".
- **Período.** 2016 a 2026. **Inclusão:** revisado por pares; relação direta
  com QP1 a QP3; inglês ou português; literatura cinzenta só de fonte primária.
  **Exclusão:** preprint com versão revisada; livro didático de framework;
  "reactive" de outras áreas; veículo sem revisão identificável.
- **Estratégia.** Palavras-chave mais *snowballing* para frente (Wohlin,
  2014; 2016) a partir de bainomugisha2013, salvaneschi2014, salvaneschi2017,
  czaplicki2013, elliott1997, salvaneschi2015, edwards2009, salvaneschi2013,
  zimmerle2022 e Green & Petre (1996); para trás a partir de zimmerle2025.
- **Cópias.** O texto completo de cada fonte, lida ou só baixada, fica em
  `acervo/`, com o nome na forma desde que entra (ADR 0038), e de onde a
  cópia veio, com o link e a data do download, numa linha de
  `acervo/procedencia.tsv` (ADR 0039), escrita no mesmo passo do
  download, ou, na que o autor baixa, logo depois de renomeá-la. Nos três
  primeiros ciclos, até 13/10/2026, o link ficou numa `annotation` do
  `refs.bib`, numa nota ou só na conversa; a passada de procedência da
  tarefa da Bibliografia que imprime a URL e o acesso o recupera.

| Etapa | Registros |
|---|---|
| Buscas por palavras-chave (19 consultas) | 301 resultados exibidos |
| *Snowballing* para frente (10 sementes) | 359 citantes exibidos (de 932, com sobreposição) |
| *Snowballing* para trás (1 trabalho) | 82 referências |
| Títulos únicos triados | ~530 |
| Lidos no resumo | ~40 |
| Incluídos, prioridade alta / complementares | 12 / 11 |

Limitação: a busca por palavras-chave no OpenAlex é ruidosa ("reactive"
traz química e medicina), e nos trabalhos mais citados (Bainomugisha 244
citantes; Elliott & Hudak 137; Czaplicki & Chong 104; Green & Petre 328) só
os 60 primeiros foram vistos. Não houve saturação.

### Matriz tema × referência

Retrato de 24/09/2026: a coluna da direita é o que a revisão propôs
acrescentar, não o estado do `refs.bib`.

| Tema | Em 24/09/2026 | Com a atualização |
|---|---|---|
| Modelos de computação / linguagens | vanroy2004 | |
| Paradigmas | vanroy2009 | + krishnamurthi2019 (+ krishnamurthi2008) |
| PF | hughes1990, noble1994, vanroy2009 | + mehlhorn2022 + (Zampetti et al. 2025, contraponto) |
| PR / programas reativos | berry1989, salvaneschi2015, vanroy2009; na intro: bainomugisha2013 | + zimmerle2022 + (oeyen2024, berry2020) |
| PR × PFR (tempo) | vanroy2009 | + elliott1997 + perez2023 + czaplicki2013 + (graulund2021) |
| Evidência empírica PR × Observer | salvaneschi2014 (na intro) | + salvaneschi2017 + zimmerle2025 + farias2024 + (banken2018) |
| Dimensões Cognitivas | green1989, clarke2003, sadowski2011, kiss2014 (na intro) | + blackwell2003 + zimmerle2025 + blackwell2019 |

### Incluídos de prioridade alta

No `refs.bib` desde `99f2a0e`.

Descrições baseadas no resumo (OpenAlex), salvo indicação; ler o texto
completo antes de afirmar algo além dele.

O porquê e o onde entra de cada uma estão na `annotation` da entrada no
`refs.bib` (tarefa tcc-3yqt), e a tabela fica só com a referência. Os
números de linha de `intro.org`, `cases.org` e `prog.org` dessas
anotações são de 25/09/2026 e estão vencidos.

| Chave | Referência |
|---|---|
| salvaneschi2017 | SALVANESCHI, G. et al. On the positive effect of reactive programming on software comprehension: an empirical study. *IEEE TSE*, v. 43, n. 12, p. 1125–1143, 2017. DOI 10.1109/TSE.2017.2655524 |
| zimmerle2025 | ZIMMERLE, C.; GAMA, K. On the usability of reactive programming APIs: a mixed evaluation. *Software: Practice and Experience*, v. 55, n. 9, p. 1506–1538, 2025. DOI 10.1002/spe.3435 |
| zimmerle2022 | ZIMMERLE, C. et al. Mining the usage of reactive programming APIs: a study on GitHub and Stack Overflow. MSR '22, p. 203–214. DOI 10.1145/3524842.3527966 |
| perez2023 | PEREZ, I. The beauty and elegance of functional reactive animation. FARM '23, p. 8–20. DOI 10.1145/3609023.3609806 |
| czaplicki2013 | CZAPLICKI, E.; CHONG, S. Asynchronous functional reactive programming for GUIs. PLDI '13, p. 411–422. DOI 10.1145/2491956.2462161 |
| madsen2020 | MADSEN, M.; LHOTÁK, O.; TIP, F. A semantics for the essence of React. ECOOP 2020, LIPIcs 166, 12:1–12:26. DOI 10.4230/LIPIcs.ECOOP.2020.12 |
| blouin2022 | BLOUIN, A.; JÉZÉQUEL, J.-M. Interacto: a modern user interaction processing model. *IEEE TSE*, v. 48, n. 9, p. 3206–3226, 2022. DOI 10.1109/TSE.2021.3083321 |
| krishnamurthi2019 | KRISHNAMURTHI, S.; FISLER, K. Programming paradigms and beyond. In: *The Cambridge Handbook of Computing Education Research*, 2019, p. 377–413. DOI 10.1017/9781108654555.014 |
| blackwell2003 | BLACKWELL, A.; GREEN, T. Notational systems: the cognitive dimensions of notations framework. In: *HCI Models, Theories, and Frameworks*, 2003, p. 103–133. DOI 10.1016/B978-155860808-5/50005-8 |
| blackwell2019 | BLACKWELL, A. F.; PETRE, M.; CHURCH, L. Fifty years of the psychology of programming. *Int. J. Human-Computer Studies*, v. 131, p. 52–63, 2019. DOI 10.1016/j.ijhcs.2019.06.009 |
| mehlhorn2022 | MEHLHORN, N.; HANENBERG, S. Imperative versus declarative collection processing: an RCT on the understandability of traditional loops versus the stream API in Java. ICSE '22, p. 1157–1168. DOI 10.1145/3510003.3519016 |
| farias2024 | FARIAS, E. C.; ZIMMERLE, C.; GAMA, K. Perspectives and challenges of iOS developers in using reactive programming with RxSwift. SBES 2024, p. 609–615. DOI 10.5753/sbes.2024.3569 |

Leituras depois de 25/09/2026:

- **krishnamurthi2019**: resumo não obtido na revisão; saiu para a
  tarefa tcc-2b0, por servir só ao `prog.org`, e o trecho do rascunho
  está em `docs/paradigma-modelo-e-notacao.md`, seção "Por que o
  paradigma não é a unidade de comparação";
- **blackwell2019**: lido em 03/10/2026 nas partes sobre as DCs
  (`docs/metodo-da-avaliacao.md`, seção "Blackwell, Petre e Church
  2019");
- **zimmerle2025**: lido em 03/10/2026 no texto completo
  (`docs/trabalhos-relacionados-e-lacuna.md`, seção "Zimmerle e Gama
  2025").

## Segundo ciclo

Em 02/10/2026.

O *snowballing* para a frente saturou: a segunda iteração trouxe um
incluído marginal e a terceira, nenhum; nada do que entrou muda o nicho
(`docs/trabalhos-relacionados-e-lacuna.md`, seção "A lacuna"). As bases
brasileiras só trouxeram o que a base já tinha.

- **Bases.** OpenAlex (`buscar_literatura.py` e a API direto) e
  Crossref; BDTD (`bdtd`) e SBC-OpenLib (`buscar --sbc`); ACM DL, à mão,
  pelo autor. O Semantic Scholar recusou as consultas (HTTP 429). SciELO
  e Portal CAPES não foram consultados.
- **Critérios.** Os da seção "Protocolo e primeiro ciclo", escritos em
  `buscas/69-criterios-segundo-ciclo.md`: entram (I1) PR, PFR,
  *signals* ou UI declarativa para GUIs, web ou apps móveis; (I2) estudo
  empírico de compreensão, usabilidade, manutenção ou defeitos de PR, PF
  ou declarativo contra *callbacks*, Observer ou imperativo; (I3) DCs
  aplicadas a linguagem, API, biblioteca ou notação textual; (I4)
  *survey* ou revisão de PR, PFR ou *frameworks* de UI; (I5) várias
  tecnologias de UI nas mesmas interfaces. Na BDTD, dissertações e teses
  de Computação também entram. Citantes desde 2013, ano de
  bainomugisha2013 e czaplicki2013, para alcançar o nicho; 914 dos 1230
  são de 2016 em diante.
- **Estratégia.** Iteração 1: todos os citantes, sem filtro de termos,
  de bainomugisha2013, elliott1997, czaplicki2013 e Green & Petre
  (1996). Iteração 2: citantes de 13 incluídos novos ou próximos do
  nicho. Iteração 3: referências de Sperber & Schlegel (2025) e
  trabalhos que citam o 7GUIs no texto completo, no lugar dos citantes
  de Kiss (2014), que o OpenAlex não indexa. Triagem por título e resumo
  em seis lotes de cerca de 205 registros, por subagentes; os resumos
  dos candidatos de `docs/trabalhos-relacionados-e-lacuna.md`, seção
  "Candidatos sobre eventos, PR e interfaces declarativas", foram
  relidos no OpenAlex ou no Crossref.

| Etapa | Registros |
|---|---|
| Citantes das 4 sementes, todos os anos | 2359 (308 + 629 + 171 + 1251, com sobreposição) |
| Citantes únicos desde 2013 | 1230 (263 já vistos no primeiro ciclo, pelo DOI; 280 sem resumo) |
| Incluídos por título e resumo, iteração 1 | 89 (44 com DOI fora do primeiro ciclo) |
| Iteração 2 (13 trabalhos) | 79 citantes, 70 inéditos, 1 incluído (*Realizing persistent signals in JavaScript*, REBLS 2023) |
| Iteração 3 | 14 referências e 4 trabalhos com "7GUIs"; nenhum incluído |
| BDTD (14 consultas) e SBC-OpenLib (10) | 556 exibidos, 508 títulos únicos, 2 incluídos, ambos já na base (Lima 2024; farias2024) |
| Nicho e *survey* no OpenAlex (16 consultas) | 211 exibidos, mais 813 títulos varridos por `title.search` ("reactive programming", "functional reactive") |
| *Survey* no Crossref (5 consultas) | 500 títulos varridos |
| ACM DL: "reactive programming" e survey, review, mapping ou overview no título | 4 resultados, nenhuma *survey* além de bainomugisha2013 |
| Candidatos novos (`docs/trabalhos-relacionados-e-lacuna.md`, seção "Candidatos sobre eventos, PR e interfaces declarativas") | 12 |

Limitações:

- o número de incluídos é o dos subagentes, de critério largo; o corte
  que vale para o texto é o de
  `docs/trabalhos-relacionados-e-lacuna.md`, seção "Candidatos sobre
  eventos, PR e interfaces declarativas";
- 280 registros sem resumo foram julgados pelo título;
- dissertações em francês saíram pelo idioma;
- os citantes de Kiss (2014) não foram vistos (vistos em parte no
  terceiro ciclo, seção "Terceiro ciclo").

## Terceiro ciclo

Em 09/10/2026.

O ciclo não achou trabalho que avalie pelas DCs a notação do React, do
Solid ou do Angular com *signals*, nem que compare os três modelos de
programação nas mesmas interfaces: o nicho
(`docs/trabalhos-relacionados-e-lacuna.md`, seção "A lacuna") se mantém.
Os dois incluídos novos avaliam pelas DCs, pelos próprios autores, a
notação de bibliotecas de controles de interface feitas em Angular e em
React (Narechania et al., 2025; Verma, Odak e Narechania, 2026), e não a
das bibliotecas de base (`docs/trabalhos-relacionados-e-lacuna.md`,
seção "Autoavaliações pelas DCs de bibliotecas de controles"). Dos
citantes de Kiss (2014), o ciclo viu os que o Google Acadêmico, o texto
completo do OpenAlex e a web acham: 13 trabalhos que citam a dissertação
ou o 7GUIs, nenhum incluído. O Google Acadêmico tem a dissertação e o
7GUIs só como registros de citação; o autor consultou os citantes deles
em 13/10/2026 (`buscas/86`).

- **Motivo.** O que a checagem adversarial de 08/10/2026 (tcc-kh1) deixou
  aberto: os citantes de Kiss (2014), fora do OpenAlex; os de Green (1989)
  e de Blackwell e Green (2003), não vistos; a iteração 3 do segundo
  ciclo, parcial.
- **Critérios.** Os do apêndice da revisão e de `buscas/69-criterios-segundo-ciclo.md`
  (I1 a I5). Segue para a iteração seguinte, nos dois sentidos (Wohlin,
  2014, p. 3-4), o incluído que aplica as DCs a notação, linguagem ou
  biblioteca de interface ou de PR, ou que compara notações de interface
  nas mesmas interfaces (N1 e N2). Citantes de 2013 em diante.
- **Conjunto inicial (15 sementes).** Os que aplicam as DCs a notações de
  interface: Kiss (2014), Mernik et al. (2009) e Zimmerle e Gama (2025),
  mais a tese de Zimmerle (2024) para trás. Os textos que apresentam as
  DCs: Green (1989), Green e Blackwell (1998, o tutorial), Blackwell et al.
  (2001), Blackwell e Green (2003) e Green et al. (2006), mais Green e
  Petre (1996), refeito para os citantes desde 02/10/2026. No lugar dos
  citantes de Kiss, os trabalhos que citam o 7GUIs ou Kiss: Lu, Greenman e
  Krishnamurthi (2021), Wiersdorf et al. (2024), Disch, Heegaard e Bahr
  (2025), Borowski et al. (2022), Nielsen et al. (2026), Bahr e Møgelberg
  (2026) e Vidal (2018).
- **Bases.** OpenAlex (citantes, referências e texto completo); Semantic
  Scholar pelo site (a API respondeu HTTP 429 às 13 tentativas); busca na
  web (11 consultas); GitHub (busca de repositórios). Google Acadêmico,
  em 13/10/2026, pelo autor: os citantes dos três registros (a
  dissertação e dois do 7GUIs). ACM DL e CORE pediram verificação
  anti-robô ao navegador do agente e não foram consultados.
- **Saídas.** `buscas/80` a `buscas/86`.

Etapas e registros:

- **Iteração 1, para a frente: citantes das 15 sementes no OpenAlex**:
  2376 com sobreposição (Green e Petre 1251, Green 470, Blackwell e
  Green 255, Blackwell et al. 197, tutorial 105, Green et al. 67, Varv
  21, Mernik et al. 4, Lu et al. 3, Zimmerle e Gama 2, Disch et al. 1,
  os outros 0); 1956 únicos; 1009 desde 2013, 635 já vistos
- **Iteração 1, triagem por título e resumo**: 374 novos (75 sem resumo,
  julgados pelo título); 2 incluídos (Narechania et al. 2025; Verma,
  Odak e Narechania 2026)
- **Iteração 1, para trás**: Kiss 60 referências, Mernik et al. 15,
  Zimmerle (2024) 23 de cerca de 140 (as com termos de interface, PR ou
  DCs); nenhum incluído
- **Iteração 2: os 2 incluídos, nos dois sentidos**: 10 citantes e 97
  referências, de visualização e proveniência; nenhum incluído: o laço
  fecha
- **Citantes de Kiss e do 7GUIs fora dos citantes do OpenAlex**: texto
  completo do OpenAlex: 5 com "7GUIs" (um novo, Bahr e Møgelberg 2026);
  web: Wiersdorf et al. (2024), que escreve "7GUI" e escapa do OpenAlex,
  e uma monografia de graduação; Semantic Scholar sem Kiss e sem
  "7GUIs"; GitHub: 315 repositórios, implementações sem artigo; nenhum
  incluído
- **Google Acadêmico (13/10/2026)**: 2 citantes da dissertação e 4 e 6
  dos dois registros do 7GUIs, 10 distintos, 5 novos (Petricek e
  Edwards 2025; Martin 2022; Disch e Heegaard 2024; Klausen, Flyvholm e
  Bahr 2026; Klausen e Flyvholm 2025); nenhum incluído. Com os 8
  anteriores, 13 trabalhos citam o 7GUIs ou Kiss
- **Busca direta pela lacuna, texto completo do OpenAlex (8
  consultas)**: "cognitive dimensions" com React 3424, Angular 335, Elm
  276, "signals JavaScript" 92, Svelte 6, RxJS 3, Jetpack Compose 2,
  SolidJS 1; triados pelo título os de 2013 em diante com termo de
  programação ou interface; nenhum incluído novo
- **Textos completos lidos**: Narechania et al. (2025, seção 4.3),
  Verma, Odak e Narechania (2026, seção 4), Pollock et al. (2024,
  Bluefish, em SolidJS: as DCs só pelo mapeamento próximo), Wiersdorf
  et al. (2024, o 7GUI nas p. 44:6-44:7), Petricek e Edwards (2025, o
  contador de Kiss como exemplo, p. 18 da cópia) e Martin (2022, tese:
  tipologia conceitual das linguagens de interação, com o React.js na
  p. 53 e o 7GUIs na p. 120, sem DCs aplicadas nem interfaces comuns)

Limitações:

- o texto completo do OpenAlex é parcial (não acha Wiersdorf et al.,
  2024), e o Google Acadêmico só mostra os citantes pelos registros de
  citação; a ACM DL e o CORE não foram consultados;
- 75 registros sem resumo foram julgados pelo título;
- três teses fora da BDTD ficaram fora pelo critério, sem o texto
  completo lido: Raffaillac (2019, HAL tel-04369360, em francês; pelo
  resumo, entrevistas, questionário e o *framework* Polyphony, sem
  avaliar o React), Dékány (2025, Masaryk, graduação; React, Vue e
  Svelte por desempenho, pelo resumo) e uma tese sueca sobre DCs (DiVA
  diva2:1632735), cuja página recusou a conexão.

## Quarto ciclo

Em 26/10/2026, para a tarefa tcc-t81w.

O ciclo achou 36 trabalhos que registram contras dos modelos
declarativos, que o texto não dizia; seis foram conferidos no PDF. O
comportamento implícito e a depuração difícil têm fontes
independentes, e o React ganhou fontes próprias. Nenhum estudo achado
mostra o declarativo perdendo para o imperativo em interfaces, e o único
empate é o de Salvaneschi et al. (2017), já no texto. Os contras e os
trechos estão em
`docs/contras-dos-modelos-declarativos.md`.

- **Motivo.** A introdução e o capítulo de programação criticam o
  *callback* e quase não dizem custo dos modelos declarativos
  (`docs/contras-dos-modelos-declarativos.md`, seção "O desequilíbrio no
  texto").
- **Perguntas.** Q1, que custos dos modelos declarativos de interface a
  literatura registra; Q2, quais problemas atribuídos ao *callback*
  reaparecem neles; Q3, em que estudos empíricos o declarativo empata ou
  perde para o imperativo.
- **Critérios**, os do plano do ciclo, com as três decisões do autor de
  26/10/2026 (só literatura revisada por pares, o eixo do Brasil e o
  começo em 2013):
  - I1, revisado por pares, tese ou dissertação, sem literatura cinzenta;
  - I2, trata de custo, limitação, erro ou dificuldade de depurar, de
    entender ou de aprender da PR, dos *signals*, da re-renderização ou
    da PF aplicada à interface ou à compreensão de programas;
  - I3, inglês ou português, de 2013 em diante, o ano de Bainomugisha et
    al., salvo fonte seminal;
  - E1, só desempenho; E2, só servidor; E3, propõe linguagem ou
    biblioteca nova sem avaliar o custo do modelo.
- **Eixos**, um subagente por eixo, com as sementes:
  1. PR e *signals*: os citantes de Bainomugisha et al. (2013), filtrados
     por termo, e de Salvaneschi e Mezini (2016), Banken, Meijer e
     Gousios (2018) e Alabor e Stolze (2020);
  2. re-renderização: Lee, Ahn e Yi (2025), Madsen, Lhoták e Tip (2020)
     e Sperber e Schlegel (2025), nos dois sentidos;
  3. PF: Zampetti et al. (2025) para trás, Mehlhorn e Hanenberg (2022) e
     Perez Dominguez (2018);
  4. estudos empíricos e por DCs: Salvaneschi et al. (2017 e 2014),
     Zimmerle e Gama (2025), Kambona et al. (2013) e Grolaux et al.
     (2026) para trás;
  5. Brasil: BDTD e SBC-OpenLib, em português e em inglês.
- **Bases.** OpenAlex (citantes, referências e palavras-chave), BDTD,
  SBC-OpenLib pelo prefixo 10.5753, Crossref e Semantic Scholar para os
  resumos e os citantes que o OpenAlex não deu, arXiv e os sites dos
  autores para o texto completo.
- **Saídas.** `buscas/87a` a `91i`, sem resumos.

Etapas e registros:

| Eixo | Consultas | Registros, com duplicatas | Triados pelo resumo | Incluídos |
|---|---|---|---|---|
| 1, PR e *signals* (`buscas/87a` a `87e`) | 24 | 518 | 45 | 12 |
| 2, re-renderização (`buscas/88a` a `88f`) | 30 | 547 | cerca de 30 | 8 |
| 3, PF (`buscas/89a` a `89g`) | 27 | 403 | cerca de 40 | 11 |
| 4, estudos empíricos (`buscas/90a` a `90p`) | 18 | 353 | cerca de 45 | 9 |
| 5, Brasil (`buscas/91a` a `91i`) | 83 | 804 | cerca de 42 | 12 |
| Total | 182 | 2.625 | cerca de 200 | 52; 36 sem as duplicatas |

- **A contagem.** Os registros são as linhas de resultado dos arquivos,
  fora `88e` e `91h`, que completam os metadados de trabalhos já achados
  (o resumo, o veículo, a cópia aberta e a versão publicada); recontados
  em 03/11/2026, o eixo 4 tem 353, e não os 370 da triagem. Os incluídos
  por eixo são os da triagem, e as consultas, as da triagem mais as sete
  que a cota cortou; a contagem dos cabeçalhos dos arquivos não reproduz
  nenhum dos dois em todos os eixos. Os 36 trabalhos são a lista
  numerada da triagem.
- **A cota do OpenAlex.** Esgotou às 22h39 UTC de 26/10/2026 (HTTP 429).
  As sete consultas cortadas rodaram às 00h26 UTC de 27/10/2026, com 169
  registros e nenhum incluído novo (`buscas/87e`, `88f` e `91i`); estão
  na tabela acima.
- **Duplicatas.** Os 52 incluídos dos cinco eixos são 36 trabalhos. Três
  já estavam no `refs.bib`: Salvaneschi e Mezini (2016,
  `salvaneschi2016`), semente do eixo 1, Zimmerle et al. (2022,
  `zimmerle2022`) e Farias, Zimmerle e Gama (2024, `farias2024`), que o
  segundo ciclo já tinha achado. Lucas et al. (2019 e 2020), do eixo 3,
  são provavelmente a versão publicada da dissertação de Mendonça (2019),
  já conhecida.
- **Textos completos conferidos pelo agente principal**, com a cópia em
  `acervo/` e a linha em `acervo/procedencia.tsv`: Ramson et al. (2024),
  Farias, Zimmerle e Gama (2024), Hwang et al. (2026), Zid et al. (2024),
  a tese de Ferreira (2023) e Khalili et al. (2026), este baixado pelo
  autor, porque a ACM bloqueia o download automático.

Limitações:

- a triagem e as leituras de texto completo fora das seis acima foram dos
  subagentes, e as afirmações vindas delas estão marcadas "só pelo
  resumo" na nota dos contras;
- o filtro "usability" nos citantes de Bainomugisha et al. não
  restringiu: devolveu 147 dos citantes;
- três trabalhos ficaram sem resumo e sem triagem: Nielebock, Heumüller e
  Ortmeier (2018, EMSE), Zuilhof, van Hees e Grelck (2023, LNCS) e Naves
  (2021, PUC-Rio); o resumo de Kurniaji, Nugroho e Islam (2023, CSIT)
  veio cortado antes dos resultados;
- dois *preprints* ficaram fora pelo I1 e merecem a versão revisada,
  quando sair: Wunder, Das e Gaboardi (2026, arXiv 2607.27074), sobre
  leituras obsoletas e inconsistências transitórias no React, e Holst e
  Dobslaw (2021, arXiv 2110.15246).

## Quinto ciclo

Em 05/11/2026 e 06/11/2026, para a auditoria da cadeia do argumento
(tarefa tcc-yb1g).

O ciclo achou um gênero que os quatro primeiros não tinham lido: quem
propõe uma notação para a interação na web e a avalia pelas DCs, contra
a prática corrente. Satyanarayan, Wongsuphasawat e Heer (2014), Wu et
al. (2022) e Chen et al. (2022) avaliam assim a própria notação, por um
subconjunto das DCs escolhido por eles e sem escrever a mesma interface
dos dois lados. Bandt (2019) escreve o mesmo aplicativo móvel em C# e em
F# e compara as duas notações pelas DCs, fora da web. Nenhum dos 30
incluídos compara, sobre as mesmas interfaces e em tecnologias web,
modelos de programação do imperativo ao declarativo: a lacuna se mantém,
com os casos mais próximos citados na introdução.

- **Motivo.** A auditoria da cadeia do argumento conferiu cada elo nas
  fontes, e a busca direta na ACM DL, na IEEE Xplore e no Google
  Acadêmico, que os quatro primeiros ciclos quase não fizeram (abaixo),
  pedia um ciclo próprio.
- **Perguntas**, uma por eixo:
  1. a lacuna: quem compara tecnologias web de interface sobre a mesma
     aplicação, e quem aplica as DCs a uma notação de interface;
  2. PR e React: o que liga a PR ao React e à interface na web;
  3. os textos das DCs: como as fontes das DCs agrupam as dimensões por
     atividade, e o que dizem da viscosidade;
  4. viscosidade e modificabilidade: quem mede a mesma mudança em dois
     tamanhos do mesmo programa ou em duas notações;
  5. separação das causas: como uma comparação entre duas tecnologias
     separa o que vem do modelo do que vem do *toolkit*, da montagem ou
     do idioma de quem escreveu.
- **Critérios.** No eixo 1, os três tipos do protocolo (seção "Protocolo
  e primeiro ciclo"), com revisão por pares, tese ou dissertação; Bandt
  (2019), trabalho de bacharelado, entra por exceção, decidida pelo
  autor em 09/11/2026, porque o desenho é o mais próximo do deste
  trabalho. Nos eixos 2 a 5, entra o trabalho que nenhum ciclo tinha
  lido, revisado por pares, tese ou dissertação, lido no texto completo
  e guardado como fonte numa nota da auditoria. Os incluídos são decisão
  do autor de 09/11/2026.
- **Bases.** OpenAlex (palavras-chave e citantes) e BDTD, pelo
  `buscar_literatura.py` da skill `escrita-academica`; à mão, no eixo 1,
  ACM DL, IEEE Xplore e Google Acadêmico, em 05/11/2026.
- **Saídas.** `buscas/92a` a `96c`, sem resumos: uma linha por trabalho
  nas listas do OpenAlex e da BDTD, e as notas da busca à mão como foram
  escritas.

Etapas e registros:

| Eixo | Consultas | Registros, com duplicatas | Lidos no resumo ou no texto | Incluídos |
|---|---|---|---|---|
| 1, a lacuna, OpenAlex e BDTD (`buscas/92a` a `92d`) | 87 | 1.442; 766 títulos únicos | cerca de 48, com os da busca à mão | 17 |
| 1, a lacuna, à mão (`buscas/92e` a `92j`) | 38 | cerca de 660 títulos vistos | | |
| 2, PR e React (`buscas/93a` a `93c`) | 26 | 202 | 19 | 2 |
| 3, os textos das DCs (`buscas/94a` a `94c`) | 27 | 727 | 43 | 7 |
| 4, viscosidade (`buscas/95a` a `95c`) | 19 | 249 | 13 | 1 |
| 5, separação das causas (`buscas/96a` a `96c`) | 21 | 231 | 27 | 3 |
| Total | 218 | 2.851, mais os vistos à mão | cerca de 105 trabalhos distintos | 30 |

- **A contagem.** As consultas e os registros são os arquivos e as
  linhas de resultado das saídas, recontados por programa em
  09/11/2026. No eixo 3, 14 das 41 tentativas falharam por erro de
  argumento e foram refeitas; as 27 da tabela são as que rodaram. No
  eixo 1, duas consultas (24 e 27 das saídas brutas) receberam HTTP 429
  e ficaram sem resultado. Os títulos únicos são os da triagem
  (`buscas/92d`). Os lidos saem das notas de cada eixo e se repetem
  entre eixos; o total distinto conta autor e ano, e é estimativa.
- **A busca à mão.** Na ACM DL, 10 consultas, com 2.170 resultados
  informados e cerca de 340 títulos vistos, os das primeiras páginas; na
  IEEE Xplore, 16 (14 na tabela de `buscas/92f` e a C1 e a C2 no texto
  dela), com 713 resultados informados e 141 títulos nas
  listas salvas, mais os vistos sem lista; no Google Acadêmico, 12, com
  cerca de 133 mil resultados informados, pelo termo amplo, e 180
  títulos nas nove listas salvas. Os cerca de 660 títulos vistos somam
  essas três contagens, e os vistos sem lista na IEEE ficam fora: é
  estimativa. As páginas salvas da ACM são a verificação da Cloudflare,
  e as da IEEE, a página sem a lista, que entra por JavaScript; nenhuma
  entra como registro.
- **Incluídos do eixo 1.** Satyanarayan, Wongsuphasawat e Heer (2014,
  UIST), Wu et al. (2022, TVCG, DIEL), Chen et al. (2022, TVCG, Nebula)
  e Bandt (2019, IUBH), do terceiro tipo; Hoffswell, Satyanarayan e
  Heer (2016, *Computer Graphics Forum*), que mostram a dificuldade de
  depurar a interação reativa do Vega, sem DCs; e 12 que comparam
  tecnologias web de interface ou sustentam o peso da compreensão, sem
  DCs: Droń e Szandała (2026, IEEE Software), Mosemann e Schlesinger
  (2026, GI), Pronina e Kyrychenko (2022, COLINS), Faizah et al. (2026,
  IJAI), Dymora, Mazurek e Nycz (2023, JETACOMPS), Pawelec (2018, JCSI),
  Słupny e Łukasik (2024, JCSI), Borze et al. (2025, EMES), Graziotin e
  Abrahamsson (2013, PROFES), Novac et al. (2024, ECAI), a dissertação
  de Kunduraci (2026, Tampere) e Xia et al. (2018, TSE). Satyanarayan
  et al. (2014) estava entre os citantes que o segundo, o terceiro e o
  quarto ciclos listaram (`buscas/70`, `80` e `87a`), sem ser incluído.
  Pawelec,
  Mosemann e Schlesinger e Borze et al. já apareciam em saídas de
  ciclos anteriores, sem leitura.
- **Incluídos dos eixos 2 a 5.** Eixo 2: Nishizu e Kamina (2022,
  *Journal of Information Processing*) e Oeyen, De Koster e De Meuter
  (2022, FTfJP). Eixo 3: Siddiqi e Roast (1997, *IEE Proceedings —
  Software Engineering*), Roast e Siddiqi (1996, OzCHI), Roast, Khazaei
  e Siddiqi (2000, IEEE VL), Henley e Fleming (2016, VL/HCC), Moody
  (2009, VL/HCC), Bayrak, Ocker e Vogel-Heuser (2017, JSEA) e
  Bellingham, Holland e Mulholland (2014, PPIG). Eixo 4: Roast e
  Siddiqi (1996, FAC, *Electronic Workshops in Computing*). Eixo 5:
  Prechelt (2011, TSE, Plat_Forms), Ollila, Mäkitalo e Mikkonen (2022,
  *Journal of Web Engineering*) e Karagkasidis (2008, EuroPLoP).
- **Lidos e não incluídos.** Zong et al. (2020, TVCG, Lyra 2) avaliam
  pelas DCs uma ferramenta gráfica, que cria a interação por
  demonstração, contra a especificação textual em Vega: fora do
  terceiro tipo. Botu (2026) e Dinser (2021), de bacharelado, Almeida
  (2022) e Scotti (2019), de especialização, Krouse (2018), rascunho de
  oficina, e os *preprints* de Kruchten, McNutt e McGuffin (2023) e
  Fuksa, Speth e Becker (2025) ficam fora pelo tipo de publicação.
  Guaigua Albarracín (2024) só descreve Leandersson (2022). Evergreen
  (2023), Niskanen e Nyström (2016), Mousavi (2017), Prechelt et al.
  (2001), Vokáč (2004) e Hundt (2011) foram vistos só no resumo ou no
  sumário.
- **Cópias.** As dos incluídos que estão no disco ficam em
  `acervo/candidatas/2026-11-05-lacuna/`, com a linha em
  `acervo/procedencia.tsv`, salvo as que o autor guardou fora do git;
  Satyanarayan et al. (2014) já subiu à raiz do acervo.

Limitações:

- até o quarto ciclo, a IEEE Xplore não tinha consulta registrada e a
  ACM DL tinha uma, no segundo; este ciclo fez as duas, e o Google
  Acadêmico além dos citantes de Kiss e do 7GUIs, mas só pelas primeiras
  páginas, por título e resumo, sem texto completo;
- o Google Acadêmico devolve a verificação contra robôs a cada uma ou
  duas consultas, e a ACM, o HTTP 403 ao agente: as consultas dessas
  bases foram digitadas ou salvas pelo autor;
- dois trabalhos do DiVA que aplicam as DCs a *framework* de interface,
  fora da web, ficaram sem cópia, porque o repositório não abriu em
  05/11/2026: Leandersson (2022), Flutter e React Native, e Loor (2021),
  SwiftUI; só o trecho do buscador foi visto;
- parte das leituras dos eixos 3 e 5 veio de relatórios de subagentes e
  do Codex; De Smet et al. (2014), Syromiatnikov e Weyns (2014), Wilson
  et al. (2022) e Stärk et al. (2012), lidos só por subagente, não
  contam.

## Vistos e descartados

*React: a detailed survey* (IJEECS, 2022): descritivo, veículo fraco. Holst &
Dobslaw (2021, arXiv) e Alam & Bush (2023, Research Square): preprints sem
versão revisada. Burtic & Burtic (2024, Springer Proc. in Business and
Economics) e Tsukanova & Zabrodin (2026): veículos fora da área; o resumo do
segundo parece relevante, conferir o veículo. Donvir et al. (2024, arXiv):
preprint. Estudos de desempenho de WebFlux e serverless: lado servidor.
Jain & Mittal (2024, *The rise of component-driven development in modern
frontend frameworks*, IJFMR, `acervo/artigos/jain2024-component-driven.pdf`), lido em 11/10/2026:
veículo multidisciplinar fora da área, sem método nem dados, com os
"case studies" como afirmações e dez referências de blogs e palestras;
descartado como o IJEECS acima. A lista de práticas (contêiner e
apresentação, §4.2; *context* no lugar de propriedades em cascata, §4.9)
serve só como ideia de abstrações para a QP2; para citar componente como
abstração, a candidata é Van Roy e Haridi (2004, seção 3.9), a ler.

## A base antes da revisão

Retrato de 24/09/2026.

Retrato histórico do `refs.bib` no commit `e2a6eda`, que motivou a
revisão. Desde então, em `99f2a0e` (25/09/2026) entraram os 12 de
prioridade alta (seção "Incluídos de prioridade alta"), conferidos pelo
bib-audit, e em `517cad6` saíram as duplicatas e `gammie2009`. Em
10/10/2026 o `refs.bib` tem 162 entradas, 41 delas com data de 2021 a
2026 (23 são `@online`, de documentação e de pesquisas de uso).

| Indicador | Valor |
|---|---|
| Entradas | 80 (55 nunca citadas) |
| Ano mediano | 2008 |
| Publicadas de 2021 a 2026 | 0 |
| Publicadas de 2016 a 2026 | 8 (11%) |
| Trabalho acadêmico mais recente | 2016 |
| Citadas em `prog.org` | vanroy2009 (×12), hughes1990, noble1994, vanroy2004, blackheath2016, berry1989, salvaneschi2015, rouse2005 |

Os clássicos (Hughes 1989/1990, Berry 1989, Van Roy 2004/2009, Green 1989)
sustentam definições. O problema é o estado da arte da PR/PFR em GUIs,
representado por Bainomugisha et al. (2013), Salvaneschi et al. (2014, 2015)
e Blackheath & Jones (2016), e a seção "Programação de Interfaces Gráficas"
(`prog.org:137-155`), com dois parágrafos e uma fonte. Já no `.bib` e
nunca citados no capítulo, e pertinentes: `elliott1997`, `czaplicki2012`,
`meyerovich2009` (Flapjax), `cooper2006` (FrTime), `salvaneschi2013`,
`krishnamurthi2008`, `medeiros2014`.

## Histórico

Veio de `docs/literatura.md` (índice até `ff620ad`), seções 1, 3.3, 5 e
6, em 10/10/2026, como `docs/revisao-bibliografica.md`. Em 15/10/2026,
ganhou o nome de agora, a lacuna foi para
`docs/trabalhos-relacionados-e-lacuna.md`, e vieram de
`docs/fundamentacao.md` a matriz tema × referência e os incluídos de
prioridade alta do primeiro ciclo. Em 16/10/2026, foi para
`docs/bibliografia/`, com as outras notas de fontes de apoio. Em
26/10/2026, ganhou a seção "Quarto ciclo", já com o termo do
`GLOSSARY.md` (verbete "Ciclo de busca"). Em 01/11/2026, as seções dos
três primeiros e o título passaram de "rodada" a "ciclo", como o
Apêndice A (tcc-adhv), e os nomes de arquivo em `buscas/` que diziam
"rodada" também (`69-criterios-segundo-ciclo.md`,
`80-citantes-terceiro-ciclo.txt`, `81-triagem-terceiro-ciclo.md` e
`scripts-terceiro-ciclo/`). O conteúdo das saídas guardadas em
`buscas/` fica como foi escrito, com "rodada", porque registra a busca
como ela se fez; só os caminhos dos arquivos renomeados mudaram nelas.
Em 09/11/2026, ganhou a seção "Quinto ciclo", com as saídas da auditoria
da cadeia do argumento juntadas em `buscas/92a` a `96c`; nas notas da
busca à mão, só os caminhos que apontam umas às outras mudaram.
