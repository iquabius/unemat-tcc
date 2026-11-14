import { expect } from "vitest";
import { dado, type RegistrarRequisito } from "../../conformidade/tela.ts";
import type { criarTela } from "./base.ts";

export default function frequencia(
  tela: ReturnType<typeof criarTela>,
  requisito: RegistrarRequisito,
) {
  requisito("Frequência dos lotes", (it) => {
    dado(
      "o painel com o segundo lote",
      () => tela.avancar(2000),
      () => {
        it("a nova frequência mantém a conexão e adia o lote", async () => {
          const linhas = await tela.linhas();
          const criadas = await tela.contar("contarConexoesCriadas");
          await tela.pagina
            .getByRole("combobox", { name: "Frequência" })
            .selectOption("5");
          await tela.escoar();
          expect(await tela.conexoes()).toBe(1);
          expect(await tela.contar("contarConexoesCriadas")).toBe(criadas);
          await tela.avancar(4000);
          expect(await tela.linhas()).toEqual(linhas);
          await tela.avancar(1000);
          expect(await tela.linhas()).not.toEqual(linhas);
          expect(await tela.conexoes()).toBe(1);
          expect(await tela.contar("contarConexoesCriadas")).toBe(criadas);
        });
      },
    );
  });
}
