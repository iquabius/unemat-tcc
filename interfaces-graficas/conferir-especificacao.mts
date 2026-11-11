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
// openspec/specs/<interface>/spec.md) é o de um requisito("<nome>", ...) no
// teste de conformidade da interface, e o nome de cada cenário do requisito
// (#### Scenario: <nome>) é o de um it("<nome>", ...) dentro dele. Cada
// arquivo de teste tem de ter todos os requisitos e cenários, só eles, e
// cada cenário no seu requisito, e a pasta da interface tem de ter um teste
// no primeiro nível. Sai com erro e lista as diferenças.
//
// Teste é todo arquivo .js, .ts ou .mts da pasta da interface e das
// subpastas dela, menos node_modules/, dist/, capturas/ e .angular/, que
// chama requisito(...); cada chamada de requisito e de it tem de ter o nome
// como texto literal, senão o script acusa. O script lê o arquivo pela
// árvore sintática do TypeScript: o it pertence à chamada de requisito que
// o contém, o que fica fora de todas se acusa, e um requisito dentro de
// outro também. O it.<nome> e o it[...] (it.only, it.skip, it.each,
// it["only"]) se acusam: o Vitest pula o cenário, roda só ele ou o repete.
// Pelo mesmo motivo, o it tem de levar, depois do nome, a função escrita
// ali, uma arrow ou uma function sem *, e, se vier, só o tempo limite como
// número literal: o it("x", { only: true }, fn) e o it("x"), um todo, se
// acusam. O it("x", f), com a função ou as opções numa variável, também,
// porque a árvore sintática não diz se f é uma função ou um objeto de
// opções. O que a função faz ao rodar, como o ctx.skip() do contexto do
// teste, não se confere. Parênteses, !, as, satisfies, <T>it e it<T> não
// escondem o nome, nem no acesso nem na chamada, nem a função e o tempo
// limite: (it)("x") é it("x"). Nos testes, o nome it fica com o Vitest:
// o it.textContent de uma variável it também se acusa. O código de
// autorais/, que não é de nenhuma interface, não é conferido.

import { spawnSync } from "node:child_process";
import { existsSync } from "node:fs";
import { readFile, readdir } from "node:fs/promises";
import path from "node:path";
import ts from "typescript";

const IMPLEMENTACOES = import.meta.dirname;
const SPECS = path.join(IMPLEMENTACOES, "openspec", "specs");
const OPENSPEC = path.join(IMPLEMENTACOES, "node_modules", ".bin", "openspec");
const EXTENSOES = new Set([".js", ".ts", ".mts"]);
const FORA = new Set(["node_modules", "dist", "capturas", ".angular"]);

const semShallNemMust = /should contain SHALL or MUST/;
const titulo = /^(###|####)\s+(Requirement|Scenario):\s*(.+?)\s*$/gm;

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

async function arquivos(pasta: string): Promise<string[]> {
  const saida: string[] = [];
  for (const item of await readdir(pasta, { withFileTypes: true })) {
    const caminho = path.join(pasta, item.name);
    if (item.isDirectory()) {
      if (!FORA.has(item.name)) saida.push(...(await arquivos(caminho)));
    } else if (EXTENSOES.has(path.extname(item.name))) {
      saida.push(caminho);
    }
  }
  return saida;
}

// A expressão sob parênteses, !, as, satisfies, <T>it e it<T>, que não
// mudam o valor: (it).only e it!.only são o it.only, e o it com a função
// entre parênteses ainda a leva escrita ali.
function desembrulhar(expressao: ts.Expression): ts.Expression {
  let e = expressao;
  while (
    ts.isParenthesizedExpression(e) ||
    ts.isNonNullExpression(e) ||
    ts.isAsExpression(e) ||
    ts.isSatisfiesExpression(e) ||
    ts.isTypeAssertionExpression(e) ||
    ts.isExpressionWithTypeArguments(e)
  ) {
    e = e.expression;
  }
  return e;
}

// O nome do identificador desembrulhado, ou null.
function nomeDe(expressao: ts.Expression): string | null {
  const e = desembrulhar(expressao);
  return ts.isIdentifier(e) ? e.text : null;
}

const repetidos = (nomes: string[]) => [
  ...new Set(nomes.filter((nome, i) => nomes.indexOf(nome) !== i)),
];

const guis = (await readdir(SPECS, { withFileTypes: true }))
  .filter((item) => item.isDirectory())
  .map((item) => item.name)
  .sort();

for (const gui of guis) {
  const arquivoSpec = path.join(SPECS, gui, "spec.md");
  if (!existsSync(arquivoSpec) || !existsSync(path.join(IMPLEMENTACOES, gui))) {
    problemas.push(
      `${gui}: falta o spec.md ou a pasta interfaces-graficas/${gui}/`,
    );
    continue;
  }
  const spec = await readFile(arquivoSpec, "utf8");
  // Cada cenário com o requisito em que está.
  const requisitos: string[] = [];
  const cenarios = new Map<string, string>();
  const nomesDosCenarios: string[] = [];
  for (const [, , tipo, nome] of spec.matchAll(titulo)) {
    if (tipo === "Requirement") requisitos.push(nome);
    else {
      nomesDosCenarios.push(nome);
      cenarios.set(nome, requisitos.at(-1) ?? "");
    }
  }
  for (const nome of repetidos(nomesDosCenarios)) {
    problemas.push(`${gui}: cenário repetido no spec.md: "${nome}"`);
  }

  // De cada it, o nome e o requisito que o contém (null, fora de todos).
  const testes: {
    arquivo: string;
    its: [string, string | null][];
    reqs: string[];
  }[] = [];
  for (const arquivo of (
    await arquivos(path.join(IMPLEMENTACOES, gui))
  ).sort()) {
    const texto = await readFile(arquivo, "utf8");
    const relativo = path.relative(IMPLEMENTACOES, arquivo);
    const fonte = ts.createSourceFile(
      arquivo,
      texto,
      ts.ScriptTarget.Latest,
      true,
    );
    const its: [string, string | null][] = [];
    const reqs: string[] = [];
    const achados: string[] = [];
    let chamaRequisito = false;
    // O requisito de cada it é a chamada de requisito que o contém na
    // árvore sintática, e não a última escrita antes dele.
    const visitar = (no: ts.Node, req: string | null) => {
      let dentro = req;
      if (
        (ts.isPropertyAccessExpression(no) ||
          ts.isElementAccessExpression(no)) &&
        nomeDe(no.expression) === "it"
      ) {
        // it.only, it.skip, it.each, it["only"]: o Vitest pula o cenário,
        // roda só ele ou o repete, e o nome dele não é o de um it(...)
        // simples. O it.<nome> e o it[...] se acusam, chamados ou não, com
        // template ou sem.
        const linha =
          fonte.getLineAndCharacterOfPosition(no.getStart()).line + 1;
        achados.push(
          `${relativo}:${linha}: ${no.getText(fonte)} no lugar de it(...)`,
        );
      }
      const funcao = ts.isCallExpression(no) ? nomeDe(no.expression) : null;
      if (
        ts.isCallExpression(no) &&
        (funcao === "requisito" || funcao === "it")
      ) {
        if (funcao === "requisito") chamaRequisito = true;
        const [nome] = no.arguments;
        const linha =
          fonte.getLineAndCharacterOfPosition(no.getStart()).line + 1;
        if (!nome || !ts.isStringLiteralLike(nome)) {
          achados.push(
            `${relativo}:${linha}: ${funcao}(...) sem o nome como texto literal`,
          );
        } else if (funcao === "it") {
          its.push([nome.text, req]);
          // it(nome, opções, fn) e it(nome) mudam o que roda: as opções
          // trazem only, skip, todo, fails, concurrent, repeats, retry e
          // tags, e o it sem função é um todo. O cenário é it(nome, fn),
          // com a função escrita ali, e só o tempo limite em número pode
          // vir depois dela. A function* devolve um iterador, que o Vitest
          // aprova sem rodar o corpo.
          const [, segundo, tempo, ...resto] = no.arguments;
          const corpo = segundo && desembrulhar(segundo);
          const funcaoEscrita =
            corpo !== undefined &&
            (ts.isArrowFunction(corpo) ||
              (ts.isFunctionExpression(corpo) && !corpo.asteriskToken));
          if (
            !funcaoEscrita ||
            (tempo !== undefined &&
              !ts.isNumericLiteral(desembrulhar(tempo))) ||
            resto.length > 0
          ) {
            achados.push(
              `${relativo}:${linha}: it("${nome.text}", ...) fora da forma it(nome, função[, tempo em número])`,
            );
          }
        } else if (req !== null) {
          achados.push(
            `${relativo}:${linha}: o requisito "${nome.text}" está dentro do "${req}"`,
          );
        } else {
          reqs.push(nome.text);
          dentro = nome.text;
        }
      }
      ts.forEachChild(no, (filho) => visitar(filho, dentro));
    };
    visitar(fonte, null);
    // O texto "requisito(" num comentário ou numa string não faz do
    // arquivo um teste: só a chamada.
    if (!chamaRequisito) continue;
    problemas.push(...achados);
    testes.push({ arquivo: relativo, its, reqs });
  }

  if (!testes.some((t) => path.dirname(t.arquivo) === gui)) {
    problemas.push(`${gui}: falta o teste de conformidade em ${gui}/`);
  }
  for (const { arquivo, its, reqs } of testes) {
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
    `${gui}: ${requisitos.length} requisitos, ${nomesDosCenarios.length} cenários, ${testes.length} testes de conformidade`,
  );
}

if (problemas.length > 0) {
  console.error(problemas.join("\n"));
  process.exit(1);
}
