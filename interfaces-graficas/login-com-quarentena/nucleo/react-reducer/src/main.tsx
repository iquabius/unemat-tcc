import { useEffect, useReducer, useRef } from "react";
import { createRoot } from "react-dom/client";
import {
  DURACAO_DA_SESSAO,
  MENSAGENS,
  autenticar,
  ignorarCancelamento,
  iniciarRelogio,
  podeEntrar,
  tempoDeSessao,
} from "../../../dominio";
import { hospedar } from "../../../../pagina";
import "../../../estilo.css";

type Situacao = keyof typeof MENSAGENS;

type Estado = {
  nome: string;
  senha: string;
  situacao: Situacao;
  segundos: number;
};

type Acao =
  | { tipo: "nome"; valor: string }
  | { tipo: "senha"; valor: string }
  | { tipo: "tentar" }
  | { tipo: "resposta"; valida: boolean }
  | { tipo: "tique" }
  | { tipo: "sair" };

const INICIAL: Estado = {
  nome: "",
  senha: "",
  situacao: "desconectado",
  segundos: 0,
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
    case "resposta":
      return { ...estado, situacao: acao.valida ? "conectado" : "falha" };
    case "tique": {
      const segundos = estado.segundos + 1;
      return segundos >= DURACAO_DA_SESSAO
        ? { ...estado, situacao: "desconectado" }
        : { ...estado, segundos };
    }
    case "sair":
      return { ...estado, situacao: "desconectado" };
  }
}

function PainelDeLogin() {
  const [estado, despachar] = useReducer(reducer, INICIAL);
  const { nome, senha, situacao, segundos } = estado;
  const controlador = useRef<AbortController | null>(null);

  // O relógio vive enquanto a situação for "conectado": qualquer outra
  // situação, inclusive uma tentativa nova, e a saída da página o param
  // pela limpeza.
  useEffect(() => {
    if (situacao !== "conectado") return;
    return iniciarRelogio(() => despachar({ tipo: "tique" }));
  }, [situacao]);

  // Sem isto, a tentativa continua fora da página.
  useEffect(() => () => controlador.current?.abort(), []);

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
      <label>
        Senha{" "}
        <input
          name="senha"
          type="password"
          autoComplete="current-password"
          value={senha}
          onChange={(e) => despachar({ tipo: "senha", valor: e.target.value })}
        />
      </label>
      <button
        type="button"
        className="entrar"
        disabled={!podeEntrar(nome, senha)}
        onClick={tentar}
      >
        Entrar
      </button>
      <p className="situacao" role="status">
        {MENSAGENS[situacao]}
      </p>
      {situacao === "conectado" && (
        <>
          <p className="relogio">{tempoDeSessao(segundos)}</p>
          <button
            type="button"
            className="sair"
            onClick={() => despachar({ tipo: "sair" })}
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
