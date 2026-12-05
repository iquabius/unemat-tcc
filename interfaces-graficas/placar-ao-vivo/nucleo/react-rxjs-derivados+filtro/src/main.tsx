import { useEffect, useRef, useState, useSyncExternalStore } from "react";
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
  registrarInscricao,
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
  // Os jogos do resultado do filtro, todos na abertura, sem pedido.
  jogos: readonly Jogo[];
};

// A hora vem na ação, e não do reducer, que tem de ser puro.
type Acao =
  | { tipo: "pausa" }
  | { tipo: "lote"; lote: Lote; chegada: number }
  | { tipo: "tique"; agora: number }
  | { tipo: "resultado"; jogos: readonly Jogo[] };

function iniciar(): Estado {
  return {
    pausado: false,
    lotes: {},
    chegada: undefined,
    agora: Date.now(),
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
    case "resultado":
      return { ...estado, jogos: acao.jogos };
  }
}

// Os derivados da tela, que o map calcula a cada estado novo do scan.
const derivar = (estado: Estado) => {
  const { pausado, lotes, chegada, agora, jogos } = estado;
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
        placar: formatarPlacar(placar),
        tempo: formatarTempo(placar),
        golsNovos: golsNovos(lotes.anterior?.[jogo.codigo], placar),
      };
    }),
    rotuloDaPausa: pausado ? ROTULOS.retomar : ROTULOS.pausar,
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
    situacao,
    atualizacao,
    semJogosEscondido,
    linhas,
    rotuloDaPausa,
  } = vista;
  // A espera da busca agendada e o pedido em andamento, que uma edição nova e
  // a saída cancelam: a tela não os mostra, e por isso ficam em refs, fora
  // do estado.
  const esperaDoFiltro = useRef<ReturnType<typeof setTimeout>>(undefined);
  const pedidoDoFiltro = useRef<AbortController>(undefined);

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
          </tr>
        </thead>
        <tbody>
          {linhas.map((linha) => (
            <tr key={linha.codigo}>
              <td>{linha.codigo}</td>
              <td>{linha.placar}</td>
              <td>{linha.tempo}</td>
              <td>{linha.golsNovos}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <button
        type="button"
        className="pausa"
        onClick={() => despachar({ tipo: "pausa" })}
      >
        {rotuloDaPausa}
      </button>
    </section>
  );
}

hospedar((conteiner) => {
  const raiz = createRoot(conteiner);
  raiz.render(<PainelDePlacares />);
  return () => raiz.unmount();
});
