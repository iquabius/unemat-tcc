import { expect } from "vitest";
import type { RegistrarRequisito } from "../../conformidade/tela.ts";
import type { criarTela } from "./base.ts";

export default function duracao(
  tela: ReturnType<typeof criarTela>,
  requisito: RegistrarRequisito,
) {
  const campo = '[name="dias"]';
  const mensagem =
    "Use um número inteiro de dias que resulte em uma data válida.";
  const digitarDias = (texto: string) => tela.digitar(campo, texto);

  requisito("Duração nos dois sentidos", (it) => {
    it("Datas iguais mostram zero dias", async () => {
      await tela.escolherTipo("ida-e-volta");
      expect(await tela.desabilitado(campo)).toBe(false);
      expect(await tela.valor("dias")).toBe("0");
    });
    it("Editar os dias calcula a volta", async () => {
      await tela.idaEVolta("28/02/2028", "28/02/2028");
      await digitarDias("2");
      expect(await tela.valor("volta")).toBe("01/03/2028");
      expect(await tela.botaoDesabilitado()).toBe(false);
    });
    it("Editar a volta calcula os dias", async () => {
      await tela.idaEVolta("28/02/2028", "01/03/2028");
      expect(await tela.valor("dias")).toBe("2");
    });
    it("Editar a ida recalcula os dias", async () => {
      await tela.idaEVolta("27/02/2028", "29/02/2028");
      await tela.digitarIda("28/02/2028");
      expect(await tela.valor("volta")).toBe("29/02/2028");
      expect(await tela.valor("dias")).toBe("1");
      await tela.digitarIda("01/03/2028");
      expect(await tela.valor("volta")).toBe("02/03/2028");
      expect(await tela.valor("dias")).toBe("1");
    });
    it("Volta inválida conserva os dias", async () => {
      await tela.idaEVolta("28/02/2028", "01/03/2028");
      for (const volta of ["xx", "27/02/2028"]) {
        await tela.digitarVolta(volta);
        expect(await tela.valor("dias")).toBe("2");
      }
    });
  });

  requisito("Duração válida", (it) => {
    it("Dias inválidos conservam a volta", async () => {
      await tela.idaEVolta("28/02/2028", "01/03/2028");
      for (const dias of ["-1", "1,5", "xx", "", "99999999"]) {
        await digitarDias(dias);
        expect(await tela.valor("volta")).toBe("01/03/2028");
        expect(await tela.data("dias")).toEqual([mensagem, true, true]);
      }
    });
    it("Zero dias calcula a volta no dia da ida", async () => {
      await tela.idaEVolta("28/02/2028", "01/03/2028");
      await digitarDias("-1");
      await digitarDias("0");
      expect(await tela.valor("volta")).toBe("28/02/2028");
      expect(await tela.data("dias")).toEqual([null, false, false]);
    });
    it("Dias desabilitados não contam em só ida", async () => {
      await tela.idaEVolta("28/02/2028", "01/03/2028");
      await digitarDias("-1");
      await tela.escolherTipo("ida");
      expect(await tela.desabilitado(campo)).toBe(true);
      expect(await tela.data("dias")).toEqual([null, false, false]);
      await tela.escolherTipo("ida-e-volta");
      expect(await tela.valor("dias")).toBe("2");
      expect(await tela.data("dias")).toEqual([null, false, false]);
    });
  });
}
