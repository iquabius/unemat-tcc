// Jogos, mensagens e o servidor SSE simulado do Placar ao Vivo,
// iguais em todas as implementações web. Nada aqui depende de interface.

/** Gols de cada lado: o placar de um jogo ou o palpite do usuário. */
export interface Gols {
  mandante: number;
  visitante: number;
}

/**
 * O que a fonte envia de cada jogo: a partida (o ciclo do relógio em que
 * ela se joga), o minuto e os gols.
 */
export interface Placar extends Gols {
  partida: number;
  minuto: number;
}

export interface Jogo {
  codigo: string;
  /** Minutos em que cada lado marca, do roteiro simulado da partida. */
  roteiro: { mandante: readonly number[]; visitante: readonly number[] };
  palpite: Gols;
}

/** Placar de cada jogo num lote, pelo código. */
export type Lote = Readonly<Record<string, Placar>>;

/** Intervalo entre dois lotes do servidor. */
export const INTERVALO_MS = 1000;

/**
 * Endereço do servidor de placares. O EventSource do navegador que o abre
 * (new EventSource(URL_DOS_PLACARES)) recebe um lote a cada INTERVALO_MS,
 * num evento message com o JSON do Lote, do servidor simulado abaixo.
 */
export const URL_DOS_PLACARES = "https://placares.simulado/lotes";
export const URL_COM_RECONEXAO = `${URL_DOS_PLACARES}?reconexao`;
export const URL_COM_FREQUENCIA = `${URL_DOS_PLACARES}?frequencia`;
export const QUEDA_MS = 12500;
export const RECONEXAO_MS = 2000;
let intervaloPedido = INTERVALO_MS;
const alterarIntervalo = new EventTarget();

/** Intervalo entre dois tiques do relógio do painel. */
export const TIQUE_MS = 1000;

export const JOGOS: readonly Jogo[] = [
  {
    codigo: "FLA × PAL",
    roteiro: { mandante: [2, 55], visitante: [9, 80] },
    palpite: { mandante: 1, visitante: 0 },
  },
  {
    codigo: "COR × SAO",
    roteiro: { mandante: [15], visitante: [32] },
    palpite: { mandante: 2, visitante: 0 },
  },
  {
    codigo: "GRE × INT",
    roteiro: { mandante: [30], visitante: [42] },
    palpite: { mandante: 1, visitante: 0 },
  },
  {
    codigo: "CAM × CRU",
    roteiro: { mandante: [20, 47], visitante: [66] },
    palpite: { mandante: 2, visitante: 1 },
  },
];

export const MENSAGENS = {
  aguardando: "Aguardando placares…",
  pausado: "Pausado.",
  semJogo: "Nenhum jogo selecionado.",
  reconectando: "Reconectando…",
} as const;

/** Os rótulos do botão de pausa, que mudam com a pausa. */
export const ROTULOS = {
  pausar: "Pausar",
  retomar: "Retomar",
} as const;

/**
 * O código do jogo da linha de cima (passo -1) ou da de baixo (passo 1)
 * nos JOGOS, ou undefined na ponta e sem jogo selecionado: o que o
 * "Anterior" e o "Próximo" selecionam, e sem o qual ficam desabilitados.
 */
export function vizinho(
  codigo: string | undefined,
  passo: -1 | 1,
): string | undefined {
  const i = JOGOS.findIndex((jogo) => jogo.codigo === codigo);
  return i < 0 ? undefined : JOGOS[i + passo]?.codigo;
}

// O relógio da partida anda 1 minuto por segundo, num ciclo de 100 s: do
// minuto 0 ao 90, e 9 s de "Fim" antes de a partida recomeçar. O placar
// depende só do segundo em que o lote sai, e não de quando a conexão
// abre. Cada jogo começou 20 minutos antes do anterior.
const CICLO_S = 100;
const DURACAO_MIN = 90;
const DEFASAGEM_MIN = 20;

export function placaresEm(instante: number): Lote {
  const segundo = Math.floor(instante / 1000);
  const lote: Record<string, Placar> = {};
  JOGOS.forEach((jogo, i) => {
    const relogio = segundo + DEFASAGEM_MIN * i;
    const minuto = relogio % CICLO_S;
    const ate = (gols: readonly number[]) =>
      gols.filter((m) => m <= minuto).length;
    lote[jogo.codigo] = {
      partida: Math.floor(relogio / CICLO_S),
      minuto,
      mandante: ate(jogo.roteiro.mandante),
      visitante: ate(jogo.roteiro.visitante),
    };
  });
  return lote;
}

/** O lote de uma mensagem do servidor. */
export function lerLote(mensagem: MessageEvent): Lote {
  return JSON.parse(mensagem.data) as Lote;
}

// Conexões abertas agora, da criação ao close(), para a limpeza ao sair da
// tela.
let conexoes = 0;
let conexoesCriadas = 0;

/**
 * Conexão com o servidor simulado, com a parte da API do EventSource do
 * navegador (WHATWG, HTML Standard, § 9.2.2) que as implementações da
 * primeira rodada usam: o evento message, por addEventListener, que traz
 * um lote a cada INTERVALO_MS, e o método close(), que para os lotes na
 * hora, sem evento, como no navegador. O servidor não cai na primeira
 * rodada: a queda, o evento error e a reconexão que o navegador faz
 * sozinho entram com a segunda (ADR 0029). O temporizador é o da página,
 * para o relógio falso do teste de conformidade o controlar.
 */
class ConexaoSimulada extends EventTarget {
  readyState = 0;
  private lotes?: ReturnType<typeof setInterval>;
  private transicao?: ReturnType<typeof setTimeout>;

  constructor(
    simularQueda: boolean,
    private permiteFrequencia: boolean,
  ) {
    super();
    conexoes++;
    conexoesCriadas++;
    if (permiteFrequencia)
      alterarIntervalo.addEventListener("change", this.reagendar);
    this.abrir();
    if (simularQueda) {
      this.transicao = setTimeout(() => {
        clearInterval(this.lotes);
        this.readyState = 0;
        this.transicao = setTimeout(() => this.abrir(), RECONEXAO_MS);
        this.dispatchEvent(new Event("error"));
      }, QUEDA_MS);
    }
  }

  private abrir() {
    if (this.readyState === 2) return;
    this.readyState = 1;
    this.reagendar();
  }

  private reagendar = () => {
    if (this.readyState !== 1) return;
    clearInterval(this.lotes);
    this.lotes = setInterval(
      () => {
        const data = JSON.stringify(placaresEm(Date.now()));
        this.dispatchEvent(new MessageEvent("message", { data }));
      },
      this.permiteFrequencia ? intervaloPedido : INTERVALO_MS,
    );
  };

  close(): void {
    if (this.readyState === 2) return;
    this.readyState = 2;
    conexoes--;
    clearInterval(this.lotes);
    clearTimeout(this.transicao);
    if (this.permiteFrequencia)
      alterarIntervalo.removeEventListener("change", this.reagendar);
  }
}

// O servidor simulado toma o lugar do EventSource do navegador só na
// URL_DOS_PLACARES; qualquer outro endereço abre a conexão de verdade. É
// uma função, e não uma classe: instanceof EventSource dá falso depois do
// import, o que nada aqui testa.
const EventSourceDoNavegador = globalThis.EventSource;
function EventSourceSimulado(
  this: unknown,
  url: string | URL,
  opcoes?: EventSourceInit,
) {
  const endereco = String(url);
  return endereco === URL_DOS_PLACARES ||
    endereco === URL_COM_RECONEXAO ||
    endereco === URL_COM_FREQUENCIA
    ? new ConexaoSimulada(
        endereco !== URL_DOS_PLACARES,
        endereco === URL_COM_FREQUENCIA,
      )
    : new EventSourceDoNavegador(url, opcoes);
}
Object.assign(EventSourceSimulado, { CONNECTING: 0, OPEN: 1, CLOSED: 2 });
globalThis.EventSource = EventSourceSimulado as unknown as typeof EventSource;

/** Conexões abertas agora, para o teste de conformidade. */
export function contarConexoes(): number {
  return conexoes;
}

// Relógios abertos agora, para a limpeza ao sair da tela.
let relogios = 0;

/**
 * Chama aoTique a cada TIQUE_MS. Devolve a função que para o relógio;
 * chamá-la de novo não faz nada.
 */
export function iniciarRelogio(aoTique: () => void): () => void {
  relogios++;
  const intervalo = setInterval(aoTique, TIQUE_MS);
  let parado = false;
  return () => {
    if (parado) return;
    parado = true;
    relogios--;
    clearInterval(intervalo);
  };
}

/** Relógios abertos agora, para o teste de conformidade. */
export function contarRelogios(): number {
  return relogios;
}
Object.assign(globalThis, {
  contarConexoes,
  contarRelogios,
  contarConexoesCriadas: () => conexoesCriadas,
});

/** "2 × 1", ou "—" antes do primeiro lote. */
export function formatarPlacar(gols: Gols | undefined): string {
  return gols === undefined ? "—" : `${gols.mandante} × ${gols.visitante}`;
}

/** "41'", "Fim" depois dos 90 minutos, ou "—" antes do primeiro lote. */
export function formatarTempo(placar: Placar | undefined): string {
  if (placar === undefined) return "—";
  return placar.minuto > DURACAO_MIN ? "Fim" : `${placar.minuto}'`;
}

/**
 * Gols desde o lote anterior: "+1 × 0", "0 × +1" ou "="; "—" sem os dois
 * lotes ou quando eles são de partidas diferentes.
 */
export function golsNovos(
  anterior: Placar | undefined,
  atual: Placar | undefined,
): string {
  if (anterior === undefined || atual === undefined) return "—";
  if (atual.partida !== anterior.partida) return "—";
  const m = atual.mandante - anterior.mandante;
  const v = atual.visitante - anterior.visitante;
  if (m === 0 && v === 0) return "=";
  const lado = (n: number) => (n > 0 ? `+${n}` : "0");
  return `${lado(m)} × ${lado(v)}`;
}

/**
 * "Atualizado há 7 s": os segundos inteiros entre a chegada do lote e agora,
 * ou "" antes do primeiro lote. Nunca negativo: o agora pode ser o do último
 * tique, lido antes da chegada do lote.
 */
export function formatarAtualizacao(
  chegada: number | undefined,
  agora: number,
): string {
  if (chegada === undefined) return "";
  return `Atualizado há ${Math.max(0, Math.floor((agora - chegada) / 1000))} s`;
}

/** O placar bate com o palpite do jogo. */
export function noPalpite(jogo: Jogo, placar: Placar | undefined): boolean {
  return (
    placar !== undefined &&
    placar.mandante === jogo.palpite.mandante &&
    placar.visitante === jogo.palpite.visitante
  );
}

export function pontosDoBolao(palpite: Gols, placar?: Placar): number {
  if (!placar) return 0;
  if (
    placar.mandante === palpite.mandante &&
    placar.visitante === palpite.visitante
  )
    return 3;
  const resultado = ({ mandante, visitante }: Gols) =>
    Math.sign(mandante - visitante);
  return resultado(placar) === resultado(palpite) ? 1 : 0;
}

/** O palpite editado de cada jogo, pelo código, como o Lote. */
export type Palpites = Readonly<Record<string, Gols>>;

/** A soma dos pontos do bolão nos jogos, pelo palpite e pelo lote. */
export function totalDoBolao(
  palpites: Palpites,
  lote: Lote | undefined,
): number {
  return JOGOS.reduce(
    (soma, { codigo }) =>
      soma + pontosDoBolao(palpites[codigo], lote?.[codigo]),
    0,
  );
}

export const FREQUENCIAS = [1, 5, 10] as const;
const URL_DA_FREQUENCIA = "https://placares.simulado/frequencia";

export function pedirFrequencia(segundos: number): void {
  const pedido = new Request(URL_DA_FREQUENCIA, {
    method: "PUT",
    body: JSON.stringify(segundos),
  });
  void receberFrequencia(pedido);
}

async function receberFrequencia(pedido: Request) {
  const segundos = Number(await pedido.text());
  if (FREQUENCIAS.some((frequencia) => frequencia === segundos)) {
    intervaloPedido = segundos * 1000;
    alterarIntervalo.dispatchEvent(new Event("change"));
  }
}

export const ESPERA_FILTRO_MS = 300;
export const LATENCIA_FILTRO_MS = 500;
// Os pedidos de jogos recebidos e os que ainda esperam a resposta.
let pedidosDeJogos = 0;
let pedidosDeJogosAbertos = 0;
Object.assign(globalThis, {
  contarPedidosDeJogos: () => pedidosDeJogos,
  contarPedidosDeJogosAbertos: () => pedidosDeJogosAbertos,
});

function jogosDoTime(time: string): readonly Jogo[] {
  const busca = time.trim().toUpperCase();
  return JOGOS.filter(({ codigo }) =>
    codigo.split(" × ").some((sigla) => sigla.includes(busca)),
  );
}

export function pedirJogos(time: string): readonly Jogo[] {
  pedidosDeJogos++;
  return jogosDoTime(time);
}

/**
 * Servidor simulado, com a forma de uma chamada fetch: devolve uma Promise
 * com os jogos do time, que se resolve depois de LATENCIA_FILTRO_MS, e
 * aceita um AbortSignal, que a rejeita com um AbortError.
 */
export function buscarJogos(
  time: string,
  sinal: AbortSignal,
): Promise<readonly Jogo[]> {
  pedidosDeJogos++;
  pedidosDeJogosAbertos++;
  return new Promise((resolve, reject) => {
    const cancelar = () => {
      pedidosDeJogosAbertos--;
      clearTimeout(resposta);
      reject(new DOMException("Pedido cancelado", "AbortError"));
    };
    const resposta = setTimeout(() => {
      pedidosDeJogosAbertos--;
      sinal.removeEventListener("abort", cancelar);
      resolve(jogosDoTime(time));
    }, LATENCIA_FILTRO_MS);
    if (sinal.aborted) cancelar();
    else sinal.addEventListener("abort", cancelar, { once: true });
  });
}

/** Diferencia o cancelamento (esperado) de uma falha de verdade. */
export function foiCancelado(erro: unknown): boolean {
  return erro instanceof DOMException && erro.name === "AbortError";
}

export function vizinhoVisivel(
  jogos: readonly Jogo[],
  codigo: string | undefined,
  passo: -1 | 1,
): string | undefined {
  const i = jogos.findIndex((jogo) => jogo.codigo === codigo);
  return i < 0 ? undefined : jogos[i + passo]?.codigo;
}
