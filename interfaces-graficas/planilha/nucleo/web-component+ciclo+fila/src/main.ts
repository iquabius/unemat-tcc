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

const modelo = /* HTML */ `
  <main class="planilha">
    <h1>Orçamento do mês</h1>
    <div class="barra">
      <label for="formula"></label>
      <input id="formula" autocomplete="off" />
    </div>
    <table>
      <thead>
        <tr>
          <th>Célula</th>
          <th>Item</th>
          <th>Valor</th>
        </tr>
      </thead>
      <tbody></tbody>
    </table>
    <p class="mensagem" role="status"></p>
    <p class="salvamento" role="status"></p>
  </main>
`;

interface Linha {
  botao: HTMLButtonElement;
  valor: HTMLTableCellElement;
}

class OrcamentoDoMes extends HTMLElement {
  private rotulo!: HTMLLabelElement;
  private campo!: HTMLInputElement;
  private mensagem!: HTMLParagraphElement;
  private linhas = new Map<string, Linha>();

  // O estado: a fórmula e o valor de cada célula, as células que citam cada
  // uma (as arestas do grafo, refeitas quando uma fórmula muda) e a
  // selecionada. O rascunho é o texto do campo.
  private formulas = new Map<string, string>();
  private valores = new Map<string, Valor>();
  private dependentes = new Map<string, Set<string>>();
  private selecionada = CELULAS[0].nome;

  // O salvamento: as edições à espera, o andamento da fila, a última
  // célula cuja gravação falhou e o controlador que cancela o pedido ao
  // sair da tela. Cada montagem cria um elemento, e com ele a fila.
  private salvamento!: HTMLParagraphElement;
  private fila: Edicao[] = [];
  private andamento: "nenhum" | "salvando" | "terminado" = "nenhum";
  private falha?: string;
  private sessao = new AbortController();

  connectedCallback() {
    this.innerHTML = modelo;
    this.rotulo = this.querySelector("label")!;
    this.campo = this.querySelector("input")!;
    this.mensagem = this.querySelector(".mensagem")!;
    this.salvamento = this.querySelector(".salvamento")!;
    const corpo = this.querySelector("tbody")!;
    for (const { nome, item, inicial } of CELULAS) {
      const linha = document.createElement("tr");
      const cabeca = document.createElement("th");
      const botao = document.createElement("button");
      botao.type = "button";
      botao.textContent = nome;
      botao.addEventListener("click", () => this.selecionar(nome));
      cabeca.append(botao);
      const descricao = document.createElement("td");
      descricao.textContent = item;
      const valor = document.createElement("td");
      valor.className = "valor";
      linha.append(cabeca, descricao, valor);
      corpo.append(linha);
      this.linhas.set(nome, { botao, valor });
      this.formulas.set(nome, inicial);
      this.dependentes.set(nome, new Set());
    }
    for (const [nome, formula] of this.formulas) {
      for (const citada of referencias(formula)) {
        this.dependentes.get(citada)!.add(nome);
      }
    }
    // Na abertura, cada célula se avalia uma vez: a que cita outra ainda não
    // avaliada avalia aquela antes.
    const calcular = (nome: string): Valor => {
      if (!this.valores.has(nome)) {
        this.valores.set(nome, avaliar(this.formulas.get(nome)!, calcular));
      }
      return this.valores.get(nome)!;
    };
    for (const nome of this.formulas.keys()) {
      calcular(nome);
      this.mostrarValor(nome);
    }

    this.campo.addEventListener("keydown", (evento) => {
      if (evento.key === "Enter") {
        this.aplicar(this.selecionada, this.campo.value);
      } else if (evento.key === "Escape") {
        this.campo.value = this.formulas.get(this.selecionada)!;
      }
    });
    this.selecionar(this.selecionada);
  }

  // Sair da tela cancela o pedido em andamento e descarta a fila.
  disconnectedCallback() {
    this.sessao.abort();
    this.fila = [];
  }

  // Mostrar a fórmula da célula descarta o rascunho.
  private selecionar(nome: string) {
    this.selecionada = nome;
    for (const [outra, { botao }] of this.linhas) {
      botao.setAttribute("aria-pressed", String(outra === nome));
    }
    this.rotulo.textContent = nome;
    this.campo.value = this.formulas.get(nome)!;
    this.mostrarMensagem();
  }

  private aplicar(nome: string, formula: string) {
    if (formula === this.formulas.get(nome)) return;
    for (const citada of referencias(this.formulas.get(nome)!)) {
      this.dependentes.get(citada)!.delete(nome);
    }
    this.formulas.set(nome, formula);
    for (const citada of referencias(formula)) {
      this.dependentes.get(citada)!.add(nome);
    }
    this.propagar(nome);
    this.mostrarMensagem();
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
    this.mostrarSalvamento();
    while (this.fila.length > 0) {
      const edicao = this.fila.shift()!;
      try {
        await salvar(edicao, this.sessao.signal);
      } catch {
        if (this.sessao.signal.aborted) return;
        this.falha = edicao.nome;
        this.mostrarSalvamento();
      }
    }
    this.andamento = "terminado";
    this.mostrarSalvamento();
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

    const mudaram = new Set<string>();
    for (const nome of ordem) {
      // A célula do ciclo não se avalia: vale CICLO.
      if (this.emCiclo(nome)) {
        if (this.valores.get(nome) === CICLO) continue;
        this.valores.set(nome, CICLO);
        mudaram.add(nome);
        this.mostrarValor(nome);
        continue;
      }
      // A que saiu do ciclo se avalia, mesmo sem citada que mudou.
      const formula = this.formulas.get(nome)!;
      if (
        nome !== origem &&
        this.valores.get(nome) !== CICLO &&
        !referencias(formula).some((citada) => mudaram.has(citada))
      ) {
        continue;
      }
      const valor = avaliar(formula, (citada) => this.valores.get(citada)!);
      if (valor === this.valores.get(nome)) continue;
      this.valores.set(nome, valor);
      mudaram.add(nome);
      this.mostrarValor(nome);
    }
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

  private mostrarValor(nome: string) {
    this.linhas.get(nome)!.valor.textContent = formatar(
      this.valores.get(nome)!,
    );
  }

  private mostrarSalvamento() {
    const falha = this.falha && MENSAGENS.falha(this.falha);
    this.salvamento.textContent =
      this.andamento === "salvando"
        ? falha
          ? `${falha} ${MENSAGENS.salvando}`
          : MENSAGENS.salvando
        : this.andamento === "terminado"
          ? falha || MENSAGENS.salvo
          : "";
  }

  private mostrarMensagem() {
    const valor = this.valores.get(this.selecionada);
    this.mensagem.textContent =
      valor === CICLO
        ? MENSAGEM_DE_CICLO
        : valor === ERRO
          ? MENSAGEM_DE_ERRO
          : "";
  }
}

customElements.define("orcamento-do-mes", OrcamentoDoMes);

hospedar((conteiner) => {
  const planilha = document.createElement("orcamento-do-mes");
  conteiner.append(planilha);
  return () => planilha.remove();
});
