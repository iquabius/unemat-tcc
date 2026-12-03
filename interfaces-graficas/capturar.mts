// Captura a tela das implementações em
// interfaces-graficas/<interface>/capturas/<pasta>-<cena>.png, em que
// <pasta> é a da versão: a tecnologia seguida das mudanças que ela tem,
// como react ou react+quarentena.
//
// Uso: npm run capturas [-- [--conferir] [<interface>[/<pasta>] ...]]
//   npm run capturas                                       todas
//   npm run capturas -- reserva-de-passagem                uma interface
//   npm run capturas -- reserva-de-passagem/react          uma versão
//   npm run capturas -- login-com-quarentena/react+quarentena uma versão
//   npm run capturas -- --conferir                         só compara
//
// Com --conferir, as imagens vão para uma pasta temporária e são comparadas
// com as de interfaces-graficas/<interface>/capturas/; o script lista as que
// mudaram, as novas e as que sumiram, e sai com erro se houver alguma. As
// imagens de uma pasta que deixou de existir só se procuram, entre as
// interfaces que ainda têm alguma versão, nas que o filtro nomeia
// inteiras, ou em todas quando não há filtro.
//
// Cada interface pode ter um cenas.mts com as cenas a capturar (ações do
// Playwright antes da captura); sem ele, as cenas começam só pelo estado
// inicial. Cada mudança no nome da pasta pode ter um cenas/<mudança>.mts,
// que acrescenta ou substitui cenas pelo nome. No fim, avisa quando a mesma
// cena sai diferente entre as versões com as mesmas mudanças: elas seguem a
// mesma especificação e a mesma aparência, então as imagens deveriam ser
// idênticas.

import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { existsSync } from "node:fs";
import { mkdir, mkdtemp, readFile, readdir } from "node:fs/promises";
import { tmpdir } from "node:os";
import path from "node:path";
import { chromium, type Page } from "playwright";
import {
  IMPLEMENTACOES,
  construirEServir,
  implementacoes,
  mudancasDa,
} from "./implementacoes-web.mts";

export type Cenas = Record<string, (pagina: Page) => Promise<void>>;

const RAIZ = path.dirname(IMPLEMENTACOES);

// Data fixa para que as implementações que mostram "hoje" gerem sempre a
// mesma imagem.
const DATA_FIXA = new Date("2026-09-26T12:00:00");

async function cenasDo(gui: string, versao: string): Promise<Cenas> {
  const arquivo = path.join(IMPLEMENTACOES, gui, "cenas.mts");
  const cenas = existsSync(arquivo)
    ? { ...((await import(arquivo)) as { cenas: Cenas }).cenas }
    : { inicial: async () => {} };
  for (const mudanca of mudancasDa(versao)) {
    const modulo = path.join(IMPLEMENTACOES, gui, "cenas", `${mudanca}.mts`);
    if (existsSync(modulo))
      Object.assign(cenas, ((await import(modulo)) as { cenas: Cenas }).cenas);
  }
  return cenas;
}

const argumentos = process.argv.slice(2);
const conferir = argumentos.includes("--conferir");
const filtros = argumentos.filter((a) => !a.startsWith("--"));
const todas = await implementacoes([]);
const lista = filtros.length ? await implementacoes(filtros) : todas;
if (lista.length === 0) {
  console.error(`Nenhuma implementação encontrada para: ${filtros.join(" ")}`);
  process.exit(1);
}

const temporaria = conferir
  ? await mkdtemp(path.join(tmpdir(), "capturas-"))
  : null;

// interface/cena (+mudanças) → pasta da versão → hash da imagem
const hashes = new Map<string, Map<string, string>>();
// Resultado da conferência, em caminhos relativos à raiz
const mudaram: string[] = [];
const novas: string[] = [];
const sumiram: string[] = [];

// Registra uma imagem gerada: hash para o aviso entre versões e, no
// --conferir, comparação com a versionada.
async function registrar(
  gui: string,
  tecnologia: string,
  cena: string,
  imagem: Buffer,
) {
  const mudancas = mudancasDa(tecnologia).sort().join("+");
  const chave = `${gui}/${cena}${mudancas ? ` (+${mudancas})` : ""}`;
  if (!hashes.has(chave)) hashes.set(chave, new Map());
  hashes
    .get(chave)!
    .set(tecnologia, createHash("sha256").update(imagem).digest("hex"));

  const versionada = path.join(
    IMPLEMENTACOES,
    gui,
    "capturas",
    `${tecnologia}-${cena}.png`,
  );
  if (!conferir) {
    console.log(path.relative(RAIZ, versionada));
  } else if (!existsSync(versionada)) {
    novas.push(path.relative(RAIZ, versionada));
  } else if (!imagem.equals(await readFile(versionada))) {
    mudaram.push(path.relative(RAIZ, versionada));
  }
}

// A tecnologia de uma captura é a de nome mais longo que prefixa o arquivo:
// "web-component-" também prefixaria "web-component-effect-inicial.png".
function tecnologiaDa(gui: string, arquivo: string): string | undefined {
  return todas
    .filter(([g, versao]) => g === gui && arquivo.startsWith(`${versao}-`))
    .map(([, versao]) => versao)
    .sort((a, b) => b.length - a.length)[0];
}

async function procurarOrfas(gui: string) {
  const pasta = path.join(IMPLEMENTACOES, gui, "capturas");
  if (!existsSync(pasta)) return;
  for (const arquivo of await readdir(pasta)) {
    if (arquivo.endsWith(".png") && !tecnologiaDa(gui, arquivo))
      sumiram.push(path.relative(RAIZ, path.join(pasta, arquivo)));
  }
}

// Capturas versionadas desta tecnologia que nenhuma cena gerou.
async function procurarSumidas(
  gui: string,
  tecnologia: string,
  cenas: string[],
) {
  const versionadas = path.join(IMPLEMENTACOES, gui, "capturas");
  if (!conferir || !existsSync(versionadas)) return;
  for (const arquivo of await readdir(versionadas)) {
    const cena = arquivo.slice(tecnologia.length + 1, -".png".length);
    if (
      tecnologiaDa(gui, arquivo) === tecnologia &&
      arquivo.endsWith(".png") &&
      !cenas.includes(cena)
    ) {
      sumiram.push(path.relative(RAIZ, path.join(versionadas, arquivo)));
    }
  }
}

// As famílias das fontes vêm do fonts.conf daqui, para não dependerem da
// máquina; o hinting e a versão de cada fonte continuam vindo do sistema.
const FONTCONFIG_FILE = path.join(IMPLEMENTACOES, "fonts.conf");

// Sem a DejaVu, o fontconfig troca os nomes genéricos por outra fonte, e as
// imagens saem diferentes sem erro: confere antes de abrir o navegador.
const FAMILIAS: Record<string, string> = {
  "system-ui": "DejaVu Sans",
  "sans-serif": "DejaVu Sans",
  "ui-monospace": "DejaVu Sans Mono",
  monospace: "DejaVu Sans Mono",
};
for (const [generico, esperada] of Object.entries(FAMILIAS)) {
  // No padrão do fc-match, o hífen separa o tamanho: "ui-monospace" sem o
  // escape seria a família "ui".
  const padrao = generico.replaceAll("-", "\\-");
  let familia: string;
  try {
    familia = execFileSync("fc-match", ["-f", "%{family}", padrao], {
      env: { ...process.env, FONTCONFIG_FILE },
      encoding: "utf8",
    });
  } catch {
    console.error("As capturas pedem o fc-match, do fontconfig.");
    process.exit(1);
  }
  if (!familia.split(",").includes(esperada)) {
    console.error(
      `O fonts.conf troca ${generico} pela ${esperada}, mas o fontconfig ` +
        `deu ${familia || "nada"}: instale a ${esperada}, ou corrija o ` +
        `erro do fontconfig, se ele acusou um acima.`,
    );
    process.exit(1);
  }
}

const navegador = await chromium.launch({
  env: { ...process.env, FONTCONFIG_FILE },
});
try {
  for (const [gui, tecnologia] of lista) {
    const versionadas = path.join(IMPLEMENTACOES, gui, "capturas");
    const destino = temporaria ? path.join(temporaria, gui) : versionadas;
    await mkdir(destino, { recursive: true });

    const cenas = await cenasDo(gui, tecnologia);
    const { endereco, servidor } = await construirEServir(gui, tecnologia);
    try {
      for (const [cena, agir] of Object.entries(cenas)) {
        const contexto = await navegador.newContext({
          viewport: { width: 480, height: 200 },
          deviceScaleFactor: 2,
          locale: "pt-BR",
        });
        const pagina = await contexto.newPage();
        await pagina.clock.setFixedTime(DATA_FIXA);
        await pagina.goto(endereco);
        await pagina.waitForLoadState("networkidle");
        await agir(pagina);
        await pagina.waitForTimeout(100);
        const nome = `${tecnologia}-${cena}.png`;
        const imagem = await pagina.screenshot({
          path: path.join(destino, nome),
          fullPage: true,
        });
        await contexto.close();
        await registrar(gui, tecnologia, cena, imagem);
      }

      await procurarSumidas(gui, tecnologia, Object.keys(cenas));
    } finally {
      servidor.close();
    }
  }
} finally {
  await navegador.close();
}

let divergentes = 0;
for (const [chave, porTecnologia] of hashes) {
  if (new Set(porTecnologia.values()).size > 1) {
    divergentes++;
    const grupos = new Map<string, string[]>();
    for (const [tecnologia, hash] of porTecnologia) {
      grupos.set(hash, [...(grupos.get(hash) ?? []), tecnologia]);
    }
    const descricao = [...grupos.values()].map((t) => t.join(", ")).join(" | ");
    console.warn(`AVISO: ${chave} difere entre as versões: ${descricao}`);
  }
}
if (divergentes === 0) {
  console.log(
    `Sem divergências nas ${hashes.size} cenas entre versões selecionadas com as mesmas mudanças.`,
  );
}

if (conferir) {
  for (const gui of new Set(lista.map(([g]) => g))) {
    if (!filtros.length || filtros.includes(gui)) await procurarOrfas(gui);
  }
  const relatar = (titulo: string, arquivos: string[]) => {
    if (arquivos.length === 0) return;
    console.log(`\n${titulo} (${arquivos.length}):`);
    for (const arquivo of arquivos) console.log(`  ${arquivo}`);
  };
  relatar("Mudaram", mudaram);
  relatar("Novas, sem versão", novas);
  relatar("Versionadas que nenhuma cena gera mais", sumiram);
  const pendentes = mudaram.length + novas.length + sumiram.length;
  if (pendentes === 0) {
    console.log("\nCapturas em dia: todas iguais às versionadas.");
  } else {
    console.log(`\nAs imagens geradas agora estão em ${temporaria}.`);
    console.log(
      "Se a mudança é intencional, rode npm run capturas e inclua as imagens no commit.",
    );
    process.exitCode = 1;
  }
}
