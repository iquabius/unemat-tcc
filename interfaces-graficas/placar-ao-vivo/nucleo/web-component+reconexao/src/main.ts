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

const modelo = /* HTML */ `
  <section class="painel">
    <p class="situacao" role="status"></p>
    <p class="atualizacao"></p>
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
      <tbody></tbody>
    </table>
    <div class="navegacao">
      <button type="button" class="anterior" disabled>
        <span aria-hidden="true">↑</span> Anterior
      </button>
      <button type="button" class="proximo" disabled>
        <span aria-hidden="true">↓</span> Próximo
      </button>
    </div>
    <button type="button" class="pausa">${ROTULOS.pausar}</button>
    <section class="detalhe">
      <p class="detalhe-jogo"></p>
      <dl hidden>
        <dt>Placar</dt>
        <dd></dd>
        <dt>Tempo</dt>
        <dd></dd>
        <dt>Gols novos</dt>
        <dd></dd>
        <dt>Palpite</dt>
        <dd></dd>
      </dl>
    </section>
  </section>
`;

interface Celulas {
  linha: HTMLTableRowElement;
  placar: HTMLTableCellElement;
  tempo: HTMLTableCellElement;
  golsNovos: HTMLTableCellElement;
}

class PainelDePlacares extends HTMLElement {
  private situacao!: HTMLParagraphElement;
  private atualizacao!: HTMLParagraphElement;
  private pausa!: HTMLButtonElement;
  private anterior!: HTMLButtonElement;
  private proximo!: HTMLButtonElement;
  private detalheJogo!: HTMLParagraphElement;
  private detalheDados!: HTMLDListElement;
  private detalheValores: HTMLElement[] = [];
  private celulas = new Map<string, Celulas>();

  // Estado da coordenação: a conexão aberta (nenhuma em pausa), os dois
  // últimos lotes, o atual e o anterior, que dão os gols novos da linha e
  // do painel de detalhe, a hora em que o último chegou e o relógio, que
  // vive com o painel, e não com a conexão.
  private conexao?: EventSource;
  private lotes: { anterior?: Lote; atual?: Lote } = {};
  private chegada?: number;
  private pararRelogio?: () => void;
  // O código do jogo selecionado, nenhum na abertura: a seleção fica presa
  // ao jogo, e não à posição da linha.
  private selecionado?: string;

  connectedCallback() {
    this.innerHTML = modelo;
    this.situacao = this.querySelector(".situacao")!;
    this.atualizacao = this.querySelector(".atualizacao")!;
    this.pausa = this.querySelector(".pausa")!;
    this.anterior = this.querySelector(".anterior")!;
    this.proximo = this.querySelector(".proximo")!;
    this.detalheJogo = this.querySelector(".detalhe-jogo")!;
    this.detalheDados = this.querySelector(".detalhe dl")!;
    this.detalheValores = [...this.detalheDados.querySelectorAll("dd")];
    const corpo = this.querySelector("tbody")!;
    const celula = (texto: string) => {
      const td = document.createElement("td");
      td.textContent = texto;
      return td;
    };
    for (const jogo of JOGOS) {
      const celulas = {
        linha: document.createElement("tr"),
        placar: celula(formatarPlacar(undefined)),
        tempo: celula(formatarTempo(undefined)),
        golsNovos: celula(golsNovos(undefined, undefined)),
      };
      celulas.linha.append(
        celula(jogo.codigo),
        celulas.placar,
        celulas.tempo,
        celulas.golsNovos,
        celula(formatarPlacar(jogo.palpite)),
      );
      // A linha entra na ordem do Tab, e o Enter e o Espaço a selecionam
      // como o clique; o preventDefault() impede o Espaço de rolar a
      // página.
      celulas.linha.tabIndex = 0;
      celulas.linha.addEventListener("click", () =>
        this.selecionar(jogo.codigo),
      );
      celulas.linha.addEventListener("keydown", (evento) => {
        if (evento.key !== "Enter" && evento.key !== " ") return;
        evento.preventDefault();
        this.selecionar(jogo.codigo);
      });
      corpo.append(celulas.linha);
      this.celulas.set(jogo.codigo, celulas);
    }

    this.pausa.addEventListener("click", () => this.alternarPausa());
    this.anterior.addEventListener("click", () => this.andar(-1));
    this.proximo.addEventListener("click", () => this.andar(1));
    this.situacao.textContent = MENSAGENS.aguardando;
    this.mostrarDetalhe();
    this.conectar();
    this.pararRelogio = iniciarRelogio(() => this.mostrarAtualizacao());
  }

  // Sem isto, o servidor continua enviando lotes, e o relógio continua
  // batendo, para um painel fora da página.
  disconnectedCallback() {
    this.conexao?.close();
    this.pararRelogio?.();
  }

  private conectar() {
    this.conexao = new EventSource(URL_COM_RECONEXAO);
    this.conexao.addEventListener("message", (mensagem) =>
      this.receber(lerLote(mensagem)),
    );
    // Na queda, o EventSource tenta de novo sozinho, e os lotes da tabela
    // ficam até o próximo chegar. O error também sai quando ele desiste,
    // com o readyState em CLOSED, e aí não há reconexão a anunciar.
    this.conexao.addEventListener("error", () => {
      if (this.conexao?.readyState === EventSource.CONNECTING)
        this.situacao.textContent = MENSAGENS.reconectando;
    });
  }

  private alternarPausa() {
    if (this.conexao) {
      this.conexao.close();
      this.conexao = undefined;
      this.pausa.textContent = ROTULOS.retomar;
      this.situacao.textContent = MENSAGENS.pausado;
    } else {
      this.conectar();
      this.pausa.textContent = ROTULOS.pausar;
      this.situacao.textContent = this.lotes.atual ? "" : MENSAGENS.aguardando;
    }
  }

  private receber(lote: Lote) {
    this.lotes = { anterior: this.lotes.atual, atual: lote };
    for (const jogo of JOGOS) {
      const celulas = this.celulas.get(jogo.codigo)!;
      const placar = lote[jogo.codigo];
      celulas.placar.textContent = formatarPlacar(placar);
      celulas.tempo.textContent = formatarTempo(placar);
      celulas.golsNovos.textContent = golsNovos(
        this.lotes.anterior?.[jogo.codigo],
        placar,
      );
      celulas.linha.classList.toggle("alerta", noPalpite(jogo, placar));
    }
    this.chegada = Date.now();
    this.situacao.textContent = "";
    this.mostrarAtualizacao();
    this.mostrarDetalhe();
  }

  private selecionar(codigo: string) {
    this.selecionado = codigo;
    for (const [codigoDaLinha, { linha }] of this.celulas) {
      if (codigoDaLinha === codigo) linha.setAttribute("aria-current", "true");
      else linha.removeAttribute("aria-current");
    }
    this.anterior.disabled = vizinho(codigo, -1) === undefined;
    this.proximo.disabled = vizinho(codigo, 1) === undefined;
    this.mostrarDetalhe();
  }

  // O botão com o foco que fica desabilitado passa o foco ao outro, para
  // quem usa o teclado não o perder na página.
  private andar(passo: -1 | 1) {
    const [botao, outro] =
      passo < 0 ? [this.anterior, this.proximo] : [this.proximo, this.anterior];
    const codigo = vizinho(this.selecionado, passo);
    if (codigo === undefined) return;
    const tinhaFoco = document.activeElement === botao;
    this.selecionar(codigo);
    if (tinhaFoco && vizinho(codigo, passo) === undefined) outro.focus();
  }

  // Chamada a cada lote e a cada seleção: o painel de detalhe muda pelos
  // dois.
  private mostrarDetalhe() {
    const jogo = JOGOS.find(({ codigo }) => codigo === this.selecionado);
    this.detalheJogo.textContent = jogo?.codigo ?? MENSAGENS.semJogo;
    this.detalheDados.hidden = jogo === undefined;
    if (jogo === undefined) return;
    const placar = this.lotes.atual?.[jogo.codigo];
    const valores = [
      formatarPlacar(placar),
      formatarTempo(placar),
      golsNovos(this.lotes.anterior?.[jogo.codigo], placar),
      formatarPlacar(jogo.palpite),
    ];
    valores.forEach((texto, i) => (this.detalheValores[i].textContent = texto));
  }

  // Chamada a cada lote e a cada tique: o mesmo texto muda pelos dois.
  private mostrarAtualizacao() {
    this.atualizacao.textContent = formatarAtualizacao(
      this.chegada,
      Date.now(),
    );
  }
}

customElements.define("painel-de-placares", PainelDePlacares);

hospedar((conteiner) => {
  const painel = document.createElement("painel-de-placares");
  conteiner.append(painel);
  return () => painel.remove();
});
