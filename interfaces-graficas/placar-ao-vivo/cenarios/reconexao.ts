import { expect } from "vitest";
import {
  dado,
  quando,
  type RegistrarRequisito,
} from "../../conformidade/tela.ts";
import type { criarTela } from "./base.ts";

export default function reconexao(
  tela: ReturnType<typeof criarTela>,
  requisito: RegistrarRequisito,
) {
  requisito("Reconexão após queda", (it) => {
    dado(
      "o painel com o último lote antes da queda",
      () => tela.avancar(12000),
      () => {
        it("queda mantém o último lote enquanto reconecta", async () => {
          const linhas = await tela.linhas();
          await tela.avancar(500);
          expect(await tela.situacao()).toBe("Reconectando…");
          expect(await tela.linhas()).toEqual(linhas);
        });
      },
    );
    dado(
      "o painel reconectando",
      () => tela.avancar(12500),
      () => {
        quando(
          "chega o primeiro lote depois da queda",
          () => tela.avancar(3000),
          () => {
            it("o primeiro lote da reconexão encerra o aviso", async () => {
              expect(await tela.situacao()).toBe("");
              expect(await tela.conexoes()).toBe(1);
            });
          },
        );
        it("a pausa cancela a tentativa de reconexão", async () => {
          await tela.pausar();
          await tela.avancar(3000);
          expect(await tela.situacao()).toBe("Pausado.");
          expect(await tela.conexoes()).toBe(0);
        });
        it("sair cancela a tentativa de reconexão", async () => {
          await tela.sairDaTela();
          await tela.avancar(3000);
          expect(await tela.conexoes()).toBe(0);
          expect(await tela.relogios()).toBe(0);
        });
      },
    );
  });
}
