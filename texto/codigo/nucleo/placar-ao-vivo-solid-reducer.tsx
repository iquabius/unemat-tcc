// Cópia, sem os import, para a listagem do texto, de
// interfaces-graficas/placar-ao-vivo/nucleo/solid-reducer/src/main.tsx.
// Não edite: mude a fonte e rode bin/listagens-do-nucleo.py. A fonte
// se confere pelo teste de conformidade da interface
// (interfaces-graficas/placar-ao-vivo/conformidade.test.ts), e a cópia, por
// bin/listagens-do-nucleo.py --conferir, que a compara com a fonte.

// #region listagem
// interfaces-graficas/placar-ao-vivo/nucleo/solid-reducer/src/main.tsx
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

function PainelDePlacares() {
  // O setter troca o primeiro nível pelo objeto que o reducer devolve e
  // notifica só as chaves que mudaram; a chave que o objeto omitisse sairia
  // do store.
  const [estado, setEstado] = createStore(iniciar());
  const despachar = (acao: Acao) =>
    setEstado(() => reducer(snapshot(estado), acao));

  // O efeito roda de novo quando a pausa se altera; a limpeza que ele
  // devolve fecha a conexão antes disso e quando o painel sai da tela.
  createEffect(
    () => estado.pausado,
    (estaPausado) => {
      if (estaPausado) return;
      const conexao = new EventSource(URL_DOS_PLACARES);
      conexao.addEventListener("message", (mensagem) => {
        despachar({
          tipo: "lote",
          lote: lerLote(mensagem),
          chegada: Date.now(),
        });
      });
      return () => conexao.close();
    },
  );

  // O relógio vive com o painel, e não com a conexão: fora do efeito, a
  // limpeza que a função do onSettled devolve o para só quando o painel
  // sai da tela.
  onSettled(() =>
    iniciarRelogio(() => despachar({ tipo: "tique", agora: Date.now() })),
  );

  const situacao = () =>
    estado.pausado
      ? MENSAGENS.pausado
      : estado.lotes.atual
        ? ""
        : MENSAGENS.aguardando;

  return (
    <section class="painel">
      <p class="situacao" role="status">
        {situacao()}
      </p>
      <p class="atualizacao">
        {formatarAtualizacao(estado.chegada, estado.agora)}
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
          <For each={JOGOS}>
            {(jogo) => {
              const placar = () => estado.lotes.atual?.[jogo.codigo];
              return (
                <tr>
                  <td>{jogo.codigo}</td>
                  <td>{formatarPlacar(placar())}</td>
                  <td>{formatarTempo(placar())}</td>
                  <td>
                    {golsNovos(estado.lotes.anterior?.[jogo.codigo], placar())}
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
        onClick={() => despachar({ tipo: "pausa" })}>
        {estado.pausado ? ROTULOS.retomar : ROTULOS.pausar}
      </button>
    </section>
  );
}

hospedar((conteiner) => render(() => <PainelDePlacares />, conteiner));
// #endregion listagem
