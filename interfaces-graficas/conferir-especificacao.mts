// Confere a especificação das interfaces em openspec/: a estrutura, pelo
// openspec validate, e a ligação de cada cenário a uma verificação do teste
// de conformidade da interface.
//
// Uso: npm run conferir-especificacao
//
// Do validate, só fica de fora o aviso de que o requisito não tem SHALL nem
// MUST: os requisitos são escritos em português, com "deve" (tcc-wlx). Os
// outros avisos aparecem, e um item inválido faz o script falhar.
//
// O nome do requisito (### Requirement: <nome> em
// spec.md ou na especificação do módulo) é o de um requisito("<nome>", ...) no
// teste de conformidade da interface, e o nome de cada cenário do requisito
// (#### Scenario: <nome>) é o de um it("<nome>", ...) dentro dele. Cada
// arquivo de teste tem de ter todos os requisitos e cenários, só eles, e
// cada cenário no seu requisito, e a pasta da interface tem de ter um teste
// no primeiro nível. Sai com erro e lista as diferenças.
//
// Teste é todo arquivo .js, .ts ou .mts da pasta da interface e das
// subpastas dela, menos o que o .gitignore deixa de fora, que chama
// requisito(...). As chamadas vêm das regras do ast-grep em
// ast-grep/regras/ (sgconfig.yml), com os casos de cada uma em
// ast-grep/testes/: o it pertence à chamada de requisito mais próxima que o
// contém, o que fica fora de todas se acusa, e o requisito dentro de outro
// e a chamada sem o nome como texto literal, também. O código de
// autorais/, que não é de nenhuma interface, não é conferido.
//
// A forma do it (it.only, it.skip, it.each, as opções) não se confere
// aqui: o npm run lint acusa o cenário focado ou pulado pela sintaxe, e o
// npm run conformidade o reprova pelo que o Vitest rodou
// (interfaces-graficas/AGENTS.md, seção "Teste de conformidade na web").
// O it.only("x"), o it.skip("x"), o it.each(...)("x"), o (it)("x"), o it!("x"), o
// it<T>("x") e o it("x") sem função não são chamadas de it: sem outro
// it("x"), o cenário x sai como faltando.

import { spawnSync } from "node:child_process";
import { existsSync } from "node:fs";
import { readdir } from "node:fs/promises";
import path from "node:path";
import {
  SPECS,
  type Especificacao,
  chaveDoCenario,
  comporEspecificacao,
  especificacaoDoModulo,
  lerEspecificacao,
  mudancasDaEspecificacao,
} from "./especificacao.mts";
import { implementacoes, mudancasDa } from "./implementacoes-web.mts";

const IMPLEMENTACOES = import.meta.dirname;
const BIN = path.join(IMPLEMENTACOES, "node_modules", ".bin");
const OPENSPEC = path.join(BIN, "openspec");
const AST_GREP = path.join(BIN, "ast-grep");

const semShallNemMust = /should contain SHALL or MUST/;

type Validacao = {
  items: {
    id: string;
    type: string;
    valid: boolean;
    issues: { level: string; path: string; message: string }[];
  }[];
};

const problemas: string[] = [];

const validate = spawnSync(
  OPENSPEC,
  ["validate", "--all", "--json", "--no-interactive"],
  {
    cwd: IMPLEMENTACOES,
    encoding: "utf8",
    env: { ...process.env, OPENSPEC_TELEMETRY: "0" },
  },
);
if (validate.error) {
  console.error(
    `openspec validate não rodou (${validate.error.message}); rode npm install em interfaces-graficas/`,
  );
  process.exit(1);
}
let validacao: Validacao;
try {
  validacao = JSON.parse(validate.stdout) as Validacao;
} catch {
  console.error(
    `openspec validate saiu com ${validate.status} sem JSON:`,
    validate.stdout,
    validate.stderr,
  );
  process.exit(1);
}
for (const item of validacao.items) {
  const avisos = item.issues.filter((i) => !semShallNemMust.test(i.message));
  for (const { level, path: onde, message } of avisos) {
    console.log(`${item.type} ${item.id}: ${level} ${onde}: ${message}`);
  }
  if (!item.valid)
    problemas.push(`${item.type} ${item.id}: inválido no validate`);
}
console.log(`openspec validate: ${validacao.items.length} itens`);

// Um achado do ast-grep scan --json=stream, com o que o script lê.
type Achado = {
  ruleId: string;
  file: string;
  message: string;
  range: { start: { line: number } };
  metaVariables: { single: Record<string, { text: string } | undefined> };
};

// As regras cujo achado faz do arquivo um teste, além do sem-nome-literal
// de um requisito.
const DE_REQUISITO = new Set(["requisito", "requisito-dentro-de-requisito"]);

// A saída do scan cabe nisto com folga: 64 MiB, e não o 1 MiB do padrão.
const SAIDA_MAXIMA = 64 * 1024 * 1024;

// O valor do texto literal ("x", 'x' ou `x`, que as regras já só aceitam sem
// ${...}), e não a escrita que o ast-grep dá: sem barra invertida, o que
// está entre as aspas; com ela, entre aspas duplas, o JSON.parse, que
// decodifica \" \\ e \uXXXX como o JavaScript. O escape que ele não lê
// (\', \x, \u{...}, ou fora das aspas duplas) dá null, que se acusa, em vez
// de um nome que não bate com o do Vitest. A metavariável que falta é regra
// quebrada.
function valorDe(literal: { text: string } | undefined, regra: string) {
  if (!literal) throw new Error(`a regra ${regra} não deu a metavariável`);
  const { text } = literal;
  if (!text.includes("\\")) return text.slice(1, -1);
  if (!text.startsWith('"')) return null;
  try {
    return JSON.parse(text) as string;
  } catch {
    return null;
  }
}

const repetidos = (nomes: string[]) => [
  ...new Set(nomes.filter((nome, i) => nomes.indexOf(nome) !== i)),
];

const guis = (await readdir(SPECS, { withFileTypes: true }))
  .filter((item) => item.isDirectory())
  .map((item) => item.name)
  .sort();

const scan = spawnSync(
  AST_GREP,
  [
    "scan",
    "--json=stream",
    // Só as regras das chamadas: as dos termos nos comentários são do npm
    // run conferir-termos, e o achado delas num teste viraria problema da
    // especificação. A regra nova das chamadas leva um id que comece por
    // um destes prefixos, senão o scan a deixa de fora.
    "--filter=^(requisito|cenario|sem-nome-literal)",
    ...guis.filter((gui) => existsSync(path.join(IMPLEMENTACOES, gui))),
  ],
  { cwd: IMPLEMENTACOES, encoding: "utf8", maxBuffer: SAIDA_MAXIMA },
);
// Sai com 1 quando acha uma regra de severidade error, que vai à lista.
if (scan.error || (scan.status !== 0 && scan.status !== 1)) {
  console.error(
    `ast-grep scan não rodou (${scan.error?.message ?? scan.stderr}); rode npm install em interfaces-graficas/`,
  );
  process.exit(1);
}
const achados = scan.stdout
  .split("\n")
  .filter(Boolean)
  .map((linha) => JSON.parse(linha) as Achado);
const versoes = await implementacoes([]);

for (const gui of guis) {
  const arquivoSpec = path.join(SPECS, gui, "spec.md");
  if (!existsSync(arquivoSpec) || !existsSync(path.join(IMPLEMENTACOES, gui))) {
    problemas.push(
      `${gui}: falta o spec.md ou a pasta interfaces-graficas/${gui}/`,
    );
    continue;
  }
  // De cada it, o nome e o requisito que o contém (null, fora de todos).
  const testes: {
    arquivo: string;
    its: [string, string | null][];
    reqs: string[];
  }[] = [];
  const daGui = achados
    .filter((a) => a.file.split(path.sep)[0] === gui)
    .sort((a, b) => a.range.start.line - b.range.start.line);
  for (const arquivo of [...new Set(daGui.map((a) => a.file))].sort()) {
    const doArquivo = daGui.filter((a) => a.file === arquivo);
    // O texto "requisito(" num comentário ou numa string não faz do
    // arquivo um teste: só a chamada, com o nome literal ou sem ele.
    const chamaRequisito = doArquivo.some(
      (a) =>
        DE_REQUISITO.has(a.ruleId) ||
        a.metaVariables.single.F?.text === "requisito",
    );
    if (!chamaRequisito && path.dirname(arquivo) !== path.join(gui, "cenarios"))
      continue;
    const its: [string, string | null][] = [];
    const reqs: string[] = [];
    for (const { ruleId, message, range, metaVariables } of doArquivo) {
      const onde = `${arquivo}:${range.start.line + 1}`;
      if (
        !["requisito", "cenario", "cenario-fora-de-requisito"].includes(ruleId)
      ) {
        problemas.push(`${onde}: ${message}`);
        continue;
      }
      const { NOME, REQ } = metaVariables.single;
      const nome = valorDe(NOME, ruleId);
      const req = ruleId === "cenario" ? valorDe(REQ, ruleId) : null;
      if (nome === null || (ruleId === "cenario" && req === null)) {
        problemas.push(`${onde}: nome com escape que o conferidor não lê`);
      } else if (ruleId === "requisito") reqs.push(nome);
      else its.push([nome, req]);
    }
    testes.push({ arquivo, its, reqs });
  }

  if (!existsSync(path.join(IMPLEMENTACOES, gui, "conformidade.test.ts"))) {
    problemas.push(`${gui}: falta o teste de conformidade em ${gui}/`);
  }
  const pasta = path.join(gui, "cenarios");
  const ordem = await mudancasDaEspecificacao(gui);
  const modulos = new Set([
    "base",
    ...ordem,
    ...versoes.filter(([g]) => g === gui).flatMap(([, v]) => mudancasDa(v)),
  ]);
  const pastaCenarios = path.join(IMPLEMENTACOES, pasta);
  if (existsSync(pastaCenarios)) {
    for (const nome of await readdir(pastaCenarios)) {
      if (/^[a-z]+\.ts$/.test(nome)) modulos.add(path.basename(nome, ".ts"));
    }
  }
  const pastaVersoes = path.join(SPECS, gui, "versoes");
  if (existsSync(pastaVersoes)) {
    for (const nome of await readdir(pastaVersoes)) {
      if (/^[a-z]+\.md$/.test(nome)) modulos.add(path.basename(nome, ".md"));
    }
  }
  const viva = await lerEspecificacao(gui);
  const especificacoes = new Map<string, Especificacao>();
  for (const modulo of modulos) {
    const arquivo = path.join(pasta, `${modulo}.ts`);
    if (!testes.some((t) => t.arquivo === arquivo)) {
      if (!existsSync(path.join(IMPLEMENTACOES, arquivo))) {
        problemas.push(`${arquivo}: falta o módulo de cenários`);
        continue;
      }
      testes.push({ arquivo, its: [], reqs: [] });
    }
    especificacoes.set(arquivo, await especificacaoDoModulo(gui, modulo));
  }
  for (const nome of repetidos(viva.cenarios.map((c) => c.nome))) {
    problemas.push(`${gui}: cenário repetido no spec.md: "${nome}"`);
  }
  if (
    ["base", ...ordem].every((m) =>
      especificacoes.has(path.join(pasta, `${m}.ts`)),
    )
  ) {
    const composta = await comporEspecificacao(gui, ["base", ...ordem]);
    const atual = new Set([
      ...viva.requisitos.map((r) => JSON.stringify([r])),
      ...viva.cenarios.map(({ requisito, nome }) =>
        chaveDoCenario(requisito, nome),
      ),
    ]);
    const esperada = new Set(
      [...composta].flatMap(([req, cenarios]) => [
        JSON.stringify([req]),
        ...[...cenarios.keys()].map((nome) => chaveDoCenario(req, nome)),
      ]),
    );
    for (const chave of atual) {
      if (!esperada.has(chave))
        problemas.push(`${gui}: só no spec.md: ${chave}`);
    }
    for (const chave of esperada) {
      if (!atual.has(chave))
        problemas.push(`${gui}: só na composição dos módulos: ${chave}`);
    }
  }
  for (const { arquivo, its, reqs } of testes) {
    const { requisitos, cenarios: lista } = especificacoes.get(arquivo) ?? viva;
    const cenarios = new Map(
      lista.map(({ requisito, nome }) => [nome, requisito]),
    );
    const nomesDosCenarios = lista.map(({ nome }) => nome);
    for (const nome of repetidos(nomesDosCenarios)) {
      problemas.push(
        `${arquivo}: cenário repetido na especificação: "${nome}"`,
      );
    }
    const nomes = its.map(([nome]) => nome);
    for (const nome of requisitos.filter((r) => !reqs.includes(r))) {
      problemas.push(`${arquivo}: falta o requisito "${nome}"`);
    }
    for (const nome of reqs.filter((r) => !requisitos.includes(r))) {
      problemas.push(
        `${arquivo}: requisito que a especificação não tem: "${nome}"`,
      );
    }
    for (const nome of repetidos(reqs)) {
      problemas.push(`${arquivo}: requisito repetido: "${nome}"`);
    }
    for (const nome of nomesDosCenarios.filter((c) => !nomes.includes(c))) {
      problemas.push(`${arquivo}: falta o cenário "${nome}"`);
    }
    for (const [nome, req] of its) {
      if (!cenarios.has(nome)) {
        problemas.push(`${arquivo}: it sem cenário: "${nome}"`);
      } else if (req === null) {
        problemas.push(
          `${arquivo}: o cenário "${nome}" está fora de todo requisito, e não no "${cenarios.get(nome)}"`,
        );
      } else if (cenarios.get(nome) !== req) {
        problemas.push(
          `${arquivo}: o cenário "${nome}" está no requisito "${req}", e não no "${cenarios.get(nome)}"`,
        );
      }
    }
    for (const nome of repetidos(nomes)) {
      problemas.push(`${arquivo}: cenário repetido: "${nome}"`);
    }
  }

  console.log(
    `${gui}: ${viva.requisitos.length} requisitos, ${viva.cenarios.length} cenários, ${testes.length} módulos de conformidade`,
  );
}

if (problemas.length > 0) {
  console.error(problemas.join("\n"));
  process.exit(1);
}
