// Teste de conformidade do Contador, igual para todas as implementações web:
// cada it é um cenário de interfaces-graficas/openspec/specs/contador/spec.md.

import { expect, it } from "vitest";
import {
  Tela,
  dado,
  emCadaImplementacao,
  quando,
  requisito,
} from "../conformidade/tela.ts";

class Contador extends Tela {
  valor = () => this.texto("output");
  incrementar = () => this.clicar('button[aria-label="Incrementar"]');
}
const tela = new Contador();

await emCadaImplementacao("contador", tela, {}, () => {
  requisito("Abertura", () => {
    it("1 abre com o valor 0", async () => {
      expect(await tela.valor()).toBe("0");
      expect(await tela.texto('button[aria-label="Incrementar"]')).toBe("+");
    });

    it("1 só há o botão de incrementar", async () => {
      const controles = await tela.avaliar(
        (s) =>
          [...document.querySelectorAll(s)].map((el) =>
            el.getAttribute("aria-label"),
          ),
        "button, input, select, textarea, a[href], [role=button], [contenteditable]",
      );
      expect(controles).toEqual(["Incrementar"]);
    });
  });

  requisito("Incremento", () => {
    dado(
      'o valor "0"',
      async () => {},
      () => {
        // O ENTÃO pede o valor depois de cada clique: o passo o guarda.
        let valores: (string | null)[];
        quando(
          'o usuário clica três vezes no botão "Incrementar"',
          async () => {
            valores = [];
            for (let i = 0; i < 3; i++) {
              await tela.incrementar();
              valores.push(await tela.valor());
            }
          },
          () => {
            it("2 cada clique soma 1", async () => {
              expect(valores).toEqual(["1", "2", "3"]);
            });
          },
        );
      },
    );
  });

  requisito("Valor anunciado", () => {
    let daAbertura: Awaited<ReturnType<Tela["guardar"]>>;
    dado(
      "o valor que mudou desde a abertura",
      async () => {
        daAbertura = await tela.guardar("output");
        await tela.incrementar();
      },
      () => {
        quando(
          "o teste o procura na tela",
          async () => {},
          () => {
            it("3 o valor é a mesma região de status", async () => {
              expect(await tela.mesmo(daAbertura, "output")).toBe(true);
              expect(
                await tela.avaliar((s) => {
                  const el = document.querySelector(s);
                  return [el?.tagName, el?.getAttribute("role") ?? "status"];
                }, "output"),
              ).toEqual(["OUTPUT", "status"]);
            });
          },
        );
      },
    );
  });
});
