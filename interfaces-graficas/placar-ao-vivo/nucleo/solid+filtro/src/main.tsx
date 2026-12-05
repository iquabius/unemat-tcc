import { createEffect, createSignal, For, onSettled } from "solid-js";
import { render } from "@solidjs/web";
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
  const [pausado, setPausado] = createSignal(false);
  // Os dois últimos lotes: o atual dá o placar, o anterior, os gols novos.
  const [lotes, setLotes] = createSignal<{ anterior?: Lote; atual?: Lote }>({});
  // A hora em que chegou o último lote e a do último tique do relógio.
  const [chegada, setChegada] = createSignal<number>();
  const [agora, setAgora] = createSignal(Date.now());
  // Os jogos do resultado do filtro, todos na abertura, sem pedido, e a
  // espera da busca agendada e o pedido em andamento, que uma edição nova e
  // a saída cancelam: a tela não os mostra, e o componente executa uma vez
  // só, e por isso eles ficam em variáveis, fora dos signals.
  const [jogos, setJogos] = createSignal<readonly Jogo[]>(JOGOS);
  let esperaDoFiltro: ReturnType<typeof setTimeout> | undefined;
  let pedidoDoFiltro: AbortController | undefined;

  // O efeito roda de novo quando pausado se altera; a limpeza que ele
  // devolve fecha a conexão antes disso e quando o painel sai da tela.
  createEffect(pausado, (estaPausado) => {
    if (estaPausado) return;
    const conexao = new EventSource(URL_DOS_PLACARES);
    conexao.addEventListener("message", (mensagem) => {
      const lote = lerLote(mensagem);
      setLotes(({ atual }) => ({ anterior: atual, atual: lote }));
      setChegada(Date.now());
    });
    return () => conexao.close();
  });

  // O relógio vive com o painel, e não com a conexão: fora do efeito, a
  // limpeza que a função do onSettled devolve o para só quando o painel
  // sai da tela.
  onSettled(() => iniciarRelogio(() => setAgora(Date.now())));

  // A busca agendada não sai, e o pedido em andamento se aborta, depois de
  // o painel sair da tela.
  onSettled(() => () => {
    clearTimeout(esperaDoFiltro);
    pedidoDoFiltro?.abort();
  });

  // Só a última edição pede os jogos, ESPERA_FILTRO_MS depois dela, e só a
  // resposta do último pedido chega à tela.
  function filtrar(time: string) {
    clearTimeout(esperaDoFiltro);
    pedidoDoFiltro?.abort();
    esperaDoFiltro = setTimeout(() => {
      const pedido = new AbortController();
      pedidoDoFiltro = pedido;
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

  const situacao = () =>
    pausado() ? MENSAGENS.pausado : lotes().atual ? "" : MENSAGENS.aguardando;

  return (
    <section class="painel">
      <p class="situacao" role="status">
        {situacao()}
      </p>
      <p class="atualizacao">{formatarAtualizacao(chegada(), agora())}</p>
      <label>
        Time{" "}
        <input
          class="filtro"
          onInput={(evento) => filtrar(evento.currentTarget.value)}
        />
      </label>
      <p class="sem-jogos" hidden={jogos().length > 0}>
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
          <For each={jogos()}>
            {(jogo) => {
              const placar = () => lotes().atual?.[jogo.codigo];
              return (
                <tr>
                  <td>{jogo.codigo}</td>
                  <td>{formatarPlacar(placar())}</td>
                  <td>{formatarTempo(placar())}</td>
                  <td>
                    {golsNovos(lotes().anterior?.[jogo.codigo], placar())}
                  </td>
                </tr>
              );
            }}
          </For>
        </tbody>
      </table>
      <button
        type="button"
        class="pausa"
        onClick={() => setPausado(!pausado())}
      >
        {pausado() ? ROTULOS.retomar : ROTULOS.pausar}
      </button>
    </section>
  );
}

hospedar((conteiner) => render(() => <PainelDePlacares />, conteiner));
