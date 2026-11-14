import { expect } from "vitest";
import type { RegistrarRequisito } from "../../conformidade/tela.ts";
import type { criarTela } from "./base.ts";

export default function ciclo(
  tela: ReturnType<typeof criarTela>,
  requisito: RegistrarRequisito,
) {
  requisito("Referência circular", (it) => {
    it("ciclo indireto é gravado sem avaliação", async () => {
      expect(await tela.aplicar("A8", "=A7")).toBe(0);
      expect(await tela.valores("A7", "A8")).toEqual(["#CICLO", "#CICLO"]);
      expect(await tela.barra()).toEqual(["A8", "=A7"]);
      expect(await tela.aviso()).toBe(
        "Referência circular: a fórmula depende do próprio valor. Mude uma das células com #CICLO.",
      );
    });

    it("ciclo direto propaga erro às dependentes", async () => {
      expect(await tela.aplicar("A3", "=A3")).toBe(2);
      expect(await tela.valores("A3", "A6", "A7")).toEqual([
        "#CICLO",
        "#ERRO",
        "#ERRO",
      ]);
      await tela.selecionar("A6");
      expect(await tela.aviso()).toBe(
        "Erro na fórmula ou numa célula citada. Use números, A1 a A8, + e -.",
      );
      await tela.selecionar("A1");
      expect(await tela.aviso()).toBe("");
    });

    it("corrigir a referência volta a avaliar", async () => {
      await tela.aplicar("A8", "=A7");
      expect(await tela.aplicar("A8", "=A2")).toBe(2);
      expect(await tela.valores("A8", "A7")).toEqual(["450,00", "750,00"]);
      expect(await tela.aviso()).toBe("");
    });

    it("sair de um ciclo reavalia mesmo se uma referência continua em ciclo", async () => {
      await tela.aplicar("A3", "=A3+A1");
      await tela.aplicar("A2", "=A3");
      await tela.aplicar("A1", "=A2");
      expect(await tela.valores("A1", "A2", "A3")).toEqual([
        "#CICLO",
        "#CICLO",
        "#CICLO",
      ]);
      await tela.aplicar("A1", "3200");
      expect(await tela.valores("A1", "A2", "A3")).toEqual([
        "3.200,00",
        "#ERRO",
        "#CICLO",
      ]);
    });
  });
}
