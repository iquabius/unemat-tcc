// O cronômetro do React (texto/codigo/cronometro-react.jsx) escrito em Solid
// pelo autor: mudam o createSignal, a leitura com chamada, o onSettled no
// lugar do useEffect e o tempo decorrido como função. No Solid 2, a leitura
// de um signal no corpo do componente gera aviso, e por isso os dois signals
// começam da mesma constante. Conferido com o tsc em modo estrito, com o
// Solid 2.0.4 de interfaces-graficas/, em 2026-12-03.

// #region listagem
import { createSignal, onSettled } from "solid-js";

function Cronometro() {
  const abertura = Date.now();
  const [agora, setAgora] = createSignal(abertura);
  const [inicio, setInicio] = createSignal(abertura);

  onSettled(() => {
    const intervalo = setInterval(() => {
      setAgora(Date.now());
    }, 1000);
    return () => clearInterval(intervalo);
  });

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
