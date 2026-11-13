// O cronômetro da seção "Exemplo: construindo um cronômetro" da página
// "Referenciando valores com Refs" da documentação do React
// (https://pt-br.react.dev/learn/referencing-values-with-refs), cópia em
// acervo/meta2026i-referenciando-refs.md, l. 77-174, adaptado pelo autor
// aos requisitos do cronômetro de Meyerovich et al. (2009, p. 3, Fig. 2):
// o relógio anda a cada segundo desde que a tela abre, e o botão zera o
// tempo. Os nomes vão em português. Conferido com o tsc em modo estrito,
// com o React 19.3.0 de interfaces-graficas/, em 2026-11-13.

// #region listagem
import { useEffect, useState } from "react";

function Cronometro() {
  const [agora, setAgora] = useState(Date.now());
  const [inicio, setInicio] = useState(agora);

  useEffect(() => {
    const intervalo = setInterval(() => {
      setAgora(Date.now());
    }, 1000);
    return () => clearInterval(intervalo);
  }, []);

  const zerar = () => {
    setInicio(agora);
  };

  const decorrido = agora - inicio;

  return (
    <>
      <div>{decorrido}</div>
      <button onClick={zerar}>Zerar</button>
    </>
  );
}
// #endregion listagem
