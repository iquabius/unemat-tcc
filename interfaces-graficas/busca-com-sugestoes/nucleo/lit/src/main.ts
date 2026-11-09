import { LitElement, html, nothing } from "lit";
import { state } from "lit/decorators.js";
import {
  MENSAGENS,
  MINIMO_DE_LETRAS,
  buscarCidades,
  foiCancelada,
  rotulo,
  type Cidade,
} from "../../../dominio";
import { hospedar } from "../../../../pagina";
import "../../../estilo.css";

type Estado =
  | { tipo: "vazio" }
  | { tipo: "buscando" }
  | { tipo: "sugestoes"; cidades: Cidade[] }
  | { tipo: "nenhuma" }
  | { tipo: "falha" };

const MENSAGEM_DO_ESTADO: Partial<Record<Estado["tipo"], string>> = {
  buscando: MENSAGENS.buscando,
  nenhuma: MENSAGENS.nenhuma,
  falha: MENSAGENS.falha,
};

class BuscaDeDestino extends LitElement {
  // Estado da tela: alterá-lo agenda o render() de novo. O texto do campo,
  // a situação da busca, com as cidades sugeridas, e a cidade escolhida,
  // na estrutura do React (contrato.md).
  @state() private texto = "";
  @state() private estado: Estado = { tipo: "vazio" };
  @state() private escolha: string | null = null;

  // Estado da coordenação: a requisição em andamento e o último termo
  // buscado.
  private controlador?: AbortController;
  private ultimoTermo = "";

  // Sem shadow DOM, como o Web Component, para o estilo.css valer.
  protected override createRenderRoot() {
    return this;
  }

  // Sem isto, a requisição continua fora da página.
  override disconnectedCallback() {
    super.disconnectedCallback();
    this.cancelar();
  }

  private tratarDigitacao(evento: Event) {
    this.texto = (evento.target as HTMLInputElement).value;
    this.buscar(this.texto.trim());
  }

  private tratarTecla(evento: KeyboardEvent) {
    if (evento.key === "Escape") this.cancelar();
  }

  private buscar(termo: string) {
    if (termo === this.ultimoTermo) return;
    this.ultimoTermo = termo;
    this.controlador?.abort();
    if (termo.length < MINIMO_DE_LETRAS) {
      this.estado = { tipo: "vazio" };
      return;
    }

    const controlador = new AbortController();
    this.controlador = controlador;
    this.estado = { tipo: "buscando" };
    buscarCidades(termo, controlador.signal).then(
      (cidades) => {
        this.estado =
          cidades.length === 0
            ? { tipo: "nenhuma" }
            : { tipo: "sugestoes", cidades };
      },
      (erro) => {
        if (!foiCancelada(erro)) this.estado = { tipo: "falha" };
      },
    );
  }

  private cancelar() {
    this.controlador?.abort();
    this.estado = { tipo: "vazio" };
  }

  // Alterar o texto por código não dispara "input": nenhuma busca nova.
  private escolher(cidade: Cidade) {
    this.cancelar();
    this.texto = rotulo(cidade);
    this.escolha = rotulo(cidade);
  }

  override render() {
    const mensagem = MENSAGEM_DO_ESTADO[this.estado.tipo];

    return html`
      <section class="painel">
        <label>
          Cidade de destino
          <input
            name="destino"
            autocomplete="off"
            placeholder="Digite ao menos 2 letras"
            .value=${this.texto}
            @input=${this.tratarDigitacao}
            @keydown=${this.tratarTecla}
          />
        </label>
        <p class="situacao" role="status" ?hidden=${!mensagem}>${mensagem}</p>
        ${
          this.estado.tipo === "sugestoes"
            ? html`
                <ul class="sugestoes">
                  ${this.estado.cidades.map(
                    (cidade) => html`
                      <li>
                        <button
                          type="button"
                          @click=${() => this.escolher(cidade)}
                        >
                          ${rotulo(cidade)}
                        </button>
                      </li>
                    `,
                  )}
                </ul>
              `
            : nothing
        }
        ${
          this.escolha
            ? html`<p class="escolha">Destino: ${this.escolha}</p>`
            : nothing
        }
      </section>
    `;
  }
}

customElements.define("busca-de-destino", BuscaDeDestino);

hospedar((conteiner) => {
  const busca = document.createElement("busca-de-destino");
  conteiner.append(busca);
  return () => busca.remove();
});
