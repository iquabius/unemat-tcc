## Why

O ADR 0029 acrescenta à Reserva de Passagem um cálculo nos dois sentidos
entre o texto da volta e o da duração, como no *Temperature Converter*.

## What Changes

Acrescenta “Dias” ao lado da volta. A edição de cada um calcula o outro
quando os dados necessários são válidos. A edição da ida mantém a regra
da volta empurrada e recalcula os dias a partir das datas resultantes.

## Capabilities

### Modified Capabilities

- `reserva-de-passagem`

## Impact

- Web Component, React, Solid e Lit, nessa ordem.
- Módulo de cenários, cenas, contrato de responsabilidades e pastas das versões.
- Tarefa tcc-k6bc.
