import { createEffect, createSignal, For, onSettled } from "solid-js";
import { render } from "@solidjs/web";
import {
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

  const situacao = () =>
    pausado() ? MENSAGENS.pausado : lotes().atual ? "" : MENSAGENS.aguardando;

  return (
    <section class="painel">
      <p class="situacao" role="status">
        {situacao()}
      </p>
      <p class="atualizacao">{formatarAtualizacao(chegada(), agora())}</p>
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
          <For each={JOGOS}>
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
