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
// CONFORMIDADE_FILTROS e sai com erro se, numa implementação escolhida,
// algum cenário do spec.md não rodar, rodar mais de uma vez, não terminar
// aprovado ou levar fails, retry, repeats, each ou concurrent, ou se um
// teste dela não for cenário do spec.md. O cenário focado falha pelo
// allowOnly: false do vitest.config.mts.

import { existsSync } from "node:fs";
import path from "node:path";
import { startVitest, type TestCase } from "vitest/node";
import {
  SPECS,
  chaveDoCenario,
  comporEspecificacao,
  modulosDaVersao,
} from "./especificacao.mts";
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
// Os cenários vêm do spec.md, e sem ele o teste não tem com que comparar.
const semEspecificacao = guis.filter(
  (gui) =>
    !semTeste.includes(gui) && !existsSync(path.join(SPECS, gui, "spec.md")),
);
for (const gui of semEspecificacao)
  console.error(`ERRO: ${gui} não tem o spec.md em openspec/specs/${gui}/`);
const comTeste = guis.filter(
  (gui) => !semTeste.includes(gui) && !semEspecificacao.includes(gui),
);

// Sem pasta, o Vitest rodaria os testes de todas as interfaces.
const pastas = comTeste.map((gui) => `${gui}/`);
if (pastas.length === 0) process.exit(1);

process.env.CONFORMIDADE_FILTROS = JSON.stringify(filtros);
const vitest = await startVitest("test", pastas, {
  root: IMPLEMENTACOES,
  run: true,
  watch: false,
  // Um delta pode deixar um grupo vazio. A conferência abaixo continua
  // exigindo cada cenário vigente e acusando os que sobrarem.
  passWithNoTests: true,
});
// Todo cenário da especificação tem de rodar uma vez em cada tecnologia
// escolhida e terminar aprovado, como foi escrito, e nenhum teste da
// tecnologia pode ficar fora da especificação. A conferência é pelo que o
// Vitest diz de cada teste (o estado, as opções, o nome e os describes em
// volta), e não pela sintaxe, e por isso a forma escrita não importa,
// menos a da function*, que ele aprova sem rodar o corpo e que esta
// conferência não distingue. O estado pega o pulado (skip, todo, skipIf,
// ctx.skip()) e o que não chegou a rodar, como o de repeats negativo; as
// opções, o que muda o que conta como aprovado (fails aprova o que falha,
// retry o deixa tentar de novo, repeats o repete, each marca o teste que o
// it.each gera) e o concurrent, que rodaria os cenários ao mesmo tempo
// sobre a única página da tela.
function motivo(teste: TestCase): string | null {
  const { state } = teste.result();
  if (state !== "passed") return state === "skipped" ? "pulado" : state;
  const { fails, retry, repeats, each, concurrent } = teste.options;
  if (fails) return "com fails";
  if (retry) return "com retry";
  if (repeats) return "com repeats";
  if (each) return "com each";
  if (concurrent) return "com concurrent";
  return null;
}

// Os cenários de cada interface, como "<requisito> > <cenário>".
const especificacoes = new Map<string, Set<string>>();
for (const [gui, versao] of lista) {
  if (!comTeste.includes(gui)) continue;
  const requisitos = await comporEspecificacao(gui, modulosDaVersao(versao));
  especificacoes.set(
    `${gui}/${versao}`,
    new Set(
      [...requisitos].flatMap(([requisito, cenarios]) =>
        [...cenarios.keys()].map((nome) => chaveDoCenario(requisito, nome)),
      ),
    ),
  );
}

// O teste abre um describe por tecnologia na raiz do arquivo da interface
// (emCadaImplementacao), e dentro dele um por requisito: o cenário é o
// requisito e o nome do it. O mesmo cenário duas vezes numa tecnologia,
// como no it.for e no describe.each, que não marcam as opções do teste,
// sai repetido, e o nome que a especificação não tem, como o formatado de
// cada linha, sai fora dela. O teste fora de toda tecnologia escolhida não
// é cenário e só precisa terminar aprovado, uma vez com cada nome completo.
const fora: string[] = [];
const rodados = new Set<string>();
for (const modulo of vitest?.state.getTestModules() ?? []) {
  const gui = path.basename(path.dirname(modulo.moduleId));
  const avulsos = new Set<string>();
  for (const teste of modulo.children.allTests()) {
    const describes: string[] = [];
    for (let s: TestCase["parent"] = teste.parent; s.type === "suite";) {
      describes.unshift(s.name);
      s = s.parent;
    }
    const [tecnologia, requisito] = describes;
    let porque: string | null;
    if (lista.some(([g, t]) => g === gui && t === tecnologia)) {
      const cenarios = especificacoes.get(`${gui}/${tecnologia}`);
      const cenario = chaveDoCenario(requisito, teste.name);
      const chave = `${gui}/${tecnologia} > ${cenario}`;
      porque = !cenarios?.has(cenario)
        ? "fora da especificação"
        : rodados.has(chave)
          ? "repetido"
          : motivo(teste);
      rodados.add(chave);
    } else {
      porque = avulsos.has(teste.fullName) ? "repetido" : motivo(teste);
      avulsos.add(teste.fullName);
    }
    if (porque) fora.push(`${teste.fullName}: ${porque}`);
  }
}
// O it que nunca se registra (num if, depois de um return, num laço
// vazio) não aparece entre os testes, e o cenário dele falta.
if (vitest)
  for (const [gui, tecnologia] of lista)
    for (const cenario of especificacoes.get(`${gui}/${tecnologia}`) ?? [])
      if (!rodados.has(`${gui}/${tecnologia} > ${cenario}`))
        fora.push(
          `${gui}/${tecnologia} > ${(JSON.parse(cenario) as string[]).join(" > ")}: não rodou`,
        );
for (const nome of fora) console.error(`ERRO: cenário ${nome}`);
const falhou =
  !vitest ||
  fora.length > 0 ||
  vitest.state.getCountOfFailedTests() > 0 ||
  vitest.state.getUnhandledErrors().length > 0;
await vitest?.close();
if (comTeste.length < guis.length || falhou) process.exitCode = 1;
