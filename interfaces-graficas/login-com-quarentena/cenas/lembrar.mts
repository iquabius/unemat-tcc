import type { Cenas } from "../../capturar.mts";

export const cenas: Cenas = {
  "nome-lembrado": async (pagina) => {
    await pagina.getByRole("checkbox", { name: "Lembrar meu nome" }).check();
    await pagina.locator('[name="nome"]').fill("ana");
    await pagina.locator('[name="senha"]').fill("segredo");
    await pagina.getByRole("button", { name: "Entrar" }).click();
    await pagina.getByText("Conectado.", { exact: true }).waitFor();
    await pagina.reload();
    await pagina.locator('[name="nome"]').waitFor();
  },
};
