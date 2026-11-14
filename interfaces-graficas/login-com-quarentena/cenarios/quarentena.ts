import { expect } from "vitest";
import type { RegistrarRequisito } from "../../conformidade/tela.ts";
import type { criarTela } from "./base.ts";

export default function registrar(
  tela: ReturnType<typeof criarTela>,
  requisito: RegistrarRequisito,
) {
  async function falhar(vezes: number) {
    for (let falhas = 0; falhas < vezes; falhas++) {
      await tela.tentar("errada");
      await tela.avancar(1000);
    }
  }

  requisito("Quarentena por falhas seguidas", (it) => {
    it("terceira falha inicia a quarentena", async () => {
      const status = await tela.guardar(".situacao");
      await falhar(2);
      expect(await tela.situacao()).toBe("Nome ou senha incorretos.");
      await falhar(1);
      expect(await tela.situacao()).toBe(
        "Muitas tentativas. Tente de novo em 5 s.",
      );
      expect(await tela.mesmo(status, ".situacao")).toBe(true);
      await tela.digitarSenha("segredo");
      expect((await tela.estado()).entrar).toBe(false);
    });

    it("relógio libera o Entrar", async () => {
      await falhar(3);
      await tela.avancar(4000);
      expect(await tela.situacao()).toBe(
        "Muitas tentativas. Tente de novo em 1 s.",
      );
      expect((await tela.estado()).entrar).toBe(false);
      await tela.avancar(1000);
      expect(await tela.situacao()).toBe("Desconectado.");
      expect((await tela.estado()).entrar).toBe(true);
      expect(await tela.abertos()).toBe(1);
      await falhar(1);
      expect(await tela.situacao()).toBe("Nome ou senha incorretos.");
    });

    it("sucesso zera as falhas", async () => {
      await falhar(2);
      await tela.sessaoDe(0);
      await falhar(1);
      expect(await tela.situacao()).toBe("Nome ou senha incorretos.");
    });

    it("cancelamento não conta", async () => {
      await falhar(2);
      await tela.tentar("errada");
      await tela.avancar(500);
      await tela.entrar();
      await tela.avancar(500);
      expect(await tela.situacao()).toBe("Conectando…");
      await tela.avancar(500);
      expect(await tela.situacao()).toBe(
        "Muitas tentativas. Tente de novo em 5 s.",
      );
    });

    it("sair da tela para a quarentena", async () => {
      await falhar(3);
      expect(await tela.abertos()).toBe(2);
      await tela.sairDaTela();
      expect(await tela.abertos()).toBe(0);
      await tela.voltarATela();
      expect(await tela.situacao()).toBe("Desconectado.");
    });
  });
}
