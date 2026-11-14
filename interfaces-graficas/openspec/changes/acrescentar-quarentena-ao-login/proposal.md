## Why

O Login permite novas tentativas após qualquer número de falhas seguidas. O ADR 0029 fixa esta mudança na segunda rodada. O ADR 0050 pede a mesma quarentena sobre a base da primeira rodada.

## What Changes

Bloquear o Entrar após três recusas consecutivas e liberar após cinco segundos.

## Capabilities

### Modified Capabilities

- `login-com-quarentena`

## Impact

Especificação, contrato, domínio, conformidade e cenas do Login. Web Component, React, Solid e Lit na tarefa tcc-r29v.
