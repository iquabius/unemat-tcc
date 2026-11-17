# O Web Component com signals: como se escreve

Referência. Diz como se escreve o Web Component com *signals*, que
ficou em `interfaces-graficas/<interface>/fora/web-component-signals/`
até sair do repositório, por decisão do autor de 2026-11-10: a montagem
da tela é a do Web Component da interface, e a ligação do estado com a
tela e a orquestração se escrevem com o `solid-js` 1.9, sem JSX. O código
não se lia na análise nem no entorno do núcleo (ADR 0042).

## As regras

- nenhum tratador escreve na tela o que acompanha o estado: ele altera
  um *signal* (`createSignal`), ou o *store* com `produce` onde o Solid da
  interface guarda nele o estado, como a lista do Desenhador de
  Círculos; o derivado é um `createMemo` ou uma função, como no Solid
  da interface, e cada escrita na tela que acompanha o estado
  (`textContent`, `value`, `disabled`, `hidden`, atributo) fica num
  `createEffect`; o texto inicial que a montagem do Web Component já
  escreve fica nela, e o que só abre ou fecha um diálogo ou um *popover*
  (`showModal`, `showPopover`), como no Desenhador de Círculos, fica no
  tratador;
- os derivados e os efeitos nascem num `createRoot` aberto no
  `connectedCallback`, que devolve o descarte para o
  `disconnectedCallback` chamar;
- as partes repetidas ficam no laço de `createElement` do Web Component,
  em toda interface, e nunca no `mapArray`: a coleção que acompanha um
  *signal* se esvazia e se remonta num efeito que o lê
  (`replaceChildren` e o laço), e a coleção fixa se monta uma vez, com
  um efeito por célula que muda;
- a orquestração é a do Solid da interface, como no `createResource` da
  Busca e na tentativa do Login, que o tratador abre e cancela, e o que
  o Solid limpa (o relógio, a conexão, a tentativa aberta) se
  registra com `onCleanup` dentro do `createRoot`.

As duas últimas são decisões do autor de 2026-10-23, de quando ele
ficava entre o Web Component e o Solid na cadeia de pares (até
2026-10-30): o laço, contra o `mapArray` do `<For>` do Solid, para a
montagem continuar igual à do Web Component e mudar só no passo para
o Solid; a orquestração do Solid, contra a do Web Component no
tratador, para o passo ao Solid mudar só a montagem e o modelo de
componente. O
*store* é decisão do autor de 2026-10-24, pelo mesmo motivo: no Desenhador
de Círculos, a lista se altera no lugar com `produce`, como no Solid,
contra o *signal* da lista copiada, a forma do React, e o *signal* com
`equals: false`, a do Web Component (ADR 0040).

O efeito roda pela primeira vez na mesma tarefa, antes da pintura, no
fim do `createRoot`, antes de o `connectedCallback` voltar: a ilha
entra pelo `append` do gancho de montagem, fora de qualquer efeito
(conferido no navegador em 2026-10-23, com a Reserva de Passagem; o
caso do painel criado por um efeito da página, o do Login até
2026-10-24, deixou de existir com a página comum, ADR 0043), e por isso
o `createRenderEffect` não faz falta. O *signal* lido fora de um efeito
ou de um `createMemo` não é acompanhado, e a tela fica com o valor da
primeira leitura. O `solid-js` 2.0 muda a assinatura do `createEffect`.

## Histórico

As regras ficaram até 2026-11-04 em `interfaces-graficas/AGENTS.md`, seção
"Interface ou implementação nova", de onde vieram sem mudar palavra.
