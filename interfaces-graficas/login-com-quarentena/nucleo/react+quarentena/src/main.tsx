import { useEffect, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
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

type Situacao = keyof typeof MENSAGENS | "quarentena";

function PainelDeLogin() {
  const [nome, setNome] = useState("");
  const [senha, setSenha] = useState("");
  const [situacao, setSituacao] = useState<Situacao>("desconectado");
  const [segundos, setSegundos] = useState(0);
  const [restantes, setRestantes] = useState(0);
  const controlador = useRef<AbortController | null>(null);
  // As falhas seguidas são da coordenação: a tela não as mostra.
  const falhas = useRef(0);

  // O relógio vive enquanto a situação for "conectado": qualquer outra
  // situação, inclusive uma tentativa nova, e a saída da página o param
  // pela limpeza.
  useEffect(() => {
    if (situacao !== "conectado") return;
    let decorridos = 0;
    return iniciarRelogio(() => {
      decorridos += 1;
      if (decorridos >= DURACAO_DA_SESSAO) setSituacao("desconectado");
      else setSegundos(decorridos);
    });
  }, [situacao]);

  // O relógio da quarentena vive enquanto a situação for "quarentena", como
  // o da sessão; no último tique, as falhas voltam a zero.
  useEffect(() => {
    if (situacao !== "quarentena") return;
    let faltam = DURACAO_DA_QUARENTENA;
    return iniciarRelogio(() => {
      faltam -= 1;
      if (faltam > 0) {
        setRestantes(faltam);
        return;
      }
      falhas.current = 0;
      setSituacao("desconectado");
    });
  }, [situacao]);

  // Sem isto, a tentativa continua fora da página.
  useEffect(() => () => controlador.current?.abort(), []);

  function tentar() {
    controlador.current?.abort();
    const atual = new AbortController();
    controlador.current = atual;
    // Zera aqui, e não no efeito, que roda depois da pintura: a sessão nova
    // mostraria por um quadro o tempo da anterior.
    setSegundos(0);
    setSituacao("conectando");
    autenticar(nome, senha, atual.signal).then((valida) => {
      falhas.current = valida ? 0 : falhas.current + 1;
      if (falhas.current >= FALHAS_ATE_A_QUARENTENA) {
        setRestantes(DURACAO_DA_QUARENTENA);
        setSituacao("quarentena");
      } else setSituacao(valida ? "conectado" : "falha");
    }, ignorarCancelamento);
  }

  return (
    <section className="painel">
      <label>
        Nome{" "}
        <input
          name="nome"
          autoComplete="username"
          value={nome}
          onChange={(e) => setNome(e.target.value)}
        />
      </label>
      <label>
        Senha{" "}
        <input
          name="senha"
          type="password"
          autoComplete="current-password"
          value={senha}
          onChange={(e) => setSenha(e.target.value)}
        />
      </label>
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
            onClick={() => setSituacao("desconectado")}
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
