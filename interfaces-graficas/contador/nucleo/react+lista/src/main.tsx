import { useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import "../../../estilo.css";

function Contador({ valorInicial }: { valorInicial: number }) {
  const [itens, setItens] = useState([{ id: 1, valor: valorInicial }]);
  const proximo = useRef(2);
  const total = itens.reduce((soma, item) => soma + item.valor, 0);

  function adicionar() {
    const item = { id: proximo.current++, valor: 0 };
    setItens((atuais) => [...atuais, item]);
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
      <ol role="list">
        {itens.map(({ id, valor }) => (
          <li key={id} data-contador={id}>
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
          </li>
        ))}
      </ol>
      <div>
        Total: <output className="total">{total}</output>
      </div>
    </main>
  );
}

createRoot(document.getElementById("raiz")!).render(
  <Contador valorInicial={0} />,
);
