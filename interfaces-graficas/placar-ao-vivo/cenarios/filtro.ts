import { expect } from "vitest";
import type { RegistrarRequisito } from "../../conformidade/tela.ts";
import type { criarTela } from "./base.ts";

// O pedido sai 300 ms depois da última edição, e o servidor simulado
// responde 500 ms depois do pedido.
const ESPERA = 300;
const LATENCIA = 500;

export default function filtro(
  tela: ReturnType<typeof criarTela>,
  requisito: RegistrarRequisito,
) {
  async function buscar(time: string) {
    await tela.pagina.getByRole("textbox", { name: "Time" }).fill(time);
    await tela.escoar();
  }

  const linhas = () => tela.pagina.locator("tbody tr:visible");
  const pedidos = () => tela.contar("contarPedidosDeJogos");
  const abertos = () => tela.contar("contarPedidosDeJogosAbertos");

  requisito("Filtro de jogos por time", (it) => {
    it("sair cancela a busca pendente", async () => {
      await tela.avancar(ESPERA);
      expect(await pedidos()).toBe(0);
      await buscar("FLA");
      await tela.avancar(ESPERA - 1);
      expect(await pedidos()).toBe(0);
      await tela.sairDaTela();
      await tela.avancar(ESPERA);
      expect(await pedidos()).toBe(0);
    });
    it("sair cancela o pedido em andamento", async () => {
      await buscar("FLA");
      await tela.avancar(ESPERA);
      expect(await abertos()).toBe(1);
      await tela.sairDaTela();
      expect(await abertos()).toBe(0);
    });
    it("a edição nova cancela o pedido em andamento", async () => {
      await buscar("FLA");
      await tela.avancar(ESPERA);
      expect(await abertos()).toBe(1);
      await buscar("GRE");
      expect(await abertos()).toBe(0);
      await tela.avancar(LATENCIA);
      expect(await linhas().count()).toBe(4);
      await tela.avancar(ESPERA - 1);
      expect(await linhas().count()).toBe(4);
      await tela.avancar(1);
      expect(await linhas().count()).toBe(1);
      expect(await linhas().first().textContent()).toContain("GRE × INT");
      expect(await pedidos()).toBe(2);
    });
    it("só a última busca chega à tela", async () => {
      await buscar("FLA");
      await tela.avancar(200);
      await buscar("GRE");
      await tela.avancar(ESPERA - 1);
      expect(await pedidos()).toBe(0);
      await tela.avancar(1);
      expect(await pedidos()).toBe(1);
      await tela.avancar(LATENCIA - 1);
      expect(await linhas().count()).toBe(4);
      await tela.avancar(1);
      expect(await linhas().count()).toBe(1);
      expect(await linhas().first().textContent()).toContain("GRE × INT");
      expect(await pedidos()).toBe(1);
    });
    it("o filtro limpa a seleção de um jogo que saiu", async () => {
      await tela.clicarNaLinha("GRE × INT");
      await buscar("FLA");
      await tela.avancar(ESPERA + LATENCIA);
      expect(await tela.detalhe()).toEqual(["Nenhum jogo selecionado.", null]);
      expect(await tela.desabilitados()).toEqual([true, true]);
    });
    it("a busca vazia restaura os jogos após uma busca sem resultado", async () => {
      await buscar("XYZ");
      await tela.avancar(ESPERA + LATENCIA);
      expect(await linhas().count()).toBe(0);
      expect(await tela.texto(".sem-jogos")).toBe("Nenhum jogo encontrado.");
      await buscar("");
      await tela.avancar(ESPERA + LATENCIA);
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
    // Com dois resultados, o "Próximo" fica desabilitado no CAM × CRU e só
    // se habilita quando a seleção passa ao COR × SAO: o foco tem de esperar
    // a tela mostrar a seleção nova.
    it("o anterior que fica desabilitado passa o foco ao próximo entre dois resultados", async () => {
      await buscar("C");
      await tela.avancar(ESPERA + LATENCIA);
      expect(await linhas().count()).toBe(2);
      await tela.clicarNaLinha("CAM × CRU");
      await tela.focar(".anterior");
      expect(await tela.desabilitados()).toEqual([false, true]);
      await tela.anterior();
      expect([await tela.selecionadas(), await tela.foco()]).toEqual([
        ["COR × SAO"],
        "proximo",
      ]);
    });
  });
}
