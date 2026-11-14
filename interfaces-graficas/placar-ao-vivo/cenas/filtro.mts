import type { Cenas } from "../../capturar.mts";
import { cenas as base } from "../cenas.mts";

export const cenas: Cenas = {
  filtrado: async (pagina) => {
    await base["ao-vivo"](pagina);
    await pagina.getByRole("textbox", { name: "Time" }).fill("FLA");
    await pagina
      .locator("tbody tr:visible")
      .nth(1)
      .waitFor({ state: "hidden" });
  },
};
