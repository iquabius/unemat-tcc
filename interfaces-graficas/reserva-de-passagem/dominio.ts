// Regras de domínio, mensagens e o servidor simulado da Reserva de Passagem,
// iguais em todas as implementações web. Nada aqui depende de interface: cada
// implementação decide quando chamar.

/** Os tipos de viagem, o valor de cada opção do campo do tipo. */
export const TIPOS_DE_VIAGEM = {
  ida: "ida",
  idaEVolta: "ida-e-volta",
} as const;

export type TipoDeViagem =
  (typeof TIPOS_DE_VIAGEM)[keyof typeof TIPOS_DE_VIAGEM];

export interface Reserva {
  tipo: TipoDeViagem;
  ida: string;
  volta: string;
}

const FORMATO_DE_DATA = /^(\d{2})\/(\d{2})\/(\d{4})$/;

/** Converte "DD/MM/AAAA" numa data, ou `null` se o texto não for uma data real. */
export function parsearData(texto: string): Date | null {
  const partes = FORMATO_DE_DATA.exec(texto.trim());
  if (!partes) return null;
  const [dia, mes, ano] = partes.slice(1).map(Number);
  const data = new Date(ano, mes - 1, dia);
  // Rejeita datas que o Date "corrige", como 31/02 virando 03/03.
  const real =
    data.getFullYear() === ano &&
    data.getMonth() === mes - 1 &&
    data.getDate() === dia;
  return real ? data : null;
}

export function formatarData(data: Date): string {
  const dia = String(data.getDate()).padStart(2, "0");
  const mes = String(data.getMonth() + 1).padStart(2, "0");
  return `${dia}/${mes}/${data.getFullYear()}`;
}

export function hoje(): string {
  return formatarData(new Date());
}

export function somarDias(data: Date, dias: number): string | null {
  const resultado = new Date(diaEmUTC(data) + dias * MS_POR_DIA);
  if (
    !Number.isFinite(resultado.getTime()) ||
    resultado.getUTCFullYear() > 9999
  )
    return null;
  const dia = String(resultado.getUTCDate()).padStart(2, "0");
  const mes = String(resultado.getUTCMonth() + 1).padStart(2, "0");
  const ano = String(resultado.getUTCFullYear()).padStart(4, "0");
  const texto = `${dia}/${mes}/${ano}`;
  return parsearData(texto) ? texto : null;
}

const MS_POR_DIA = 86_400_000;

function diaEmUTC(data: Date): number {
  return Date.UTC(data.getFullYear(), data.getMonth(), data.getDate());
}

export function diasEntreDatas(ida: string, volta: string): string | null {
  const dataDeIda = parsearData(ida);
  const dataDeVolta = parsearData(volta);
  if (!dataDeIda || !dataDeVolta || dataDeVolta < dataDeIda) return null;
  return String((diaEmUTC(dataDeVolta) - diaEmUTC(dataDeIda)) / MS_POR_DIA);
}

function parsearDias(texto: string): number | null {
  if (!/^\d+$/.test(texto)) return null;
  const dias = Number(texto);
  return Number.isSafeInteger(dias) ? dias : null;
}

export function voltaPelosDias(ida: string, dias: string): string | null {
  const dataDeIda = parsearData(ida);
  const quantidade = parsearDias(dias);
  return dataDeIda && quantidade !== null
    ? somarDias(dataDeIda, quantidade)
    : null;
}

export function erroDosDias(ida: string, dias: string): string | null {
  const quantidade = parsearDias(dias);
  const dataDeIda = parsearData(ida);
  return quantidade === null ||
    (dataDeIda && somarDias(dataDeIda, quantidade) === null)
    ? "Use um número inteiro de dias que resulte em uma data válida."
    : null;
}

export function erroDaData(texto: string): string | null {
  return parsearData(texto)
    ? null
    : "Use uma data válida no formato DD/MM/AAAA.";
}

/** Erro de ordem entre as datas; `null` se alguma delas for inválida. */
export function erroDaOrdem(ida: string, volta: string): string | null {
  const dataDeIda = parsearData(ida);
  const dataDeVolta = parsearData(volta);
  if (!dataDeIda || !dataDeVolta) return null;
  return dataDeVolta < dataDeIda ? "A volta não pode ser antes da ida." : null;
}

/**
 * Erro da volta: o da data e, com ela válida, o da ordem; `null` com o
 * campo desabilitado, que não conta.
 */
export function erroDaVolta(
  habilitada: boolean,
  ida: string,
  volta: string,
): string | null {
  if (!habilitada) return null;
  return erroDaData(volta) ?? erroDaOrdem(ida, volta);
}

/** Erro de Dias; `null` com o campo desabilitado, que não conta. */
export function erroDosDiasHabilitados(
  habilitado: boolean,
  ida: string,
  dias: string,
): string | null {
  if (!habilitado) return null;
  return erroDosDias(ida, dias);
}

export function confirmacaoDaReserva(reserva: Reserva): string {
  const { tipo, ida, volta } = reserva;
  return tipo === TIPOS_DE_VIAGEM.ida
    ? `Você reservou uma passagem só de ida para ${ida}.`
    : `Você reservou passagens de ida e volta: ida em ${ida} e volta em ${volta}.`;
}

/** Latência fixa do servidor simulado. */
export const LATENCIA_MS = 500;
/** A ida que o servidor simulado recusa, para a falha se repetir. */
export const IDA_RECUSADA = "31/12/2099";

export const MENSAGENS = {
  enviando: "Enviando…",
  falha: "Não foi possível reservar. Tente de novo.",
} as const;

// Requisições abertas agora, para a limpeza ao sair da tela.
let abertas = 0;

/**
 * Servidor simulado, com a forma de uma chamada fetch: devolve uma Promise
 * que se resolve depois de LATENCIA_MS, ou se rejeita se a ida for a
 * IDA_RECUSADA, e aceita um AbortSignal.
 */
export function enviarReserva(
  reserva: Reserva,
  sinal: AbortSignal,
): Promise<void> {
  abertas++;
  return new Promise((resolve, reject) => {
    const cancelar = () => {
      abertas--;
      clearTimeout(resposta);
      reject(new DOMException("Envio cancelado", "AbortError"));
    };
    const resposta = setTimeout(() => {
      abertas--;
      sinal.removeEventListener("abort", cancelar);
      if (reserva.ida === IDA_RECUSADA)
        reject(new Error("Reserva recusada pelo servidor simulado"));
      else resolve();
    }, LATENCIA_MS);
    if (sinal.aborted) cancelar();
    else sinal.addEventListener("abort", cancelar, { once: true });
  });
}

/** Diferencia o cancelamento (esperado) de uma falha de verdade. */
export function foiCancelado(erro: unknown): boolean {
  return erro instanceof DOMException && erro.name === "AbortError";
}

/** Requisições abertas agora, para o teste de conformidade. */
export function contarAbertos(): number {
  return abertas;
}
Object.assign(globalThis, { contarAbertos });
