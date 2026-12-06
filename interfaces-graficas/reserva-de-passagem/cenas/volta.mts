import type { Cenas } from "../../capturar.mts";

export const cenas: Cenas = {
  "volta-empurrada": async (pagina) => {
    await pagina.locator('[name="tipo"]').selectOption("ida-e-volta");
    await pagina.locator('[name="ida"]').fill("28/02/2028");
  },
};
