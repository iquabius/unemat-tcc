// Os requisitos e os cenários da especificação viva de uma interface
// (openspec/specs/<interface>/spec.md), pelos títulos que o OpenSpec lê:
// "### Requirement: <nome>" e "#### Scenario: <nome>". Servem ao
// conferir-especificacao.mts, que liga cada cenário a um it do teste, e ao
// conformidade.mts, que confere que cada cenário rodou.

import { readFile } from "node:fs/promises";
import path from "node:path";

export const SPECS = path.join(import.meta.dirname, "openspec", "specs");

const titulo = /^(###|####)\s+(Requirement|Scenario):\s*(.+?)\s*$/gm;

export type Especificacao = {
  requisitos: string[];
  // Cada cenário com o requisito em que está, na ordem do arquivo.
  cenarios: { requisito: string; nome: string }[];
};

export async function lerEspecificacao(gui: string): Promise<Especificacao> {
  const texto = await readFile(path.join(SPECS, gui, "spec.md"), "utf8");
  const requisitos: string[] = [];
  const cenarios: Especificacao["cenarios"] = [];
  for (const [, , tipo, nome] of texto.matchAll(titulo)) {
    if (tipo === "Requirement") requisitos.push(nome);
    else cenarios.push({ requisito: requisitos.at(-1) ?? "", nome });
  }
  return { requisitos, cenarios };
}
