import { useEffect, useRef, useState, type KeyboardEvent } from "react";
import { createRoot } from "react-dom/client";
import {
  JOGOS,
  MENSAGENS,
  ROTULOS,
  URL_COM_RECONEXAO,
  iniciarRelogio,
  lerLote,
  formatarAtualizacao,
  formatarPlacar,
  formatarTempo,
  golsNovos,
  noPalpite,
  vizinho,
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
  // Os botões que o tratador do outro chama, para passar o foco.
  const anterior = useRef<HTMLButtonElement>(null);
  const proximo = useRef<HTMLButtonElement>(null);

  // A limpeza fecha a conexão ao pausar e ao sair da tela.
  useEffect(() => {
    if (pausado) return;
    const conexao = new EventSource(URL_COM_RECONEXAO);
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

  // O relógio vive com o painel, e não com a conexão: sem dependências, a
  // limpeza o para só ao sair da tela.
  useEffect(() => iniciarRelogio(() => setAgora(Date.now())), []);

  // O Enter e o Espaço com o foco na linha a selecionam como o clique; o
  // preventDefault() impede o Espaço de rolar a página.
  function teclarNaLinha(evento: KeyboardEvent, codigo: string) {
    if (evento.key !== "Enter" && evento.key !== " ") return;
    evento.preventDefault();
    setSelecionado(codigo);
  }

  // O botão com o foco que fica desabilitado passa o foco ao outro, para
  // quem usa o teclado não o perder na página.
  function andar(passo: -1 | 1) {
    const [botao, outro] =
      passo < 0
        ? [anterior.current, proximo.current]
        : [proximo.current, anterior.current];
    const codigo = vizinho(selecionado, passo);
    if (codigo === undefined) return;
    const tinhaFoco = document.activeElement === botao;
    setSelecionado(codigo);
    if (tinhaFoco && vizinho(codigo, passo) === undefined) outro?.focus();
  }

  const situacao = pausado
    ? MENSAGENS.pausado
    : reconectando
      ? MENSAGENS.reconectando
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
          {JOGOS.map((jogo) => {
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
          disabled={vizinho(selecionado, -1) === undefined}
          onClick={() => andar(-1)}
        >
          <span aria-hidden="true">↑</span> Anterior
        </button>
        <button
          type="button"
          className="proximo"
          ref={proximo}
          disabled={vizinho(selecionado, 1) === undefined}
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
