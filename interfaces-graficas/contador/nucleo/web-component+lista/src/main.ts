import "../../../estilo.css";

const modelo = /* HTML */ `
  <main class="lista-contadores">
    <div><button class="adicionar">Adicionar contador</button></div>
    <ol role="list"></ol>
    <div>Total: <output class="total"></output></div>
  </main>
`;

type Item = { id: number; valor: number };

class ContadorElemento extends HTMLElement {
  private itens: Item[] = [];
  private proximo = 2;
  private lista!: HTMLOListElement;
  private total!: HTMLOutputElement;

  connectedCallback() {
    this.itens = [
      { id: 1, valor: Number(this.getAttribute("valor-inicial") ?? 0) },
    ];
    this.proximo = 2;
    this.innerHTML = modelo;
    this.lista = this.querySelector("ol")!;
    this.total = this.querySelector(".total")!;
    this.querySelector(".adicionar")!.addEventListener("click", () => {
      const item = { id: this.proximo++, valor: 0 };
      this.itens.push(item);
      this.adicionarLinha(item);
      this.atualizarTotal();
    });
    this.adicionarLinha(this.itens[0]);
    this.atualizarTotal();
  }

  private adicionarLinha(item: Item) {
    const linha = document.createElement("li");
    linha.dataset.contador = String(item.id);
    const rotulo = document.createElement("span");
    rotulo.textContent = `Contador ${item.id}`;
    const valor = document.createElement("output");
    valor.textContent = String(item.valor);
    const incrementar = document.createElement("button");
    incrementar.className = "incrementar";
    incrementar.ariaLabel = `Incrementar contador ${item.id}`;
    incrementar.textContent = "+";
    incrementar.addEventListener("click", () => {
      item.valor++;
      valor.textContent = String(item.valor);
      this.atualizarTotal();
    });
    const remover = document.createElement("button");
    remover.className = "remover";
    remover.ariaLabel = `Remover contador ${item.id}`;
    remover.textContent = "Remover";
    remover.addEventListener("click", () => {
      this.itens = this.itens.filter(({ id }) => id !== item.id);
      linha.remove();
      this.atualizarTotal();
    });
    linha.append(rotulo, valor, incrementar, remover);
    this.lista.append(linha);
  }

  private atualizarTotal() {
    this.total.textContent = String(
      this.itens.reduce((soma, item) => soma + item.valor, 0),
    );
  }
}

customElements.define("contador-elemento", ContadorElemento);
