## Why

O ADR 0029 inclui frequência dos lotes na segunda rodada do Placar ao Vivo.

## What Changes

A lista Frequência deve oferecer 1, 5 e 10 s, inicialmente 1 s. A escolha deve chegar ao servidor simulado por um pedido separado e reagendar os lotes na mesma conexão, contando o intervalo novo desde o pedido.

## Capabilities

### Modified Capabilities

- `placar-ao-vivo`: frequência dos lotes.

## Impact

Domínio, testes, cenas e versões em Web Component, React, Solid e Lit.
Tarefa tcc-dnk5.
