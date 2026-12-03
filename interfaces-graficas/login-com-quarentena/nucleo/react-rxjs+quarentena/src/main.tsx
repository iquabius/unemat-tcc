import { useEffect, useRef, useState, useSyncExternalStore } from "react";
import { createRoot } from "react-dom/client";
import { BehaviorSubject, Subject, defer, scan } from "rxjs";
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
  registrarInscricao,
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

// A ponte do fluxo de ações à tela: o scan acumula as ações pelo reducer, e
// o BehaviorSubject guarda o último estado, que o useSyncExternalStore lê. O
// scan só corre enquanto a tela está inscrita e recomeça do último estado
// numa inscrição nova; a desinscrição do React, ao sair da tela, o desliga.
function criarLoja(inicial: Estado) {
  const acoes$ = new Subject<Acao>();
  const estado$ = new BehaviorSubject(inicial);
  const acumulado$ = defer(() =>
    acoes$.pipe(scan(reducer, estado$.getValue())),
  );
  return {
    despachar: (acao: Acao) => acoes$.next(acao),
    inscrever: (aoMudar: () => void) => {
      const inscricao = acumulado$.subscribe((estado) => {
        estado$.next(estado);
        aoMudar();
      });
      inscricao.add(registrarInscricao());
      return () => inscricao.unsubscribe();
    },
    ler: () => estado$.getValue(),
  };
}

function PainelDeLogin() {
  const [loja] = useState(() => criarLoja(INICIAL));
  const estado = useSyncExternalStore(loja.inscrever, loja.ler);
  const despachar = loja.despachar;
  const { nome, senha, senhaVisivel, situacao, segundos, restantes } = estado;
  const controlador = useRef<AbortController | null>(null);

  // O relógio vive enquanto a situação for "conectado": qualquer outra
  // situação, inclusive uma tentativa nova, e a saída da página o param
  // pela limpeza.
  useEffect(() => {
    if (situacao !== "conectado") return;
    return iniciarRelogio(() => despachar({ tipo: "tique" }));
  }, [situacao]);

  // O relógio da quarentena vive enquanto a situação for "quarentena", como
  // o da sessão.
  useEffect(() => {
    if (situacao !== "quarentena") return;
    return iniciarRelogio(() => despachar({ tipo: "tiqueDaQuarentena" }));
  }, [situacao]);

  // Sem isto, a tentativa continua fora da página.
  useEffect(() => () => controlador.current?.abort(), []);

  // O canal do aviso às outras abas vive com a tela.
  const canal = useRef<CanalDaSessao | null>(null);
  useEffect(() => {
    const aberto = new CanalDaSessao();
    canal.current = aberto;
    aberto.addEventListener("message", (evento) => {
      if (evento.data === AVISO_DE_SAIDA) despachar({ tipo: "avisoDeSaida" });
    });
    return () => aberto.close();
  }, []);

  function tentar() {
    controlador.current?.abort();
    const atual = new AbortController();
    controlador.current = atual;
    despachar({ tipo: "tentar" });
    autenticar(nome, senha, atual.signal).then(
      (valida) => despachar({ tipo: "resposta", valida }),
      ignorarCancelamento,
    );
  }

  return (
    <section className="painel">
      <label>
        Nome{" "}
        <input
          name="nome"
          autoComplete="username"
          value={nome}
          onChange={(e) => despachar({ tipo: "nome", valor: e.target.value })}
        />
      </label>
      <div className="senha">
        <label>
          Senha{" "}
          <input
            name="senha"
            type={senhaVisivel ? "text" : "password"}
            autoComplete="current-password"
            value={senha}
            onChange={(e) =>
              despachar({ tipo: "senha", valor: e.target.value })
            }
          />
        </label>
        <button
          type="button"
          className="exibir"
          role="switch"
          aria-checked={senhaVisivel}
          aria-label="Exibir senha"
          onClick={() => despachar({ tipo: "exibir" })}
        >
          Exibir
        </button>
      </div>
      <button
        type="button"
        className="entrar"
        disabled={
          !podeEntrarEmQuarentena(nome, senha, situacao === "quarentena")
        }
        onClick={tentar}
      >
        Entrar
      </button>
      <p className="situacao" role="status">
        {situacao === "quarentena"
          ? mensagemDaQuarentena(restantes)
          : MENSAGENS[situacao]}
      </p>
      {situacao === "conectado" && (
        <>
          <p className="relogio">{tempoDeSessao(segundos)}</p>
          <button
            type="button"
            className="sair"
            onClick={() => {
              despachar({ tipo: "sair" });
              canal.current!.postMessage(AVISO_DE_SAIDA);
            }}
          >
            Sair
          </button>
        </>
      )}
    </section>
  );
}

hospedar((conteiner) => {
  const raiz = createRoot(conteiner);
  raiz.render(<PainelDeLogin />);
  return () => raiz.unmount();
});
