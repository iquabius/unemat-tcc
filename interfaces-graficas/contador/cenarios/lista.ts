import { expect } from "vitest";
import { dado } from "../../conformidade/tela.ts";
import type { RegistrarRequisito, Tela } from "../../conformidade/tela.ts";

export default function lista(tela: Tela, requisito: RegistrarRequisito) {
  const linha = (id: number) => `li[data-contador="${id}"]`;
  const adicionar = () => tela.clicar(".adicionar");
  const incrementar = (id: number) => tela.clicar(`${linha(id)} .incrementar`);
  const remover = (id: number) => tela.clicar(`${linha(id)} .remover`);
  const valor = (id: number) => tela.texto(`${linha(id)} output`);

  requisito("Coleção de contadores", (it) => {
    it("acrescentar e remover preserva os contadores restantes", async () => {
      expect(await valor(1)).toBe("0");
      await adicionar();
      expect(
        await tela.avaliar(
          () =>
            [...document.querySelectorAll("li")].map(
              (el) => el.dataset.contador,
            ),
          null,
        ),
      ).toEqual(["1", "2"]);
      const segundo = await tela.guardar(linha(2));
      await incrementar(2);
      expect(await valor(2)).toBe("1");
      await incrementar(2);
      await remover(1);
      expect(await tela.existe(linha(1))).toBe(false);
      expect(await tela.mesmo(segundo, linha(2))).toBe(true);
      expect(await valor(2)).toBe("2");
      await adicionar();
      expect(await valor(3)).toBe("0");
    });
  });

  requisito("Total derivado", (it) => {
    let total: Awaited<ReturnType<Tela["guardar"]>>;
    dado(
      'dois contadores com valores "1" e "2"',
      async () => {
        total = await tela.guardar("output.total");
        await adicionar();
        await incrementar(1);
        await incrementar(2);
        await incrementar(2);
      },
      () => {
        it("total acompanha os incrementos e as remoções", async () => {
          expect(await tela.texto("output.total")).toBe("3");
          await remover(2);
          expect(await tela.texto("output.total")).toBe("1");
          await remover(1);
          expect(await tela.texto("output.total")).toBe("0");
          expect(await tela.mesmo(total, "output.total")).toBe(true);
        });
      },
    );
  });
}
