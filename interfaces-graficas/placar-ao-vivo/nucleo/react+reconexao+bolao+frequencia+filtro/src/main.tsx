import {
  Fragment,
  useEffect,
  useRef,
  useState,
  type KeyboardEvent,
} from "react";
import { createRoot } from "react-dom/client";
import {
  ESPERA_FILTRO_MS,
  FREQUENCIAS,
  JOGOS,
  MENSAGENS,
  ROTULOS,
  URL_COM_FREQUENCIA,
  iniciarRelogio,
  lerLote,
  formatarAtualizacao,
  formatarPlacar,
  formatarTempo,
  golsNovos,
  noPalpite,
  pedirFrequencia,
  buscarJogos,
  foiCancelado,
  pontosDoBolao,
  totalDoBolao,
  vizinhoVisivel,
  type Gols,
  type Jogo,
  type Lote,
} from "../../../dominio";
import { hospedar } from "../../../../pagina";
import "../../../estilo.css";

function PainelDePlacares() {
  const [pausado, setPausado] = useState(false);
  // A conexão caiu, e o EventSource tenta de novo até o próximo lote.
  const [reconectando, setReconectando] = useState(false);
  // Os dois últimos lotes: o atual dá o placar, o anterior, os gols novos.
  const [lotes, setLotes] = useState<{ anterior?: Lote; atual?: Lote }>({});
  // A hora em que chegou o último lote e a do último tique do relógio.
  const [chegada, setChegada] = useState<number>();
  const [agora, setAgora] = useState(Date.now);
  // O código do jogo selecionado, nenhum na abertura: a seleção fica presa
  // ao jogo, e não à posição da linha.
  const [selecionado, setSelecionado] = useState<string>();
  // O palpite do bolão de cada jogo, pelo código: começa no do domínio, e
  // os campos do bolão o editam.
  const [palpites, setPalpites] = useState<Record<string, Gols>>(() =>
    Object.fromEntries(JOGOS.map((jogo) => [jogo.codigo, jogo.palpite])),
  );
  // Os jogos do resultado do filtro, todos na abertura, sem pedido, e a
  // espera da busca agendada e o pedido em andamento, que uma edição nova e
  // a saída cancelam: a tela não os mostra, e por isso ficam em refs, fora
  // do estado.
  const [jogos, setJogos] = useState<readonly Jogo[]>(JOGOS);
  const esperaDoFiltro = useRef<ReturnType<typeof setTimeout>>(undefined);
  const pedidoDoFiltro = useRef<AbortController>(undefined);
  // Os botões que o tratador do outro chama, para passar o foco.
  const anterior = useRef<HTMLButtonElement>(null);
  const proximo = useRef<HTMLButtonElement>(null);

  // A limpeza fecha a conexão ao pausar e ao sair da tela.
  useEffect(() => {
    if (pausado) return;
    const conexao = new EventSource(URL_COM_FREQUENCIA);
    conexao.addEventListener("message", (mensagem) => {
      const lote = lerLote(mensagem);
      setLotes(({ atual }) => ({ anterior: atual, atual: lote }));
      setChegada(Date.now());
      setReconectando(false);
    });
    // Na queda, o EventSource tenta de novo sozinho, e os lotes ficam até o
    // próximo chegar. O error também sai quando ele desiste, com o
    // readyState em CLOSED, e aí não há reconexão a anunciar.
    conexao.addEventListener("error", () => {
      if (conexao.readyState === EventSource.CONNECTING) setReconectando(true);
    });
    return () => conexao.close();
  }, [pausado]);

  useEffect(() => pedirFrequencia(1), []);

  // O relógio vive com o painel, e não com a conexão: sem dependências, a
  // limpeza o para só ao sair da tela.
  useEffect(() => iniciarRelogio(() => setAgora(Date.now())), []);

  // A busca agendada não sai, e o pedido em andamento se aborta, depois de
  // o painel sair da tela.
  useEffect(
    () => () => {
      clearTimeout(esperaDoFiltro.current);
      pedidoDoFiltro.current?.abort();
    },
    [],
  );

  // O Enter e o Espaço com o foco na linha a selecionam como o clique; o
  // preventDefault() impede o Espaço de rolar a página.
  function teclarNaLinha(evento: KeyboardEvent, codigo: string) {
    if (evento.key !== "Enter" && evento.key !== " ") return;
    evento.preventDefault();
    setSelecionado(codigo);
  }

  // O campo vazio ou negativo vale 0, e o campo passa a mostrar o número
  // guardado: com type="number", o React não reescreve o campo cujo texto,
  // como "01", vale o número.
  function editarPalpite(
    codigo: string,
    lado: "mandante" | "visitante",
    campo: HTMLInputElement,
  ) {
    const gols = Math.max(0, Math.trunc(Number(campo.value)) || 0);
    campo.value = String(gols);
    setPalpites((anteriores) => ({
      ...anteriores,
      [codigo]: { ...anteriores[codigo], [lado]: gols },
    }));
  }

  // Só a última edição pede os jogos, ESPERA_FILTRO_MS depois dela, só a
  // resposta do último pedido chega à tela, e a seleção que sai do
  // resultado se limpa.
  function filtrar(time: string) {
    clearTimeout(esperaDoFiltro.current);
    pedidoDoFiltro.current?.abort();
    esperaDoFiltro.current = setTimeout(() => {
      const pedido = new AbortController();
      pedidoDoFiltro.current = pedido;
      buscarJogos(time, pedido.signal).then(
        (resultado) => {
          setJogos(resultado);
          setSelecionado((codigo) =>
            resultado.some((jogo) => jogo.codigo === codigo)
              ? codigo
              : undefined,
          );
        },
        (erro) => {
          if (!foiCancelado(erro)) throw erro;
        },
      );
    }, ESPERA_FILTRO_MS);
  }

  // O botão com o foco que fica desabilitado passa o foco ao outro, para
  // quem usa o teclado não o perder na página.
  function andar(passo: -1 | 1) {
    const [botao, outro] =
      passo < 0
        ? [anterior.current, proximo.current]
        : [proximo.current, anterior.current];
    const codigo = vizinhoVisivel(jogos, selecionado, passo);
    if (codigo === undefined) return;
    const tinhaFoco = document.activeElement === botao;
    setSelecionado(codigo);
    if (tinhaFoco && vizinhoVisivel(jogos, codigo, passo) === undefined)
      outro?.focus();
  }

  const situacao = pausado
    ? MENSAGENS.pausado
    : reconectando
      ? MENSAGENS.reconectando
      : lotes.atual
        ? ""
        : MENSAGENS.aguardando;
  const total = totalDoBolao(palpites, lotes.atual);
  const jogoSelecionado = JOGOS.find(({ codigo }) => codigo === selecionado);
  const placarSelecionado =
    jogoSelecionado && lotes.atual?.[jogoSelecionado.codigo];

  return (
    <section className="painel">
      <p className="situacao" role="status">
        {situacao}
      </p>
      <p className="atualizacao">{formatarAtualizacao(chegada, agora)}</p>
      <label>
        Time{" "}
        <input
          className="filtro"
          onChange={(evento) => filtrar(evento.target.value)}
        />
      </label>
      <p className="sem-jogos" hidden={jogos.length > 0}>
        {MENSAGENS.semResultado}
      </p>
      <table>
        <thead>
          <tr>
            <th>Jogo</th>
            <th>Placar</th>
            <th>Tempo</th>
            <th>Gols novos</th>
            <th>Palpite</th>
          </tr>
        </thead>
        <tbody>
          {jogos.map((jogo) => {
            const placar = lotes.atual?.[jogo.codigo];
            const palpite = palpites[jogo.codigo];
            return (
              <tr
                key={jogo.codigo}
                className={
                  noPalpite({ ...jogo, palpite }, placar) ? "alerta" : undefined
                }
                tabIndex={0}
                aria-current={jogo.codigo === selecionado ? "true" : undefined}
                onClick={() => setSelecionado(jogo.codigo)}
                onKeyDown={(evento) => teclarNaLinha(evento, jogo.codigo)}
              >
                <td>{jogo.codigo}</td>
                <td>{formatarPlacar(placar)}</td>
                <td>{formatarTempo(placar)}</td>
                <td>{golsNovos(lotes.anterior?.[jogo.codigo], placar)}</td>
                <td>{formatarPlacar(palpite)}</td>
              </tr>
            );
          })}
        </tbody>
      </table>
      <div className="navegacao">
        <button
          type="button"
          className="anterior"
          ref={anterior}
          disabled={vizinhoVisivel(jogos, selecionado, -1) === undefined}
          onClick={() => andar(-1)}
        >
          <span aria-hidden="true">↑</span> Anterior
        </button>
        <button
          type="button"
          className="proximo"
          ref={proximo}
          disabled={vizinhoVisivel(jogos, selecionado, 1) === undefined}
          onClick={() => andar(1)}
        >
          <span aria-hidden="true">↓</span> Próximo
        </button>
      </div>
      <button
        type="button"
        className="pausa"
        onClick={() => {
          // A pausa fecha a conexão e, com ela, a tentativa pendente.
          setPausado(!pausado);
          setReconectando(false);
        }}
      >
        {pausado ? ROTULOS.retomar : ROTULOS.pausar}
      </button>
      {/* A escolha vai ao servidor num pedido à parte, e a conexão
          continua: a lista guarda o valor dela, fora do estado. */}
      <label>
        Frequência{" "}
        <select
          className="frequencia"
          onChange={(evento) => pedirFrequencia(Number(evento.target.value))}
        >
          {FREQUENCIAS.map((segundos) => (
            <option key={segundos} value={segundos}>
              {`${segundos} s`}
            </option>
          ))}
        </select>
      </label>
      <section className="bolao" aria-label="Bolão">
        {JOGOS.map(({ codigo }) => (
          <div key={codigo}>
            {`${codigo} `}
            {(["mandante", "visitante"] as const).map((lado) => (
              <Fragment key={lado}>
                <input
                  type="number"
                  min="0"
                  aria-label={`${codigo}: gols do ${lado}`}
                  value={palpites[codigo][lado]}
                  onChange={(evento) =>
                    editarPalpite(codigo, lado, evento.currentTarget)
                  }
                />{" "}
              </Fragment>
            ))}
            <output>
              {`${pontosDoBolao(palpites[codigo], lotes.atual?.[codigo])} pontos`}
            </output>
          </div>
        ))}
        <output className="total">{`Total: ${total} pontos`}</output>
      </section>
      <section className="detalhe">
        <p className="detalhe-jogo">
          {jogoSelecionado?.codigo ?? MENSAGENS.semJogo}
        </p>
        {jogoSelecionado && (
          <dl>
            <dt>Placar</dt>
            <dd>{formatarPlacar(placarSelecionado)}</dd>
            <dt>Tempo</dt>
            <dd>{formatarTempo(placarSelecionado)}</dd>
            <dt>Gols novos</dt>
            <dd>
              {golsNovos(
                lotes.anterior?.[jogoSelecionado.codigo],
                placarSelecionado,
              )}
            </dd>
            <dt>Palpite</dt>
            <dd>{formatarPlacar(palpites[jogoSelecionado.codigo])}</dd>
          </dl>
        )}
      </section>
    </section>
  );
}

hospedar((conteiner) => {
  const raiz = createRoot(conteiner);
  raiz.render(<PainelDePlacares />);
  return () => raiz.unmount();
});
