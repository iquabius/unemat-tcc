import type { Cenas } from "../../capturar.mts";

export const cenas: Cenas = {
  reordenado: async (pagina) => {
    await pagina.getByRole("button", { name: "Adicionar contador" }).click();
    await pagina
      .getByRole("button", { name: "Incrementar contador 2" })
      .click();
    await pagina.getByRole("button", { name: "Subir contador 2" }).click();
    await pagina
      .locator('li[data-contador="2"]:first-child .incrementar:focus')
      .waitFor();
  },
};
