import type { Cenas } from "../../capturar.mts";

export const cenas: Cenas = {
  reconectando: async (pagina) => {
    await pagina.clock.install({ time: new Date("2026-10-12T10:00:00Z") });
    await pagina.reload();
    await pagina.getByRole("button", { name: "Pausar" }).waitFor();
    await pagina.clock.runFor(12500);
    await pagina
      .getByRole("status")
      .filter({ hasText: "Reconectando…" })
      .waitFor();
  },
};
