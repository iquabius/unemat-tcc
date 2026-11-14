import type { Cenas } from "../../capturar.mts";

export const cenas: Cenas = {
  quarentena: async (pagina) => {
    await pagina.locator('[name="nome"]').fill("ana");
    await pagina.locator('[name="senha"]').fill("errada");
    const entrar = pagina.getByRole("button", { name: "Entrar" });
    for (let falhas = 0; falhas < 2; falhas++) {
      await entrar.click();
      await pagina
        .getByText("Nome ou senha incorretos.", { exact: true })
        .waitFor();
    }
    await entrar.click();
    await pagina
      .getByText("Muitas tentativas. Tente de novo em 5 s.", { exact: true })
      .waitFor();
  },
};
