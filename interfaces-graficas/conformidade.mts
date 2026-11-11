// Roda o teste de conformidade das implementações web
// (interfaces-graficas/<interface>/conformidade.test.ts) pelo Vitest, que
// dirige o Chromium do Playwright.
//
// Uso: npm run conformidade [-- <interface>[/<tecnologia>] ...]
//   npm run conformidade                                todas as interfaces
//   npm run conformidade -- reserva-de-passagem         uma interface
//   npm run conformidade -- reserva-de-passagem/react   uma implementação
//
// Os filtros são os do npm run capturas. O script reprova a interface
// escolhida que não tem teste, passa os filtros ao teste pela variável
// CONFORMIDADE_FILTROS e sai com erro se algum cenário falhar ou se uma
// implementação escolhida ficar sem cenário aprovado.

import { existsSync } from "node:fs";
import path from "node:path";
import { startVitest } from "vitest/node";
import { IMPLEMENTACOES, implementacoes } from "./implementacoes-web.mts";

const filtros = process.argv.slice(2);
const lista = await implementacoes(filtros);
if (lista.length === 0) {
  console.error(`Nenhuma implementação encontrada para: ${filtros.join(" ")}`);
  process.exit(1);
}

const guis = [...new Set(lista.map(([gui]) => gui))];
const semTeste = guis.filter(
  (gui) => !existsSync(path.join(IMPLEMENTACOES, gui, "conformidade.test.ts")),
);
for (const gui of semTeste)
  console.error(`ERRO: ${gui} não tem teste de conformidade`);

// Sem pasta, o Vitest rodaria os testes de todas as interfaces.
const pastas = guis
  .filter((gui) => !semTeste.includes(gui))
  .map((gui) => `${gui}/`);
if (pastas.length === 0) process.exit(1);

process.env.CONFORMIDADE_FILTROS = JSON.stringify(filtros);
const vitest = await startVitest("test", pastas, {
  root: IMPLEMENTACOES,
  run: true,
  watch: false,
});
// A implementação sem nenhum cenário aprovado também reprova: o teste que
// não chega a nenhum it dela não pode passar como conformidade. O teste
// abre um describe por tecnologia na raiz do arquivo da interface.
const comAprovado = new Set<string>();
for (const modulo of vitest?.state.getTestModules() ?? []) {
  const gui = path.basename(path.dirname(modulo.moduleId));
  for (const suite of modulo.children.suites())
    if (!suite.children.allTests("passed").next().done)
      comAprovado.add(`${gui}/${suite.name}`);
}
const semAprovado = lista
  .filter(([gui]) => !semTeste.includes(gui))
  .map(([gui, tecnologia]) => `${gui}/${tecnologia}`)
  .filter((nome) => !comAprovado.has(nome));
if (vitest)
  for (const nome of semAprovado)
    console.error(`ERRO: nenhum cenário de ${nome} passou`);
const falhou =
  !vitest ||
  semAprovado.length > 0 ||
  vitest.state.getCountOfFailedTests() > 0 ||
  vitest.state.getUnhandledErrors().length > 0;
await vitest?.close();
if (semTeste.length > 0 || falhou) process.exitCode = 1;
