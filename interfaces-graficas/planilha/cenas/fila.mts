import type { Cenas } from "../../capturar.mts";

export const cenas: Cenas = {
  salvo: async (pagina) => {
    const campo = pagina.locator(".barra input");
    await campo.fill("3300");
    await campo.press("Enter");
    await pagina.getByText("Salvo", { exact: true }).waitFor();
  },
  falha: async (pagina) => {
    const campo = pagina.locator(".barra input");
    await campo.fill("falhar");
    await campo.press("Enter");
    await pagina.getByText("Falha ao salvar A1.", { exact: true }).waitFor();
  },
};
