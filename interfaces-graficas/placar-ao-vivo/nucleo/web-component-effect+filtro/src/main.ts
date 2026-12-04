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
  noPalpite,
  buscarJogos,
  vizinhoVisivel,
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
          <th>Palpite</th>
        </tr>
      </thead>
      <tbody></tbody>
    </table>
    <div class="navegacao">
      <button type="button" class="anterior" disabled>
        <span aria-hidden="true">↑</span> Anterior
      </button>
      <button type="button" class="proximo" disabled>
        <span aria-hidden="true">↓</span> Próximo
      </button>
    </div>
    <button type="button" class="pausa">${ROTULOS.pausar}</button>
    <section class="detalhe">
      <p class="detalhe-jogo"></p>
      <dl hidden>
        <dt>Placar</dt>
        <dd></dd>
        <dt>Tempo</dt>
        <dd></dd>
        <dt>Gols novos</dt>
        <dd></dd>
        <dt>Palpite</dt>
        <dd></dd>
      </dl>
    </section>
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
  private anterior!: HTMLButtonElement;
  private proximo!: HTMLButtonElement;
  private detalheJogo!: HTMLParagraphElement;
  private detalheDados!: HTMLDListElement;
  private detalheValores: HTMLElement[] = [];
  private celulas = new Map<string, Celulas>();

  // O que a tela mostra: os dois últimos lotes, o atual e o anterior, que dão
  // os gols novos da linha e do painel de detalhe, e a hora em que o último
  // chegou.
  private lotes: { anterior?: Lote; atual?: Lote } = {};
  private chegada?: number;
  // O código do jogo selecionado, nenhum na abertura: a seleção fica presa
  // ao jogo, e não à posição da linha.
  private selecionado?: string;
  // Os jogos do resultado do filtro, todos na abertura, sem pedido.
  private jogos: readonly Jogo[] = JOGOS;

  // A orquestração, do connectedCallback ao disconnectedCallback.
  private fiber?: Fiber.Fiber<never>;

  connectedCallback() {
    this.innerHTML = modelo;
    this.situacao = this.querySelector(".situacao")!;
    this.atualizacao = this.querySelector(".atualizacao")!;
    this.pausa = this.querySelector(".pausa")!;
    this.anterior = this.querySelector(".anterior")!;
    this.proximo = this.querySelector(".proximo")!;
    this.detalheJogo = this.querySelector(".detalhe-jogo")!;
    this.detalheDados = this.querySelector(".detalhe dl")!;
    this.detalheValores = [...this.detalheDados.querySelectorAll("dd")];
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
        celula(formatarPlacar(jogo.palpite)),
      );
      // A linha entra na ordem do Tab.
      celulas.linha.tabIndex = 0;
      corpo.append(celulas.linha);
      this.celulas.set(jogo.codigo, celulas);
    }

    this.situacao.textContent = MENSAGENS.aguardando;
    this.mostrarDetalhe();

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

        // A seleção e a navegação valem em qualquer momento, fora da ordem da
        // conexão. O Enter e o Espaço selecionam a linha como o clique; o
        // preventDefault() impede o Espaço de rolar a página.
        yield* Effect.forkScoped(
          Stream.runForEach(
            Stream.mergeAll(
              JOGOS.flatMap(({ codigo }) => {
                const { linha } = painel.celulas.get(codigo)!;
                return [
                  Stream.fromEventListener<MouseEvent>(linha, "click").pipe(
                    Stream.map(() => codigo),
                  ),
                  // O fiber lê o evento depois do despacho, quando o
                  // preventDefault() já não vale: o ouvinte o chama.
                  Stream.callback<string>((fila) => {
                    const teclar = (evento: KeyboardEvent) => {
                      if (evento.key !== "Enter" && evento.key !== " ") return;
                      evento.preventDefault();
                      Queue.offerUnsafe(fila, codigo);
                    };
                    return Effect.acquireRelease(
                      Effect.sync(() =>
                        linha.addEventListener("keydown", teclar),
                      ),
                      () =>
                        Effect.sync(() =>
                          linha.removeEventListener("keydown", teclar),
                        ),
                    );
                  }),
                ];
              }),
              { concurrency: "unbounded" },
            ),
            (codigo) => Effect.sync(() => painel.selecionar(codigo)),
          ),
        );
        yield* Effect.forkScoped(
          Stream.runForEach(
            Stream.merge(
              Stream.fromEventListener<MouseEvent>(
                painel.anterior,
                "click",
              ).pipe(Stream.map(() => -1 as const)),
              Stream.fromEventListener<MouseEvent>(
                painel.proximo,
                "click",
              ).pipe(Stream.map(() => 1 as const)),
            ),
            (passo) => Effect.sync(() => painel.andar(passo)),
          ),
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
      celulas.linha.classList.toggle("alerta", noPalpite(jogo, placar));
    }
    this.chegada = Date.now();
    this.situacao.textContent = "";
    this.mostrarAtualizacao();
    this.mostrarDetalhe();
  }

  // As linhas fora do resultado se escondem, a seleção que sai se limpa,
  // e o Anterior e o Próximo se recalculam pelo resultado.
  private mostrarFiltro() {
    for (const [codigo, { linha }] of this.celulas)
      linha.hidden = !this.jogos.some((jogo) => jogo.codigo === codigo);
    this.querySelector<HTMLElement>(".sem-jogos")!.hidden =
      this.jogos.length > 0;
    this.selecionar(
      this.jogos.some(({ codigo }) => codigo === this.selecionado)
        ? this.selecionado
        : undefined,
    );
  }

  private selecionar(codigo: string | undefined) {
    this.selecionado = codigo;
    for (const [codigoDaLinha, { linha }] of this.celulas) {
      if (codigoDaLinha === codigo) linha.setAttribute("aria-current", "true");
      else linha.removeAttribute("aria-current");
    }
    this.anterior.disabled =
      vizinhoVisivel(this.jogos, codigo, -1) === undefined;
    this.proximo.disabled = vizinhoVisivel(this.jogos, codigo, 1) === undefined;
    this.mostrarDetalhe();
  }

  // O botão com o foco que fica desabilitado passa o foco ao outro, para
  // quem usa o teclado não o perder na página.
  private andar(passo: -1 | 1) {
    const [botao, outro] =
      passo < 0 ? [this.anterior, this.proximo] : [this.proximo, this.anterior];
    const codigo = vizinhoVisivel(this.jogos, this.selecionado, passo);
    if (codigo === undefined) return;
    const tinhaFoco = document.activeElement === botao;
    this.selecionar(codigo);
    if (tinhaFoco && vizinhoVisivel(this.jogos, codigo, passo) === undefined)
      outro.focus();
  }

  // Chamada a cada lote e a cada seleção: o painel de detalhe muda pelos
  // dois.
  private mostrarDetalhe() {
    const jogo = JOGOS.find(({ codigo }) => codigo === this.selecionado);
    this.detalheJogo.textContent = jogo?.codigo ?? MENSAGENS.semJogo;
    this.detalheDados.hidden = jogo === undefined;
    if (jogo === undefined) return;
    const placar = this.lotes.atual?.[jogo.codigo];
    const valores = [
      formatarPlacar(placar),
      formatarTempo(placar),
      golsNovos(this.lotes.anterior?.[jogo.codigo], placar),
      formatarPlacar(jogo.palpite),
    ];
    valores.forEach((texto, i) => (this.detalheValores[i].textContent = texto));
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
