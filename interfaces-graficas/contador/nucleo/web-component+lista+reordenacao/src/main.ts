import { hospedar } from "../../../../pagina";
import "../../../estilo.css";

const modelo = /* HTML */ `
  <main class="lista-contadores">
    <div><button class="adicionar">Adicionar contador</button></div>
    <ol role="list"></ol>
    <div>Total: <output class="total"></output></div>
  </main>
`;

type Item = { id: number; valor: number };
type Gesto = { ponteiro: number; origem: number; alvo: number | null };

function alvoDoPonteiro(lista: HTMLOListElement, x: number, y: number) {
  const linha = document
    .elementFromPoint(x, y)
    ?.closest<HTMLLIElement>("li[data-contador]");
  return linha?.parentElement === lista ? Number(linha.dataset.contador) : null;
}

class ContadorElemento extends HTMLElement {
  private itens: Item[] = [];
  private proximo = 2;
  private lista!: HTMLOListElement;
  private total!: HTMLOutputElement;
  private gesto: Gesto | null = null;

  connectedCallback() {
    this.itens = [
      { id: 1, valor: Number(this.getAttribute("valor-inicial") ?? 0) },
    ];
    this.proximo = 2;
    this.innerHTML = modelo;
    this.lista = this.querySelector("ol")!;
    this.total = this.querySelector(".total")!;
    this.lista.addEventListener("pointermove", (evento) => {
      if (this.gesto?.ponteiro !== evento.pointerId) return;
      this.gesto.alvo = alvoDoPonteiro(
        this.lista,
        evento.clientX,
        evento.clientY,
      );
      this.atualizarMarcas();
    });
    this.lista.addEventListener("pointerup", (evento) => {
      const gesto = this.gesto;
      if (gesto?.ponteiro !== evento.pointerId) return;
      const alvo = alvoDoPonteiro(this.lista, evento.clientX, evento.clientY);
      this.cancelar(evento);
      if (alvo !== null)
        this.mover(
          gesto.origem,
          this.itens.findIndex(({ id }) => id === alvo),
        );
    });
    this.lista.addEventListener("pointercancel", (evento) =>
      this.cancelar(evento),
    );
    this.lista.addEventListener("lostpointercapture", (evento) =>
      this.cancelar(evento),
    );
    this.querySelector(".adicionar")!.addEventListener("click", () => {
      const item = { id: this.proximo++, valor: 0 };
      this.itens.push(item);
      this.adicionarLinha(item);
      this.atualizarTotal();
    });
    this.adicionarLinha(this.itens[0]);
    this.atualizarTotal();
  }

  private mover(id: number, destino: number) {
    const origem = this.itens.findIndex((item) => item.id === id);
    if (
      origem < 0 ||
      destino < 0 ||
      destino >= this.itens.length ||
      destino === origem
    )
      return false;
    const [item] = this.itens.splice(origem, 1);
    this.itens.splice(destino, 0, item);
    const linha = this.lista.children[origem];
    this.lista.insertBefore(
      linha,
      this.lista.children[destino + Number(origem < destino)] ?? null,
    );
    this.atualizarLimites();
    return true;
  }

  private cancelar(evento: PointerEvent) {
    if (this.gesto?.ponteiro !== evento.pointerId) return;
    this.gesto = null;
    this.atualizarMarcas();
  }

  private atualizarMarcas() {
    for (const linha of this.lista.children) {
      const id = Number((linha as HTMLElement).dataset.contador);
      linha.toggleAttribute("data-arrastando", this.gesto?.origem === id);
      linha.toggleAttribute(
        "data-alvo",
        this.gesto?.alvo === id && this.gesto.origem !== id,
      );
    }
  }

  private atualizarLimites() {
    for (const [indice, linha] of [...this.lista.children].entries()) {
      linha.querySelector<HTMLButtonElement>(".subir")!.disabled = indice === 0;
      linha.querySelector<HTMLButtonElement>(".descer")!.disabled =
        indice === this.itens.length - 1;
    }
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
      this.atualizarLimites();
      this.atualizarTotal();
    });
    const alca = document.createElement("span");
    alca.className = "alca";
    alca.ariaHidden = "true";
    alca.textContent = "↕";
    alca.addEventListener("pointerdown", (evento) => {
      if (this.gesto || !evento.isPrimary || evento.button !== 0) return;
      this.lista.setPointerCapture(evento.pointerId);
      this.gesto = { ponteiro: evento.pointerId, origem: item.id, alvo: null };
      this.atualizarMarcas();
    });
    const botaoDeMover = (nome: string, passo: number) => {
      const botao = document.createElement("button");
      botao.className = nome.toLowerCase();
      botao.ariaLabel = `${nome} contador ${item.id}`;
      botao.textContent = nome;
      botao.addEventListener("click", () => {
        const origem = this.itens.indexOf(item);
        if (this.mover(item.id, origem + passo)) incrementar.focus();
      });
      return botao;
    };
    linha.append(
      rotulo,
      valor,
      incrementar,
      remover,
      botaoDeMover("Subir", -1),
      botaoDeMover("Descer", 1),
      alca,
    );
    this.lista.append(linha);
    this.atualizarLimites();
  }

  private atualizarTotal() {
    this.total.textContent = String(
      this.itens.reduce((soma, item) => soma + item.valor, 0),
    );
  }
}

customElements.define("contador-elemento", ContadorElemento);

hospedar((conteiner) => {
  const elemento = document.createElement("contador-elemento");
  elemento.setAttribute("valor-inicial", "0");
  conteiner.append(elemento);
  return () => elemento.remove();
});
