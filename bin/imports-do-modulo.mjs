#!/usr/bin/env node
// SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
// SPDX-License-Identifier: MIT
//
// Dá, pelo parser do TypeScript, as linhas de cada ImportDeclaration do
// nível de cima de um módulo, para o bin/listagens-do-nucleo.py tirá-las
// da cópia.
//
//     node bin/imports-do-modulo.mjs <typescript> < textos.json
//
// <typescript> é o caminho absoluto da pasta do pacote typescript, o de
// interfaces-graficas/node_modules. Lê da entrada padrão um JSON com o
// texto de cada arquivo, {"<arquivo>": "<texto>"}, o mesmo que quem
// chama vai cortar, sem ler o disco. Escreve no stdout um JSON com, para
// cada arquivo, a lista [primeira, última] das linhas de cada import,
// contadas de 0. Sai com 2, com o arquivo e a linha no stderr, se o
// parser acha erro de sintaxe ou se há outro texto, código ou
// comentário, antes do começo ou depois do fim de um import, na mesma
// linha, que a cópia por linhas inteiras levaria junto. O comentário na
// linha de cima do import não faz parte dele e fica na cópia; o de
// dentro de um import de várias linhas sai com ele.
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
import { join } from "node:path";

const [pacote] = process.argv.slice(2);
const ts = createRequire(join(pacote, "package.json"))(pacote);
const textos = JSON.parse(readFileSync(0, "utf8"));

const resultado = {};
const erros = [];
for (const [arquivo, texto] of Object.entries(textos)) {
  const tipo = arquivo.endsWith(".tsx") ? ts.ScriptKind.TSX : ts.ScriptKind.TS;
  const fonte = ts.createSourceFile(
    arquivo,
    texto,
    ts.ScriptTarget.Latest,
    false,
    tipo,
  );
  // A linha conta só o "\n", como o split do Python que a usa; o
  // getLineAndCharacterOfPosition contaria também o "\r", o U+2028
  // e o U+2029.
  const linha = (pos) => texto.slice(0, pos).split("\n").length - 1;
  for (const d of fonte.parseDiagnostics) {
    const mensagem = ts.flattenDiagnosticMessageText(d.messageText, " ");
    erros.push(`${arquivo}:${linha(d.start) + 1}: ${mensagem}`);
  }
  const intervalos = [];
  for (const declaracao of fonte.statements) {
    if (!ts.isImportDeclaration(declaracao)) continue;
    const inicio = declaracao.getStart(fonte);
    const fim = declaracao.getEnd();
    const antes = texto.slice(texto.lastIndexOf("\n", inicio - 1) + 1, inicio);
    const depois = texto.slice(fim).split("\n", 1)[0];
    if (antes.trim() !== "" || depois.trim() !== "") {
      erros.push(
        `${arquivo}:${linha(inicio) + 1}: import com outro texto na mesma linha`,
      );
    }
    intervalos.push([linha(inicio), linha(fim)]);
  }
  resultado[arquivo] = intervalos;
}
if (erros.length > 0) {
  process.stderr.write(erros.join("\n") + "\n");
  process.exit(2);
}
process.stdout.write(JSON.stringify(resultado));
