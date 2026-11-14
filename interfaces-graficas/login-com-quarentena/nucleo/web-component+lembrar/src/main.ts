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

const modelo = /* HTML */ `
  <section class="painel">
    <label>Nome <input name="nome" autocomplete="username" /></label>
    <div class="senha">
      <label>
        Senha
        <input name="senha" type="password" autocomplete="current-password" />
      </label>
      <button
        type="button"
        class="exibir"
        role="switch"
        aria-checked="false"
        aria-label="Exibir senha"
      >
        Exibir
      </button>
    </div>
    <label class="lembrar"
      ><input type="checkbox" name="lembrar" /> Lembrar meu nome</label
    >
    <button type="button" class="entrar" disabled>Entrar</button>
    <p class="situacao" role="status"></p>
    <p class="relogio" hidden></p>
    <button type="button" class="sair" hidden>Sair</button>
  </section>
`;

class PainelDeLogin extends HTMLElement {
  private nome!: HTMLInputElement;
  private senha!: HTMLInputElement;
  private lembrar!: HTMLInputElement;
  private exibir!: HTMLButtonElement;
  private entrar!: HTMLButtonElement;
  private situacao!: HTMLParagraphElement;
  private relogio!: HTMLParagraphElement;
  private sair!: HTMLButtonElement;

  // Estado da coordenação: a tentativa em andamento, o relógio da sessão e
  // o canal do aviso às outras abas.
  private controlador?: AbortController;
  private canal?: CanalDaSessao;
  private pararRelogio?: () => void;
  private segundos = 0;

  connectedCallback() {
    this.innerHTML = modelo;
    this.nome = this.querySelector('[name="nome"]')!;
    this.senha = this.querySelector('[name="senha"]')!;
    this.exibir = this.querySelector(".exibir")!;
    this.entrar = this.querySelector(".entrar")!;
    this.situacao = this.querySelector(".situacao")!;
    this.relogio = this.querySelector(".relogio")!;
    this.sair = this.querySelector(".sair")!;

    this.lembrar = this.querySelector('[name="lembrar"]')!;
    this.nome.value = lerNomeLembrado();
    this.lembrar.checked = Boolean(this.nome.value);
    this.lembrar.addEventListener("change", () => {
      if (!this.lembrar.checked) guardarNomeLembrado("");
    });

    this.nome.addEventListener("input", () => this.habilitarEntrar());
    this.senha.addEventListener("input", () => this.habilitarEntrar());
    this.exibir.addEventListener("click", () =>
      this.mostrarSenha(this.senha.type === "password"),
    );
    this.entrar.addEventListener("click", () => this.tentar());
    this.sair.addEventListener("click", () => {
      this.encerrarSessao();
      this.canal!.postMessage(AVISO_DE_SAIDA);
    });
    this.situacao.textContent = MENSAGENS.desconectado;

    this.canal = new CanalDaSessao();
    this.canal.addEventListener("message", (evento) => {
      if (evento.data === AVISO_DE_SAIDA) this.encerrarPorOutraAba();
    });
  }

  // Sem isto, a tentativa, o relógio e o canal continuam fora da página.
  disconnectedCallback() {
    this.controlador?.abort();
    this.pararRelogio?.();
    this.canal?.close();
  }

  private habilitarEntrar() {
    this.entrar.disabled = !podeEntrar(this.nome.value, this.senha.value);
  }

  // A senha visível fica no type do campo e no aria-checked do Exibir.
  private mostrarSenha(visivel: boolean) {
    this.senha.type = visivel ? "text" : "password";
    this.exibir.setAttribute("aria-checked", String(visivel));
  }

  private tentar() {
    this.mostrarSenha(false);
    this.controlador?.abort();
    this.pararSessao();
    const controlador = new AbortController();
    this.controlador = controlador;
    this.situacao.textContent = MENSAGENS.conectando;
    const nomeEnviado = this.nome.value;
    autenticar(nomeEnviado, this.senha.value, controlador.signal).then(
      (valida) => {
        if (valida) {
          if (this.lembrar.checked) guardarNomeLembrado(nomeEnviado);
          this.iniciarSessao();
        } else this.situacao.textContent = MENSAGENS.falha;
      },
      ignorarCancelamento,
    );
  }

  private iniciarSessao() {
    this.segundos = 0;
    this.situacao.textContent = MENSAGENS.conectado;
    this.relogio.textContent = tempoDeSessao(0);
    this.relogio.hidden = false;
    this.sair.hidden = false;
    this.pararRelogio = iniciarRelogio(() => {
      this.segundos += 1;
      if (this.segundos >= DURACAO_DA_SESSAO) this.encerrarSessao();
      else this.relogio.textContent = tempoDeSessao(this.segundos);
    });
  }

  // Sem mexer na situação: a tentativa nova escreve a dela, e a região
  // anunciada não recebe "Desconectado." antes de "Conectando…".
  private pararSessao() {
    this.pararRelogio?.();
    this.relogio.hidden = true;
    this.sair.hidden = true;
  }

  private encerrarSessao() {
    this.pararSessao();
    this.situacao.textContent = MENSAGENS.desconectado;
  }

  // Só a sessão em andamento se encerra: sem ela, o Sair está escondido,
  // e a tentativa e a falha ficam como estão.
  private encerrarPorOutraAba() {
    if (this.sair.hidden) return;
    this.pararSessao();
    this.situacao.textContent = MENSAGENS.encerradaNoutraAba;
  }
}

customElements.define("painel-de-login", PainelDeLogin);

hospedar((conteiner) => {
  const painel = document.createElement("painel-de-login");
  conteiner.append(painel);
  return () => painel.remove();
});
