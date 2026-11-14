import { useEffect, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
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

type Situacao = keyof typeof MENSAGENS | "quarentena";

function PainelDeLogin() {
  const [nome, setNome] = useState(lerNomeLembrado);
  const [senha, setSenha] = useState("");
  const [lembrar, setLembrar] = useState(() => Boolean(nome));
  // A resposta lê a opção no nó, e não no fecho do clique em Entrar: a
  // especificação pede a opção marcada quando a resposta chega.
  const opcao = useRef<HTMLInputElement>(null);
  const [senhaVisivel, setSenhaVisivel] = useState(false);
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

  // O canal do aviso às outras abas vive com a tela. O aviso encerra só a
  // sessão em andamento: a tentativa e a falha ficam como estão.
  const canal = useRef<CanalDaSessao | null>(null);
  useEffect(() => {
    const aberto = new CanalDaSessao();
    canal.current = aberto;
    aberto.addEventListener("message", (evento) => {
      if (evento.data === AVISO_DE_SAIDA)
        setSituacao((atual) =>
          atual === "conectado" ? "encerradaNoutraAba" : atual,
        );
    });
    return () => aberto.close();
  }, []);

  function tentar() {
    setSenhaVisivel(false);
    controlador.current?.abort();
    const atual = new AbortController();
    controlador.current = atual;
    // Zera aqui, e não no efeito, que roda depois da pintura: a sessão nova
    // mostraria por um quadro o tempo da anterior.
    setSegundos(0);
    setSituacao("conectando");
    autenticar(nome, senha, atual.signal).then((valida) => {
      falhas.current = valida ? 0 : falhas.current + 1;
      if (valida && opcao.current?.checked) guardarNomeLembrado(nome);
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
      <div className="senha">
        <label>
          Senha{" "}
          <input
            name="senha"
            type={senhaVisivel ? "text" : "password"}
            autoComplete="current-password"
            value={senha}
            onChange={(e) => setSenha(e.target.value)}
          />
        </label>
        <button
          type="button"
          className="exibir"
          role="switch"
          aria-checked={senhaVisivel}
          aria-label="Exibir senha"
          onClick={() => setSenhaVisivel(!senhaVisivel)}
        >
          Exibir
        </button>
      </div>
      <label className="lembrar">
        <input
          type="checkbox"
          name="lembrar"
          ref={opcao}
          checked={lembrar}
          onChange={(e) => {
            setLembrar(e.target.checked);
            if (!e.target.checked) guardarNomeLembrado("");
          }}
        />{" "}
        Lembrar meu nome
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
            onClick={() => {
              setSituacao("desconectado");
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
