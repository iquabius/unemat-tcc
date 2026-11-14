import { useRef, useState, type MouseEvent, type PointerEvent } from "react";
import { flushSync } from "react-dom";
import { createRoot } from "react-dom/client";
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

function Contador({ valorInicial }: { valorInicial: number }) {
  const [itens, setItens] = useState([{ id: 1, valor: valorInicial }]);
  const proximo = useRef(2);
  const total = itens.reduce((soma, item) => soma + item.valor, 0);

  function adicionar() {
    const item = { id: proximo.current++, valor: 0 };
    setItens((atuais) => [...atuais, item]);
  }

  const [gesto, setGesto] = useState<Gesto | null>(null);
  const lista = useRef<HTMLOListElement>(null);

  function pressionar(evento: PointerEvent<HTMLSpanElement>, id: number) {
    if (gesto || !evento.isPrimary || evento.button !== 0) return;
    lista.current!.setPointerCapture(evento.pointerId);
    setGesto({ ponteiro: evento.pointerId, origem: id, alvo: null });
  }

  function deslocar(evento: PointerEvent<HTMLOListElement>) {
    if (gesto?.ponteiro !== evento.pointerId) return;
    const alvo = alvoDoPonteiro(
      evento.currentTarget,
      evento.clientX,
      evento.clientY,
    );
    if (alvo !== gesto.alvo) setGesto({ ...gesto, alvo });
  }

  function soltar(evento: PointerEvent<HTMLOListElement>) {
    if (gesto?.ponteiro !== evento.pointerId) return;
    const alvo = alvoDoPonteiro(
      evento.currentTarget,
      evento.clientX,
      evento.clientY,
    );
    setGesto(null);
    if (alvo !== null)
      setItens((atuais) =>
        mover(
          atuais,
          gesto.origem,
          atuais.findIndex(({ id }) => id === alvo),
        ),
      );
  }

  function cancelar(evento: PointerEvent<HTMLOListElement>) {
    if (gesto?.ponteiro === evento.pointerId) setGesto(null);
  }

  function moverPorBotao(
    evento: MouseEvent<HTMLButtonElement>,
    id: number,
    destino: number,
  ) {
    const linha = evento.currentTarget.closest("li")!;
    flushSync(() => setItens((atuais) => mover(atuais, id, destino)));
    linha.querySelector<HTMLButtonElement>(".incrementar")!.focus();
  }

  function incrementar(id: number) {
    setItens((atuais) =>
      atuais.map((item) =>
        item.id === id ? { ...item, valor: item.valor + 1 } : item,
      ),
    );
  }

  return (
    <main className="lista-contadores">
      <div>
        <button className="adicionar" onClick={adicionar}>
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
        {itens.map(({ id, valor }, indice) => (
          <li
            key={id}
            data-contador={id}
            data-arrastando={gesto?.origem === id ? "" : undefined}
            data-alvo={
              gesto?.alvo === id && gesto.origem !== id ? "" : undefined
            }
          >
            <span>Contador {id}</span>
            <output>{valor}</output>
            <button
              className="incrementar"
              aria-label={`Incrementar contador ${id}`}
              onClick={() => incrementar(id)}
            >
              +
            </button>
            <button
              className="remover"
              aria-label={`Remover contador ${id}`}
              onClick={() =>
                setItens((atuais) => atuais.filter((item) => item.id !== id))
              }
            >
              Remover
            </button>
            <button
              className="subir"
              aria-label={`Subir contador ${id}`}
              disabled={indice === 0}
              onClick={(evento) => moverPorBotao(evento, id, indice - 1)}
            >
              Subir
            </button>
            <button
              className="descer"
              aria-label={`Descer contador ${id}`}
              disabled={indice === itens.length - 1}
              onClick={(evento) => moverPorBotao(evento, id, indice + 1)}
            >
              Descer
            </button>
            <span
              className="alca"
              aria-hidden="true"
              onPointerDown={(evento) => pressionar(evento, id)}
            >
              ↕
            </span>
          </li>
        ))}
      </ol>
      <div>
        Total: <output className="total">{total}</output>
      </div>
    </main>
  );
}

hospedar((conteiner) => {
  const raiz = createRoot(conteiner);
  raiz.render(<Contador valorInicial={0} />);
  return () => raiz.unmount();
});
