import { expect } from "vitest";
import type { RegistrarRequisito } from "../../conformidade/tela.ts";
import type { criarTela } from "./base.ts";

export default function volta(
  tela: ReturnType<typeof criarTela>,
  requisito: RegistrarRequisito,
) {
  requisito("Volta empurrada pela ida", (it) => {
    it("Ida posterior empurra a volta pelo calendário", async () => {
      await tela.idaEVolta("26/02/2028", "27/02/2028");
      await tela.digitarIda("28/02/2028");
      expect(await tela.valor("volta")).toBe("29/02/2028");
      expect(await tela.botaoDesabilitado()).toBe(false);
    });
    it("Ida anterior ou igual conserva a volta", async () => {
      await tela.idaEVolta("26/02/2028", "28/02/2028");
      for (const ida of ["27/02/2028", "28/02/2028"]) {
        await tela.digitarIda(ida);
        expect(await tela.valor("volta")).toBe("28/02/2028");
      }
    });
    it("Edição da ida conserva uma volta inválida", async () => {
      await tela.idaEVolta("26/02/2028", "xx");
      await tela.digitarIda("28/02/2028");
      expect(await tela.valor("volta")).toBe("xx");
      expect(await tela.marcada("volta")).toBe(true);
    });
    it("Ida inválida conserva a volta", async () => {
      await tela.idaEVolta("26/02/2028", "27/02/2028");
      await tela.digitarIda("31/02/2028");
      expect(await tela.valor("volta")).toBe("27/02/2028");
    });
    it("Só ida conserva a volta desabilitada", async () => {
      await tela.idaEVolta("26/02/2028", "27/02/2028");
      await tela.escolherTipo("ida");
      await tela.digitarIda("28/02/2028");
      expect(await tela.valor("volta")).toBe("27/02/2028");
      expect(await tela.desabilitado('[name="volta"]')).toBe(true);
    });
    it("Ida no último dia representável conserva a volta", async () => {
      await tela.idaEVolta("26/02/2028", "27/02/2028");
      await tela.digitarIda("31/12/9999");
      expect(await tela.valor("volta")).toBe("27/02/2028");
      expect(await tela.data("volta")).toEqual([
        "A volta não pode ser antes da ida.",
        true,
        true,
      ]);
    });
  });
}
