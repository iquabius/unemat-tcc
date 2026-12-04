import { createEffect, createStore, onSettled, Show, snapshot } from "solid-js";
import { render } from "@solidjs/web";
import {
  AVISO_DE_SAIDA,
  CanalDaSessao,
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

type Situacao = keyof typeof MENSAGENS | "quarentena";

type Estado = {
  nome: string;
  senha: string;
  senhaVisivel: boolean;
  situacao: Situacao;
  segundos: number;
  falhas: number;
  restantes: number;
};

type Acao =
  | { tipo: "nome"; valor: string }
  | { tipo: "senha"; valor: string }
  | { tipo: "exibir" }
  | { tipo: "tentar" }
  | { tipo: "resposta"; valida: boolean }
  | { tipo: "tique" }
  | { tipo: "tiqueDaQuarentena" }
  | { tipo: "sair" }
  | { tipo: "avisoDeSaida" };

const INICIAL: Estado = {
  nome: "",
  senha: "",
  senhaVisivel: false,
  situacao: "desconectado",
  segundos: 0,
  falhas: 0,
  restantes: 0,
};

function reducer(estado: Estado, acao: Acao): Estado {
  switch (acao.tipo) {
    case "nome":
      return { ...estado, nome: acao.valor };
    case "senha":
      return { ...estado, senha: acao.valor };
    case "exibir":
      return { ...estado, senhaVisivel: !estado.senhaVisivel };
    case "tentar":
      // Zera aqui, e não no efeito, que roda depois da pintura: a sessão
      // nova mostraria por um quadro o tempo da anterior.
      return {
        ...estado,
        senhaVisivel: false,
        situacao: "conectando",
        segundos: 0,
      };
    case "resposta": {
      const falhas = acao.valida ? 0 : estado.falhas + 1;
      return falhas >= FALHAS_ATE_A_QUARENTENA
        ? {
            ...estado,
            falhas,
            situacao: "quarentena",
            restantes: DURACAO_DA_QUARENTENA,
          }
        : { ...estado, falhas, situacao: acao.valida ? "conectado" : "falha" };
    }
    case "tique": {
      const segundos = estado.segundos + 1;
      return segundos >= DURACAO_DA_SESSAO
        ? { ...estado, situacao: "desconectado" }
        : { ...estado, segundos };
    }
    case "tiqueDaQuarentena":
      // No último tique, as falhas voltam a zero.
      return estado.restantes > 1
        ? { ...estado, restantes: estado.restantes - 1 }
        : { ...estado, falhas: 0, situacao: "desconectado" };
    case "sair":
      return { ...estado, situacao: "desconectado" };
    case "avisoDeSaida":
      // O aviso encerra só a sessão em andamento: a tentativa e a falha
      // ficam como estão.
      return estado.situacao === "conectado"
        ? { ...estado, situacao: "encerradaNoutraAba" }
        : estado;
  }
}

function PainelDeLogin() {
  // O setter troca o primeiro nível pelo objeto que o reducer devolve e
  // notifica só as chaves que mudaram; a chave que o objeto omitisse sairia
  // do store. O store começa de uma cópia: o do próprio INICIAL voltaria,
  // com o estado da tela anterior, na volta à página.
  const [estado, setEstado] = createStore({ ...INICIAL });
  const despachar = (acao: Acao) =>
    setEstado(() => reducer(snapshot(estado), acao));
  let controlador: AbortController | undefined;

  // O relógio vive enquanto a situação for "conectado": qualquer outra
  // situação, inclusive uma tentativa nova, e a saída da página o param
  // pela limpeza que o efeito devolve.
  createEffect(
    () => estado.situacao,
    (atual) => {
      if (atual !== "conectado") return;
      return iniciarRelogio(() => despachar({ tipo: "tique" }));
    },
  );

  // O relógio da quarentena vive enquanto a situação for "quarentena", como
  // o da sessão.
  createEffect(
    () => estado.situacao,
    (atual) => {
      if (atual !== "quarentena") return;
      return iniciarRelogio(() => despachar({ tipo: "tiqueDaQuarentena" }));
    },
  );

  // Sem isto, a tentativa continua fora da página.
  onSettled(() => () => controlador?.abort());

  // O canal do aviso às outras abas vive com a tela.
  let canal: CanalDaSessao | undefined;
  onSettled(() => {
    const aberto = new CanalDaSessao();
    canal = aberto;
    aberto.addEventListener("message", (evento) => {
      if (evento.data === AVISO_DE_SAIDA) despachar({ tipo: "avisoDeSaida" });
    });
    return () => aberto.close();
  });

  function tentar() {
    controlador?.abort();
    const atual = new AbortController();
    controlador = atual;
    despachar({ tipo: "tentar" });
    autenticar(estado.nome, estado.senha, atual.signal).then(
      (valida) => despachar({ tipo: "resposta", valida }),
      ignorarCancelamento,
    );
  }

  return (
    <section class="painel">
      <label>
        Nome{" "}
        <input
          name="nome"
          autocomplete="username"
          value={estado.nome}
          onInput={(e) =>
            despachar({ tipo: "nome", valor: e.currentTarget.value })
          }
        />
      </label>
      <div class="senha">
        <label>
          Senha{" "}
          <input
            name="senha"
            type={estado.senhaVisivel ? "text" : "password"}
            autocomplete="current-password"
            value={estado.senha}
            onInput={(e) =>
              despachar({ tipo: "senha", valor: e.currentTarget.value })
            }
          />
        </label>
        <button
          type="button"
          class="exibir"
          role="switch"
          aria-checked={estado.senhaVisivel ? "true" : "false"}
          aria-label="Exibir senha"
          onClick={() => despachar({ tipo: "exibir" })}
        >
          Exibir
        </button>
      </div>
      <button
        type="button"
        class="entrar"
        disabled={
          !podeEntrarEmQuarentena(
            estado.nome,
            estado.senha,
            estado.situacao === "quarentena",
          )
        }
        onClick={tentar}
      >
        Entrar
      </button>
      <p class="situacao" role="status">
        {estado.situacao === "quarentena"
          ? mensagemDaQuarentena(estado.restantes)
          : MENSAGENS[estado.situacao]}
      </p>
      <Show when={estado.situacao === "conectado"}>
        <p class="relogio">{tempoDeSessao(estado.segundos)}</p>
        <button
          type="button"
          class="sair"
          onClick={() => {
            despachar({ tipo: "sair" });
            canal?.postMessage(AVISO_DE_SAIDA);
          }}
        >
          Sair
        </button>
      </Show>
    </section>
  );
}

hospedar((conteiner) => render(() => <PainelDeLogin />, conteiner));
