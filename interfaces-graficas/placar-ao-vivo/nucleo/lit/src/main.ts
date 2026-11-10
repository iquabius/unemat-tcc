import { LitElement, html, nothing } from "lit";
import { state } from "lit/decorators.js";
import {
  JOGOS,
  MENSAGENS,
  URL_DOS_PLACARES,
  iniciarRelogio,
  lerLote,
  formatarAtualizacao,
  formatarPlacar,
  formatarTempo,
  golsNovos,
  noPalpite,
  type Lote,
} from "../../../dominio";
import { hospedar } from "../../../../pagina";
import "../../../estilo.css";

class PainelDePlacares extends LitElement {
  // Estado da tela: alterá-lo agenda o render() de novo. A pausa; os dois
  // últimos lotes, que mudam juntos: o atual dá o placar, o anterior, os
  // gols novos; a hora em que o último chegou e a do último tique do
  // relógio. É a estrutura do React (contrato.md): a tela mostra a pausa,
  // e não a conexão.
  @state() private pausado = false;
  @state() private lotes: { anterior?: Lote; atual?: Lote } = {};
  @state() private chegada?: number;
  @state() private agora = Date.now();

  // Estado da coordenação: a conexão aberta, nenhuma em pausa, e o
  // relógio, que vive com o painel, e não com a conexão.
  private conexao?: EventSource;
  private pararRelogio?: () => void;

  // Sem shadow DOM, como o Web Component, para o estilo.css valer.
  protected override createRenderRoot() {
    return this;
  }

  override connectedCallback() {
    super.connectedCallback();
    if (!this.pausado) this.conectar();
    this.pararRelogio = iniciarRelogio(() => (this.agora = Date.now()));
  }

  // Sem isto, o servidor continua mandando lotes, e o relógio continua
  // batendo, para um painel fora da página.
  override disconnectedCallback() {
    super.disconnectedCallback();
    this.conexao?.close();
    this.pararRelogio?.();
  }

  private conectar() {
    this.conexao = new EventSource(URL_DOS_PLACARES);
    this.conexao.addEventListener("message", (mensagem) =>
      this.receber(lerLote(mensagem)),
    );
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
  }

  // A hora de agora muda a cada lote e a cada tique: o mesmo texto da
  // atualização muda pelos dois.
  private receber(lote: Lote) {
    this.lotes = { anterior: this.lotes.atual, atual: lote };
    this.chegada = Date.now();
    this.agora = this.chegada;
  }

  override render() {
    const situacao = this.pausado
      ? MENSAGENS.pausado
      : this.lotes.atual
        ? ""
        : MENSAGENS.aguardando;

    return html`
      <section class="painel">
        <p class="situacao" role="status">${situacao}</p>
        <p class="atualizacao">
          ${formatarAtualizacao(this.chegada, this.agora)}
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
            ${JOGOS.map((jogo) => {
              const placar = this.lotes.atual?.[jogo.codigo];
              return html`
                <tr class=${noPalpite(jogo, placar) ? "alerta" : nothing}>
                  <td>${jogo.codigo}</td>
                  <td>${formatarPlacar(placar)}</td>
                  <td>${formatarTempo(placar)}</td>
                  <td>
                    ${golsNovos(this.lotes.anterior?.[jogo.codigo], placar)}
                  </td>
                  <td>${formatarPlacar(jogo.palpite)}</td>
                </tr>
              `;
            })}
          </tbody>
        </table>
        <button type="button" class="pausa" @click=${this.alternarPausa}>
          ${this.pausado ? "Retomar" : "Pausar"}
        </button>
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
