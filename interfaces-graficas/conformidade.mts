// Roda o teste de conformidade das implementações web
// (interfaces-graficas/<interface>/conformidade.test.ts) pelo Vitest, que
// dirige o Chromium do Playwright.
//
// Uso: npm run conformidade [-- [--por-pasta] <interface>[/<tecnologia>] ...]
//   npm run conformidade                                todas as interfaces
//   npm run conformidade -- reserva-de-passagem         uma interface
//   npm run conformidade -- reserva-de-passagem/react   uma implementação
//   npm run conformidade -- --por-pasta placar-ao-vivo  e a contagem por pasta
//
// Com --por-pasta, o script imprime no fim, além do resultado do Vitest,
// uma linha por pasta escolhida com os cenários aprovados e os da
// especificação dela ("placar-ao-vivo/react+filtro: 43 de 43"), e os
// problemas pelo motivo ("37 de 38, 1 falhou"). A contagem sai da mesma
// conferência da execução que reprova, numa execução só do Vitest. A
// opção vale em qualquer posição entre os filtros.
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

const argumentos = process.argv.slice(2);
const porPasta = argumentos.includes("--por-pasta");
const filtros = argumentos.filter((a) => a !== "--por-pasta");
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

// Por pasta, para o --por-pasta: os cenários da especificação e, de cada
// cenário que rodou, o conjunto dos motivos de todas as execuções dele, o
// da conferência (repetido, fora da especificação) e o do estado do
// Vitest. A linha conta cenários, e não execuções: o aprovado é o cenário
// da especificação que rodou sem motivo nenhum, e cada motivo diz em
// quantos cenários apareceu, na ordem fixa da tabela, para a linha não
// mudar com a ordem das execuções. O pending, do teste que não chegou a
// rodar, sai como o do cenário que nunca se registrou.
const contagens = new Map<
  string,
  { especificados: Set<string>; motivos: Map<string, Set<string>> }
>();
const ROTULOS: Record<string, [string, string]> = {
  failed: ["falhou", "falharam"],
  "não rodou": ["não rodou", "não rodaram"],
  pulado: ["pulado", "pulados"],
  repetido: ["repetido", "repetidos"],
};
function contar(pasta: string, cenario: string, porque: string | null): void {
  const contagem = contagens.get(pasta);
  if (!contagem) return;
  const motivos = contagem.motivos.get(cenario) ?? new Set<string>();
  contagem.motivos.set(cenario, motivos);
  if (porque !== null) motivos.add(porque === "pending" ? "não rodou" : porque);
}
// "37 de 38, 1 falhou": o total é o dos cenários da especificação da
// pasta, e o teste fora dela entra só entre os problemas. A pasta que não
// chega ao Vitest diz por quê. O motivo sem plural na tabela, como "fora
// da especificação" e "com retry", não muda com o número e vem depois dos
// da tabela, em ordem alfabética. Devolve se alguma linha mostrou
// problema.
function imprimirPorPasta(): boolean {
  console.log("");
  let mostrou = false;
  for (const [gui, versao] of lista) {
    const pasta = `${gui}/${versao}`;
    const contagem = contagens.get(pasta);
    if (!contagem) {
      console.log(
        `${pasta}: ${semTeste.includes(gui) ? "sem teste de conformidade" : "sem spec.md"}`,
      );
      mostrou = true;
      continue;
    }
    const vistos = [...contagem.motivos.values()];
    const aprovados = [...contagem.especificados].filter(
      (c) => contagem.motivos.get(c)?.size === 0,
    ).length;
    const todos = new Set(vistos.flatMap((m) => [...m]));
    const ordem = [
      ...Object.keys(ROTULOS),
      ...[...todos].filter((m) => !(m in ROTULOS)).sort(),
    ];
    const problemas = ordem.flatMap((porque) => {
      const n = vistos.filter((m) => m.has(porque)).length;
      if (n === 0) return [];
      const [um, varios] = ROTULOS[porque] ?? [porque, porque];
      return [`, ${n} ${n > 1 ? varios : um}`];
    });
    if (problemas.length > 0) mostrou = true;
    console.log(
      `${pasta}: ${aprovados} de ${contagem.especificados.size}${problemas.join("")}`,
    );
  }
  return mostrou;
}

// Sem pasta, o Vitest rodaria os testes de todas as interfaces.
const pastas = comTeste.map((gui) => `${gui}/`);
if (pastas.length === 0) {
  if (porPasta) imprimirPorPasta();
  process.exit(1);
}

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
  const daVersao = new Set(
    [...requisitos].flatMap(([requisito, cenarios]) =>
      [...cenarios.keys()].map((nome) => chaveDoCenario(requisito, nome)),
    ),
  );
  especificacoes.set(`${gui}/${versao}`, daVersao);
  contagens.set(`${gui}/${versao}`, {
    especificados: daVersao,
    motivos: new Map(),
  });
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
let avulsosReprovados = 0;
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
      contar(`${gui}/${tecnologia}`, cenario, porque);
      // A conferência acusa só o repetido ou o fora da especificação, e o
      // estado da execução entra no conjunto do cenário também, para a
      // falha não sumir atrás deles.
      if (porque === "repetido" || porque === "fora da especificação")
        contar(`${gui}/${tecnologia}`, cenario, motivo(teste));
    } else {
      porque = avulsos.has(teste.fullName) ? "repetido" : motivo(teste);
      avulsos.add(teste.fullName);
      if (porque) avulsosReprovados++;
    }
    if (porque) fora.push(`${teste.fullName}: ${porque}`);
  }
}
// O it que nunca se registra (num if, depois de um return, num laço
// vazio) não aparece entre os testes, e o cenário dele falta.
if (vitest)
  for (const [gui, tecnologia] of lista)
    for (const cenario of especificacoes.get(`${gui}/${tecnologia}`) ?? [])
      if (!rodados.has(`${gui}/${tecnologia} > ${cenario}`)) {
        fora.push(
          `${gui}/${tecnologia} > ${(JSON.parse(cenario) as string[]).join(" > ")}: não rodou`,
        );
        contar(`${gui}/${tecnologia}`, cenario, "não rodou");
      }
for (const nome of fora) console.error(`ERRO: cenário ${nome}`);

const falhou =
  !vitest ||
  fora.length > 0 ||
  vitest.state.getCountOfFailedTests() > 0 ||
  vitest.state.getUnhandledErrors().length > 0;
// O teste avulso reprovado, que não é de pasta nenhuma, e o erro não
// tratado, que o Vitest acusa à parte do resultado dos testes, mesmo
// quando nasce durante um cenário, reprovam a execução sem entrar na
// contagem de pasta nenhuma, e por isso ganham uma linha própria. O que
// reprova sem nada disso, como o erro num afterAll, que fica na suíte e
// deixa o Vitest sair com erro, ganha a mesma linha sem número: a
// execução reprovada nunca termina com todas as linhas limpas.
if (porPasta) {
  const mostrou = imprimirPorPasta();
  const erros = vitest.state.getUnhandledErrors().length;
  const partes = [
    [avulsosReprovados, "teste avulso reprovado", "testes avulsos reprovados"],
    [erros, "erro não tratado", "erros não tratados"],
  ] as const;
  const semPasta = partes
    .filter(([n]) => n > 0)
    .map(([n, um, varios]) => `${n} ${n > 1 ? varios : um}`);
  const reprovou =
    comTeste.length < guis.length ||
    falhou ||
    Number(process.exitCode ?? 0) !== 0;
  if (reprovou && !mostrou && semPasta.length === 0)
    semPasta.push("um erro que não é de cenário; a saída do Vitest diz qual");
  if (semPasta.length > 0)
    console.log(`fora das pastas: ${semPasta.join(", ")}`);
}
await vitest?.close();
if (comTeste.length < guis.length || falhou) process.exitCode = 1;
