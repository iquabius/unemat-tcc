import { createEffect, createSignal, For, onCleanup, Show } from "solid-js";
import { render } from "solid-js/web";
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
  const [pausado, setPausado] = createSignal(false);
  // A conexão caiu, e o EventSource tenta de novo até o próximo lote.
  const [reconectando, setReconectando] = createSignal(false);
  // Os dois últimos lotes: o atual dá o placar, o anterior, os gols novos.
  const [lotes, setLotes] = createSignal<{ anterior?: Lote; atual?: Lote }>({});
  // A hora em que chegou o último lote e a do último tique do relógio.
  const [chegada, setChegada] = createSignal<number>();
  const [agora, setAgora] = createSignal(Date.now());
  // O código do jogo selecionado, nenhum na abertura: a seleção fica presa
  // ao jogo, e não à posição da linha.
  const [selecionado, setSelecionado] = createSignal<string>();
  // O palpite do bolão de cada jogo, pelo código: começa no do domínio, e
  // os campos do bolão o editam.
  const [palpites, setPalpites] = createSignal<Record<string, Gols>>(
    Object.fromEntries(JOGOS.map((jogo) => [jogo.codigo, jogo.palpite])),
  );
  // Os jogos do resultado do filtro, todos na abertura, sem pedido, e a
  // espera da busca agendada e o pedido em andamento, que uma edição nova e
  // a saída cancelam: a tela não os mostra, e o componente executa uma vez
  // só, e por isso eles ficam em variáveis, fora dos signals.
  const [jogos, setJogos] = createSignal<readonly Jogo[]>(JOGOS);
  let esperaDoFiltro: ReturnType<typeof setTimeout> | undefined;
  let pedidoDoFiltro: AbortController | undefined;
  // Os botões que o tratador do outro chama, para passar o foco.
  let anterior!: HTMLButtonElement;
  let proximo!: HTMLButtonElement;

  // O efeito roda de novo quando pausado se altera; o onCleanup fecha a
  // conexão antes disso e quando o painel sai da tela.
  createEffect(() => {
    if (pausado()) return;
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
    onCleanup(() => conexao.close());
  });

  pedirFrequencia(1);

  // O relógio vive com o painel, e não com a conexão: fora do efeito, o
  // onCleanup o para só quando o painel sai da tela.
  onCleanup(iniciarRelogio(() => setAgora(Date.now())));

  // A busca agendada não sai, e o pedido em andamento se aborta, depois de
  // o painel sair da tela.
  onCleanup(() => {
    clearTimeout(esperaDoFiltro);
    pedidoDoFiltro?.abort();
  });

  // O Enter e o Espaço com o foco na linha a selecionam como o clique; o
  // preventDefault() impede o Espaço de rolar a página.
  function teclarNaLinha(evento: KeyboardEvent, codigo: string) {
    if (evento.key !== "Enter" && evento.key !== " ") return;
    evento.preventDefault();
    setSelecionado(codigo);
  }

  // O campo vazio ou negativo vale 0.
  function editarPalpite(
    codigo: string,
    lado: "mandante" | "visitante",
    campo: HTMLInputElement,
  ) {
    const gols = Math.max(0, Math.trunc(Number(campo.value)) || 0);
    setPalpites((anteriores) => ({
      ...anteriores,
      [codigo]: { ...anteriores[codigo], [lado]: gols },
    }));
  }

  // Só a última edição pede os jogos, ESPERA_FILTRO_MS depois dela, só a
  // resposta do último pedido chega à tela, e a seleção que sai do
  // resultado se limpa.
  function filtrar(time: string) {
    clearTimeout(esperaDoFiltro);
    pedidoDoFiltro?.abort();
    esperaDoFiltro = setTimeout(() => {
      const pedido = new AbortController();
      pedidoDoFiltro = pedido;
      buscarJogos(time, pedido.signal).then(
        (resultado) => {
          setJogos(resultado);
          if (!resultado.some((jogo) => jogo.codigo === selecionado()))
            setSelecionado(undefined);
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
      passo < 0 ? [anterior, proximo] : [proximo, anterior];
    const codigo = vizinhoVisivel(jogos(), selecionado(), passo);
    if (codigo === undefined) return;
    const tinhaFoco = document.activeElement === botao;
    setSelecionado(codigo);
    if (tinhaFoco && vizinhoVisivel(jogos(), codigo, passo) === undefined)
      outro.focus();
  }

  const situacao = () =>
    pausado()
      ? MENSAGENS.pausado
      : reconectando()
        ? MENSAGENS.reconectando
        : lotes().atual
          ? ""
          : MENSAGENS.aguardando;
  const total = () => totalDoBolao(palpites(), lotes().atual);
  const jogoSelecionado = () =>
    JOGOS.find(({ codigo }) => codigo === selecionado());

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
            <th>Palpite</th>
          </tr>
        </thead>
        <tbody>
          <For each={jogos()}>
            {(jogo) => {
              const placar = () => lotes().atual?.[jogo.codigo];
              return (
                <tr
                  classList={{
                    alerta: noPalpite(
                      { ...jogo, palpite: palpites()[jogo.codigo] },
                      placar(),
                    ),
                  }}
                  tabindex="0"
                  aria-current={
                    jogo.codigo === selecionado() ? "true" : undefined
                  }
                  onClick={() => setSelecionado(jogo.codigo)}
                  onKeyDown={(evento) => teclarNaLinha(evento, jogo.codigo)}
                >
                  <td>{jogo.codigo}</td>
                  <td>{formatarPlacar(placar())}</td>
                  <td>{formatarTempo(placar())}</td>
                  <td>
                    {golsNovos(lotes().anterior?.[jogo.codigo], placar())}
                  </td>
                  <td>{formatarPlacar(palpites()[jogo.codigo])}</td>
                </tr>
              );
            }}
          </For>
        </tbody>
      </table>
      <div class="navegacao">
        <button
          type="button"
          class="anterior"
          ref={anterior}
          disabled={vizinhoVisivel(jogos(), selecionado(), -1) === undefined}
          onClick={() => andar(-1)}
        >
          <span aria-hidden="true">↑</span> Anterior
        </button>
        <button
          type="button"
          class="proximo"
          ref={proximo}
          disabled={vizinhoVisivel(jogos(), selecionado(), 1) === undefined}
          onClick={() => andar(1)}
        >
          <span aria-hidden="true">↓</span> Próximo
        </button>
      </div>
      <button
        type="button"
        class="pausa"
        onClick={() => {
          // A pausa fecha a conexão e, com ela, a tentativa pendente.
          setPausado(!pausado());
          setReconectando(false);
        }}
      >
        {pausado() ? ROTULOS.retomar : ROTULOS.pausar}
      </button>
      {/* A escolha vai ao servidor num pedido à parte, e a conexão
          continua: a lista guarda o valor dela, fora do estado. */}
      <label>
        Frequência{" "}
        <select
          class="frequencia"
          onChange={(evento) =>
            pedirFrequencia(Number(evento.currentTarget.value))
          }
        >
          <For each={FREQUENCIAS}>
            {(segundos) => <option value={segundos}>{`${segundos} s`}</option>}
          </For>
        </select>
      </label>
      <section class="bolao" aria-label="Bolão">
        <For each={JOGOS}>
          {({ codigo }) => (
            <div>
              {`${codigo} `}
              <For each={["mandante", "visitante"] as const}>
                {(lado) => (
                  <>
                    <input
                      type="number"
                      min="0"
                      aria-label={`${codigo}: gols do ${lado}`}
                      value={palpites()[codigo][lado]}
                      onInput={(evento) =>
                        editarPalpite(codigo, lado, evento.currentTarget)
                      }
                    />{" "}
                  </>
                )}
              </For>
              <output>
                {`${pontosDoBolao(palpites()[codigo], lotes().atual?.[codigo])} pontos`}
              </output>
            </div>
          )}
        </For>
        <output class="total">{`Total: ${total()} pontos`}</output>
      </section>
      <section class="detalhe">
        <p class="detalhe-jogo">
          {jogoSelecionado()?.codigo ?? MENSAGENS.semJogo}
        </p>
        <Show when={jogoSelecionado()}>
          {(jogo) => {
            const placar = () => lotes().atual?.[jogo().codigo];
            return (
              <dl>
                <dt>Placar</dt>
                <dd>{formatarPlacar(placar())}</dd>
                <dt>Tempo</dt>
                <dd>{formatarTempo(placar())}</dd>
                <dt>Gols novos</dt>
                <dd>
                  {golsNovos(lotes().anterior?.[jogo().codigo], placar())}
                </dd>
                <dt>Palpite</dt>
                <dd>{formatarPlacar(palpites()[jogo().codigo])}</dd>
              </dl>
            );
          }}
        </Show>
      </section>
    </section>
  );
}

hospedar((conteiner) => render(() => <PainelDePlacares />, conteiner));
