import { expect } from "vitest";
import type { RegistrarRequisito } from "../../conformidade/tela.ts";
import type { criarTela } from "./base.ts";

export default function filtro(
  tela: ReturnType<typeof criarTela>,
  requisito: RegistrarRequisito,
) {
  async function buscar(time: string) {
    await tela.pagina.getByRole("textbox", { name: "Time" }).fill(time);
    await tela.escoar();
  }

  const linhas = () => tela.pagina.locator("tbody tr:visible");

  requisito("Filtro de jogos por time", (it) => {
    it("sair cancela a busca pendente", async () => {
      await tela.avancar(300);
      expect(await tela.contar("contarPedidosDeJogos")).toBe(0);
      await buscar("FLA");
      await tela.avancar(299);
      expect(await tela.contar("contarPedidosDeJogos")).toBe(0);
      await tela.sairDaTela();
      await tela.avancar(300);
      expect(await tela.contar("contarPedidosDeJogos")).toBe(0);
    });
    it("só a última busca chega à tela após 300 ms", async () => {
      await buscar("FLA");
      await tela.avancar(200);
      await buscar("GRE");
      await tela.avancar(299);
      expect(await linhas().count()).toBe(4);
      expect(await tela.contar("contarPedidosDeJogos")).toBe(0);
      await tela.avancar(1);
      expect(await linhas().count()).toBe(1);
      expect(await linhas().first().textContent()).toContain("GRE × INT");
      expect(await tela.contar("contarPedidosDeJogos")).toBe(1);
    });
    it("o filtro limpa a seleção de um jogo que saiu", async () => {
      await tela.clicarNaLinha("GRE × INT");
      await buscar("FLA");
      await tela.avancar(300);
      expect(await tela.detalhe()).toEqual(["Nenhum jogo selecionado.", null]);
      expect(await tela.desabilitados()).toEqual([true, true]);
    });
    it("a busca vazia restaura os jogos após uma busca sem resultado", async () => {
      await buscar("XYZ");
      await tela.avancar(300);
      expect(await linhas().count()).toBe(0);
      expect(await tela.texto(".sem-jogos")).toBe("Nenhum jogo encontrado.");
      await buscar("");
      await tela.avancar(300);
      expect(await linhas().count()).toBe(4);
      expect(await tela.texto(".sem-jogos")).toBeNull();
    });
    // O relógio começa no minuto 0 do FLA × PAL, sem gols, e o primeiro gol
    // sai no minuto 2: o placar, e não só o minuto, muda entre os lotes.
    it("o jogo filtrado continua recebendo placares", async () => {
      const placar = () => linhas().first().locator("td").nth(1).textContent();
      await buscar(" fla ");
      await tela.avancar(1000);
      expect(await linhas().count()).toBe(1);
      expect(await linhas().first().textContent()).toContain("FLA × PAL");
      expect(await placar()).toBe("0 × 0");
      await tela.avancar(1000);
      expect(await linhas().count()).toBe(1);
      expect(await linhas().first().textContent()).toContain("FLA × PAL");
      expect(await placar()).toBe("1 × 0");
    });
  });
}
