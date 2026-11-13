// O cronômetro do React (texto/codigo/cronometro-react.jsx) escrito em Solid
// pelo autor: mudam o createSignal, a leitura com chamada, o onCleanup no
// lugar do useEffect e o tempo decorrido como função. Conferido com o tsc em
// modo estrito, com o Solid 1.9.15 de interfaces-graficas/, em 2026-11-13.

// #region listagem
import { createSignal, onCleanup } from "solid-js";

function Cronometro() {
  const [agora, setAgora] = createSignal(Date.now());
  const [inicio, setInicio] = createSignal(agora());

  const intervalo = setInterval(() => {
    setAgora(Date.now());
  }, 1000);
  onCleanup(() => clearInterval(intervalo));

  const zerar = () => {
    setInicio(agora());
  };

  const decorrido = () => agora() - inicio();

  return (
    <>
      <div>{decorrido()}</div>
      <button onClick={zerar}>Zerar</button>
    </>
  );
}
// #endregion listagem
