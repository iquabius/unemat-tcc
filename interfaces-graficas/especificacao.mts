// Os requisitos e os cenários da especificação viva de uma interface
// (openspec/specs/<interface>/spec.md), pelos títulos que o OpenSpec lê:
// "### Requirement: <nome>" e "#### Scenario: <nome>". Servem ao
// conferir-especificacao.mts, que liga cada cenário a um it do teste, e ao
// conformidade.mts, que confere que cada cenário rodou.

import { existsSync } from "node:fs";
import { readFile } from "node:fs/promises";
import path from "node:path";
import { mudancasDa } from "./implementacoes-web.mts";

export const SPECS = path.join(import.meta.dirname, "openspec", "specs");

const titulo =
  /^(?:###|####)[ \t]+(Requirement|Scenario|Remove Requirement|Remove Scenario):[ \t]*(.+?)[ \t]*$/gm;

export type Especificacao = {
  requisitos: string[];
  // Cada cenário com o requisito em que está, na ordem do arquivo.
  cenarios: { requisito: string; nome: string }[];
  removerRequisitos: string[];
  removerCenarios: Especificacao["cenarios"];
};

async function ler(arquivo: string): Promise<Especificacao> {
  const texto = await readFile(arquivo, "utf8");
  const requisitos: string[] = [];
  const cenarios: Especificacao["cenarios"] = [];
  const removerRequisitos: string[] = [];
  const removerCenarios: Especificacao["cenarios"] = [];
  let requisito = "";
  for (const [, tipo, nome] of texto.matchAll(titulo)) {
    if (tipo === "Requirement") {
      requisitos.push(nome);
      requisito = nome;
    } else if (tipo === "Remove Requirement") {
      removerRequisitos.push(nome);
      requisito = "";
    } else {
      if (!requisito)
        throw new Error(`${arquivo}: cenário sem requisito: ${nome}`);
      (tipo === "Scenario" ? cenarios : removerCenarios).push({
        requisito,
        nome,
      });
    }
  }
  return { requisitos, cenarios, removerRequisitos, removerCenarios };
}

export function lerEspecificacao(gui: string): Promise<Especificacao> {
  return ler(path.join(SPECS, gui, "spec.md"));
}

export async function especificacaoDoModulo(gui: string, modulo: string) {
  const arquivo = path.join(SPECS, gui, "versoes", `${modulo}.md`);
  if (modulo === "base" && !existsSync(arquivo)) return lerEspecificacao(gui);
  return ler(arquivo);
}

export const modulosDaVersao = (versao: string) => [
  "base",
  ...mudancasDa(versao),
];
export const chaveDoCenario = (requisito: string, nome: string) =>
  JSON.stringify([requisito, nome]);

export async function mudancasDaEspecificacao(gui: string) {
  const arquivo = path.join(SPECS, gui, "versoes", "ordem.txt");
  if (!existsSync(arquivo)) return [];
  const nomes = (await readFile(arquivo, "utf8"))
    .trim()
    .split(/\s+/)
    .filter(Boolean);
  if (
    nomes.some((nome) => !/^[a-z]+$/.test(nome) || nome === "base") ||
    new Set(nomes).size !== nomes.length
  )
    throw new Error(`${arquivo}: lista de mudanças inválida`);
  return nomes;
}

export async function comporEspecificacao(gui: string, modulos: string[]) {
  const requisitos = new Map<string, Map<string, string>>();
  for (const modulo of modulos) {
    const spec = await especificacaoDoModulo(gui, modulo);
    // Uma mesma mudança pode ser feita sobre bases diferentes no grafo.
    for (const requisito of spec.removerRequisitos)
      requisitos.delete(requisito);
    for (const { requisito, nome } of spec.removerCenarios)
      requisitos.get(requisito)?.delete(nome);
    for (const requisito of spec.requisitos) {
      if (!requisitos.has(requisito)) requisitos.set(requisito, new Map());
    }
    for (const { requisito, nome } of spec.cenarios)
      requisitos.get(requisito)!.set(nome, modulo);
  }
  return requisitos;
}
