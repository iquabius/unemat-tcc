// Cópia, sem os import, para a listagem do texto, de
// interfaces-graficas/placar-ao-vivo/nucleo/react-rxjs-derivados/src/main.tsx.
// Não edite: mude a fonte e rode bin/listagens-do-nucleo.py. A fonte
// se confere pelo teste de conformidade da interface
// (interfaces-graficas/placar-ao-vivo/conformidade.test.ts), e a cópia, por
// bin/listagens-do-nucleo.py --conferir, que a compara com a fonte.

// #region listagem
// interfaces-graficas/placar-ao-vivo/nucleo/react-rxjs-derivados/src/main.tsx
type Estado = {
  pausado: boolean;
  // Os dois últimos lotes: o atual dá o placar, o anterior, os gols novos.
  lotes: { anterior?: Lote; atual?: Lote };
  // A hora em que chegou o último lote e a do último tique do relógio.
  chegada: number | undefined;
  agora: number;
};

// A hora vem na ação, e não do reducer, que tem de ser puro.
type Acao =
  | { tipo: "pausa" }
  | { tipo: "lote"; lote: Lote; chegada: number }
  | { tipo: "tique"; agora: number };

function iniciar(): Estado {
  return { pausado: false, lotes: {}, chegada: undefined, agora: Date.now() };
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
  }
}

// Os derivados da tela, que o map calcula a cada estado novo do scan.
const derivar = (estado: Estado) => {
  const { pausado, lotes, chegada, agora } = estado;
  return {
    ...estado,
    situacao: pausado
      ? MENSAGENS.pausado
      : lotes.atual
        ? ""
        : MENSAGENS.aguardando,
    atualizacao: formatarAtualizacao(chegada, agora),
    linhas: JOGOS.map((jogo) => {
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
  const { pausado, situacao, atualizacao, linhas, rotuloDaPausa } = vista;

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

  return (
    <section className="painel">
      <p className="situacao" role="status">
        {situacao}
      </p>
      <p className="atualizacao">{atualizacao}</p>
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
        onClick={() => despachar({ tipo: "pausa" })}>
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
// #endregion listagem
