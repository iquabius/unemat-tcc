import { expect } from "vitest";
import type { RegistrarRequisito } from "../../conformidade/tela.ts";
import { criarTela } from "./base.ts";

const OPCAO = '[name="lembrar"]';

export default function registrar(
  tela: ReturnType<typeof criarTela>,
  requisito: RegistrarRequisito,
) {
  async function guardarNome() {
    await tela.clicar(OPCAO);
    await tela.sessaoDe(0);
    await reabrir();
  }

  async function reabrir() {
    await tela.sairDaTela();
    await tela.voltarATela();
  }

  requisito("Lembrar meu nome", (it) => {
    it("restaura só o nome", async () => {
      await tela.tentar("segredo");
      await tela.digitarNome("bia");
      await tela.clicar(OPCAO);
      await tela.avancar(1000);
      const reaberta = await tela.outraAba(criarTela);
      expect(await reaberta.valor("nome")).toBe("ana");
      expect(await reaberta.valor("senha")).toBe("");
      expect(
        await reaberta.avaliar(
          (seletor) =>
            document.querySelector<HTMLInputElement>(seletor)!.checked,
          OPCAO,
        ),
      ).toBe(true);
    });

    it("senha basta com nome restaurado", async () => {
      await guardarNome();
      await tela.digitarSenha("segredo");
      expect((await tela.estado()).entrar).toBe(true);
      await tela.entrar();
      await tela.avancar(1000);
      expect(await tela.situacao()).toBe("Conectado.");
    });

    it("desmarcar esquece o nome", async () => {
      await guardarNome();
      await tela.clicar(OPCAO);
      await reabrir();
      expect(await tela.valor("nome")).toBe("");
      expect(
        await tela.avaliar(
          (seletor) =>
            document.querySelector<HTMLInputElement>(seletor)!.checked,
          OPCAO,
        ),
      ).toBe(false);
    });

    it("falha não salva o nome", async () => {
      await tela.clicar(OPCAO);
      await tela.tentar("errada");
      await tela.avancar(1000);
      await reabrir();
      expect(await tela.valor("nome")).toBe("");
    });
  });
}
