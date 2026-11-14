import type { Cenas } from "../../capturar.mts";

export const cenas: Cenas = {
  "tres-cliques": async (pagina) => {
    const botao = pagina.getByRole("button", {
      name: "Incrementar contador 1",
    });
    for (let i = 0; i < 3; i++) await botao.click();
  },
  "dois-contadores": async (pagina) => {
    await pagina.getByRole("button", { name: "Adicionar contador" }).click();
    await pagina
      .getByRole("button", { name: "Incrementar contador 2" })
      .click();
  },
};
