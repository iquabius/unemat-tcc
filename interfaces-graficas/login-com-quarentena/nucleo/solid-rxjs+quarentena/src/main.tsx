import { createEffect, createStore, from, onSettled, Show } from "solid-js";
import { render } from "@solidjs/web";
import { BehaviorSubject, Observable, Subject, defer, scan } from "rxjs";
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
  registrarInscricao,
  tempoDeSessao,
} from "../../../dominio";
import { hospedar } from "../../../../pagina";
import "../../../estilo.css";

type Situacao = keyof typeof MENSAGENS | "quarentena";

type Estado = {
  nome: string;
  senha: string;
  situacao: Situacao;
  segundos: number;
  falhas: number;
  restantes: number;
};

type Acao =
  | { tipo: "nome"; valor: string }
  | { tipo: "senha"; valor: string }
  | { tipo: "tentar" }
  | { tipo: "resposta"; valida: boolean }
  | { tipo: "tique" }
  | { tipo: "tiqueDaQuarentena" }
  | { tipo: "sair" };

const INICIAL: Estado = {
  nome: "",
  senha: "",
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
    case "tentar":
      // Zera aqui, e não no efeito, que roda depois da pintura: a sessão
      // nova mostraria por um quadro o tempo da anterior.
      return {
        ...estado,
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
  }
}

// A ponte do fluxo de ações à tela: o scan acumula as ações pelo reducer, e
// o BehaviorSubject guarda o último estado, que o store derivado recebe pelo
// from. O scan só corre enquanto a tela está inscrita e recomeça do último
// estado numa inscrição nova; o from desinscreve ao sair da tela.
function criarLoja(inicial: Estado) {
  const acoes$ = new Subject<Acao>();
  const estado$ = new BehaviorSubject(inicial);
  const acumulado$ = defer(() =>
    acoes$.pipe(scan(reducer, estado$.getValue())),
  );
  return {
    despachar: (acao: Acao) => acoes$.next(acao),
    estado$: new Observable<Estado>((assinante) => {
      const inscricao = acumulado$.subscribe((estado) => estado$.next(estado));
      inscricao.add(estado$.subscribe(assinante));
      inscricao.add(registrarInscricao());
      return inscricao;
    }),
  };
}

function PainelDeLogin() {
  const loja = criarLoja(INICIAL);
  // O store derivado recebe cada estado que o fluxo emite e notifica só as
  // chaves que mudaram. O shallow troca os valores por referência, como o
  // setter do Solid com reducer: sem ele, o store encaixaria os objetos
  // aninhados que chegam do fluxo nos que já guarda.
  const [estado] = createStore<Estado>(() => from(loja.estado$), INICIAL, {
    shallow: true,
  });
  const despachar = loja.despachar;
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
      <label>
        Senha{" "}
        <input
          name="senha"
          type="password"
          autocomplete="current-password"
          value={estado.senha}
          onInput={(e) =>
            despachar({ tipo: "senha", valor: e.currentTarget.value })
          }
        />
      </label>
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
          onClick={() => despachar({ tipo: "sair" })}
        >
          Sair
        </button>
      </Show>
    </section>
  );
}

hospedar((conteiner) => render(() => <PainelDeLogin />, conteiner));
