import {
  useEffect,
  useRef,
  useState,
  useSyncExternalStore,
  type KeyboardEvent,
} from "react";
import { flushSync } from "react-dom";
import { createRoot } from "react-dom/client";
import { BehaviorSubject, Subject, defer, map, scan } from "rxjs";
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
  registrarInscricao,
  vizinhoVisivel,
  buscarJogos,
  foiCancelado,
  type Jogo,
  type Lote,
} from "../../../dominio";
import { hospedar } from "../../../../pagina";
import "../../../estilo.css";

type Estado = {
  pausado: boolean;
  // Os dois últimos lotes: o atual dá o placar, o anterior, os gols novos.
  lotes: { anterior?: Lote; atual?: Lote };
  // A hora em que chegou o último lote e a do último tique do relógio.
  chegada: number | undefined;
  agora: number;
  // O código do jogo selecionado, nenhum na abertura: a seleção fica presa
  // ao jogo, e não à posição da linha.
  selecionado: string | undefined;
  // Os jogos do resultado do filtro, todos na abertura, sem pedido.
  jogos: readonly Jogo[];
};

// A hora vem na ação, e não do reducer, que tem de ser puro.
type Acao =
  | { tipo: "pausa" }
  | { tipo: "lote"; lote: Lote; chegada: number }
  | { tipo: "tique"; agora: number }
  | { tipo: "selecionar"; codigo: string }
  | { tipo: "resultado"; jogos: readonly Jogo[] };

function iniciar(): Estado {
  return {
    pausado: false,
    lotes: {},
    chegada: undefined,
    agora: Date.now(),
    selecionado: undefined,
    jogos: JOGOS,
  };
}

function reducer(estado: Estado, acao: Acao): Estado {
  switch (acao.tipo) {
    case "pausa":
      return { ...estado, pausado: !estado.pausado };
    case "lote":
      return {
        ...estado,
        lotes: { anterior: estado.lotes.atual, atual: acao.lote },
        chegada: acao.chegada,
      };
    case "tique":
      return { ...estado, agora: acao.agora };
    case "selecionar":
      return { ...estado, selecionado: acao.codigo };
    case "resultado":
      // A seleção que sai do resultado se limpa.
      return {
        ...estado,
        jogos: acao.jogos,
        selecionado: acao.jogos.some(
          (jogo) => jogo.codigo === estado.selecionado,
        )
          ? estado.selecionado
          : undefined,
      };
  }
}

// Os derivados da tela, que o map calcula a cada estado novo do scan.
const derivar = (estado: Estado) => {
  const { pausado, lotes, chegada, agora, selecionado, jogos } = estado;
  const jogoSelecionado = JOGOS.find(({ codigo }) => codigo === selecionado);
  const placarSelecionado =
    jogoSelecionado && lotes.atual?.[jogoSelecionado.codigo];
  return {
    ...estado,
    situacao: pausado
      ? MENSAGENS.pausado
      : lotes.atual
        ? ""
        : MENSAGENS.aguardando,
    atualizacao: formatarAtualizacao(chegada, agora),
    semJogosEscondido: jogos.length > 0,
    linhas: jogos.map((jogo) => {
      const placar = lotes.atual?.[jogo.codigo];
      return {
        codigo: jogo.codigo,
        classe: noPalpite(jogo, placar) ? "alerta" : undefined,
        marca: jogo.codigo === selecionado ? ("true" as const) : undefined,
        placar: formatarPlacar(placar),
        tempo: formatarTempo(placar),
        golsNovos: golsNovos(lotes.anterior?.[jogo.codigo], placar),
        palpite: formatarPlacar(jogo.palpite),
      };
    }),
    anteriorDesabilitado: vizinhoVisivel(jogos, selecionado, -1) === undefined,
    proximoDesabilitado: vizinhoVisivel(jogos, selecionado, 1) === undefined,
    rotuloDaPausa: pausado ? ROTULOS.retomar : ROTULOS.pausar,
    detalhe: {
      jogo: jogoSelecionado?.codigo ?? MENSAGENS.semJogo,
      valores: jogoSelecionado && {
        placar: formatarPlacar(placarSelecionado),
        tempo: formatarTempo(placarSelecionado),
        golsNovos: golsNovos(
          lotes.anterior?.[jogoSelecionado.codigo],
          placarSelecionado,
        ),
        palpite: formatarPlacar(jogoSelecionado.palpite),
      },
    },
  };
};

// A ponte do fluxo de ações à tela: o scan acumula as ações pelo reducer, e
// o BehaviorSubject guarda o último estado, que o useSyncExternalStore lê. O
// scan só corre enquanto a tela está inscrita e recomeça do último estado
// numa inscrição nova; a desinscrição do React, ao sair da tela, o desliga.
function criarLoja(inicial: Estado) {
  const acoes$ = new Subject<Acao>();
  // A vista é o estado com os derivados; o scan recomeça dela, e o
  // reducer lê só as chaves do estado.
  const vista$ = new BehaviorSubject(derivar(inicial));
  const acumulado$ = defer(() =>
    acoes$.pipe(scan(reducer, vista$.getValue()), map(derivar)),
  );
  return {
    despachar: (acao: Acao) => acoes$.next(acao),
    inscrever: (aoMudar: () => void) => {
      const inscricao = acumulado$.subscribe((vista) => {
        vista$.next(vista);
        aoMudar();
      });
      inscricao.add(registrarInscricao());
      return () => inscricao.unsubscribe();
    },
    ler: () => vista$.getValue(),
  };
}

function PainelDePlacares() {
  const [loja] = useState(() => criarLoja(iniciar()));
  const vista = useSyncExternalStore(loja.inscrever, loja.ler);
  const despachar = loja.despachar;
  const {
    pausado,
    selecionado,
    jogos,
    situacao,
    atualizacao,
    semJogosEscondido,
    linhas,
    anteriorDesabilitado,
    proximoDesabilitado,
    rotuloDaPausa,
    detalhe,
  } = vista;
  // A espera da busca agendada e o pedido em andamento, que uma edição nova e
  // a saída cancelam: a tela não os mostra, e por isso ficam em refs, fora
  // do estado.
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
      despachar({ tipo: "lote", lote: lerLote(mensagem), chegada: Date.now() });
    });
    return () => conexao.close();
  }, [pausado]);

  // O relógio vive com o painel, e não com a conexão: sem dependências, a
  // limpeza o para só ao sair da tela.
  useEffect(
    () => iniciarRelogio(() => despachar({ tipo: "tique", agora: Date.now() })),
    [],
  );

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
    despachar({ tipo: "selecionar", codigo });
  }

  // Só a última edição pede os jogos, ESPERA_FILTRO_MS depois dela, e só a
  // resposta do último pedido chega à tela.
  function filtrar(time: string) {
    clearTimeout(esperaDoFiltro.current);
    pedidoDoFiltro.current?.abort();
    esperaDoFiltro.current = setTimeout(() => {
      const pedido = new AbortController();
      pedidoDoFiltro.current = pedido;
      buscarJogos(time, pedido.signal).then(
        (resultado) => despachar({ tipo: "resultado", jogos: resultado }),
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
    flushSync(() => despachar({ tipo: "selecionar", codigo }));
    if (tinhaFoco && vizinhoVisivel(jogos, codigo, passo) === undefined)
      outro?.focus();
  }

  return (
    <section className="painel">
      <p className="situacao" role="status">
        {situacao}
      </p>
      <p className="atualizacao">{atualizacao}</p>
      <label>
        Time{" "}
        <input
          className="filtro"
          onChange={(evento) => filtrar(evento.target.value)}
        />
      </label>
      <p className="sem-jogos" hidden={semJogosEscondido}>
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
          {linhas.map((linha) => (
            <tr
              key={linha.codigo}
              className={linha.classe}
              tabIndex={0}
              aria-current={linha.marca}
              onClick={() =>
                despachar({ tipo: "selecionar", codigo: linha.codigo })
              }
              onKeyDown={(evento) => teclarNaLinha(evento, linha.codigo)}
            >
              <td>{linha.codigo}</td>
              <td>{linha.placar}</td>
              <td>{linha.tempo}</td>
              <td>{linha.golsNovos}</td>
              <td>{linha.palpite}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <div className="navegacao">
        <button
          type="button"
          className="anterior"
          ref={anterior}
          disabled={anteriorDesabilitado}
          onClick={() => andar(-1)}
        >
          <span aria-hidden="true">↑</span> Anterior
        </button>
        <button
          type="button"
          className="proximo"
          ref={proximo}
          disabled={proximoDesabilitado}
          onClick={() => andar(1)}
        >
          <span aria-hidden="true">↓</span> Próximo
        </button>
      </div>
      <button
        type="button"
        className="pausa"
        onClick={() => despachar({ tipo: "pausa" })}
      >
        {rotuloDaPausa}
      </button>
      <section className="detalhe">
        <p className="detalhe-jogo">{detalhe.jogo}</p>
        {detalhe.valores && (
          <dl>
            <dt>Placar</dt>
            <dd>{detalhe.valores.placar}</dd>
            <dt>Tempo</dt>
            <dd>{detalhe.valores.tempo}</dd>
            <dt>Gols novos</dt>
            <dd>{detalhe.valores.golsNovos}</dd>
            <dt>Palpite</dt>
            <dd>{detalhe.valores.palpite}</dd>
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
