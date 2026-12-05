import { Effect, Fiber, Queue, Scheduler, Stream } from "effect";
import {
  DURACAO_DA_QUARENTENA,
  DURACAO_DA_SESSAO,
  FALHAS_ATE_A_QUARENTENA,
  MENSAGENS,
  autenticar,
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

// Os eventos que a orquestração espera, na ordem em que chegam.
type Evento = "entrar" | "sair";

// O relógio do domínio como fluxo: começa quando o fluxo começa e para
// quando ele termina ou é interrompido.
const tiques = Stream.callback<void>((fila) =>
  Effect.acquireRelease(
    Effect.sync(() => iniciarRelogio(() => Queue.offerUnsafe(fila, undefined))),
    (parar) => Effect.sync(parar),
  ),
);

class PainelDeLogin extends HTMLElement {
  private nome!: HTMLInputElement;
  private senha!: HTMLInputElement;
  private entrar!: HTMLButtonElement;
  private situacao!: HTMLParagraphElement;
  private relogio!: HTMLParagraphElement;
  private sair!: HTMLButtonElement;

  // A orquestração, do connectedCallback ao disconnectedCallback.
  private fiber?: Fiber.Fiber<never>;

  connectedCallback() {
    this.innerHTML = modelo;
    this.nome = this.querySelector('[name="nome"]')!;
    this.senha = this.querySelector('[name="senha"]')!;
    this.entrar = this.querySelector(".entrar")!;
    this.situacao = this.querySelector(".situacao")!;
    this.relogio = this.querySelector(".relogio")!;
    this.sair = this.querySelector(".sair")!;
    this.situacao.textContent = MENSAGENS.desconectado;

    // No navegador, o agendador padrão do Effect cede por setTimeout(0), que o
    // relógio falso do teste de conformidade captura, e o fiber só andaria
    // quando o teste avança o relógio; o modo "sync" cede por microtarefa.
    this.fiber = Effect.runFork(this.orquestrar(), {
      scheduler: new Scheduler.MixedScheduler("sync"),
    });
  }

  // Sem isto, a tentativa e o relógio continuam fora da página:
  // interromper o fiber fecha o escopo dele, com os ouvintes.
  disconnectedCallback() {
    if (this.fiber) Effect.runFork(Fiber.interrupt(this.fiber));
  }

  private orquestrar() {
    const painel = this;
    return Effect.scoped(
      Effect.gen(function* () {
        let restantes = 0;

        // A edição dos campos vale em qualquer momento, fora da ordem da
        // sessão.
        yield* Effect.forkScoped(
          Stream.runForEach(
            Stream.merge(
              Stream.fromEventListener<Event>(painel.nome, "input"),
              Stream.fromEventListener<Event>(painel.senha, "input"),
            ),
            () => Effect.sync(() => painel.habilitarEntrar(restantes > 0)),
          ),
        );

        const eventos = yield* Stream.toQueue(
          Stream.mergeAll(
            [
              Stream.fromEventListener<MouseEvent>(painel.entrar, "click").pipe(
                Stream.map((): Evento => "entrar"),
              ),
              Stream.fromEventListener<MouseEvent>(painel.sair, "click").pipe(
                Stream.map((): Evento => "sair"),
              ),
            ],
            { concurrency: "unbounded" },
          ),
          { capacity: "unbounded" },
        );
        const proximo = Queue.take(eventos).pipe(Effect.orDie);
        // Fora da sessão, o Sair está escondido.
        const proximoEntrar = Effect.gen(function* () {
          while ((yield* proximo) !== "entrar");
          return "entrar" as const;
        });

        let falhas = 0;
        yield* proximoEntrar;
        for (;;) {
          painel.situacao.textContent = MENSAGENS.conectando;
          const nome = painel.nome.value;
          const senha = painel.senha.value;
          const resposta = yield* Effect.raceFirst(
            Effect.promise((sinal) => autenticar(nome, senha, sinal)),
            proximoEntrar,
          );
          if (resposta === "entrar") continue;
          if (!resposta) {
            falhas += 1;
            if (falhas < FALHAS_ATE_A_QUARENTENA) {
              painel.situacao.textContent = MENSAGENS.falha;
            } else {
              restantes = DURACAO_DA_QUARENTENA;
              painel.situacao.textContent = mensagemDaQuarentena(restantes);
              painel.habilitarEntrar(true);
              yield* tiques.pipe(
                Stream.take(DURACAO_DA_QUARENTENA),
                Stream.runForEach(() =>
                  Effect.sync(() => {
                    restantes -= 1;
                    if (restantes > 0) {
                      painel.situacao.textContent =
                        mensagemDaQuarentena(restantes);
                    }
                  }),
                ),
              );
              falhas = 0;
              painel.situacao.textContent = MENSAGENS.desconectado;
              painel.habilitarEntrar(false);
            }
            yield* proximoEntrar;
            continue;
          }

          falhas = 0;
          painel.iniciarSessao();
          let segundos = 0;
          const fim = yield* Effect.raceFirst(
            tiques.pipe(
              Stream.take(DURACAO_DA_SESSAO),
              Stream.runForEach(() =>
                Effect.sync(() => {
                  segundos += 1;
                  painel.relogio.textContent = tempoDeSessao(segundos);
                }),
              ),
              Effect.as("expirou" as const),
            ),
            proximo,
          );
          if (fim === "entrar") {
            painel.pararSessao();
            continue;
          }
          painel.encerrarSessao();
          yield* proximoEntrar;
        }
      }),
    );
  }

  private habilitarEntrar(emQuarentena: boolean) {
    this.entrar.disabled = !podeEntrarEmQuarentena(
      this.nome.value,
      this.senha.value,
      emQuarentena,
    );
  }

  private iniciarSessao() {
    this.situacao.textContent = MENSAGENS.conectado;
    this.relogio.textContent = tempoDeSessao(0);
    this.relogio.hidden = false;
    this.sair.hidden = false;
  }

  // Sem mexer na situação: a tentativa nova escreve a dela, e a região
  // anunciada não recebe "Desconectado." antes de "Conectando…".
  private pararSessao() {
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
