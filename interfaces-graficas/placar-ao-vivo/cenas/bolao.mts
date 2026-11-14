import type { Cenas } from "../../capturar.mts";
import { cenas as base } from "../cenas.mts";

export const cenas: Cenas = {
  bolao: async (pagina) => {
    await base["ao-vivo"](pagina);
    await pagina
      .getByRole("spinbutton", { name: "FLA × PAL: gols do visitante" })
      .fill("1");
  },
};
