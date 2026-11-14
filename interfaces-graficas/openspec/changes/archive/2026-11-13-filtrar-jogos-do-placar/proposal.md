## Why

O ADR 0029 inclui filtro de jogos por time na segunda rodada do Placar ao Vivo.

## What Changes

O campo Time deve pedir ao servidor os jogos cuja sigla contém a busca, sem distinguir caixa nem espaços nas pontas, 300 ms após a última edição. Uma nova edição e a saída cancelam o pedido anterior. Campo vazio mostra todos. A seleção que sai é limpa, a navegação percorre só os resultados e os lotes continuam atualizando a lista. Sem resultado, mostra “Nenhum jogo encontrado.”.

## Capabilities

### Modified Capabilities

- `placar-ao-vivo`: filtro de jogos por time.

## Impact

Domínio, testes, cenas e versões em Web Component, React, Solid e Lit.
Tarefa tcc-dnk5.
