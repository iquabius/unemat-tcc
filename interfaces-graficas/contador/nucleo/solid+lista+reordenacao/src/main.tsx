import { For, createMemo, createSignal } from "solid-js";
import { createStore } from "solid-js/store";
import { render } from "solid-js/web";
import { hospedar } from "../../../../pagina";
import "../../../estilo.css";

type Item = { id: number; valor: number };
type Gesto = { ponteiro: number; origem: number; alvo: number | null };

function alvoDoPonteiro(lista: HTMLOListElement, x: number, y: number) {
  const linha = document
    .elementFromPoint(x, y)
    ?.closest<HTMLLIElement>("li[data-contador]");
  return linha?.parentElement === lista ? Number(linha.dataset.contador) : null;
}

function mover(itens: Item[], id: number, destino: number) {
  const origem = itens.findIndex((item) => item.id === id);
  if (
    origem < 0 ||
    destino < 0 ||
    destino >= itens.length ||
    destino === origem
  )
    return itens;
  const ordem = [...itens];
  const [item] = ordem.splice(origem, 1);
  ordem.splice(destino, 0, item);
  return ordem;
}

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

  const [gesto, setGesto] = createSignal<Gesto | null>(null);
  let lista!: HTMLOListElement;

  function pressionar(evento: PointerEvent, id: number) {
    if (gesto() || !evento.isPrimary || evento.button !== 0) return;
    lista.setPointerCapture(evento.pointerId);
    setGesto({ ponteiro: evento.pointerId, origem: id, alvo: null });
  }

  function deslocar(evento: PointerEvent) {
    const atual = gesto();
    if (atual?.ponteiro !== evento.pointerId) return;
    const alvo = alvoDoPonteiro(lista, evento.clientX, evento.clientY);
    if (alvo !== atual.alvo) setGesto({ ...atual, alvo });
  }

  function soltar(evento: PointerEvent) {
    const atual = gesto();
    if (atual?.ponteiro !== evento.pointerId) return;
    const alvo = alvoDoPonteiro(lista, evento.clientX, evento.clientY);
    setGesto(null);
    if (alvo !== null)
      setEstado("itens", (atuais) =>
        mover(
          atuais,
          atual.origem,
          atuais.findIndex(({ id }) => id === alvo),
        ),
      );
  }

  function cancelar(evento: PointerEvent) {
    if (gesto()?.ponteiro === evento.pointerId) setGesto(null);
  }

  function moverPorBotao(
    evento: MouseEvent & { currentTarget: HTMLButtonElement },
    id: number,
    destino: number,
  ) {
    const linha = evento.currentTarget.closest("li")!;
    setEstado("itens", (atuais) => mover(atuais, id, destino));
    linha.querySelector<HTMLButtonElement>(".incrementar")!.focus();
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
      <ol
        role="list"
        ref={lista}
        onPointerMove={deslocar}
        onPointerUp={soltar}
        onPointerCancel={cancelar}
        onLostPointerCapture={cancelar}
      >
        <For each={estado.itens}>
          {(item, indice) => (
            <li
              data-contador={item.id}
              data-arrastando={gesto()?.origem === item.id ? "" : undefined}
              data-alvo={
                gesto()?.alvo === item.id && gesto()?.origem !== item.id
                  ? ""
                  : undefined
              }
            >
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
              <button
                class="subir"
                aria-label={`Subir contador ${item.id}`}
                disabled={indice() === 0}
                onClick={(evento) =>
                  moverPorBotao(evento, item.id, indice() - 1)
                }
              >
                Subir
              </button>
              <button
                class="descer"
                aria-label={`Descer contador ${item.id}`}
                disabled={indice() === estado.itens.length - 1}
                onClick={(evento) =>
                  moverPorBotao(evento, item.id, indice() + 1)
                }
              >
                Descer
              </button>
              <span
                class="alca"
                aria-hidden="true"
                onPointerDown={(evento) => pressionar(evento, item.id)}
              >
                ↕
              </span>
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

hospedar((conteiner) => render(() => <Contador valorInicial={0} />, conteiner));
