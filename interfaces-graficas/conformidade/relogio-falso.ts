// O relógio falso do teste de conformidade, que o Playwright põe na página
// antes de qualquer script dela (page.addInitScript): troca setTimeout,
// setInterval, clearTimeout e clearInterval pelos dele, que só andam com
// avancar(ms), e, quando recebe o início, também o Date.now. Assim o teste
// não espera em tempo real a latência de um servidor simulado nem os
// segundos de uma sessão.
//
// O React faz a tela e roda os efeitos em mensagens de MessageChannel, fora
// do relógio: o escoar espera quatro voltas delas, e o avancar escoa antes
// de cada disparo, para o efeito que um disparo agenda já estar na fila do
// próximo. Com o React 19.3, o teste falha com duas voltas e passa com três
// (medido em 2026-10-12); quatro dão folga.
//
// A função vai à página como texto, pelo toString: não pode usar nada de
// fora dela.

export type Relogio = {
  escoar(): Promise<void>;
  avancar(ms: number): Promise<void>;
};

declare global {
  // eslint-disable-next-line no-var
  var relogioDoTeste: Relogio;
}

export function instalarRelogioFalso(inicio: number | null): void {
  type Pendente = { quando: number; repetir: number; chamar: () => void };
  const originais = { clearTimeout, clearInterval };
  const pendentes = new Map<number, Pendente>();
  let agora = 0;
  // Longe dos ids do navegador, para cancelar não confundir os dois.
  let ultimoId = 1e9;
  function agendar(chamar: () => void, ms: unknown, repetir: boolean) {
    const atraso = Math.max(0, Number(ms) || 0);
    pendentes.set(++ultimoId, {
      quando: agora + atraso,
      repetir: repetir ? Math.max(1, atraso) : 0,
      chamar,
    });
    return ultimoId;
  }
  // O id que não é do relógio falso vai ao cancelamento original.
  const cancelar = (id?: number) => {
    if (id === undefined || pendentes.delete(id)) return;
    originais.clearTimeout.call(window, id);
    originais.clearInterval.call(window, id);
  };
  Object.assign(window, {
    setTimeout: (
      fn: (...a: unknown[]) => void,
      ms?: number,
      ...args: unknown[]
    ) => agendar(() => fn(...args), ms, false),
    setInterval: (
      fn: (...a: unknown[]) => void,
      ms?: number,
      ...args: unknown[]
    ) => agendar(() => fn(...args), ms, true),
    clearTimeout: cancelar,
    clearInterval: cancelar,
  });
  if (inicio !== null) Date.now = () => inicio + agora;

  const mensagem = () =>
    new Promise<void>((r) => {
      const canal = new MessageChannel();
      canal.port1.onmessage = () => r();
      canal.port2.postMessage(0);
    });
  const escoar = async () => {
    for (let i = 0; i < 4; i++) await mensagem();
  };
  globalThis.relogioDoTeste = {
    escoar,
    async avancar(ms: number) {
      const fim = agora + ms;
      for (;;) {
        await escoar();
        let id = 0;
        let proximo: Pendente | undefined;
        for (const [i, p] of pendentes) {
          if (p.quando <= fim && (!proximo || p.quando < proximo.quando)) {
            id = i;
            proximo = p;
          }
        }
        if (!proximo) break;
        agora = proximo.quando;
        if (proximo.repetir) proximo.quando += proximo.repetir;
        else pendentes.delete(id);
        proximo.chamar();
      }
      agora = fim;
    },
  };
}
