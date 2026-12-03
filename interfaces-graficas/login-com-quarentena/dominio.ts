// Regras, mensagens, o servidor simulado e o relógio da sessão do Login com
// Quarentena, iguais em todas as implementações web. Nada aqui depende de
// interface.

/** Nome e senha mais curtos que isso deixam o "Entrar" desabilitado. */
export const MINIMO_DE_CARACTERES = 2;
/** Latência fixa do servidor simulado. */
export const LATENCIA_MS = 1000;
/** Intervalo entre dois tiques do relógio da sessão. */
export const TIQUE_MS = 1000;
/** Duração da sessão, em tiques (segundos). */
export const DURACAO_DA_SESSAO = 10;
export const FALHAS_ATE_A_QUARENTENA = 3;
export const DURACAO_DA_QUARENTENA = 5;

export const mensagemDaQuarentena = (restantes: number) =>
  `Muitas tentativas. Tente de novo em ${restantes} s.`;

export function podeEntrarEmQuarentena(
  nome: string,
  senha: string,
  emQuarentena: boolean,
): boolean {
  return !emQuarentena && podeEntrar(nome, senha);
}

export const MENSAGENS = {
  desconectado: "Desconectado.",
  conectando: "Conectando…",
  conectado: "Conectado.",
  falha: "Nome ou senha incorretos.",
  encerradaNoutraAba: "Sessão encerrada noutra aba.",
} as const;

/** Nome do BroadcastChannel que avisa as outras abas do "Sair". */
export const CANAL = "login-com-quarentena";
/** O aviso que o "Sair" envia pelo canal. */
export const AVISO_DE_SAIDA = "sair";

export const tempoDeSessao = (segundos: number) =>
  `Tempo de sessão: ${segundos} s`;

export function podeEntrar(nome: string, senha: string): boolean {
  return (
    nome.length >= MINIMO_DE_CARACTERES && senha.length >= MINIMO_DE_CARACTERES
  );
}

// Requisições, relógios e canais abertos agora, para a limpeza ao sair da
// tela.
let abertos = 0;

/**
 * O canal do aviso às outras abas, com o nome CANAL: um BroadcastChannel
 * que entra na contagem enquanto está aberto; fechá-lo de novo não conta.
 */
export class CanalDaSessao extends BroadcastChannel {
  private fechado = false;
  constructor() {
    super(CANAL);
    abertos++;
  }
  override close(): void {
    if (!this.fechado) {
      this.fechado = true;
      abertos--;
    }
    super.close();
  }
}

/**
 * Servidor simulado, com a forma de uma chamada fetch: devolve uma Promise
 * que se resolve com true só para ana/segredo, depois de LATENCIA_MS, e
 * aceita um AbortSignal.
 */
export function autenticar(
  nome: string,
  senha: string,
  sinal: AbortSignal,
): Promise<boolean> {
  abertos++;
  return new Promise((resolve, reject) => {
    const cancelar = () => {
      abertos--;
      clearTimeout(espera);
      reject(new DOMException("Tentativa cancelada", "AbortError"));
    };
    const espera = setTimeout(() => {
      abertos--;
      sinal.removeEventListener("abort", cancelar);
      resolve(nome === "ana" && senha === "segredo");
    }, LATENCIA_MS);
    if (sinal.aborted) cancelar();
    else sinal.addEventListener("abort", cancelar, { once: true });
  });
}

/** Para o segundo argumento de then: engole o cancelamento, repassa o resto. */
export function ignorarCancelamento(erro: unknown): void {
  if (!(erro instanceof DOMException && erro.name === "AbortError")) throw erro;
}

/**
 * Relógio da sessão: chama aoTique a cada TIQUE_MS, como um setInterval, e
 * devolve a função que o para; chamá-la de novo não faz nada.
 */
export function iniciarRelogio(aoTique: () => void): () => void {
  abertos++;
  const intervalo = setInterval(aoTique, TIQUE_MS);
  let parado = false;
  return () => {
    if (parado) return;
    parado = true;
    abertos--;
    clearInterval(intervalo);
  };
}

/** Requisições, relógios e canais abertos, para o teste de conformidade. */
export function contarAbertos(): number {
  return abertos;
}

// Inscrições abertas agora num fluxo, como as do RxJS nas colunas que o usam,
// à parte de contarAbertos(): o teste confere os abertos com a tela aberta, e
// as pastas sem fluxo não têm inscrição.
let inscricoes = 0;

/**
 * Inscrição num fluxo: entra na contagem agora e sai quando a função
 * devolvida é chamada; chamá-la de novo não faz nada. O domínio não importa o
 * RxJS: quem se inscreve chama esta função junto da inscrição e a devolvida
 * junto da desinscrição.
 */
export function registrarInscricao(): () => void {
  inscricoes++;
  let cancelada = false;
  return () => {
    if (cancelada) return;
    cancelada = true;
    inscricoes--;
  };
}

/** Inscrições abertas, para o teste de conformidade. */
export function contarInscricoes(): number {
  return inscricoes;
}
Object.assign(globalThis, { contarAbertos, contarInscricoes });
