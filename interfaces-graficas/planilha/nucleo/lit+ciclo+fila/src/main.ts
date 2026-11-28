import { LitElement, html } from "lit";
import { state } from "lit/decorators.js";
import {
  CELULAS,
  CICLO,
  ERRO,
  MENSAGEM_DE_CICLO,
  MENSAGEM_DE_ERRO,
  MENSAGENS,
  avaliar,
  formatar,
  referencias,
  salvar,
  type Edicao,
  type Valor,
} from "../../../dominio";
import "../../../estilo.css";
import { hospedar } from "../../../../pagina";

class OrcamentoDoMes extends LitElement {
  // O estado: a fórmula e o valor de cada célula, as células que citam cada
  // uma (as arestas do grafo, refeitas quando uma fórmula muda), a
  // selecionada e o rascunho, o texto do campo. Os mapas da fórmula e do
  // valor se trocam por uma cópia a cada alteração, porque o Lit compara
  // o @state() por referência e só agenda o render() de novo quando ela
  // muda. As arestas não aparecem na tela, não são @state() e se alteram
  // no lugar, como no Web Component.
  @state() private formulas: ReadonlyMap<string, string> = new Map();
  @state() private valores: ReadonlyMap<string, Valor> = new Map();
  private dependentes = new Map<string, Set<string>>();
  @state() private selecionada = CELULAS[0].nome;
  @state() private rascunho = "";

  // O salvamento: o andamento e a última célula cuja gravação falhou, que
  // a tela mostra, em @state(); as edições à espera e o controlador que
  // cancela o pedido ao sair da tela, que ela não mostra, em campos
  // comuns, como no Web Component. Cada montagem cria um elemento.
  @state() private andamento: "nenhum" | "salvando" | "terminado" = "nenhum";
  @state() private falha?: string;
  private fila: Edicao[] = [];
  private sessao = new AbortController();

  // Sem shadow DOM, como o Web Component, para o estilo.css valer.
  protected override createRenderRoot() {
    return this;
  }

  override connectedCallback() {
    super.connectedCallback();
    const formulas = new Map<string, string>();
    for (const { nome, inicial } of CELULAS) {
      formulas.set(nome, inicial);
      this.dependentes.set(nome, new Set());
    }
    for (const [nome, formula] of formulas) {
      for (const citada of referencias(formula)) {
        this.dependentes.get(citada)!.add(nome);
      }
    }
    // Na abertura, cada célula se avalia uma vez: a que cita outra ainda não
    // avaliada avalia aquela antes.
    const valores = new Map<string, Valor>();
    const calcular = (nome: string): Valor => {
      if (!valores.has(nome)) {
        valores.set(nome, avaliar(formulas.get(nome)!, calcular));
      }
      return valores.get(nome)!;
    };
    for (const nome of formulas.keys()) calcular(nome);
    this.formulas = formulas;
    this.valores = valores;
    this.selecionar(this.selecionada);
  }

  // Sair da tela cancela o pedido em andamento e descarta a fila.
  override disconnectedCallback() {
    super.disconnectedCallback();
    this.sessao.abort();
    this.fila = [];
  }

  private tratarTecla(evento: KeyboardEvent) {
    if (evento.key === "Enter") {
      this.aplicar(this.selecionada, this.rascunho);
    } else if (evento.key === "Escape") {
      this.rascunho = this.formulas.get(this.selecionada)!;
    }
  }

  // Mostrar a fórmula da célula descarta o rascunho.
  private selecionar(nome: string) {
    this.selecionada = nome;
    this.rascunho = this.formulas.get(nome)!;
  }

  private aplicar(nome: string, formula: string) {
    if (formula === this.formulas.get(nome)) return;
    for (const citada of referencias(this.formulas.get(nome)!)) {
      this.dependentes.get(citada)!.delete(nome);
    }
    this.formulas = new Map(this.formulas).set(nome, formula);
    for (const citada of referencias(formula)) {
      this.dependentes.get(citada)!.add(nome);
    }
    this.propagar(nome);
    this.enfileirar({ nome, formula });
  }

  // A edição que encontra a fila parada começa outra rodada, sem a falha
  // da anterior.
  private enfileirar(edicao: Edicao) {
    this.fila.push(edicao);
    if (this.andamento === "salvando") return;
    this.falha = undefined;
    void this.salvarFila();
  }

  // Um pedido por vez, na ordem da fila. A falha não se refaz; o pedido
  // cancelado ao sair da tela para a fila sem mexer na tela.
  private async salvarFila() {
    this.andamento = "salvando";
    while (this.fila.length > 0) {
      const edicao = this.fila.shift()!;
      try {
        await salvar(edicao, this.sessao.signal);
      } catch {
        if (this.sessao.signal.aborted) return;
        this.falha = edicao.nome;
      }
    }
    this.andamento = "terminado";
  }

  // Avalia a célula e, na ordem das dependências, cada dependente uma vez, e
  // só a que cita uma célula que mudou de valor.
  private propagar(origem: string) {
    const ordem: string[] = [];
    const visitadas = new Set<string>();
    const visitar = (nome: string) => {
      if (visitadas.has(nome)) return;
      visitadas.add(nome);
      for (const dependente of this.dependentes.get(nome)!) visitar(dependente);
      ordem.unshift(nome);
    };
    visitar(origem);

    const valores = new Map(this.valores);
    const mudaram = new Set<string>();
    for (const nome of ordem) {
      // A célula do ciclo não se avalia: vale CICLO.
      if (this.emCiclo(nome)) {
        if (valores.get(nome) === CICLO) continue;
        valores.set(nome, CICLO);
        mudaram.add(nome);
        continue;
      }
      // A que saiu do ciclo se avalia, mesmo sem citada que mudou.
      const formula = this.formulas.get(nome)!;
      if (
        nome !== origem &&
        valores.get(nome) !== CICLO &&
        !referencias(formula).some((citada) => mudaram.has(citada))
      ) {
        continue;
      }
      const valor = avaliar(formula, (citada) => valores.get(citada)!);
      if (valor === valores.get(nome)) continue;
      valores.set(nome, valor);
      mudaram.add(nome);
    }
    this.valores = valores;
  }

  // A célula está num ciclo quando, seguindo as que a citam, se volta a ela.
  private emCiclo(nome: string) {
    const visitadas = new Set<string>();
    const volta = (atual: string): boolean => {
      for (const dependente of this.dependentes.get(atual)!) {
        if (dependente === nome) return true;
        if (visitadas.has(dependente)) continue;
        visitadas.add(dependente);
        if (volta(dependente)) return true;
      }
      return false;
    };
    return volta(nome);
  }

  override render() {
    const valor = this.valores.get(this.selecionada);
    const mensagem =
      valor === CICLO
        ? MENSAGEM_DE_CICLO
        : valor === ERRO
          ? MENSAGEM_DE_ERRO
          : "";
    const falha = this.falha && MENSAGENS.falha(this.falha);
    const salvamento =
      this.andamento === "salvando"
        ? falha
          ? `${falha} ${MENSAGENS.salvando}`
          : MENSAGENS.salvando
        : this.andamento === "terminado"
          ? falha || MENSAGENS.salvo
          : "";

    return html`
      <main class="planilha">
        <h1>Orçamento do mês</h1>
        <div class="barra">
          <label for="formula">${this.selecionada}</label>
          <input
            id="formula"
            autocomplete="off"
            .value=${this.rascunho}
            @input=${(evento: Event) =>
              (this.rascunho = (evento.target as HTMLInputElement).value)}
            @keydown=${this.tratarTecla}
          />
        </div>
        <table>
          <thead>
            <tr>
              <th>Célula</th>
              <th>Item</th>
              <th>Valor</th>
            </tr>
          </thead>
          <tbody>
            ${CELULAS.map(
              ({ nome, item }) => html`
                <tr>
                  <th>
                    <button
                      type="button"
                      aria-pressed=${String(nome === this.selecionada)}
                      @click=${() => this.selecionar(nome)}
                    >
                      ${nome}
                    </button>
                  </th>
                  <td>${item}</td>
                  <td class="valor">${formatar(this.valores.get(nome)!)}</td>
                </tr>
              `,
            )}
          </tbody>
        </table>
        <p class="mensagem" role="status">${mensagem}</p>
        <p class="salvamento" role="status">${salvamento}</p>
      </main>
    `;
  }
}

customElements.define("orcamento-do-mes", OrcamentoDoMes);

hospedar((conteiner) => {
  const planilha = document.createElement("orcamento-do-mes");
  conteiner.append(planilha);
  return () => planilha.remove();
});
