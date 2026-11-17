import {
  MENSAGENS,
  TIPOS_DE_VIAGEM,
  confirmacaoDaReserva,
  enviarReserva,
  erroDaData,
  erroDaOrdem,
  foiCancelado,
  hoje,
  parsearData,
  somarDias,
  type TipoDeViagem,
} from "../../../dominio";
import { hospedar } from "../../../../pagina";
import "../../../estilo.css";

const modelo = /* HTML */ `
  <section class="painel">
    <form class="formulario" novalidate>
      <label>
        Tipo de viagem
        <select name="tipo">
          <option value="${TIPOS_DE_VIAGEM.ida}">Só ida</option>
          <option value="${TIPOS_DE_VIAGEM.idaEVolta}">Ida e volta</option>
        </select>
      </label>

      <label>
        Data de ida
        <input name="ida" placeholder="DD/MM/AAAA" />
      </label>
      <p class="erro" data-erro="ida" hidden></p>

      <label>
        Data de volta
        <input name="volta" placeholder="DD/MM/AAAA" disabled />
      </label>
      <p class="erro" data-erro="volta" hidden></p>

      <button type="submit">Reservar</button>
    </form>
    <p class="situacao" role="status"></p>
  </section>
`;

type Campo = "ida" | "volta";

class ReservaDePassagem extends HTMLElement {
  private formulario!: HTMLFormElement;
  private campos!: Record<Campo, HTMLInputElement>;
  private tipo!: HTMLSelectElement;
  private botaoDeReservar!: HTMLButtonElement;
  private situacao!: HTMLParagraphElement;

  // Estado da coordenação: o envio em andamento, que ignora o reenvio.
  private controlador?: AbortController;

  connectedCallback() {
    this.innerHTML = modelo;
    this.formulario = this.querySelector("form")!;
    this.tipo = this.querySelector("select")!;
    this.botaoDeReservar = this.querySelector("button")!;
    this.situacao = this.querySelector(".situacao")!;
    this.campos = {
      ida: this.campo("ida"),
      volta: this.campo("volta"),
    };

    this.campos.ida.value = hoje();
    this.campos.volta.value = hoje();

    this.campos.ida.addEventListener("input", () => this.tratarIda());
    this.campos.volta.addEventListener("input", () => this.validar());
    this.tipo.addEventListener("change", () => this.tratarMudancaDeTipo());
    this.formulario.addEventListener("submit", (evento) =>
      this.tratarEnvio(evento),
    );

    this.validar();
  }

  // Sem isto, o envio continua fora da página.
  disconnectedCallback() {
    this.controlador?.abort();
  }

  private campo(nome: Campo): HTMLInputElement {
    return this.querySelector(`input[name="${nome}"]`)!;
  }

  // Com as duas datas válidas, a ida que passa da volta empurra a volta
  // para o dia seguinte, se ele couber no formato.
  private tratarIda() {
    const { ida, volta } = this.campos;
    const dataDeIda = parsearData(ida.value);
    const dataDeVolta = parsearData(volta.value);
    if (!volta.disabled && dataDeIda && dataDeVolta && dataDeIda > dataDeVolta)
      volta.value = somarDias(dataDeIda, 1) ?? volta.value;
    this.validar();
  }

  private tratarMudancaDeTipo() {
    this.campos.volta.disabled = this.tipo.value !== TIPOS_DE_VIAGEM.idaEVolta;
    this.validar();
  }

  // O clique durante o envio é ignorado; editar não cancela o envio, e a
  // confirmação é da reserva que saiu.
  private tratarEnvio(evento: SubmitEvent) {
    evento.preventDefault();
    if (this.controlador) return;
    const reserva = {
      tipo: this.tipo.value as TipoDeViagem,
      ida: this.campos.ida.value,
      volta: this.campos.volta.value,
    };
    const controlador = new AbortController();
    this.controlador = controlador;
    this.situacao.textContent = MENSAGENS.enviando;
    enviarReserva(reserva, controlador.signal)
      .then(
        () => (this.situacao.textContent = confirmacaoDaReserva(reserva)),
        (erro) => {
          if (!foiCancelado(erro)) this.situacao.textContent = MENSAGENS.falha;
        },
      )
      .finally(() => (this.controlador = undefined));
  }

  // Revalida o formulário inteiro a cada evento: mostra os erros e habilita
  // o botão só se não houver erro nenhum.
  private validar() {
    const { ida, volta } = this.campos;
    const idaEVolta = !volta.disabled;
    const erroIda = erroDaData(ida.value);
    const erroVolta = idaEVolta ? erroDaData(volta.value) : null;
    const erroOrdem = idaEVolta ? erroDaOrdem(ida.value, volta.value) : null;

    this.mostrarErro("ida", erroIda);
    this.mostrarErro("volta", erroVolta ?? erroOrdem);
    this.botaoDeReservar.disabled = [erroIda, erroVolta, erroOrdem].some(
      Boolean,
    );
  }

  private mostrarErro(campo: Campo, erro: string | null) {
    const paragrafo = this.querySelector<HTMLParagraphElement>(
      `[data-erro="${campo}"]`,
    )!;
    this.campos[campo].setAttribute("aria-invalid", erro ? "true" : "false");
    paragrafo.textContent = erro ?? "";
    paragrafo.hidden = !erro;
  }
}

customElements.define("reserva-de-passagem", ReservaDePassagem);

hospedar((conteiner) => {
  const reserva = document.createElement("reserva-de-passagem");
  conteiner.append(reserva);
  return () => reserva.remove();
});
