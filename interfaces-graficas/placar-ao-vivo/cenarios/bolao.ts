import { expect } from "vitest";
import { dado, type RegistrarRequisito } from "../../conformidade/tela.ts";
import type { criarTela } from "./base.ts";

export default function bolao(
  tela: ReturnType<typeof criarTela>,
  requisito: RegistrarRequisito,
) {
  requisito("Bolão", (it) => {
    dado(
      "o painel com o segundo lote",
      () => tela.avancar(2000),
      () => {
        it("editar o palpite recalcula os pontos e o total", async () => {
          const campo = tela.pagina.getByRole("spinbutton", {
            name: "FLA × PAL: gols do visitante",
          });
          expect(await tela.texto(".bolao .total")).toBe("Total: 5 pontos");
          await campo.fill("1");
          await tela.escoar();
          expect(await tela.texto(".bolao div:first-child output")).toBe(
            "0 pontos",
          );
          expect(await tela.texto(".bolao .total")).toBe("Total: 2 pontos");
          expect(await tela.destacadas()).toEqual([]);
          expect((await tela.linhas())[0]).toMatch(/1 × 1$/);
          await campo.fill("-1");
          await tela.escoar();
          expect(await campo.inputValue()).toBe("0");
          expect((await tela.linhas())[0]).toMatch(/1 × 0$/);
          expect(await tela.texto(".bolao .total")).toBe("Total: 5 pontos");
        });
      },
    );
  });
}
