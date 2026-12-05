import { Effect, Fiber, Queue, Scheduler, Stream } from "effect";
import {
  ESPERA_FILTRO_MS,
  JOGOS,
  MENSAGENS,
  ROTULOS,
  URL_DOS_PLACARES,
  iniciarRelogio,
  lerLote,
  formatarAtualizacao,
  formatarPlacar,
  formatarTempo,
  golsNovos,
  buscarJogos,
  type Jogo,
  type Lote,
} from "../../../dominio";
import { hospedar } from "../../../../pagina";
import "../../../estilo.css";

const modelo = /* HTML */ `
  <section class="painel">
    <p class="situacao" role="status"></p>
    <p class="atualizacao"></p>
    <label>Time <input class="filtro" /></label>
    <p class="sem-jogos" hidden>${MENSAGENS.semResultado}</p>
    <table>
      <thead>
        <tr>
          <th>Jogo</th>
          <th>Placar</th>
          <th>Tempo</th>
          <th>Gols novos</th>
        </tr>
      </thead>
      <tbody></tbody>
    </table>
    <button type="button" class="pausa">${ROTULOS.pausar}</button>
  </section>
`;

interface Celulas {
  linha: HTMLTableRowElement;
  placar: HTMLTableCellElement;
  tempo: HTMLTableCellElement;
  golsNovos: HTMLTableCellElement;
}

class PainelDePlacares extends HTMLElement {
  private situacao!: HTMLParagraphElement;
  private atualizacao!: HTMLParagraphElement;
  private pausa!: HTMLButtonElement;
  private celulas = new Map<string, Celulas>();

  // O que a tela mostra: os dois últimos lotes, o atual e o anterior, que dão
  // os gols novos da linha, e a hora em que o último chegou.
  private lotes: { anterior?: Lote; atual?: Lote } = {};
  private chegada?: number;
  // Os jogos do resultado do filtro, todos na abertura, sem pedido.
  private jogos: readonly Jogo[] = JOGOS;

  // A orquestração, do connectedCallback ao disconnectedCallback.
  private fiber?: Fiber.Fiber<never>;

  connectedCallback() {
    this.innerHTML = modelo;
    this.situacao = this.querySelector(".situacao")!;
    this.atualizacao = this.querySelector(".atualizacao")!;
    this.pausa = this.querySelector(".pausa")!;
    const corpo = this.querySelector("tbody")!;
    const celula = (texto: string) => {
      const td = document.createElement("td");
      td.textContent = texto;
      return td;
    };
    for (const jogo of JOGOS) {
      const celulas = {
        linha: document.createElement("tr"),
        placar: celula(formatarPlacar(undefined)),
        tempo: celula(formatarTempo(undefined)),
        golsNovos: celula(golsNovos(undefined, undefined)),
      };
      celulas.linha.append(
        celula(jogo.codigo),
        celulas.placar,
        celulas.tempo,
        celulas.golsNovos,
      );
      corpo.append(celulas.linha);
      this.celulas.set(jogo.codigo, celulas);
    }

    this.situacao.textContent = MENSAGENS.aguardando;

    // No navegador, o agendador padrão do Effect cede por setTimeout(0), que o
    // relógio falso do teste de conformidade captura, e o fiber só andaria
    // quando o teste avança o relógio; o modo "sync" cede por microtarefa.
    this.fiber = Effect.runFork(this.orquestrar(), {
      scheduler: new Scheduler.MixedScheduler("sync"),
    });
  }

  // Sem isto, o servidor continua enviando lotes, e o relógio continua
  // batendo, para um painel fora da página: interromper o fiber fecha o
  // escopo dele, com a conexão, o relógio e os ouvintes.
  disconnectedCallback() {
    if (this.fiber) Effect.runFork(Fiber.interrupt(this.fiber));
  }

  private orquestrar() {
    const painel = this;
    // Os lotes chegam enquanto a conexão está aberta; a interrupção a fecha.
    const conectado = Effect.scoped(
      Effect.gen(function* () {
        const conexao = yield* Effect.acquireRelease(
          Effect.sync(() => new EventSource(URL_DOS_PLACARES)),
          (conexao) => Effect.sync(() => conexao.close()),
        );
        return yield* Stream.runForEach(
          Stream.fromEventListener<MessageEvent>(conexao, "message"),
          (mensagem) => Effect.sync(() => painel.receber(lerLote(mensagem))),
        );
      }),
    );
    return Effect.scoped(
      Effect.gen(function* () {
        // O relógio vive com o painel, e não com a conexão.
        yield* Effect.acquireRelease(
          Effect.sync(() => iniciarRelogio(() => painel.mostrarAtualizacao())),
          (parar) => Effect.sync(parar),
        );

        // Só a última edição pede os jogos, ESPERA_FILTRO_MS depois dela, e
        // só a resposta do último pedido chega à tela: a edição nova
        // interrompe a espera e o pedido da anterior.
        const filtro = painel.querySelector<HTMLInputElement>(".filtro")!;
        const edicoes = yield* Stream.toQueue(
          Stream.fromEventListener<Event>(filtro, "input").pipe(
            Stream.map(() => filtro.value),
          ),
          { capacity: "unbounded" },
        );
        const proximaEdicao = Queue.take(edicoes).pipe(Effect.orDie);
        yield* Effect.forkScoped(
          Effect.gen(function* () {
            let time = yield* proximaEdicao;
            for (;;) {
              const busca = Effect.gen(function* () {
                yield* Effect.sleep(ESPERA_FILTRO_MS);
                return yield* Effect.promise((sinal) =>
                  buscarJogos(time, sinal),
                );
              });
              const resposta = yield* Effect.raceFirst(busca, proximaEdicao);
              if (typeof resposta === "string") {
                time = resposta;
                continue;
              }
              painel.jogos = resposta;
              painel.mostrarFiltro();
              time = yield* proximaEdicao;
            }
          }),
        );

        const pausas = yield* Stream.toQueue(
          Stream.fromEventListener<MouseEvent>(painel.pausa, "click"),
          { capacity: "unbounded" },
        );
        const proximaPausa = Queue.take(pausas).pipe(Effect.orDie);

        for (;;) {
          yield* Effect.raceFirst(conectado, proximaPausa);
          painel.pausa.textContent = ROTULOS.retomar;
          painel.situacao.textContent = MENSAGENS.pausado;
          yield* proximaPausa;
          painel.pausa.textContent = ROTULOS.pausar;
          painel.situacao.textContent = painel.lotes.atual
            ? ""
            : MENSAGENS.aguardando;
        }
      }),
    );
  }

  private receber(lote: Lote) {
    this.lotes = { anterior: this.lotes.atual, atual: lote };
    for (const jogo of JOGOS) {
      const celulas = this.celulas.get(jogo.codigo)!;
      const placar = lote[jogo.codigo];
      celulas.placar.textContent = formatarPlacar(placar);
      celulas.tempo.textContent = formatarTempo(placar);
      celulas.golsNovos.textContent = golsNovos(
        this.lotes.anterior?.[jogo.codigo],
        placar,
      );
    }
    this.chegada = Date.now();
    this.situacao.textContent = "";
    this.mostrarAtualizacao();
  }

  // As linhas fora do resultado se escondem.
  private mostrarFiltro() {
    for (const [codigo, { linha }] of this.celulas)
      linha.hidden = !this.jogos.some((jogo) => jogo.codigo === codigo);
    this.querySelector<HTMLElement>(".sem-jogos")!.hidden =
      this.jogos.length > 0;
  }

  // Chamada a cada lote e a cada tique: o mesmo texto muda pelos dois.
  private mostrarAtualizacao() {
    this.atualizacao.textContent = formatarAtualizacao(
      this.chegada,
      Date.now(),
    );
  }
}

customElements.define("painel-de-placares", PainelDePlacares);

hospedar((conteiner) => {
  const painel = document.createElement("painel-de-placares");
  conteiner.append(painel);
  return () => painel.remove();
});
