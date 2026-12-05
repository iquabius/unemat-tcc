# Implementações de referência

Referência. Que fonte da forma idiomática cada pasta de
`interfaces-graficas/` seguiu na seleção do jogo do Placar ao Vivo
(tcc-n2nx), para a análise ver de relance onde duas pastas seguem o
mesmo exemplo. A seleção saiu do Placar ao Vivo em 04/12/2026 (ADR
0002), e a tabela fica como registro das pastas de antes. A nota não
recebe entradas novas: o registro de cada pasta é o `README.org` dela,
com o link, a data, a licença e o que cada
fonte valida ou, na remissão pelo caminho, com as fontes nomeadas e o
resto no `README.org` da pasta a que ela remete
(`interfaces-graficas/AGENTS.md`, seção "Receita, fontes e registro de
cada mudança"), e o cruzamento entre pastas sai das fontes dele (skill
`forma-idiomatica`, que tem também a ordem das fontes).

## A seleção do jogo no Placar ao Vivo (tcc-n2nx)

Lidas em 10/11/2026. Nenhuma pasta segue um exemplo oficial nem uma
implementação pública (nível 2 da ordem): todas param na documentação
da tecnologia (nível 1).

| Pasta | Fontes | O que a pasta segue delas |
|---|---|---|
| `placar-ao-vivo/nucleo/web-component/` | MDN: "Keyboard-navigable JavaScript widgets", `KeyboardEvent.key`, `tabindex`, `aria-hidden`, `aria-current`, `HTMLElement.focus()`, `disabled` | o `tabIndex = 0` e o `keydown` na linha, o `preventDefault()` do Espaço, a seta escondida do nome acessível, o foco passado ao botão habilitado |
| `placar-ao-vivo/nucleo/lit/` | lit.dev: "Expressions", "Events", "Conditionals", "Lists", "Shadow DOM" (`@query`), "Reactive properties"; quatro das do MDN do Web Component: `KeyboardEvent.key`, `tabindex`, `aria-hidden`, `HTMLElement.focus()` | o `?disabled`, o `@click` e o `@keydown` no *template*, o `nothing` no `aria-current` e no `dl` do detalhe, o `map` das linhas, o `@query` dos botões, o `@state()` da seleção |
| `placar-ao-vivo/nucleo/react/` | react.dev: "Choosing the State Structure", "Manipulating the DOM with Refs", "Responding to Events", componentes comuns, "Conditional Rendering", "Rendering Lists"; três das do MDN do Web Component: `KeyboardEvent.key`, `tabindex`, `aria-hidden` | o código selecionado no estado e o jogo achado no corpo do componente (o `selecionado`, o `selectedId` do react.dev), o `useRef` dos botões com o `focus()` no tratador, o `preventDefault()` do Espaço, o `&&` do `dl` do detalhe, a `key` de cada linha |
| `placar-ao-vivo/nucleo/solid/` | docs.solidjs.com: "Event handlers", "Refs", "Conditional rendering", "List rendering", "Derived signals", `createSelector` (recusado); quatro das do MDN do Web Component: `KeyboardEvent.key`, `tabindex`, `aria-hidden`, `HTMLElement.focus()` | o `onClick` e o `onKeyDown` na linha, o `ref` em variável `let`, o `<Show>` do `dl` do detalhe, o `<For>` das linhas, o jogo selecionado como função derivada |
