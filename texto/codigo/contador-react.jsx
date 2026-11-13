// O contador da documentação do Solid (texto/codigo/contador-solid.jsx)
// escrito em React pelo autor: mudam o useState, a leitura sem chamada e o
// dobro como constante no corpo do componente. Conferido com o tsc em modo
// estrito, com o React 19.3.0 de interfaces-graficas/, em 2026-11-13.

// #region listagem
import { useState } from "react";

function Counter() {
  const [count, setCount] = useState(0);

  const increment = () => {
    setCount((prev) => prev + 1);
  };

  const doubleCount = count * 2;

  return (
    <>
      <div>Current count: {count}</div>
      <div>Doubled count: {doubleCount}</div>
      <button onClick={increment}>Increment</button>
    </>
  );
}
// #endregion listagem
