import { LitElement, html, nothing } from "lit";
import { state } from "lit/decorators.js";
import {
  AVISO_DE_SAIDA,
  CanalDaSessao,
  DURACAO_DA_QUARENTENA,
  DURACAO_DA_SESSAO,
  FALHAS_ATE_A_QUARENTENA,
  MENSAGENS,
  autenticar,
  guardarNomeLembrado,
  ignorarCancelamento,
  iniciarRelogio,
  lerNomeLembrado,
  mensagemDaQuarentena,
  podeEntrarEmQuarentena,
  tempoDeSessao,
} from "../../../dominio";
import { hospedar } from "../../../../pagina";
import "../../../estilo.css";

type Situacao = keyof typeof MENSAGENS | "quarentena";

class PainelDeLogin extends LitElement {
  // Estado da tela: alterá-lo agenda o render() de novo. O que se digitou,
  // que habilita o Entrar; a situação, cuja chave "conectado" é a sessão
  // aberta, na estrutura do React (contrato.md); e os segundos da sessão,
  // que o Web Component guarda como estado da coordenação e que entram
  // aqui porque a tela mostra o tempo de sessão.
  @state() private nome = lerNomeLembrado();
  @state() private senha = "";
  @state() private lembrar = Boolean(this.nome);
  @state() private senhaVisivel = false;
  @state() private situacao: Situacao = "desconectado";
  @state() private segundos = 0;
  // Os segundos que faltam da quarentena, que a tela mostra.
  @state() private restantes = 0;

  // Estado da coordenação: a tentativa em andamento, o relógio da sessão,
  // o canal do aviso às outras abas, as falhas seguidas e o relógio da
  // quarentena.
  private controlador?: AbortController;
  private pararRelogio?: () => void;
  private canal?: CanalDaSessao;
  private falhas = 0;
  private pararQuarentena?: () => void;

  // Sem shadow DOM, como o Web Component, para o estilo.css valer.
  protected override createRenderRoot() {
    return this;
  }

  override connectedCallback() {
    super.connectedCallback();
    this.canal = new CanalDaSessao();
    this.canal.addEventListener("message", (evento) => {
      if (evento.data === AVISO_DE_SAIDA) this.encerrarPorOutraAba();
    });
  }

  // Sem isto, a tentativa, os relógios e o canal continuam fora da página.
  override disconnectedCallback() {
    super.disconnectedCallback();
    this.controlador?.abort();
    this.pararRelogio?.();
    this.pararQuarentena?.();
    this.canal?.close();
  }

  private marcarLembrar(marcada: boolean) {
    this.lembrar = marcada;
    if (!marcada) guardarNomeLembrado("");
  }

  private tentar() {
    this.senhaVisivel = false;
    this.controlador?.abort();
    this.pararRelogio?.();
    const controlador = new AbortController();
    this.controlador = controlador;
    this.situacao = "conectando";
    const nomeEnviado = this.nome;
    autenticar(nomeEnviado, this.senha, controlador.signal).then((valida) => {
      this.falhas = valida ? 0 : this.falhas + 1;
      if (valida) {
        if (this.lembrar) guardarNomeLembrado(nomeEnviado);
        this.iniciarSessao();
      } else if (this.falhas >= FALHAS_ATE_A_QUARENTENA)
        this.iniciarQuarentena();
      else this.situacao = "falha";
    }, ignorarCancelamento);
  }

  private iniciarQuarentena() {
    this.restantes = DURACAO_DA_QUARENTENA;
    this.situacao = "quarentena";
    this.pararQuarentena = iniciarRelogio(() => {
      this.restantes -= 1;
      if (this.restantes > 0) return;
      this.pararQuarentena!();
      this.falhas = 0;
      this.situacao = "desconectado";
    });
  }

  private iniciarSessao() {
    this.segundos = 0;
    this.situacao = "conectado";
    this.pararRelogio = iniciarRelogio(() => {
      this.segundos += 1;
      if (this.segundos >= DURACAO_DA_SESSAO) this.encerrarSessao();
    });
  }

  private encerrarSessao() {
    this.pararRelogio?.();
    this.situacao = "desconectado";
  }

  private sair() {
    this.encerrarSessao();
    this.canal!.postMessage(AVISO_DE_SAIDA);
  }

  // Só a sessão em andamento se encerra: a tentativa e a falha ficam como
  // estão.
  private encerrarPorOutraAba() {
    if (this.situacao !== "conectado") return;
    this.pararRelogio?.();
    this.situacao = "encerradaNoutraAba";
  }

  override render() {
    return html`
      <section class="painel">
        <label>
          Nome
          <input
            name="nome"
            autocomplete="username"
            .value=${this.nome}
            @input=${(evento: Event) =>
              (this.nome = (evento.target as HTMLInputElement).value)}
          />
        </label>
        <div class="senha">
          <label>
            Senha
            <input
              name="senha"
              type=${this.senhaVisivel ? "text" : "password"}
              autocomplete="current-password"
              @input=${(evento: Event) =>
                (this.senha = (evento.target as HTMLInputElement).value)}
            />
          </label>
          <button
            type="button"
            class="exibir"
            role="switch"
            aria-checked=${this.senhaVisivel}
            aria-label="Exibir senha"
            @click=${() => (this.senhaVisivel = !this.senhaVisivel)}
          >
            Exibir
          </button>
        </div>
        <label class="lembrar"
          ><input
            type="checkbox"
            name="lembrar"
            .checked=${this.lembrar}
            @change=${(evento: Event) =>
              this.marcarLembrar((evento.target as HTMLInputElement).checked)}
          />
          Lembrar meu nome</label
        >
        <button
          type="button"
          class="entrar"
          ?disabled=${!podeEntrarEmQuarentena(
            this.nome,
            this.senha,
            this.situacao === "quarentena",
          )}
          @click=${this.tentar}
        >
          Entrar
        </button>
        <p class="situacao" role="status">
          ${
            this.situacao === "quarentena"
              ? mensagemDaQuarentena(this.restantes)
              : MENSAGENS[this.situacao]
          }
        </p>
        ${
          this.situacao === "conectado"
            ? html`
                <p class="relogio">${tempoDeSessao(this.segundos)}</p>
                <button type="button" class="sair" @click=${this.sair}>
                  Sair
                </button>
              `
            : nothing
        }
      </section>
    `;
  }
}

customElements.define("painel-de-login", PainelDeLogin);

hospedar((conteiner) => {
  const painel = document.createElement("painel-de-login");
  conteiner.append(painel);
  return () => painel.remove();
});
