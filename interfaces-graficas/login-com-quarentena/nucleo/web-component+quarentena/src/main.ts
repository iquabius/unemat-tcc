import {
  DURACAO_DA_QUARENTENA,
  DURACAO_DA_SESSAO,
  FALHAS_ATE_A_QUARENTENA,
  MENSAGENS,
  autenticar,
  ignorarCancelamento,
  iniciarRelogio,
  mensagemDaQuarentena,
  podeEntrarEmQuarentena,
  tempoDeSessao,
} from "../../../dominio";
import { hospedar } from "../../../../pagina";
import "../../../estilo.css";

const modelo = /* HTML */ `
  <section class="painel">
    <label>Nome <input name="nome" autocomplete="username" /></label>
    <label>
      Senha
      <input name="senha" type="password" autocomplete="current-password" />
    </label>
    <button type="button" class="entrar" disabled>Entrar</button>
    <p class="situacao" role="status"></p>
    <p class="relogio" hidden></p>
    <button type="button" class="sair" hidden>Sair</button>
  </section>
`;

class PainelDeLogin extends HTMLElement {
  private nome!: HTMLInputElement;
  private senha!: HTMLInputElement;
  private entrar!: HTMLButtonElement;
  private situacao!: HTMLParagraphElement;
  private relogio!: HTMLParagraphElement;
  private sair!: HTMLButtonElement;

  // Estado da coordenação: a tentativa em andamento, o relógio da sessão,
  // as falhas seguidas e o relógio da quarentena, com os segundos que
  // faltam.
  private controlador?: AbortController;
  private pararRelogio?: () => void;
  private segundos = 0;
  private falhas = 0;
  private pararQuarentena?: () => void;
  private restantes = 0;

  connectedCallback() {
    this.innerHTML = modelo;
    this.nome = this.querySelector('[name="nome"]')!;
    this.senha = this.querySelector('[name="senha"]')!;
    this.entrar = this.querySelector(".entrar")!;
    this.situacao = this.querySelector(".situacao")!;
    this.relogio = this.querySelector(".relogio")!;
    this.sair = this.querySelector(".sair")!;

    this.nome.addEventListener("input", () => this.habilitarEntrar());
    this.senha.addEventListener("input", () => this.habilitarEntrar());
    this.entrar.addEventListener("click", () => this.tentar());
    this.sair.addEventListener("click", () => this.encerrarSessao());
    this.situacao.textContent = MENSAGENS.desconectado;
  }

  // Sem isto, a tentativa e os relógios continuam fora da página.
  disconnectedCallback() {
    this.controlador?.abort();
    this.pararRelogio?.();
    this.pararQuarentena?.();
  }

  private habilitarEntrar() {
    this.entrar.disabled = !podeEntrarEmQuarentena(
      this.nome.value,
      this.senha.value,
      this.restantes > 0,
    );
  }

  private tentar() {
    this.controlador?.abort();
    this.pararSessao();
    const controlador = new AbortController();
    this.controlador = controlador;
    this.situacao.textContent = MENSAGENS.conectando;
    autenticar(this.nome.value, this.senha.value, controlador.signal).then(
      (valida) => {
        if (valida) {
          this.falhas = 0;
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
}

customElements.define("painel-de-login", PainelDeLogin);

hospedar((conteiner) => {
  const painel = document.createElement("painel-de-login");
  conteiner.append(painel);
  return () => painel.remove();
});
