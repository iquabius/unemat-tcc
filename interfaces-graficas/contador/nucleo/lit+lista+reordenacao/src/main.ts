import { LitElement, html } from "lit";
import { query, state } from "lit/decorators.js";
import { repeat } from "lit/directives/repeat.js";
import { hospedar } from "../../../../pagina";
import "../../../estilo.css";

type Gesto = { ponteiro: number; origem: number; alvo: number | null };

function alvoDoPonteiro(lista: HTMLOListElement, x: number, y: number) {
  const linha = document
    .elementFromPoint(x, y)
    ?.closest<HTMLLIElement>("li[data-contador]");
  return linha?.parentElement === lista ? Number(linha.dataset.contador) : null;
}

class ContadorElemento extends LitElement {
  // Estado da tela: alterá-lo agenda o render() de novo.
  @state() private itens: { id: number; valor: number }[] = [];
  @state() private gesto: Gesto | null = null;
  private proximo = 2;
  @query("ol") private lista!: HTMLOListElement;

  private pressionar(evento: PointerEvent, id: number) {
    if (this.gesto || !evento.isPrimary || evento.button !== 0) return;
    this.lista.setPointerCapture(evento.pointerId);
    this.gesto = { ponteiro: evento.pointerId, origem: id, alvo: null };
  }

  private deslocar(evento: PointerEvent) {
    if (this.gesto?.ponteiro !== evento.pointerId) return;
    const alvo = alvoDoPonteiro(this.lista, evento.clientX, evento.clientY);
    if (alvo !== this.gesto.alvo) this.gesto = { ...this.gesto, alvo };
  }

  private soltar(evento: PointerEvent) {
    const gesto = this.gesto;
    if (gesto?.ponteiro !== evento.pointerId) return;
    const alvo = alvoDoPonteiro(this.lista, evento.clientX, evento.clientY);
    this.gesto = null;
    if (alvo !== null)
      this.mover(
        gesto.origem,
        this.itens.findIndex(({ id }) => id === alvo),
      );
  }

  private cancelar(evento: PointerEvent) {
    if (this.gesto?.ponteiro === evento.pointerId) this.gesto = null;
  }

  // Sem shadow DOM, como o Web Component, para o estilo.css valer.
  protected override createRenderRoot() {
    return this;
  }

  override connectedCallback() {
    super.connectedCallback();
    this.itens = [
      { id: 1, valor: Number(this.getAttribute("valor-inicial") ?? 0) },
    ];
    this.proximo = 2;
  }

  // O tratador só altera o estado; o render() leva o valor à tela. O Lit
  // chama o tratador com `this` no elemento, sem arrow function nem
  // `bind(this)`.
  private adicionar() {
    this.itens = [...this.itens, { id: this.proximo++, valor: 0 }];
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
    const ordem = [...this.itens];
    const [item] = ordem.splice(origem, 1);
    ordem.splice(destino, 0, item);
    this.itens = ordem;
    return true;
  }

  private async moverPorBotao(id: number, destino: number) {
    if (!this.mover(id, destino)) return;
    await this.updateComplete;
    this.querySelector<HTMLButtonElement>(
      `li[data-contador="${id}"] .incrementar`,
    )!.focus();
  }

  private incrementar(id: number) {
    this.itens = this.itens.map((item) =>
      item.id === id ? { ...item, valor: item.valor + 1 } : item,
    );
  }

  override render() {
    const total = this.itens.reduce((soma, item) => soma + item.valor, 0);
    return html`
      <main class="lista-contadores">
        <div>
          <button class="adicionar" @click=${this.adicionar}>
            Adicionar contador
          </button>
        </div>
        <ol
          role="list"
          @pointermove=${this.deslocar}
          @pointerup=${this.soltar}
          @pointercancel=${this.cancelar}
          @lostpointercapture=${this.cancelar}
        >
          ${repeat(
            this.itens,
            (item) => item.id,
            ({ id, valor }, indice) =>
              html` <li
                data-contador=${id}
                ?data-arrastando=${this.gesto?.origem === id}
                ?data-alvo=${
                  this.gesto?.alvo === id && this.gesto.origem !== id
                }
              >
                <span>Contador ${id}</span>
                <output>${valor}</output>
                <button
                  class="incrementar"
                  aria-label="Incrementar contador ${id}"
                  @click=${() => this.incrementar(id)}
                >
                  +
                </button>
                <button
                  class="remover"
                  aria-label="Remover contador ${id}"
                  @click=${() => {
                    this.itens = this.itens.filter((item) => item.id !== id);
                  }}
                >
                  Remover
                </button>
                <button
                  class="subir"
                  aria-label="Subir contador ${id}"
                  ?disabled=${indice === 0}
                  @click=${() => this.moverPorBotao(id, indice - 1)}
                >
                  Subir
                </button>
                <button
                  class="descer"
                  aria-label="Descer contador ${id}"
                  ?disabled=${indice === this.itens.length - 1}
                  @click=${() => this.moverPorBotao(id, indice + 1)}
                >
                  Descer
                </button>
                <span
                  class="alca"
                  aria-hidden="true"
                  @pointerdown=${(evento: PointerEvent) =>
                    this.pressionar(evento, id)}
                  >↕</span
                >
              </li>`,
          )}
        </ol>
        <div>Total: <output class="total">${total}</output></div>
      </main>
    `;
  }
}

customElements.define("contador-elemento", ContadorElemento);

hospedar((conteiner) => {
  const elemento = document.createElement("contador-elemento");
  elemento.setAttribute("valor-inicial", "0");
  conteiner.append(elemento);
  return () => elemento.remove();
});
