import type { Cenas } from "../../capturar.mts";
import { cenas as base } from "../cenas.mts";

export const cenas: Cenas = {
  frequencia: async (pagina) => {
    await base["ao-vivo"](pagina);
    await pagina
      .getByRole("combobox", { name: "Frequência" })
      .selectOption("5");
  },
};
