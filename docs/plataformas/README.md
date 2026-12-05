# Plataformas: as notas e as tecnologias da análise

Referência. O índice das notas de `docs/plataformas/`: a web, em que a
análise fica, com as tecnologias do núcleo por modelo de programação, e o Android e o *desktop*, fora da análise desde
17/10/2026, como referência para os trabalhos futuros da conclusão.

**Conclusão (10/11/2026, revista em 02/12/2026 e em 05/12/2026).** A
análise fica só na web, em TypeScript (ADR 0001). O núcleo é o Web
Component, o Lit, o React e o Solid, com os passos da segunda rodada, a
da refatoração, ao React com
`useReducer`, ao React com RxJS, ao React com derivados no RxJS, ao Solid
com mensagem e ao Solid com RxJS (ADRs 0013 e 0029), sem entorno; o
passo ao Web Component com Effect saiu em 05/12/2026 (ADR 0029); o
Web Component com *signals* saiu em 31/10/2026, e o código dele fica no
repositório. O Cycle.js, o entorno até 10/11/2026 (ADR 0042), o Angular
com *signals*, que saiu pelo ADR 0013, e o Android e o *desktop*, pelo ADR
0001, de 17/10/2026, vão para os trabalhos futuros da conclusão
(tcc-dpci), e o código deles saiu do repositório em 25/10/2026 e fica
no commit anterior ao que tirou a pasta `fora-da-analise/`.

Os termos seguem o `GLOSSARY.md` e o ADR 0021, com as definições e as
fontes em `docs/paradigma-modelo-e-notacao.md`: o modelo de programação
é a célula de dois eixos, a propagação e a orquestração, e a notação é
a forma escrita de um modelo de programação numa tecnologia.

## A web, na análise

| Célula (orquestração × propagação) | Núcleo |
|---|---|
| atribuição × manual | Web Component |
| atribuição × re-renderização | Lit, React |
| atribuição × granular | Solid |
| mensagem × re-renderização | React com `useReducer` |
| mensagem × granular | Solid com mensagem |
| acumulação × re-renderização | React com RxJS |
| acumulação × granular | Solid com RxJS |
| acumulação × combinadores | React com derivados no RxJS |

Os passos do núcleo, e o que cada um isola, estão em
`docs/delineamento.md`.

As notas:

- `web.md`: as tecnologias web e as descartadas, o modelo de
  programação e a montagem da tela de cada uma, onde ficam o estilo e o
  *layout*, a documentação, as medidas de uso e a literatura cinzenta;
- `bibliotecas-de-formulario.md`: a biblioteca de formulário de cada
  tecnologia na Reserva de Passagem, medida em 25/10/2026 para a
  vertente do ecossistema da terceira rodada de então e guardada para os
  trabalhos futuros em 31/10/2026 (ADR 0029);
- `bibliotecas-de-inscricao-e-reconexao.md`: a biblioteca que trata a
  inscrição e a reconexão no Placar ao Vivo, medida e guardada do mesmo
  jeito;
- `medida-das-bibliotecas.md`: os eixos, as janelas, o filtro e as
  variantes de regra com que se mede a forma de cada vertente da
  terceira rodada de então, que foram aos trabalhos futuros em
  31/10/2026, a sensibilidade da escolha e as medidas da máquina de
  estados, da API nova da plataforma e dos padrões de projeto (medida de
  08/11/2026);
- `scripts-da-medida/`: o código que fez essa medida e a de 25/10/2026,
  o registro das consultas e as tabelas de onde as notas copiaram os
  números;
- `websocket-e-sse.md`: o WebSocket (RFC 6455) e os Server-Sent Events
  (EventSource) pelas fontes primárias, e o que cada um dá de nascença
  ao Placar ao Vivo; desde 31/10/2026, o SSE vale em todas as rodadas
  (ADR 0029);
- `javascript-por-edicao.md`: em que edição da ECMA-262 entrou cada
  recurso do JavaScript que as listagens e as implementações usam, a
  edição que o texto cita e a `lib` do `tsc` das listagens (desde
  15/11/2026);
- `alternativas.md`: as tecnologias web fora do TCC que contam no estado
  da arte, com a célula, as fontes do acervo e o que falta para cada
  uma entrar, para os trabalhos futuros (desde 07/11/2026);
- `ides.md`: as cinco IDEs mais usadas por quem programa em JavaScript,
  com o VS Code como padrão do TCC, e as ações de cada uma que editam
  vários lugares numa ação só, com os rótulos e os atalhos (desde
  01/12/2026).

## Android e *desktop*, nos trabalhos futuros

- `android.md`: Views e Compose, em Kotlin, e a escolha da linguagem,
  com o script que refaz a conta da JetBrains
  (`android-jetbrains-2025.py`); fora da análise desde 17/10/2026 (ADR
  0001);
- `desktop.md`: os três pares candidatos (Swing × JavaFX, Windows Forms
  × WPF e Qt Widgets × QML), a pré-análise dos implementados e o que
  comparar dentro do granular; fora da análise desde 17/10/2026 (ADR
  0001).

As medidas de biblioteca de formulário dessas plataformas, do Lit e do
Angular estão em `bibliotecas-de-formulario.md`, seção "Tecnologias fora
da análise (medida de 12/10/2026)".

## Histórico

Até 16/10/2026, esta nota era `docs/plataformas.md` e guardava também as
seções da web, do Android e dos três pares de *desktop*, que foram para
as notas de cada plataforma.

Em 19/10/2026, virou o índice das notas de plataformas, com a web na
análise e o Android e o *desktop* nos trabalhos futuros (ADRs 0001
e 0013). A seção "Resumo", com a tabela das plataformas e dos três pares
de *desktop* e a leitura dela, saiu, e a seção "O que comparar dentro do
granular" foi sem mudança para `docs/plataformas/desktop.md`.

Em 26/10/2026, a conclusão, a tabela e a cadeia de "A web, na análise"
passaram a dizer a volta do Lit, num ramo do Web Component, decidida em
25/10/2026 (ADR 0013), e o primeiro passo da cadeia com a orquestração.

Em 06/11/2026, a conclusão e a tabela de "A web, na análise" passaram ao
núcleo de nove células (ADR 0013), com o entorno só no Cycle.js. Em
10/11/2026, a conclusão e a tabela tiraram o entorno, e a coluna dele
(ADR 0042).
