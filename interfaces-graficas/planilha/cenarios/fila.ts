import { expect } from "vitest";
import type { RegistrarRequisito } from "../../conformidade/tela.ts";
import type { criarTela } from "./base.ts";

export default function fila(
  tela: ReturnType<typeof criarTela>,
  requisito: RegistrarRequisito,
) {
  const estado = () => tela.texto(".salvamento");
  const salva = (nome: string) =>
    tela.avaliar(
      (nome) =>
        (
          globalThis as unknown as {
            formulaSalva: (nome: string) => string | null;
          }
        ).formulaSalva(nome),
      nome,
    );

  requisito("Salvamento em fila", (it) => {
    it("salva edições em ordem", async () => {
      const regiao = await tela.guardar(".salvamento");
      await tela.aplicar("A1", "3300");
      await tela.aplicar("A1", "3400");
      await tela.aplicar("A2", "500");
      expect(await estado()).toBe("Salvando…");
      expect(await tela.mesmo(regiao, ".salvamento")).toBe(true);
      expect(await tela.atributo(".salvamento", "role")).toBe("status");
      expect(await salva("A1")).toBeNull();
      await tela.avancar(500);
      expect(await salva("A1")).toBe("3300");
      expect(await salva("A2")).toBeNull();
      await tela.avancar(500);
      expect(await salva("A1")).toBe("3400");
      expect(await salva("A2")).toBeNull();
      await tela.avancar(500);
      expect(await salva("A2")).toBe("500");
      expect(await estado()).toBe("Salvo");
    });

    it("a falha mantém a edição local e a fila continua", async () => {
      await tela.aplicar("A1", "falhar");
      await tela.aplicar("A2", "500");
      await tela.avancar(500);
      expect(await estado()).toBe("Falha ao salvar A1. Salvando…");
      expect(await tela.valores("A1")).toEqual(["falhar"]);
      await tela.avancar(500);
      expect(await salva("A1")).toBeNull();
      expect(await salva("A2")).toBe("500");
      expect(await estado()).toBe("Falha ao salvar A1.");
    });
  });

  requisito("Saída durante o salvamento", (it) => {
    it("sair cancela o pedido e a fila", async () => {
      await tela.aplicar("A1", "3300");
      await tela.aplicar("A2", "500");
      expect(await tela.contar("contarAbertos")).toBe(1);
      await tela.sairDaTela();
      expect(await tela.contar("contarAbertos")).toBe(0);
      await tela.avancar(1500);
      await tela.voltarATela();
      expect(await salva("A1")).toBeNull();
      expect(await salva("A2")).toBeNull();
      expect(await tela.valores("A1", "A2")).toEqual(["3.200,00", "450,00"]);
      expect(await estado()).toBe("");
    });
  });
}
