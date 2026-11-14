## Why

Uma interrupção do servidor deixa a tabela parada. O ADR 0029 exige que
a segunda rodada mostre a reconexão.

## What Changes

O EventSource simulado recebe uma queda e reconecta. O painel acompanha
o evento de erro e mantém o aviso até o próximo lote.

## Capabilities

### Modified Capabilities

- `placar-ao-vivo`: informa a reconexão e conserva o último lote.

## Impact

Web Component, React, Solid e Lit, domínio, teste e cenas do Placar ao
Vivo. Tarefa tcc-dnk5.
