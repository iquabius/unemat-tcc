import { LitElement, html, nothing } from "lit";
import { query, state } from "lit/decorators.js";
import { live } from "lit/directives/live.js";
import { repeat } from "lit/directives/repeat.js";
import {
  ESPERA_FILTRO_MS,
  FREQUENCIAS,
  JOGOS,
  MENSAGENS,
  ROTULOS,
  URL_COM_FREQUENCIA,
  iniciarRelogio,
  lerLote,
  formatarAtualizacao,
  formatarPlacar,
  formatarTempo,
  golsNovos,
  noPalpite,
  pedirFrequencia,
  buscarJogos,
  foiCancelado,
  pontosDoBolao,
  totalDoBolao,
  vizinhoVisivel,
  type Gols,
  type Jogo,
  type Lote,
} from "../../../dominio";
import { hospedar } from "../../../../pagina";
import "../../../estilo.css";

class PainelDePlacares extends LitElement {
  // Estado da tela: alterá-lo agenda o render() de novo. A pausa; os dois
  // últimos lotes, que mudam juntos: o atual dá o placar, o anterior, os
  // gols novos; a hora em que o último chegou e a do último tique do
  // relógio; e o código do jogo selecionado, nenhum na abertura, que
  // prende a seleção ao jogo, e não à posição da linha. É a estrutura do
  // React (contrato.md): a tela mostra a pausa, e não a conexão.
  @state() private pausado = false;
  // A conexão caiu, e o EventSource tenta de novo até o próximo lote.
  @state() private reconectando = false;
  @state() private lotes: { anterior?: Lote; atual?: Lote } = {};
  @state() private chegada?: number;
  @state() private agora = Date.now();
  @state() private selecionado?: string;
  // O palpite do bolão de cada jogo, pelo código: começa no do domínio, e
  // os campos do bolão o editam.
  @state() private palpites: Record<string, Gols> = Object.fromEntries(
    JOGOS.map((jogo) => [jogo.codigo, jogo.palpite]),
  );

  // Estado da coordenação: a conexão aberta, nenhuma em pausa, e o
  // relógio, que vive com o painel, e não com a conexão.
  private conexao?: EventSource;
  private pararRelogio?: () => void;
  // Os jogos do resultado do filtro, todos na abertura, sem pedido, que a
  // tela mostra, e a espera da busca agendada e o pedido em andamento, que
  // uma edição nova e a saída cancelam e que a tela não mostra.
  @state() private jogos: readonly Jogo[] = JOGOS;
  private esperaDoFiltro?: ReturnType<typeof setTimeout>;
  private pedidoDoFiltro?: AbortController;

  // Os botões que o tratador do outro chama, para passar o foco.
  @query(".anterior") private anterior!: HTMLButtonElement;
  @query(".proximo") private proximo!: HTMLButtonElement;

  // Sem shadow DOM, como o Web Component, para o estilo.css valer.
  protected override createRenderRoot() {
    return this;
  }

  override connectedCallback() {
    pedirFrequencia(1);
    super.connectedCallback();
    if (!this.pausado) this.conectar();
    this.pararRelogio = iniciarRelogio(() => (this.agora = Date.now()));
  }

  // Sem isto, o servidor continua enviando lotes, e o relógio continua
  // batendo, para um painel fora da página.
  override disconnectedCallback() {
    super.disconnectedCallback();
    clearTimeout(this.esperaDoFiltro);
    this.pedidoDoFiltro?.abort();
    this.conexao?.close();
    this.pararRelogio?.();
  }

  private conectar() {
    this.conexao = new EventSource(URL_COM_FREQUENCIA);
    this.conexao.addEventListener("message", (mensagem) =>
      this.receber(lerLote(mensagem)),
    );
    // Na queda, o EventSource tenta de novo sozinho, e os lotes ficam até o
    // próximo chegar. O error também sai quando ele desiste, com o
    // readyState em CLOSED, e aí não há reconexão a anunciar.
    this.conexao.addEventListener("error", () => {
      if (this.conexao?.readyState === EventSource.CONNECTING)
        this.reconectando = true;
    });
  }

  // O tratador abre e fecha a conexão, como no Web Component.
  private alternarPausa() {
    if (this.pausado) {
      this.conectar();
    } else {
      this.conexao?.close();
      this.conexao = undefined;
    }
    this.pausado = !this.pausado;
    // A pausa fecha a conexão e, com ela, a tentativa pendente.
    this.reconectando = false;
  }

  private receber(lote: Lote) {
    this.lotes = { anterior: this.lotes.atual, atual: lote };
    this.chegada = Date.now();
    this.reconectando = false;
  }

  // O campo vazio ou negativo vale 0. O palpite se troca por uma cópia,
  // porque o Lit compara o @state() por referência.
  private editarPalpite(
    codigo: string,
    lado: "mandante" | "visitante",
    campo: HTMLInputElement,
  ) {
    const gols = Math.max(0, Math.trunc(Number(campo.value)) || 0);
    this.palpites = {
      ...this.palpites,
      [codigo]: { ...this.palpites[codigo], [lado]: gols },
    };
  }

  // Só a última edição pede os jogos, ESPERA_FILTRO_MS depois dela, só a
  // resposta do último pedido chega à tela, e a seleção que sai do
  // resultado se limpa.
  private filtrar(time: string) {
    clearTimeout(this.esperaDoFiltro);
    this.pedidoDoFiltro?.abort();
    this.esperaDoFiltro = setTimeout(() => {
      const pedido = new AbortController();
      this.pedidoDoFiltro = pedido;
      buscarJogos(time, pedido.signal).then(
        (jogos) => {
          this.jogos = jogos;
          if (!this.jogos.some((jogo) => jogo.codigo === this.selecionado))
            this.selecionado = undefined;
        },
        (erro) => {
          if (!foiCancelado(erro)) throw erro;
        },
      );
    }, ESPERA_FILTRO_MS);
  }

  // O Enter e o Espaço com o foco na linha a selecionam como o clique; o
  // preventDefault() impede o Espaço de rolar a página.
  private teclarNaLinha(evento: KeyboardEvent, codigo: string) {
    if (evento.key !== "Enter" && evento.key !== " ") return;
    evento.preventDefault();
    this.selecionado = codigo;
  }

  // O botão com o foco que fica desabilitado passa o foco ao outro, para
  // quem usa o teclado não o perder na página.
  private andar(passo: -1 | 1) {
    const [botao, outro] =
      passo < 0 ? [this.anterior, this.proximo] : [this.proximo, this.anterior];
    const codigo = vizinhoVisivel(this.jogos, this.selecionado, passo);
    if (codigo === undefined) return;
    const tinhaFoco = document.activeElement === botao;
    this.selecionado = codigo;
    if (tinhaFoco && vizinhoVisivel(this.jogos, codigo, passo) === undefined)
      outro.focus();
  }

  override render() {
    const situacao = this.pausado
      ? MENSAGENS.pausado
      : this.reconectando
        ? MENSAGENS.reconectando
        : this.lotes.atual
          ? ""
          : MENSAGENS.aguardando;
    const total = totalDoBolao(this.palpites, this.lotes.atual);
    const jogoSelecionado = JOGOS.find(
      ({ codigo }) => codigo === this.selecionado,
    );
    const placarSelecionado =
      jogoSelecionado && this.lotes.atual?.[jogoSelecionado.codigo];

    return html`
      <section class="painel">
        <p class="situacao" role="status">${situacao}</p>
        <p class="atualizacao">
          ${formatarAtualizacao(this.chegada, this.agora)}
        </p>
        <label
          >Time
          <input
            class="filtro"
            @input=${(evento: InputEvent) =>
              this.filtrar((evento.currentTarget as HTMLInputElement).value)}
        /></label>
        <p class="sem-jogos" ?hidden=${this.jogos.length > 0}>
          ${MENSAGENS.semResultado}
        </p>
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
          <tbody>
            ${repeat(
              this.jogos,
              (jogo) => jogo.codigo,
              (jogo) => {
                const placar = this.lotes.atual?.[jogo.codigo];
                return html`
                  <tr
                    class=${
                      noPalpite(
                        { ...jogo, palpite: this.palpites[jogo.codigo] },
                        placar,
                      )
                        ? "alerta"
                        : nothing
                    }
                    tabindex="0"
                    aria-current=${
                      jogo.codigo === this.selecionado ? "true" : nothing
                    }
                    @click=${() => (this.selecionado = jogo.codigo)}
                    @keydown=${(evento: KeyboardEvent) =>
                      this.teclarNaLinha(evento, jogo.codigo)}
                  >
                    <td>${jogo.codigo}</td>
                    <td>${formatarPlacar(placar)}</td>
                    <td>${formatarTempo(placar)}</td>
                    <td>
                      ${golsNovos(this.lotes.anterior?.[jogo.codigo], placar)}
                    </td>
                    <td>${formatarPlacar(this.palpites[jogo.codigo])}</td>
                  </tr>
                `;
              },
            )}
          </tbody>
        </table>
        <div class="navegacao">
          <button
            type="button"
            class="anterior"
            ?disabled=${
              vizinhoVisivel(this.jogos, this.selecionado, -1) === undefined
            }
            @click=${() => this.andar(-1)}
          >
            <span aria-hidden="true">↑</span> Anterior
          </button>
          <button
            type="button"
            class="proximo"
            ?disabled=${
              vizinhoVisivel(this.jogos, this.selecionado, 1) === undefined
            }
            @click=${() => this.andar(1)}
          >
            <span aria-hidden="true">↓</span> Próximo
          </button>
        </div>
        <button type="button" class="pausa" @click=${this.alternarPausa}>
          ${this.pausado ? ROTULOS.retomar : ROTULOS.pausar}
        </button>
        <!-- A escolha vai ao servidor num pedido à parte, e a conexão
             continua: a lista guarda o valor dela, fora do @state(). -->
        <label
          >Frequência
          <select
            class="frequencia"
            @change=${(evento: Event) =>
              pedirFrequencia(
                Number((evento.currentTarget as HTMLSelectElement).value),
              )}
          >
            ${FREQUENCIAS.map(
              (segundos) =>
                html`<option value=${segundos}>${`${segundos} s`}</option>`,
            )}
          </select></label
        >
        <section class="bolao" aria-label="Bolão">
          ${JOGOS.map(
            ({ codigo }) => html`
              <div>
                ${codigo}
                ${(["mandante", "visitante"] as const).map(
                  (lado) => html`
                    <input
                      type="number"
                      min="0"
                      aria-label=${`${codigo}: gols do ${lado}`}
                      .value=${live(String(this.palpites[codigo][lado]))}
                      @input=${(evento: InputEvent) =>
                        this.editarPalpite(
                          codigo,
                          lado,
                          evento.currentTarget as HTMLInputElement,
                        )}
                    />
                  `,
                )}
                <output
                  >${`${pontosDoBolao(
                    this.palpites[codigo],
                    this.lotes.atual?.[codigo],
                  )} pontos`}</output
                >
              </div>
            `,
          )}
          <output class="total">${`Total: ${total} pontos`}</output>
        </section>
        <section class="detalhe">
          <p class="detalhe-jogo">
            ${jogoSelecionado?.codigo ?? MENSAGENS.semJogo}
          </p>
          ${
            jogoSelecionado
              ? html`
                  <dl>
                    <dt>Placar</dt>
                    <dd>${formatarPlacar(placarSelecionado)}</dd>
                    <dt>Tempo</dt>
                    <dd>${formatarTempo(placarSelecionado)}</dd>
                    <dt>Gols novos</dt>
                    <dd>
                      ${golsNovos(
                        this.lotes.anterior?.[jogoSelecionado.codigo],
                        placarSelecionado,
                      )}
                    </dd>
                    <dt>Palpite</dt>
                    <dd>
                      ${formatarPlacar(this.palpites[jogoSelecionado.codigo])}
                    </dd>
                  </dl>
                `
              : nothing
          }
        </section>
      </section>
    `;
  }
}

customElements.define("painel-de-placares", PainelDePlacares);

hospedar((conteiner) => {
  const painel = document.createElement("painel-de-placares");
  conteiner.append(painel);
  return () => painel.remove();
});
