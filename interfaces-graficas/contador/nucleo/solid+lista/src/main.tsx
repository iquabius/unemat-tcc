import { For, createMemo } from "solid-js";
import { createStore } from "solid-js/store";
import { render } from "solid-js/web";
import "../../../estilo.css";

function Contador(props: { valorInicial: number }) {
  const [estado, setEstado] = createStore({
    itens: [{ id: 1, valor: props.valorInicial }],
  });
  let proximo = 2;
  const total = createMemo(() =>
    estado.itens.reduce((soma, item) => soma + item.valor, 0),
  );

  function adicionar() {
    setEstado("itens", estado.itens.length, { id: proximo++, valor: 0 });
  }

  function incrementar(id: number) {
    setEstado(
      "itens",
      (item) => item.id === id,
      "valor",
      (valor) => valor + 1,
    );
  }

  return (
    <main class="lista-contadores">
      <div>
        <button class="adicionar" onClick={adicionar}>
          Adicionar contador
        </button>
      </div>
      <ol role="list">
        <For each={estado.itens}>
          {(item) => (
            <li data-contador={item.id}>
              <span>Contador {item.id}</span>
              <output>{item.valor}</output>
              <button
                class="incrementar"
                aria-label={`Incrementar contador ${item.id}`}
                onClick={() => incrementar(item.id)}
              >
                +
              </button>
              <button
                class="remover"
                aria-label={`Remover contador ${item.id}`}
                onClick={() =>
                  setEstado("itens", (atuais) =>
                    atuais.filter(({ id }) => id !== item.id),
                  )
                }
              >
                Remover
              </button>
            </li>
          )}
        </For>
      </ol>
      <div>
        Total: <output class="total">{total()}</output>
      </div>
    </main>
  );
}

render(() => <Contador valorInicial={0} />, document.getElementById("raiz")!);
