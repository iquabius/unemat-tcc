import { LitElement, html, nothing } from "lit";
import { state } from "lit/decorators.js";
import {
  AVISO_DE_SAIDA,
  CanalDaSessao,
  DURACAO_DA_SESSAO,
  MENSAGENS,
  autenticar,
  guardarNomeLembrado,
  ignorarCancelamento,
  iniciarRelogio,
  lerNomeLembrado,
  podeEntrar,
  tempoDeSessao,
} from "../../../dominio";
import { hospedar } from "../../../../pagina";
import "../../../estilo.css";

type Situacao = keyof typeof MENSAGENS;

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

  // Estado da coordenação: a tentativa em andamento, o relógio da sessão e
  // o canal do aviso às outras abas.
  private controlador?: AbortController;
  private pararRelogio?: () => void;
  private canal?: CanalDaSessao;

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

  // Sem isto, a tentativa, o relógio e o canal continuam fora da página.
  override disconnectedCallback() {
    super.disconnectedCallback();
    this.controlador?.abort();
    this.pararRelogio?.();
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
      if (valida) {
        if (this.lembrar) guardarNomeLembrado(nomeEnviado);
        this.iniciarSessao();
      } else this.situacao = "falha";
    }, ignorarCancelamento);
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
          ?disabled=${!podeEntrar(this.nome, this.senha)}
          @click=${this.tentar}
        >
          Entrar
        </button>
        <p class="situacao" role="status">${MENSAGENS[this.situacao]}</p>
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
