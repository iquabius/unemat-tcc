import { LitElement, html, nothing } from "lit";
import { state } from "lit/decorators.js";
import {
  MENSAGENS,
  TIPOS_DE_VIAGEM,
  confirmacaoDaReserva,
  diasEntreDatas,
  enviarReserva,
  erroDaData,
  erroDaOrdem,
  erroDosDias,
  foiCancelado,
  hoje,
  parsearData,
  somarDias,
  voltaPelosDias,
  type TipoDeViagem,
} from "../../../dominio";
import { hospedar } from "../../../../pagina";
import "../../../estilo.css";

class ReservaDePassagem extends LitElement {
  // Estado da tela: alterá-lo agenda o render() de novo.
  @state() private tipo: TipoDeViagem = TIPOS_DE_VIAGEM.ida;
  @state() private ida = hoje();
  @state() private volta = hoje();
  @state() private dias = "0";
  @state() private situacao = "";

  // Estado da coordenação: o envio em andamento, que ignora o reenvio.
  private controlador?: AbortController;

  // Sem shadow DOM, como o Web Component, para o estilo.css valer.
  protected override createRenderRoot() {
    return this;
  }

  // Sem isto, o envio continua fora da página.
  override disconnectedCallback() {
    super.disconnectedCallback();
    this.controlador?.abort();
  }

  // O clique durante o envio é ignorado; editar não cancela o envio, e a
  // confirmação é da reserva que saiu.
  private tratarEnvio(evento: SubmitEvent) {
    evento.preventDefault();
    if (this.controlador) return;
    const reserva = { tipo: this.tipo, ida: this.ida, volta: this.volta };
    const controlador = new AbortController();
    this.controlador = controlador;
    this.situacao = MENSAGENS.enviando;
    enviarReserva(reserva, controlador.signal)
      .then(
        () => (this.situacao = confirmacaoDaReserva(reserva)),
        (erro) => {
          if (!foiCancelado(erro)) this.situacao = MENSAGENS.falha;
        },
      )
      .finally(() => (this.controlador = undefined));
  }

  // Com as duas datas válidas, a ida que passa da volta empurra a volta
  // para o dia seguinte, se ele couber no formato.
  private tratarIda(evento: Event) {
    this.ida = (evento.target as HTMLInputElement).value;
    const dataDeIda = parsearData(this.ida);
    const dataDeVolta = parsearData(this.volta);
    const idaEVolta = this.tipo === TIPOS_DE_VIAGEM.idaEVolta;
    if (idaEVolta && dataDeIda && dataDeVolta && dataDeIda > dataDeVolta)
      this.volta = somarDias(dataDeIda, 1) ?? this.volta;
    this.recalcularDias();
  }

  // As datas em ordem dão os dias; as outras os deixam como estão.
  private recalcularDias() {
    if (this.tipo === TIPOS_DE_VIAGEM.idaEVolta)
      this.dias = diasEntreDatas(this.ida, this.volta) ?? this.dias;
  }

  private tratarTipo(evento: Event) {
    this.tipo = (evento.target as HTMLSelectElement).value as TipoDeViagem;
    this.recalcularDias();
  }

  private tratarVolta(evento: Event) {
    this.volta = (evento.target as HTMLInputElement).value;
    this.recalcularDias();
  }

  // Os dias válidos dão a volta; os inválidos a deixam como está.
  private tratarDias(evento: Event) {
    this.dias = (evento.target as HTMLInputElement).value;
    if (this.tipo === TIPOS_DE_VIAGEM.idaEVolta)
      this.volta = voltaPelosDias(this.ida, this.dias) ?? this.volta;
  }

  // Revalida o formulário inteiro a cada render(): mostra os erros e
  // habilita o botão só se não houver erro nenhum.
  override render() {
    const idaEVolta = this.tipo === TIPOS_DE_VIAGEM.idaEVolta;
    const erroIda = erroDaData(this.ida);
    const erroVolta = idaEVolta ? erroDaData(this.volta) : null;
    const erroOrdem = idaEVolta ? erroDaOrdem(this.ida, this.volta) : null;
    const erroNaVolta = erroVolta ?? erroOrdem;
    const erroDias = idaEVolta ? erroDosDias(this.ida, this.dias) : null;
    const temErro = [erroIda, erroVolta, erroOrdem, erroDias].some(Boolean);

    return html`
      <section class="painel">
        <form class="formulario" novalidate @submit=${this.tratarEnvio}>
          <label>
            Tipo de viagem
            <select name="tipo" @change=${this.tratarTipo}>
              <option value=${TIPOS_DE_VIAGEM.ida}>Só ida</option>
              <option value=${TIPOS_DE_VIAGEM.idaEVolta}>Ida e volta</option>
            </select>
          </label>

          <label>
            Data de ida
            <input
              name="ida"
              placeholder="DD/MM/AAAA"
              .value=${this.ida}
              aria-invalid=${erroIda ? "true" : "false"}
              @input=${this.tratarIda}
            />
          </label>
          ${erroIda ? html`<p class="erro">${erroIda}</p>` : nothing}

          <div class="volta-e-dias">
            <div>
              <label>
                Data de volta
                <input
                  name="volta"
                  placeholder="DD/MM/AAAA"
                  .value=${this.volta}
                  ?disabled=${!idaEVolta}
                  aria-invalid=${erroNaVolta ? "true" : "false"}
                  @input=${this.tratarVolta}
                />
              </label>
              ${
                erroNaVolta ? html`<p class="erro">${erroNaVolta}</p>` : nothing
              }
            </div>
            <div>
              <label>
                Dias
                <input
                  name="dias"
                  inputmode="numeric"
                  .value=${this.dias}
                  ?disabled=${!idaEVolta}
                  aria-invalid=${erroDias ? "true" : "false"}
                  aria-describedby=${erroDias ? "erro-dias" : nothing}
                  @input=${this.tratarDias}
                />
              </label>
              ${
                erroDias
                  ? html`<p id="erro-dias" class="erro">${erroDias}</p>`
                  : nothing
              }
            </div>
          </div>

          <button type="submit" ?disabled=${temErro}>Reservar</button>
        </form>
        <p class="situacao" role="status">${this.situacao}</p>
      </section>
    `;
  }
}

customElements.define("reserva-de-passagem", ReservaDePassagem);

hospedar((conteiner) => {
  const reserva = document.createElement("reserva-de-passagem");
  conteiner.append(reserva);
  return () => reserva.remove();
});
