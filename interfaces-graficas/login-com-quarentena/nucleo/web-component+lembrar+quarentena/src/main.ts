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

  // Estado da coordenação: a tentativa em andamento, o relógio da sessão,
  // o canal do aviso às outras abas, as falhas seguidas e o relógio da
  // quarentena, com os segundos que faltam.
  private controlador?: AbortController;
  private canal?: CanalDaSessao;
  private pararRelogio?: () => void;
  private segundos = 0;
  private falhas = 0;
  private pararQuarentena?: () => void;
  private restantes = 0;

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

  // Sem isto, a tentativa, os relógios e o canal continuam fora da página.
  disconnectedCallback() {
    this.controlador?.abort();
    this.pararRelogio?.();
    this.pararQuarentena?.();
    this.canal?.close();
  }

  private habilitarEntrar() {
    this.entrar.disabled = !podeEntrarEmQuarentena(
      this.nome.value,
      this.senha.value,
      this.restantes > 0,
    );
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
          this.falhas = 0;
          if (this.lembrar.checked) guardarNomeLembrado(nomeEnviado);
          this.iniciarSessao();
        } else {
          this.falhas += 1;
          if (this.falhas >= FALHAS_ATE_A_QUARENTENA) this.iniciarQuarentena();
          else this.situacao.textContent = MENSAGENS.falha;
        }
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

  private iniciarQuarentena() {
    this.restantes = DURACAO_DA_QUARENTENA;
    this.situacao.textContent = mensagemDaQuarentena(this.restantes);
    this.pararQuarentena = iniciarRelogio(() => {
      this.restantes -= 1;
      if (this.restantes > 0) {
        this.situacao.textContent = mensagemDaQuarentena(this.restantes);
        return;
      }
      this.pararQuarentena!();
      this.falhas = 0;
      this.situacao.textContent = MENSAGENS.desconectado;
      this.habilitarEntrar();
    });
    this.habilitarEntrar();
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
