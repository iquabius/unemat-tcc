import {
  createEffect,
  createStore,
  For,
  from,
  onSettled,
  Show,
} from "solid-js";
import { render } from "@solidjs/web";
import { BehaviorSubject, Observable, Subject, defer, scan } from "rxjs";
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
  noPalpite,
  registrarInscricao,
  vizinho,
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
};

// A hora vem na ação, e não do reducer, que tem de ser puro.
type Acao =
  | { tipo: "pausa" }
  | { tipo: "lote"; lote: Lote; chegada: number }
  | { tipo: "tique"; agora: number }
  | { tipo: "selecionar"; codigo: string };

function iniciar(): Estado {
  return {
    pausado: false,
    lotes: {},
    chegada: undefined,
    agora: Date.now(),
    selecionado: undefined,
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
  }
}

// A ponte do fluxo de ações à tela: o scan acumula as ações pelo reducer, e
// o BehaviorSubject guarda o último estado, que o store derivado recebe pelo
// from. O scan só corre enquanto a tela está inscrita e recomeça do último
// estado numa inscrição nova; o from desinscreve ao sair da tela.
function criarLoja(inicial: Estado) {
  const acoes$ = new Subject<Acao>();
  const estado$ = new BehaviorSubject(inicial);
  const acumulado$ = defer(() =>
    acoes$.pipe(scan(reducer, estado$.getValue())),
  );
  return {
    despachar: (acao: Acao) => acoes$.next(acao),
    estado$: new Observable<Estado>((assinante) => {
      const inscricao = acumulado$.subscribe((estado) => estado$.next(estado));
      inscricao.add(estado$.subscribe(assinante));
      inscricao.add(registrarInscricao());
      return inscricao;
    }),
  };
}

function PainelDePlacares() {
  const inicial = iniciar();
  const loja = criarLoja(inicial);
  // O store derivado recebe cada estado que o fluxo emite e notifica só as
  // chaves que mudaram. O shallow troca os valores por referência, como o
  // setter do Solid com reducer: sem ele, o store encaixaria os objetos
  // aninhados que chegam do fluxo nos que já guarda.
  const [estado] = createStore<Estado>(() => from(loja.estado$), inicial, {
    shallow: true,
  });
  const despachar = loja.despachar;
  // Os botões que o tratador do outro chama, para passar o foco.
  let anterior!: HTMLButtonElement;
  let proximo!: HTMLButtonElement;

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

  // O Enter e o Espaço com o foco na linha a selecionam como o clique; o
  // preventDefault() impede o Espaço de rolar a página.
  function teclarNaLinha(evento: KeyboardEvent, codigo: string) {
    if (evento.key !== "Enter" && evento.key !== " ") return;
    evento.preventDefault();
    despachar({ tipo: "selecionar", codigo });
  }

  // O botão com o foco que fica desabilitado passa o foco ao outro, para
  // quem usa o teclado não o perder na página.
  function andar(passo: -1 | 1) {
    const [botao, outro] =
      passo < 0 ? [anterior, proximo] : [proximo, anterior];
    const codigo = vizinho(estado.selecionado, passo);
    if (codigo === undefined) return;
    const tinhaFoco = document.activeElement === botao;
    despachar({ tipo: "selecionar", codigo });
    if (tinhaFoco && vizinho(codigo, passo) === undefined) outro.focus();
  }

  const situacao = () =>
    estado.pausado
      ? MENSAGENS.pausado
      : estado.lotes.atual
        ? ""
        : MENSAGENS.aguardando;
  const jogoSelecionado = () =>
    JOGOS.find(({ codigo }) => codigo === estado.selecionado);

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
            <th>Palpite</th>
          </tr>
        </thead>
        <tbody>
          <For each={JOGOS}>
            {(jogo) => {
              const placar = () => estado.lotes.atual?.[jogo.codigo];
              return (
                <tr
                  class={{ alerta: noPalpite(jogo, placar()) }}
                  tabindex="0"
                  aria-current={
                    jogo.codigo === estado.selecionado ? "true" : undefined
                  }
                  onClick={() =>
                    despachar({ tipo: "selecionar", codigo: jogo.codigo })
                  }
                  onKeyDown={(evento) => teclarNaLinha(evento, jogo.codigo)}
                >
                  <td>{jogo.codigo}</td>
                  <td>{formatarPlacar(placar())}</td>
                  <td>{formatarTempo(placar())}</td>
                  <td>
                    {golsNovos(estado.lotes.anterior?.[jogo.codigo], placar())}
                  </td>
                  <td>{formatarPlacar(jogo.palpite)}</td>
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
          disabled={vizinho(estado.selecionado, -1) === undefined}
          onClick={() => andar(-1)}
        >
          <span aria-hidden="true">↑</span> Anterior
        </button>
        <button
          type="button"
          class="proximo"
          ref={proximo}
          disabled={vizinho(estado.selecionado, 1) === undefined}
          onClick={() => andar(1)}
        >
          <span aria-hidden="true">↓</span> Próximo
        </button>
      </div>
      <button
        type="button"
        class="pausa"
        onClick={() => despachar({ tipo: "pausa" })}
      >
        {estado.pausado ? ROTULOS.retomar : ROTULOS.pausar}
      </button>
      <section class="detalhe">
        <p class="detalhe-jogo">
          {jogoSelecionado()?.codigo ?? MENSAGENS.semJogo}
        </p>
        <Show when={jogoSelecionado()}>
          {(jogo) => {
            const placar = () => estado.lotes.atual?.[jogo().codigo];
            return (
              <dl>
                <dt>Placar</dt>
                <dd>{formatarPlacar(placar())}</dd>
                <dt>Tempo</dt>
                <dd>{formatarTempo(placar())}</dd>
                <dt>Gols novos</dt>
                <dd>
                  {golsNovos(estado.lotes.anterior?.[jogo().codigo], placar())}
                </dd>
                <dt>Palpite</dt>
                <dd>{formatarPlacar(jogo().palpite)}</dd>
              </dl>
            );
          }}
        </Show>
      </section>
    </section>
  );
}

hospedar((conteiner) => render(() => <PainelDePlacares />, conteiner));
