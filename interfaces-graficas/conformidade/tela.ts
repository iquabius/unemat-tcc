// A base do teste de conformidade das implementações web: abre cada
// implementação da interface no Chromium do Playwright, uma página nova por
// cenário, com o relógio falso, e dá ao teste os passos que leem e mexem na
// página. O teste só age pela página, sem importar o código de uma
// tecnologia, e por isso o mesmo arquivo serve a todas.
//
// Os cenários se escrevem em Given-When-Then com os blocos do Vitest, sem
// biblioteca de BDD:
//
//   requisito("Tentativa", () => {
//     dado('o nome "ana" e a senha "errada"', async () => { ... }, () => {
//       quando('o usuário clica no "Entrar"', () => tela.clicar(".entrar"), () => {
//         it("3 conectando", async () => {
//           expect(await tela.texto(".situacao")).toBe("Conectando…");
//         });
//       });
//     });
//   });
//
// O requisito é o "### Requirement" e o nome do it, o "#### Scenario" do
// openspec/specs/<interface>/spec.md, letra por letra: o
// conferir-especificacao.mts confere os dois. O dado e o quando são um
// describe com o passo no beforeEach, que o Vitest roda antes de cada it de
// dentro, de fora para dentro, sobre a página nova: o caminho comum a vários
// cenários se escreve uma vez, e cada cenário continua isolado dos outros.

import path from "node:path";
import { pathToFileURL } from "node:url";
import {
  chromium,
  type Browser,
  type BrowserContext,
  type ElementHandle,
  type Page,
} from "playwright";
import {
  afterAll,
  afterEach,
  beforeAll,
  beforeEach,
  describe,
  it,
} from "vitest";
import {
  comporEspecificacao,
  especificacaoDoModulo,
  modulosDaVersao,
} from "../especificacao.mts";
import {
  IMPLEMENTACOES,
  construirEServir,
  implementacoes,
} from "../implementacoes-web.mts";
import { instalarRelogioFalso } from "./relogio-falso.ts";

export type Opcoes = {
  // O Date.now da página começa nesta hora e anda com o relógio falso; sem
  // ela, o Date.now é o de verdade.
  inicio?: number;
};

// Os passos que valem para todas as interfaces. Cada interface estende a
// classe com os dela.
export class Tela {
  #pagina: Page | undefined;
  #inicio: number | null = null;

  get pagina(): Page {
    if (!this.#pagina) throw new Error("a página só existe dentro de um it");
    return this.#pagina;
  }
  set pagina(pagina: Page | undefined) {
    this.#pagina = pagina;
  }

  // Abre o endereço na página, com o relógio falso antes dos scripts dela e
  // o Date.now no início dado (null, o de verdade), e a toma como a página
  // da tela. O build é estático, e o script de módulo roda antes do load.
  async abrir(
    pagina: Page,
    endereco: string,
    inicio: number | null,
  ): Promise<void> {
    await pagina.addInitScript(instalarRelogioFalso, inicio);
    await pagina.goto(endereco, { waitUntil: "load" });
    this.#inicio = inicio;
    this.pagina = pagina;
    await this.escoar();
  }

  // Outra aba: uma página nova no mesmo contexto do navegador, no mesmo
  // endereço e com o relógio falso do mesmo início; o contexto a fecha com o
  // cenário. A tela da outra aba vem do criar, que o cenário passa com os
  // argumentos do construtor da subclasse.
  async outraAba<T extends Tela>(criar: () => T): Promise<T> {
    const outra = criar();
    await outra.abrir(
      await this.pagina.context().newPage(),
      this.pagina.url(),
      this.#inicio,
    );
    return outra;
  }

  // Roda a função na página, com o argumento serializado. A função vai como
  // texto, e por isso só usa o argumento e o que a página tem.
  avaliar<T, A>(funcao: (arg: A) => T | Promise<T>, arg: A): Promise<T> {
    // O Playwright tipa o argumento já desembrulhado (Unboxed<A>), que
    // aqui é o próprio A: o teste não passa handles à função.
    return this.pagina.evaluate(funcao as (arg: unknown) => T, arg);
  }

  escoar(): Promise<void> {
    return this.pagina.evaluate(() => globalThis.relogioDoTeste.escoar());
  }

  avancar(ms: number): Promise<void> {
    return this.pagina.evaluate(
      (ms) => globalThis.relogioDoTeste.avancar(ms),
      ms,
    );
  }

  // O texto do elemento, com os espaços juntados, ou null se ele não está
  // na página ou está com hidden.
  texto(seletor: string): Promise<string | null> {
    return this.avaliar((seletor) => {
      const el = document.querySelector<HTMLElement>(seletor);
      return el && !el.hidden
        ? (el.textContent ?? "").replace(/\s+/g, " ").trim()
        : null;
    }, seletor);
  }

  existe(seletor: string): Promise<boolean> {
    return this.avaliar((s) => document.querySelector(s) !== null, seletor);
  }

  // O clique e a digitação vão ao elemento pelo DOM, como o usuário que
  // clica num botão desabilitado não dispara nada, e depois escoam.
  async clicar(seletor: string): Promise<void> {
    await this.avaliar((s) => {
      const el = document.querySelector<HTMLElement>(s);
      if (!el) throw new Error(`nada em ${s}`);
      el.click();
    }, seletor);
    await this.escoar();
  }

  // Troca o valor pelo setter do protótipo, que o React e o Solid observam,
  // e dispara o evento: input para o campo de texto, change para a escolha.
  async digitar(
    seletor: string,
    texto: string,
    evento: "input" | "change" = "input",
  ): Promise<void> {
    await this.avaliar(
      ([s, texto, evento]) => {
        const el = document.querySelector<HTMLInputElement>(s);
        if (!el) throw new Error(`nada em ${s}`);
        // O setter do protótipo se chama com o el de this, pelo call.
        // eslint-disable-next-line @typescript-eslint/unbound-method
        const setter = Object.getOwnPropertyDescriptor(
          Object.getPrototypeOf(el),
          "value",
        )!.set!;
        setter.call(el, texto);
        el.dispatchEvent(new Event(evento, { bubbles: true }));
      },
      [seletor, texto, evento] as const,
    );
    await this.escoar();
  }

  async teclar(seletor: string, tecla: string): Promise<void> {
    await this.avaliar(
      ([s, key]) => {
        document
          .querySelector(s)!
          .dispatchEvent(new KeyboardEvent("keydown", { key, bubbles: true }));
      },
      [seletor, tecla] as const,
    );
    await this.escoar();
  }

  // O que a função do domínio em globalThis conta, como o contarAbertos().
  contar(funcao: string): Promise<number> {
    return this.avaliar(
      (f) => (globalThis as unknown as Record<string, () => number>)[f](),
      funcao,
    );
  }

  // Sai da tela e volta pela rota da página que hospeda a interface
  // (interfaces-graficas/pagina.ts): "#/" é a página sem ela. O hashchange
  // chega numa tarefa própria, depois da troca.
  async irPara(hash: string): Promise<void> {
    await this.avaliar((hash) => {
      const mudou = new Promise((r) =>
        addEventListener("hashchange", r, { once: true }),
      );
      location.hash = hash;
      return mudou.then(() => undefined);
    }, hash);
    await this.escoar();
  }
  sairDaTela = () => this.irPara("/");
  voltarATela = () => this.irPara("");

  // Guarda o elemento de agora, para o teste conferir depois se o seletor
  // ainda dá nele: a região de status não pode ser trocada por outra.
  async guardar(seletor: string): Promise<ElementHandle | null> {
    return this.pagina.$(seletor);
  }
  mesmo(guardado: ElementHandle | null, seletor: string): Promise<boolean> {
    if (!guardado) return Promise.resolve(false);
    return guardado.evaluate(
      (el, s) => el === document.querySelector(s),
      seletor,
    );
  }
  atributo(seletor: string, nome: string): Promise<string | null> {
    return this.avaliar(
      ([s, nome]) => document.querySelector(s)?.getAttribute(nome) ?? null,
      [seletor, nome] as const,
    );
  }
}

// As implementações da interface que o npm run conformidade escolheu, pela
// variável CONFORMIDADE_FILTROS (os filtros do comando, em JSON); sem ela,
// todas.
async function tecnologiasDe(gui: string): Promise<string[]> {
  const filtros = JSON.parse(
    process.env.CONFORMIDADE_FILTROS ?? "[]",
  ) as string[];
  return (await implementacoes(filtros))
    .filter(([g]) => g === gui)
    .map(([, tecnologia]) => tecnologia);
}

// Roda os cenários de `corpo` em cada implementação de `gui`, num describe
// com o nome da tecnologia: constrói e serve o build uma vez, e abre uma
// página nova, em pt-BR e com o relógio falso, antes de cada it.
export async function emCadaImplementacao<T extends Tela>(
  gui: string,
  tela: T,
  opcoes: Opcoes,
  base: (tela: T, registrar: RegistrarRequisito) => void,
): Promise<void> {
  const tecnologias = await tecnologiasDe(gui);
  let navegador: Browser;
  beforeAll(async () => {
    navegador = await chromium.launch();
  });
  afterAll(() => navegador?.close());

  for (const tecnologia of tecnologias) {
    const nomes = modulosDaVersao(tecnologia);
    const especificacao = await comporEspecificacao(gui, nomes);
    const declarados = await Promise.all(
      nomes.map((nome) => especificacaoDoModulo(gui, nome)),
    );
    const modulos = new Map([["base", base]]);
    for (const mudanca of nomes.slice(1)) {
      const url = pathToFileURL(
        path.join(IMPLEMENTACOES, gui, "cenarios", `${mudanca}.ts`),
      );
      const modulo = (await import(url.href)) as { default: typeof base };
      modulos.set(mudanca, modulo.default);
    }
    describe(tecnologia, () => {
      let endereco: string;
      let fechar: () => void = () => {};
      let contexto: BrowserContext | undefined;
      beforeAll(async () => {
        const servido = await construirEServir(gui, tecnologia);
        endereco = servido.endereco;
        fechar = () => servido.servidor.close();
      });
      afterAll(() => fechar());
      beforeEach(async () => {
        contexto = await navegador.newContext({ locale: "pt-BR" });
        await tela.abrir(
          await contexto.newPage(),
          endereco,
          opcoes.inicio ?? null,
        );
      });
      afterEach(async () => {
        tela.pagina = undefined;
        await contexto?.close();
      });
      for (const [i, [modulo, registrar]] of [...modulos].entries()) {
        registrar(tela, (nome, corpo) => {
          const previstos = especificacao.get(nome);
          const historicos = new Set(
            declarados[i].cenarios
              .filter((c) => c.requisito === nome)
              .map((c) => c.nome),
          );
          const cenario = new Proxy(it, {
            apply(alvo, contexto, argumentos: unknown[]) {
              const [titulo] = argumentos;
              if (
                typeof titulo === "string" &&
                historicos.has(titulo) &&
                previstos?.get(titulo) !== modulo
              )
                return;
              return Reflect.apply(alvo, contexto, argumentos) as unknown;
            },
          });
          requisito(nome, () => corpo(cenario));
        });
      }
    });
  }
}

export type RegistrarRequisito = (
  nome: string,
  corpo: (cenario: typeof it) => void,
) => void;

// Um "### Requirement" da especificação.
export function requisito(nome: string, corpo: () => void): void {
  describe(nome, corpo);
}

function contexto(
  palavra: string,
  descricao: string,
  passo: () => Promise<unknown>,
  corpo: () => void,
): void {
  describe(`${palavra} ${descricao}`, () => {
    beforeEach(async () => {
      await passo();
    });
    corpo();
  });
}

// O **DADO** de um cenário: o estado de antes, e o passo que o monta.
export const dado = (
  descricao: string,
  passo: () => Promise<unknown>,
  corpo: () => void,
) => contexto("dado", descricao, passo, corpo);

// O **QUANDO**: a ação, e o passo que a faz.
export const quando = (
  descricao: string,
  passo: () => Promise<unknown>,
  corpo: () => void,
) => contexto("quando", descricao, passo, corpo);

// O **E** de um dado ou de um quando: mais um passo, dentro do anterior.
export const e = (
  descricao: string,
  passo: () => Promise<unknown>,
  corpo: () => void,
) => contexto("e", descricao, passo, corpo);
