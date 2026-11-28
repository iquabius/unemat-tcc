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

const modelo = /* HTML */ `
  <section class="painel">
    <p class="situacao" role="status"></p>
    <p class="atualizacao"></p>
    <label>Time <input class="filtro" /></label>
    <p class="sem-jogos" hidden>${MENSAGENS.semResultado}</p>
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
    <label
      >Frequência
      <select class="frequencia"></select
    ></label>
    <section class="bolao" aria-label="Bolão"></section>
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
  palpite: HTMLTableCellElement;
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
  // Os pontos de cada jogo no bolão, pelo código, e o total.
  private pontos = new Map<string, HTMLOutputElement>();
  private total!: HTMLOutputElement;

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
  // O palpite do bolão de cada jogo, pelo código: começa no do domínio, e
  // os campos do bolão o editam.
  private palpites: Record<string, Gols> = Object.fromEntries(
    JOGOS.map((jogo) => [jogo.codigo, { ...jogo.palpite }]),
  );
  // Os jogos do resultado do filtro, todos na abertura, sem pedido, e a
  // espera da busca agendada e o pedido em andamento, que uma edição nova
  // e a saída cancelam.
  private jogos: readonly Jogo[] = JOGOS;
  private esperaDoFiltro?: ReturnType<typeof setTimeout>;
  private pedidoDoFiltro?: AbortController;

  connectedCallback() {
    pedirFrequencia(1);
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
        palpite: celula(formatarPlacar(jogo.palpite)),
      };
      celulas.linha.append(
        celula(jogo.codigo),
        celulas.placar,
        celulas.tempo,
        celulas.golsNovos,
        celulas.palpite,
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

    this.montarBolao();
    // A escolha vai ao servidor num pedido à parte, e a conexão continua.
    const frequencia = this.querySelector<HTMLSelectElement>(".frequencia")!;
    for (const segundos of FREQUENCIAS) {
      const opcao = document.createElement("option");
      opcao.value = String(segundos);
      opcao.textContent = `${segundos} s`;
      frequencia.append(opcao);
    }
    frequencia.addEventListener("change", () =>
      pedirFrequencia(Number(frequencia.value)),
    );
    const filtro = this.querySelector<HTMLInputElement>(".filtro")!;
    filtro.addEventListener("input", () => this.filtrar(filtro.value));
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
    clearTimeout(this.esperaDoFiltro);
    this.pedidoDoFiltro?.abort();
    this.conexao?.close();
    this.pararRelogio?.();
  }

  // Só a última edição pede os jogos, ESPERA_FILTRO_MS depois dela, e só
  // a resposta do último pedido chega à tela.
  private filtrar(time: string) {
    clearTimeout(this.esperaDoFiltro);
    this.pedidoDoFiltro?.abort();
    this.esperaDoFiltro = setTimeout(() => {
      const pedido = new AbortController();
      this.pedidoDoFiltro = pedido;
      buscarJogos(time, pedido.signal).then(
        (jogos) => {
          this.jogos = jogos;
          this.mostrarFiltro();
        },
        (erro) => {
          if (!foiCancelado(erro)) throw erro;
        },
      );
    }, ESPERA_FILTRO_MS);
  }

  // As linhas fora do resultado se escondem, a seleção que sai se limpa,
  // e o Anterior e o Próximo se recalculam pelo resultado.
  private mostrarFiltro() {
    for (const [codigo, { linha }] of this.celulas)
      linha.hidden = !this.jogos.some((jogo) => jogo.codigo === codigo);
    this.querySelector<HTMLElement>(".sem-jogos")!.hidden =
      this.jogos.length > 0;
    this.selecionar(
      this.jogos.some(({ codigo }) => codigo === this.selecionado)
        ? this.selecionado
        : undefined,
    );
  }

  // Uma linha por jogo, com o código, os dois campos do palpite e os
  // pontos, e o total no fim.
  private montarBolao() {
    const bolao = this.querySelector(".bolao")!;
    for (const jogo of JOGOS) {
      const linha = document.createElement("div");
      linha.append(`${jogo.codigo} `);
      for (const lado of ["mandante", "visitante"] as const) {
        const campo = document.createElement("input");
        campo.type = "number";
        campo.min = "0";
        campo.value = String(this.palpites[jogo.codigo][lado]);
        campo.setAttribute("aria-label", `${jogo.codigo}: gols do ${lado}`);
        campo.addEventListener("input", () =>
          this.editarPalpite(jogo.codigo, lado, campo),
        );
        linha.append(campo, " ");
      }
      const pontos = document.createElement("output");
      linha.append(pontos);
      this.pontos.set(jogo.codigo, pontos);
      bolao.append(linha);
    }
    this.total = document.createElement("output");
    this.total.className = "total";
    bolao.append(this.total);
    this.mostrarBolao();
  }

  // O campo vazio ou negativo vale 0, e o campo passa a mostrar o número
  // guardado.
  private editarPalpite(
    codigo: string,
    lado: "mandante" | "visitante",
    campo: HTMLInputElement,
  ) {
    const gols = Math.max(0, Math.trunc(Number(campo.value)) || 0);
    this.palpites[codigo][lado] = gols;
    campo.value = String(gols);
    this.mostrarBolao();
    this.mostrarDetalhe();
  }

  // Chamada a cada lote e a cada edição do palpite: os pontos, o palpite da
  // tabela e o destaque mudam pelos dois.
  private mostrarBolao() {
    for (const jogo of JOGOS) {
      const palpite = this.palpites[jogo.codigo];
      const placar = this.lotes.atual?.[jogo.codigo];
      const celulas = this.celulas.get(jogo.codigo)!;
      celulas.palpite.textContent = formatarPlacar(palpite);
      celulas.linha.classList.toggle(
        "alerta",
        noPalpite({ ...jogo, palpite }, placar),
      );
      const pontos = pontosDoBolao(palpite, placar);
      this.pontos.get(jogo.codigo)!.textContent = `${pontos} pontos`;
    }
    const total = totalDoBolao(this.palpites, this.lotes.atual);
    this.total.textContent = `Total: ${total} pontos`;
  }

  private conectar() {
    this.conexao = new EventSource(URL_COM_FREQUENCIA);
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
    }
    this.chegada = Date.now();
    this.situacao.textContent = "";
    this.mostrarAtualizacao();
    this.mostrarDetalhe();
    this.mostrarBolao();
  }

  private selecionar(codigo: string | undefined) {
    this.selecionado = codigo;
    for (const [codigoDaLinha, { linha }] of this.celulas) {
      if (codigoDaLinha === codigo) linha.setAttribute("aria-current", "true");
      else linha.removeAttribute("aria-current");
    }
    this.anterior.disabled =
      vizinhoVisivel(this.jogos, codigo, -1) === undefined;
    this.proximo.disabled = vizinhoVisivel(this.jogos, codigo, 1) === undefined;
    this.mostrarDetalhe();
  }

  // O botão com o foco que fica desabilitado passa o foco ao outro, para
  // quem usa o teclado não o perder na página.
  private andar(passo: -1 | 1) {
    const [botao, outro] =
      passo < 0 ? [this.anterior, this.proximo] : [this.proximo, this.anterior];
    const codigo = vizinhoVisivel(this.jogos, this.selecionado, passo);
    if (codigo === undefined) return;
    const tinhaFoco = document.activeElement === botao;
    this.selecionar(codigo);
    if (tinhaFoco && vizinhoVisivel(this.jogos, codigo, passo) === undefined)
      outro.focus();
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
      formatarPlacar(this.palpites[jogo.codigo]),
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
