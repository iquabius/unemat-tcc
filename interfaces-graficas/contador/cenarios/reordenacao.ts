import { expect } from "vitest";
import { dado } from "../../conformidade/tela.ts";
import type { RegistrarRequisito, Tela } from "../../conformidade/tela.ts";

export default function reordenacao(tela: Tela, requisito: RegistrarRequisito) {
  const linha = (id: number) => `li[data-contador="${id}"]`;
  const ordem = () =>
    tela.avaliar(
      () =>
        [...document.querySelectorAll("li")].map((el) => el.dataset.contador),
      null,
    );
  const adicionar = () => tela.clicar(".adicionar");
  const centro = async (id: number, alca = false) => {
    const caixa = await tela.pagina
      .locator(linha(id) + (alca ? " .alca" : ""))
      .boundingBox();
    if (!caixa) throw new Error("O alvo do arraste deve estar visível");
    return { x: caixa.x + caixa.width / 2, y: caixa.y + caixa.height / 2 };
  };
  async function arrastar(origem: number, destino: number) {
    const inicio = await centro(origem, true);
    const fim = await centro(destino);
    await tela.pagina.mouse.move(inicio.x, inicio.y);
    await tela.pagina.mouse.down();
    await tela.pagina.mouse.move(fim.x, fim.y);
    await tela.escoar();
  }

  requisito("Reordenação por botões", (it) => {
    dado("dois contadores", adicionar, () => {
      it("botões movem a linha e devolvem o foco após a atualização", async () => {
        await tela.clicar(`${linha(2)} .incrementar`);
        const segundo = await tela.guardar(linha(2));
        for (const [botao, ids] of [
          ["subir", ["2", "1"]],
          ["descer", ["1", "2"]],
        ] as const) {
          await tela.pagina.locator(`${linha(2)} .${botao}`).focus();
          await tela.pagina.keyboard.press("Enter");
          await tela.escoar();
          expect(await ordem()).toEqual(ids);
          expect(await tela.mesmo(segundo, linha(2))).toBe(true);
          expect(await tela.existe(`${linha(2)} .incrementar:focus`)).toBe(
            true,
          );
          expect(
            await tela.existe(`${linha(Number(ids[0]))} .subir:disabled`),
          ).toBe(true);
          expect(
            await tela.existe(`${linha(Number(ids[1]))} .descer:disabled`),
          ).toBe(true);
          expect(await tela.texto(`${linha(2)} output`)).toBe("1");
        }
      });
    });
  });

  requisito("Reordenação por arraste", (it) => {
    dado("dois contadores", adicionar, () => {
      it("arraste move um contador ao alvo sem mudar o total", async () => {
        await tela.clicar(`${linha(1)} .incrementar`);
        const primeiro = await tela.guardar(linha(1));
        await arrastar(1, 2);
        expect(await ordem()).toEqual(["1", "2"]);
        expect(await tela.existe(`${linha(1)}[data-arrastando]`)).toBe(true);
        expect(await tela.existe(`${linha(2)}[data-alvo]`)).toBe(true);
        await tela.pagina.mouse.up();
        await tela.escoar();
        expect(await ordem()).toEqual(["2", "1"]);
        expect(await tela.mesmo(primeiro, linha(1))).toBe(true);
        expect(await tela.texto(`${linha(1)} output`)).toBe("1");
        expect(await tela.texto(".total")).toBe("1");
        expect(await tela.existe("[data-arrastando], [data-alvo]")).toBe(false);
      });

      it("soltar fora ou cancelar descarta o gesto", async () => {
        await arrastar(1, 2);
        await tela.pagina.mouse.move(1, 1);
        await tela.pagina.mouse.up();
        await tela.escoar();
        expect(await ordem()).toEqual(["1", "2"]);
        expect(await tela.existe("[data-arrastando], [data-alvo]")).toBe(false);

        const sessao = await tela.pagina.context().newCDPSession(tela.pagina);
        await sessao.send("Input.dispatchTouchEvent", {
          type: "touchStart",
          touchPoints: [await centro(1, true)],
        });
        await sessao.send("Input.dispatchTouchEvent", {
          type: "touchMove",
          touchPoints: [await centro(2)],
        });
        expect(await tela.existe(`${linha(2)}[data-alvo]`)).toBe(true);
        await sessao.send("Input.dispatchTouchEvent", {
          type: "touchCancel",
          touchPoints: [],
        });
        await tela.escoar();
        expect(await ordem()).toEqual(["1", "2"]);
        expect(await tela.existe("[data-arrastando], [data-alvo]")).toBe(false);
      });

      it("toque reordena os contadores", async () => {
        const sessao = await tela.pagina.context().newCDPSession(tela.pagina);
        await sessao.send("Input.dispatchTouchEvent", {
          type: "touchStart",
          touchPoints: [await centro(2, true)],
        });
        await sessao.send("Input.dispatchTouchEvent", {
          type: "touchMove",
          touchPoints: [await centro(1)],
        });
        await sessao.send("Input.dispatchTouchEvent", {
          type: "touchEnd",
          touchPoints: [],
        });
        await tela.escoar();
        expect(await ordem()).toEqual(["2", "1"]);
      });

      it("sair da tela descarta o gesto", async () => {
        await arrastar(1, 2);
        await tela.irPara("#/");
        expect(await tela.existe("ol")).toBe(false);
        await tela.pagina.mouse.up();
        await tela.irPara("");
        expect(await ordem()).toEqual(["1"]);
        expect(await tela.existe("[data-arrastando], [data-alvo]")).toBe(false);
      });
    });
  });
}
