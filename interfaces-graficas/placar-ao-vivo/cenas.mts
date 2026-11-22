import type { Page } from "playwright";
import type { Cenas } from "../capturar.mts";

// O placar depende do segundo do relógio, que o capturar.mts fixa. Cada cena
// recarrega a página, para a conexão começar com a cena e com o relógio
// dela, e espera os lotes pela tela, e não pelo tempo: o lote sai 1 s
// depois da conexão.
async function recarregar(pagina: Page) {
  await pagina.reload();
  await pagina.waitForLoadState("networkidle");
}

const celula = (coluna: number) =>
  `.painel tbody tr:first-child td:nth-child(${coluna})`;

// Os dois primeiros lotes da especificação, às 10:00:01 e às 10:00:02 UTC:
// os gols novos, o destaque do FLA × PAL e o GRE × INT que perdeu o
// destaque. O aoAbrir age na página logo depois da abertura, antes do
// primeiro lote.
export async function doisLotes(
  pagina: Page,
  aoAbrir?: (pagina: Page) => Promise<void>,
) {
  await pagina.clock.setFixedTime(new Date("2026-10-12T10:00:01Z"));
  await recarregar(pagina);
  await aoAbrir?.(pagina);
  await pagina.waitForFunction(
    (seletor) => document.querySelector(seletor)?.textContent?.trim() !== "—",
    celula(2),
  );
  await pagina.clock.setFixedTime(new Date("2026-10-12T10:00:02Z"));
  await pagina.waitForFunction(
    (seletor) => document.querySelector(seletor)?.textContent?.trim() !== "—",
    celula(4),
  );
}

// A captura sai 100 ms depois da cena, antes do lote seguinte.
export const cenas: Cenas = {
  aguardando: recarregar,
  "ao-vivo": doisLotes,
  pausado: async (pagina) => {
    await doisLotes(pagina);
    await pagina.getByRole("button", { name: "Pausar" }).click();
  },
  // O GRE × INT selecionado no segundo lote: a linha marcada, o painel de
  // detalhe com o gol do INT e os dois botões da barra habilitados.
  selecionado: async (pagina) => {
    await doisLotes(pagina);
    await pagina.getByRole("row", { name: /GRE × INT/ }).click();
  },
};
