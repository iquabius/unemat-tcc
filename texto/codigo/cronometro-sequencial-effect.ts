// O cronômetro com Zerar de Meyerovich et al. (2009, p. 2-3, Fig. 1 e 2),
// escrito pelo autor na orquestração sequencial com o Effect 4.1.4 (a
// versão latest do npm em 2026-11-14): o laço espera o que vier primeiro,
// o segundo seguinte ou o clique, e segue em ordem. O clique interrompe a
// espera do segundo, e por isso o segundo seguinte conta a partir dele,
// ao contrário do setInterval da Fig. 1. A API (Effect.callback com a
// limpeza devolvida, Effect.race, Effect.gen) segue a documentação que
// acompanha o pacote, em dist/Effect.d.ts. É um módulo, que a página do
// Código cronometro-pagina carrega pelo .js que o tsc emite, com o Effect
// pelo importmap dela; os elementos se acham pelo id dela, com o ! que o
// tsc estrito pede no getElementById (decisões do autor de 2026-11-19).
// Rodado como página inteira no Chromium headless do Playwright de
// interfaces-graficas/ em 2026-11-14: 0, 1, 2 e 3, 0 no clique em Zerar e
// 1, 2 e 3. Como módulo, formatado pelo Prettier 3.9.10, conferido com o
// tsc 6.0.3 em modo estrito, com o effect 4.1.4 do npm instalado fora do
// repositório, e rodado no Chromium do app em 2026-11-19: a contagem
// subiu de 1 em 1, voltou a 0 no Zerar e seguiu com 1, 2, 3 e 4, sem erro
// no console. Reformatado pelo mesmo Prettier em 2026-11-22, nas 51
// colunas do override deste arquivo no .prettierrc.yaml da pasta, que diz
// o motivo.

// #region listagem
import { Effect } from "effect";
const botao = document.getElementById("zerar")!;
const caixa =
  document.getElementById("decorrido")!;

const clique = Effect.callback((resume) => {
  const tratar = () => resume(Effect.void);
  botao.addEventListener("click", tratar, {
    once: true,
  });
  return Effect.sync(() =>
    botao.removeEventListener("click", tratar),
  );
});

const cronometro = Effect.gen(function* () {
  let decorrido = 0;
  while (true) {
    caixa.textContent = String(decorrido);
    const evento = yield* Effect.race(
      Effect.as(Effect.sleep("1 second"), "tique"),
      Effect.as(clique, "zerar"),
    );
    decorrido =
      evento === "tique" ? decorrido + 1 : 0;
  }
});

Effect.runFork(cronometro);
// #endregion listagem
