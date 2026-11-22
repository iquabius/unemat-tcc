import type { Cenas } from "../../capturar.mts";
import { doisLotes } from "../cenas.mts";

// O filtro se digita na abertura, e a resposta, 800 ms depois, chega entre
// os dois primeiros lotes, que a cena espera como a "ao-vivo": a captura
// sai 100 ms depois do segundo lote. Se a resposta atrasar, a cena ainda a
// espera depois dos lotes.
export const cenas: Cenas = {
  filtrado: async (pagina) => {
    await doisLotes(pagina, (pagina) =>
      pagina.getByRole("textbox", { name: "Time" }).fill("FLA"),
    );
    await pagina
      .locator("tbody tr:visible")
      .nth(1)
      .waitFor({ state: "hidden" });
  },
};
