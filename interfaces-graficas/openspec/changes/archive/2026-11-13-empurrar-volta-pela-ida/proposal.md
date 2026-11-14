## Why

O ADR 0029 acrescenta à Reserva de Passagem a correção automática da
volta quando o usuário edita a ida e ultrapassa a data de volta.

## What Changes

Em “Ida e volta”, uma edição válida da ida para depois da volta leva a
volta ao dia seguinte à nova ida. A validação continua a tratar uma
volta digitada antes da ida e uma volta anterior ao ativar “Ida e volta”.

## Capabilities

### Modified Capabilities

- `reserva-de-passagem`

## Impact

- Web Component, React, Solid e Lit, nessa ordem.
- Módulo de cenários, cenas, contrato de responsabilidades e pastas das versões.
- Tarefa tcc-k9i2.
