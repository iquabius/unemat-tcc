import { useEffect, useRef, useState, type KeyboardEvent } from "react";
import { flushSync } from "react-dom";
import { createRoot } from "react-dom/client";
import {
  ESPERA_FILTRO_MS,
  JOGOS,
  MENSAGENS,
  ROTULOS,
  URL_DOS_PLACARES,
  iniciarRelogio,
  lerLote,
  formatarAtualizacao,
  formatarPlacar,
  formatarTempo,
  golsNovos,
  noPalpite,
  buscarJogos,
  foiCancelado,
  vizinhoVisivel,
  type Jogo,
  type Lote,
} from "../../../dominio";
import { hospedar } from "../../../../pagina";
import "../../../estilo.css";

function PainelDePlacares() {
  const [pausado, setPausado] = useState(false);
  // Os dois últimos lotes: o atual dá o placar, o anterior, os gols novos.
  const [lotes, setLotes] = useState<{ anterior?: Lote; atual?: Lote }>({});
  // A hora em que chegou o último lote e a do último tique do relógio.
  const [chegada, setChegada] = useState<number>();
  const [agora, setAgora] = useState(Date.now);
  // O código do jogo selecionado, nenhum na abertura: a seleção fica presa
  // ao jogo, e não à posição da linha.
  const [selecionado, setSelecionado] = useState<string>();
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
    const conexao = new EventSource(URL_DOS_PLACARES);
    conexao.addEventListener("message", (mensagem) => {
      const lote = lerLote(mensagem);
      setLotes(({ atual }) => ({ anterior: atual, atual: lote }));
      setChegada(Date.now());
    });
    return () => conexao.close();
  }, [pausado]);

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
  // quem usa o teclado não o perder na página. Com dois resultados, o
  // outro só se habilita com a seleção nova na tela, e o flushSync a
  // mostra antes do focus().
  function andar(passo: -1 | 1) {
    const [botao, outro] =
      passo < 0
        ? [anterior.current, proximo.current]
        : [proximo.current, anterior.current];
    const codigo = vizinhoVisivel(jogos, selecionado, passo);
    if (codigo === undefined) return;
    const tinhaFoco = document.activeElement === botao;
    flushSync(() => setSelecionado(codigo));
    if (tinhaFoco && vizinhoVisivel(jogos, codigo, passo) === undefined)
      outro?.focus();
  }

  const situacao = pausado
    ? MENSAGENS.pausado
    : lotes.atual
      ? ""
      : MENSAGENS.aguardando;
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
            return (
              <tr
                key={jogo.codigo}
                className={noPalpite(jogo, placar) ? "alerta" : undefined}
                tabIndex={0}
                aria-current={jogo.codigo === selecionado ? "true" : undefined}
                onClick={() => setSelecionado(jogo.codigo)}
                onKeyDown={(evento) => teclarNaLinha(evento, jogo.codigo)}
              >
                <td>{jogo.codigo}</td>
                <td>{formatarPlacar(placar)}</td>
                <td>{formatarTempo(placar)}</td>
                <td>{golsNovos(lotes.anterior?.[jogo.codigo], placar)}</td>
                <td>{formatarPlacar(jogo.palpite)}</td>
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
        onClick={() => setPausado(!pausado)}
      >
        {pausado ? ROTULOS.retomar : ROTULOS.pausar}
      </button>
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
            <dd>{formatarPlacar(jogoSelecionado.palpite)}</dd>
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
