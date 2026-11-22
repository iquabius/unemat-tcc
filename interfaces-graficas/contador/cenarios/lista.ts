import { expect } from "vitest";
import { dado, quando } from "../../conformidade/tela.ts";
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

  requisito("Valores anunciados", (it) => {
    type Guardado = Awaited<ReturnType<Tela["guardar"]>>;
    const regioes = new Map<string, Guardado>();
    const valor1 = `${linha(1)} output`;
    const valor2 = `${linha(2)} output`;
    const total = "output.total";
    const guardar = async (seletor: string) =>
      regioes.set(seletor, await tela.guardar(seletor));
    // O estado de cada região: null se o seletor não dá em nada; senão, se
    // ele ainda dá no elemento guardado, se o elemento está entre os de
    // papel status que o Playwright computa (o <output> o tem implícito, e
    // o aria-hidden o tira), se leva aria-live="off" em qualquer caixa, se
    // o foco está nele ou dentro dele, e a árvore de acessibilidade dele,
    // que traz o papel e só o texto que chega ao leitor de tela.
    const observar = async (seletor: string) => {
      if (!(await tela.existe(seletor))) return null;
      const guardado = regioes.get(seletor) ?? null;
      const [silenciado, focado] = await tela.avaliar((s) => {
        const el = document.querySelector(s);
        return [
          el?.getAttribute("aria-live")?.trim().toLowerCase() === "off",
          el?.contains(document.activeElement) ?? false,
        ];
      }, seletor);
      return {
        mesmo: await tela.mesmo(guardado, seletor),
        status: await tela.pagina
          .getByRole("status")
          .evaluateAll((els, alvo) => els.includes(alvo), guardado),
        silenciado,
        focado,
        arvore: await tela.pagina.locator(seletor).ariaSnapshot(),
      };
    };
    const anunciado = (texto: string) => ({
      mesmo: true,
      status: true,
      silenciado: false,
      focado: false,
      // O nome acessível, que o requisito não proíbe, vem entre o papel e
      // o texto: - status "Total": "1".
      arvore: expect.stringMatching(
        new RegExp(`^- status(?: "[^"]*")?: "${texto}"$`),
      ) as string,
    });
    dado(
      "o valor do contador 1 e o total guardados na abertura",
      async () => {
        await guardar(valor1);
        await guardar(total);
      },
      () => {
        // O ENTÃO pede as regiões na abertura e depois de cada ação: o
        // passo guarda o estado das três, na ordem valor1, valor2, total.
        let estados: Awaited<ReturnType<typeof observar>>[][];
        const registrar = async () =>
          estados.push(
            await Promise.all([valor1, valor2, total].map(observar)),
          );
        quando(
          "o usuário incrementa o contador 1, acrescenta o contador 2, cujo valor se guarda quando a linha aparece, incrementa-o, remove o contador 1 e depois o 2",
          async () => {
            estados = [];
            await registrar();
            await incrementar(1);
            await registrar();
            await adicionar();
            await guardar(valor2);
            await registrar();
            await incrementar(2);
            await registrar();
            await remover(1);
            await registrar();
            await remover(2);
            await registrar();
          },
          () => {
            it("valores e total ficam nas mesmas regiões de status", () => {
              expect(estados).toEqual([
                [anunciado("0"), null, anunciado("0")],
                [anunciado("1"), null, anunciado("1")],
                [anunciado("1"), anunciado("0"), anunciado("1")],
                [anunciado("1"), anunciado("1"), anunciado("2")],
                [null, anunciado("1"), anunciado("1")],
                [null, null, anunciado("0")],
              ]);
            });
          },
        );
      },
    );
  });
}
