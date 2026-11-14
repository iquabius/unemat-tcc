import { execFileSync, spawnSync } from "node:child_process";
import { existsSync } from "node:fs";
import {
  cp,
  mkdir,
  mkdtemp,
  readFile,
  readdir,
  rm,
  writeFile,
} from "node:fs/promises";
import { tmpdir } from "node:os";
import path from "node:path";
import {
  IMPLEMENTACOES,
  implementacoes,
  projetoDa,
} from "./implementacoes-web.mts";

async function saidaDoGit(origem: string, destino: string) {
  const temporaria = await mkdtemp(path.join(tmpdir(), "comparar-versoes-"));
  try {
    for (const projeto of [origem, destino]) {
      const nome = path.basename(projeto);
      await mkdir(path.join(temporaria, nome));
      const arquivos = execFileSync("git", ["ls-files", "-z", "--", "."], {
        cwd: projeto,
        encoding: "utf8",
      })
        .split("\0")
        .filter(Boolean);
      if (!arquivos.includes("package.json"))
        throw new Error(`${projeto}: inclua a versão no índice do Git`);
      for (const arquivo of arquivos) {
        if (
          arquivo === "README.org" ||
          arquivo.split("/").some((p) => p === "dist" || p === "node_modules")
        )
          continue;
        const fonte = path.join(projeto, arquivo);
        if (!existsSync(fonte)) continue;
        const copia = path.join(temporaria, nome, arquivo);
        await mkdir(path.dirname(copia), { recursive: true });
        await cp(fonte, copia, {
          verbatimSymlinks: true,
          preserveTimestamps: true,
        });
      }
    }
    const git = spawnSync(
      "git",
      [
        "-c",
        "core.quotePath=true",
        "diff",
        "--no-index",
        "--no-color",
        "--no-ext-diff",
        "--no-textconv",
        "--no-renames",
        "--no-indent-heuristic",
        "--diff-algorithm=myers",
        "--unified=3",
        "--src-prefix=a/",
        "--dst-prefix=b/",
        "--",
        path.basename(origem),
        path.basename(destino),
      ],
      { cwd: temporaria, maxBuffer: 64 * 1024 * 1024 },
    );
    if (git.error) throw git.error;
    if (git.status !== 0 && git.status !== 1)
      throw new Error(
        git.stderr.toString() || `git diff saiu com ${git.status}`,
      );
    return git.stdout;
  } finally {
    await rm(temporaria, { recursive: true, force: true });
  }
}

const argumentos = process.argv.slice(2);
const conferir = argumentos.includes("--conferir");
const filtros = argumentos.filter((a) => a !== "--conferir");
const versoes = await implementacoes([]);
const guis = [...new Set(versoes.map(([gui]) => gui))];
for (const filtro of filtros) {
  if (!guis.includes(filtro))
    throw new Error(`Interface desconhecida: ${filtro}`);
}

for (const gui of guis) {
  if (filtros.length && !filtros.includes(gui)) continue;
  const pasta = path.join(IMPLEMENTACOES, gui, "comparacoes");
  if (!existsSync(pasta)) continue;
  const lista = path.join(pasta, "arestas.txt");
  const arestas = existsSync(lista)
    ? (await readFile(lista, "utf8"))
        .split(/\r?\n/)
        .map((linha) => linha.trim())
        .filter(Boolean)
    : [];
  const esperadas = new Set<string>();
  const nomes = new Set(
    versoes.filter(([g]) => g === gui).map(([, nome]) => nome),
  );
  for (const aresta of arestas) {
    const [origem, destino, sobra] = aresta.split("..");
    if (
      sobra !== undefined ||
      origem === destino ||
      !nomes.has(origem) ||
      !nomes.has(destino) ||
      esperadas.has(`${aresta}.diff`)
    )
      throw new Error(`${gui}: aresta inválida ou repetida: ${aresta}`);
    esperadas.add(`${aresta}.diff`);
    const saida = await saidaDoGit(
      projetoDa(gui, origem)!,
      projetoDa(gui, destino)!,
    );
    const arquivo = path.join(pasta, `${aresta}.diff`);
    if (!conferir) {
      await writeFile(arquivo, saida);
      console.log(path.relative(IMPLEMENTACOES, arquivo));
    } else if (!existsSync(arquivo) || !saida.equals(await readFile(arquivo))) {
      console.error(`${gui}/comparacoes/${aresta}.diff: ausente ou diferente`);
      process.exitCode = 1;
    }
  }
  if (conferir) {
    for (const arquivo of await readdir(pasta)) {
      if (arquivo.endsWith(".diff") && !esperadas.has(arquivo)) {
        console.error(`${gui}/comparacoes/${arquivo}: aresta fora da lista`);
        process.exitCode = 1;
      }
    }
  }
}
