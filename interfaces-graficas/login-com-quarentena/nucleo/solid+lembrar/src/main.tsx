import { createEffect, createSignal, onCleanup, Show } from "solid-js";
import { render } from "solid-js/web";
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

function PainelDeLogin() {
  const [nome, setNome] = createSignal(lerNomeLembrado());
  const [senha, setSenha] = createSignal("");
  const [lembrar, setLembrar] = createSignal(Boolean(nome()));
  const [senhaVisivel, setSenhaVisivel] = createSignal(false);
  const [situacao, setSituacao] = createSignal<Situacao>("desconectado");
  const [segundos, setSegundos] = createSignal(0);
  let controlador: AbortController | undefined;

  // O relógio vive enquanto a situação for "conectado": qualquer outra
  // situação, inclusive uma tentativa nova, e a saída da página o param
  // pela limpeza.
  createEffect(() => {
    if (situacao() !== "conectado") return;
    setSegundos(0);
    let decorridos = 0;
    onCleanup(
      iniciarRelogio(() => {
        decorridos += 1;
        if (decorridos >= DURACAO_DA_SESSAO) setSituacao("desconectado");
        else setSegundos(decorridos);
      }),
    );
  });

  // Sem isto, a tentativa continua fora da página.
  onCleanup(() => controlador?.abort());

  // O canal do aviso às outras abas vive com a tela. O aviso encerra só a
  // sessão em andamento: a tentativa e a falha ficam como estão.
  const canal = new CanalDaSessao();
  canal.addEventListener("message", (evento) => {
    if (evento.data === AVISO_DE_SAIDA && situacao() === "conectado")
      setSituacao("encerradaNoutraAba");
  });
  onCleanup(() => canal.close());

  function tentar() {
    setSenhaVisivel(false);
    controlador?.abort();
    const atual = new AbortController();
    controlador = atual;
    setSituacao("conectando");
    const nomeEnviado = nome();
    autenticar(nomeEnviado, senha(), atual.signal).then((valida) => {
      if (valida && lembrar()) guardarNomeLembrado(nomeEnviado);
      setSituacao(valida ? "conectado" : "falha");
    }, ignorarCancelamento);
  }

  return (
    <section class="painel">
      <label>
        Nome{" "}
        <input
          name="nome"
          autocomplete="username"
          value={nome()}
          onInput={(e) => setNome(e.currentTarget.value)}
        />
      </label>
      <div class="senha">
        <label>
          Senha{" "}
          <input
            name="senha"
            type={senhaVisivel() ? "text" : "password"}
            autocomplete="current-password"
            value={senha()}
            onInput={(e) => setSenha(e.currentTarget.value)}
          />
        </label>
        <button
          type="button"
          class="exibir"
          role="switch"
          aria-checked={senhaVisivel()}
          aria-label="Exibir senha"
          onClick={() => setSenhaVisivel(!senhaVisivel())}
        >
          Exibir
        </button>
      </div>
      <label class="lembrar">
        <input
          type="checkbox"
          name="lembrar"
          checked={lembrar()}
          onChange={(e) => {
            setLembrar(e.currentTarget.checked);
            if (!lembrar()) guardarNomeLembrado("");
          }}
        />{" "}
        Lembrar meu nome
      </label>
      <button
        type="button"
        class="entrar"
        disabled={!podeEntrar(nome(), senha())}
        onClick={tentar}
      >
        Entrar
      </button>
      <p class="situacao" role="status">
        {MENSAGENS[situacao()]}
      </p>
      <Show when={situacao() === "conectado"}>
        <p class="relogio">{tempoDeSessao(segundos())}</p>
        <button
          type="button"
          class="sair"
          onClick={() => {
            setSituacao("desconectado");
            canal.postMessage(AVISO_DE_SAIDA);
          }}
        >
          Sair
        </button>
      </Show>
    </section>
  );
}

hospedar((conteiner) => render(() => <PainelDeLogin />, conteiner));
