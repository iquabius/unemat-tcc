import type { Cenas } from "../../capturar.mts";

export const cenas: Cenas = {
  ciclo: async (pagina) => {
    await pagina.getByRole("button", { name: "A8", exact: true }).click();
    const campo = pagina.locator(".barra input");
    await campo.fill("=A7");
    await campo.press("Enter");
  },
};
