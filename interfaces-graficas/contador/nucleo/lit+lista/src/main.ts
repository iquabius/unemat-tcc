import { LitElement, html } from "lit";
import { state } from "lit/decorators.js";
import { repeat } from "lit/directives/repeat.js";
import "../../../estilo.css";

class ContadorElemento extends LitElement {
  // Estado da tela: alterá-lo agenda o render() de novo.
  @state() private itens: { id: number; valor: number }[] = [];
  private proximo = 2;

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
        <ol role="list">
          ${repeat(
            this.itens,
            (item) => item.id,
            ({ id, valor }) =>
              html` <li data-contador=${id}>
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
              </li>`,
          )}
        </ol>
        <div>Total: <output class="total">${total}</output></div>
      </main>
    `;
  }
}

customElements.define("contador-elemento", ContadorElemento);
