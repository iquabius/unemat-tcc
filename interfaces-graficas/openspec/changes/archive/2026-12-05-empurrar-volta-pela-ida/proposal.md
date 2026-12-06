## Why

O ADR 0050 mede a viscosidade na mesma mudança feita em cada coluna da
segunda rodada e no código da primeira de que os passos partem. Para
avaliar a Reserva de Passagem na segunda rodada no lugar do Login
(tcc-0v1i), a Reserva precisa de uma mudança comparada como a
quarentena do Login. A escolhida, em 05/12/2026, é a volta empurrada
pela ida, a mesma regra que a v0.13 especificou na rodada do código
que cresce: ela escreve num campo a partir da edição de outro, e mostra
onde cada notação põe essa regra (o tratador ou o *reducer*, que o
`scan` roda nas colunas com RxJS).

## What Changes

Em "Ida e volta", uma edição válida da ida para depois da volta válida
leva a volta ao dia seguinte à nova ida, quando esse dia cabe no
formato DD/MM/AAAA. Nos demais casos, a edição da ida conserva o texto
da volta, e a validação continua a tratar uma volta digitada antes da
ida.

## Capabilities

### Modified Capabilities

- `reserva-de-passagem`

## Impact

- Módulo de cenários `reserva-de-passagem/cenarios/volta.ts`, cenas
  `reserva-de-passagem/cenas/volta.mts`, a especificação por mudança em
  `openspec/specs/reserva-de-passagem/versoes/` (`base.md`, `volta.md`,
  `ordem.txt`) e o contrato de responsabilidades, se a regra mudar o que
  ele diz dos eventos ou do derivado.
- O `reserva-de-passagem/README.org`, que cita as pastas `+volta`, e o
  `reserva-de-passagem/dominio.ts`, com a aritmética de calendário
  (`somarDias` e `diaEmUTC`).
- Sete pastas, um commit cada: `react+volta` e `solid+volta`, sobre o
  código da primeira rodada, e `react-reducer+volta`, `react-rxjs+volta`,
  `react-rxjs-derivados+volta`, `solid-reducer+volta` e
  `solid-rxjs+volta`, sobre as colunas da segunda rodada.
- Tarefa tcc-0v1i.
