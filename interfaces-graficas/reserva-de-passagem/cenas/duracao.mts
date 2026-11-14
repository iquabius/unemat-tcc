import type { Cenas } from "../../capturar.mts";

export const cenas: Cenas = {
  duracao: async (pagina) => {
    await pagina.locator('[name="tipo"]').selectOption("ida-e-volta");
    await pagina.locator('[name="ida"]').fill("28/02/2028");
    await pagina.locator('[name="dias"]').fill("2");
  },
  "dias-invalidos": async (pagina) => {
    await pagina.locator('[name="tipo"]').selectOption("ida-e-volta");
    await pagina.locator('[name="dias"]').fill("-1");
  },
};
