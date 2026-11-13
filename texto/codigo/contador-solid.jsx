// O contador da seção "Derived state" do guia "State management" da
// documentação do Solid (https://docs.solidjs.com/guides/state-management),
// cópia em acervo/solidjs2026d-state-management.mdx, l. 177-202: a versão
// final do bloco, sem as linhas que ele marca como apagadas (del={5, 11-13})
// e com a marcada como acrescentada (ins={15}), os tabs trocados por dois
// espaços e sem a linha em branco que as linhas apagadas deixam dobrada.

// #region listagem
import { createSignal } from "solid-js";

function Counter() {
  const [count, setCount] = createSignal(0);

  const increment = () => {
    setCount((prev) => prev + 1);
  };

  const doubleCount = () => count() * 2;

  return (
    <>
      <div>Current count: {count()}</div>
      <div>Doubled count: {doubleCount()}</div>
      <button onClick={increment}>Increment</button>
    </>
  );
}
// #endregion listagem
