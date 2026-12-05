import { useEffect, useRef, useState } from "react";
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
  buscarJogos,
  foiCancelado,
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
  // Os jogos do resultado do filtro, todos na abertura, sem pedido, e a
  // espera da busca agendada e o pedido em andamento, que uma edição nova e
  // a saída cancelam: a tela não os mostra, e por isso ficam em refs, fora
  // do estado.
  const [jogos, setJogos] = useState<readonly Jogo[]>(JOGOS);
  const esperaDoFiltro = useRef<ReturnType<typeof setTimeout>>(undefined);
  const pedidoDoFiltro = useRef<AbortController>(undefined);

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

  // Só a última edição pede os jogos, ESPERA_FILTRO_MS depois dela, e só a
  // resposta do último pedido chega à tela.
  function filtrar(time: string) {
    clearTimeout(esperaDoFiltro.current);
    pedidoDoFiltro.current?.abort();
    esperaDoFiltro.current = setTimeout(() => {
      const pedido = new AbortController();
      pedidoDoFiltro.current = pedido;
      buscarJogos(time, pedido.signal).then(
        (resultado) => {
          setJogos(resultado);
        },
        (erro) => {
          if (!foiCancelado(erro)) throw erro;
        },
      );
    }, ESPERA_FILTRO_MS);
  }

  const situacao = pausado
    ? MENSAGENS.pausado
    : lotes.atual
      ? ""
      : MENSAGENS.aguardando;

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
          </tr>
        </thead>
        <tbody>
          {jogos.map((jogo) => {
            const placar = lotes.atual?.[jogo.codigo];
            return (
              <tr key={jogo.codigo}>
                <td>{jogo.codigo}</td>
                <td>{formatarPlacar(placar)}</td>
                <td>{formatarTempo(placar)}</td>
                <td>{golsNovos(lotes.anterior?.[jogo.codigo], placar)}</td>
              </tr>
            );
          })}
        </tbody>
      </table>
      <button
        type="button"
        className="pausa"
        onClick={() => setPausado(!pausado)}
      >
        {pausado ? ROTULOS.retomar : ROTULOS.pausar}
      </button>
    </section>
  );
}

hospedar((conteiner) => {
  const raiz = createRoot(conteiner);
  raiz.render(<PainelDePlacares />);
  return () => raiz.unmount();
});
