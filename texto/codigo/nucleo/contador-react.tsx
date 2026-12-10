// Cópia, sem os import, para a listagem do texto, de
// interfaces-graficas/contador/nucleo/react/src/main.tsx.
// Não edite: mude a fonte e rode bin/listagens-do-nucleo.py. A fonte
// se confere pelo teste de conformidade da interface
// (interfaces-graficas/contador/conformidade.test.ts), e a cópia, por
// bin/listagens-do-nucleo.py --conferir, que a compara com a fonte.

// #region listagem
// interfaces-graficas/contador/nucleo/react/src/main.tsx
function Contador({ valorInicial }: { valorInicial: number }) {
  const [contador, setContador] = useState(valorInicial);

  return (
    <main className="contador">
      <output>{contador}</output>
      <button
        aria-label="Incrementar"
        onClick={() => setContador(contador + 1)}>
        +
      </button>
    </main>
  );
}

createRoot(document.getElementById("raiz")!).render(
  <Contador valorInicial={0} />,
);
// #endregion listagem
