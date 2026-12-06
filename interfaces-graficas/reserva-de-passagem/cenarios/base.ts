// Teste de conformidade da Reserva de Passagem, igual para todas as
// implementações web: cada it é um cenário de
// interfaces-graficas/openspec/specs/reserva-de-passagem/spec.md. O servidor
// simulado responde em 500 ms, no relógio falso.

import { expect } from "vitest";
import { Tela, dado, e, quando } from "../../conformidade/tela.ts";
import type { RegistrarRequisito } from "../../conformidade/tela.ts";

const campo = (nome: string) => `[name="${nome}"]`;

class Reserva extends Tela {
  // A situação sem a conferência do hidden: vazia, ela é "".
  situacao = () =>
    this.avaliar(
      (s) => document.querySelector(s)?.textContent?.trim() ?? null,
      ".situacao",
    );
  valor = (nome: string) =>
    this.avaliar(
      (s) => document.querySelector<HTMLInputElement>(s)!.value,
      campo(nome),
    );
  desabilitado = (seletor: string) =>
    this.avaliar(
      (s) => document.querySelector<HTMLInputElement>(s)!.disabled,
      seletor,
    );
  // A mensagem de erro que segue o rótulo do campo, se visível.
  erro = (nome: string) =>
    this.avaliar((s) => {
      const p = document.querySelector(s)!.closest("label")!
        .nextElementSibling as HTMLElement | null;
      return p && p.classList.contains("erro") && !p.hidden
        ? (p.textContent ?? "").trim()
        : null;
    }, campo(nome));
  marcada = async (nome: string) =>
    (await this.atributo(campo(nome), "aria-invalid")) === "true";
  // O que cada cenário de uma data confere: o erro, a marca e o botão.
  async data(nome: string) {
    return [
      await this.erro(nome),
      await this.marcada(nome),
      await this.botaoDesabilitado(),
    ];
  }
  botaoDesabilitado = () => this.desabilitado('button[type="submit"]');
  abertas = () => this.contar("contarAbertos");
  inscricoes = () => this.contar("contarInscricoes");
  hoje = () =>
    this.avaliar(() => {
      const d = new Date();
      const dd = (n: number) => String(n).padStart(2, "0");
      return `${dd(d.getDate())}/${dd(d.getMonth() + 1)}/${d.getFullYear()}`;
    }, null);
  digitarIda = (texto: string) => this.digitar(campo("ida"), texto);
  digitarVolta = (texto: string) => this.digitar(campo("volta"), texto);
  escolherTipo = (tipo: "ida" | "ida-e-volta") =>
    this.digitar(campo("tipo"), tipo, "change");
  reservar = () => this.clicar('button[type="submit"]');
  // O servidor responde em 500 ms; o teste espera 600.
  chegaAResposta = () => this.avancar(600);
  async idaEVolta(ida: string, volta: string) {
    await this.digitarIda(ida);
    await this.escolherTipo("ida-e-volta");
    await this.digitarVolta(volta);
  }
}
export function criarTela() {
  return new Reserva();
}

export default function base(tela: Reserva, requisito: RegistrarRequisito) {
  const DATA_INVALIDA = "Use uma data válida no formato DD/MM/AAAA.";
  const SO_DE_IDA = "Você reservou uma passagem só de ida para 10/10/2099.";

  requisito("Valores iniciais", (it) => {
    it("1 datas começam hoje", async () => {
      const hoje = await tela.hoje();
      expect([await tela.valor("ida"), await tela.valor("volta")]).toEqual([
        hoje,
        hoje,
      ]);
    });
    it("1 nenhum erro visível", async () => {
      expect([
        [await tela.erro("ida"), await tela.erro("volta")],
        [await tela.marcada("ida"), await tela.marcada("volta")],
      ]).toEqual([
        [null, null],
        [false, false],
      ]);
    });
  });

  requisito("Data de volta só em ida e volta", (it) => {
    it("1 volta começa desabilitada", async () => {
      expect(await tela.desabilitado(campo("volta"))).toBe(true);
    });
    quando(
      'o tipo de viagem muda para "Ida e volta"',
      () => tela.escolherTipo("ida-e-volta"),
      () => {
        it("3 volta habilitada", async () => {
          expect(await tela.desabilitado(campo("volta"))).toBe(false);
        });
      },
    );
  });

  requisito("Data real no formato DD/MM/AAAA", (it) => {
    quando(
      'o usuário digita "31/02/2026" na ida',
      () => tela.digitarIda("31/02/2026"),
      () => {
        it("2 data inexistente", async () => {
          expect(await tela.data("ida")).toEqual([DATA_INVALIDA, true, true]);
        });
        e(
          'digita "10/10/2099"',
          () => tela.digitarIda("10/10/2099"),
          () => {
            it("2 data corrigida", async () => {
              expect(await tela.data("ida")).toEqual([null, false, false]);
            });
          },
        );
      },
    );

    dado(
      '"Ida e volta", com a ida em 10/10/2099',
      async () => {
        await tela.digitarIda("10/10/2099");
        await tela.escolherTipo("ida-e-volta");
      },
      () => {
        quando(
          'o usuário digita "1/1/2100" na volta',
          () => tela.digitarVolta("1/1/2100"),
          () => {
            it("4 volta mal formatada", async () => {
              expect(await tela.data("volta")).toEqual([
                DATA_INVALIDA,
                true,
                true,
              ]);
            });
            e(
              'digita "15/10/2099"',
              () => tela.digitarVolta("15/10/2099"),
              () => {
                it("4 volta corrigida", async () => {
                  expect(await tela.data("volta")).toEqual([
                    null,
                    false,
                    false,
                  ]);
                });
              },
            );
          },
        );
      },
    );
  });

  requisito("Volta não antes da ida", (it) => {
    dado(
      "a ida em 10/10/2099 e a volta com a data de hoje",
      () => tela.digitarIda("10/10/2099"),
      () => {
        quando(
          'o tipo de viagem muda para "Ida e volta"',
          () => tela.escolherTipo("ida-e-volta"),
          () => {
            it("3 volta antes da ida", async () => {
              expect(await tela.data("volta")).toEqual([
                "A volta não pode ser antes da ida.",
                true,
                true,
              ]);
            });
          },
        );
      },
    );
  });

  requisito("Reservar considera todos os erros", (it) => {
    it("1 botão começa habilitado", async () => {
      expect(await tela.botaoDesabilitado()).toBe(false);
    });
  });

  requisito("Campo desabilitado não conta", (it) => {
    dado(
      '"Ida e volta", com "xx" na volta',
      () => tela.idaEVolta("10/10/2099", "xx"),
      () => {
        quando(
          'o tipo de viagem muda para "Só ida"',
          () => tela.escolherTipo("ida"),
          () => {
            it("6 volta desabilitada não conta", async () => {
              expect([
                await tela.desabilitado(campo("volta")),
                await tela.erro("volta"),
                await tela.botaoDesabilitado(),
              ]).toEqual([true, null, false]);
            });
          },
        );
      },
    );
  });

  requisito("Envio da reserva", (it) => {
    dado(
      '"Ida e volta", ida em 10/10/2099 e volta em 15/10/2099',
      () => tela.idaEVolta("10/10/2099", "15/10/2099"),
      () => {
        quando("o usuário clica em Reservar", tela.reservar, () => {
          it("5 enviando", async () => {
            expect([
              await tela.situacao(),
              await tela.botaoDesabilitado(),
              await tela.abertas(),
            ]).toEqual(["Enviando…", false, 1]);
          });
          e("clica em Reservar de novo", tela.reservar, () => {
            it("5 reenvio ignorado", async () => {
              expect([await tela.situacao(), await tela.abertas()]).toEqual([
                "Enviando…",
                1,
              ]);
            });
          });
        });
      },
    );

    dado(
      '"Só ida", com o envio da ida em 10/10/2099 em andamento',
      async () => {
        await tela.digitarIda("10/10/2099");
        await tela.reservar();
      },
      () => {
        quando(
          'o usuário digita "11/10/2099" na ida',
          () => tela.digitarIda("11/10/2099"),
          () => {
            it("6 edição durante o envio não o cancela", async () => {
              expect([await tela.situacao(), await tela.abertas()]).toEqual([
                "Enviando…",
                1,
              ]);
            });
          },
        );
      },
    );
  });

  requisito("Confirmação da reserva", (it) => {
    dado(
      'o envio de "Ida e volta", ida em 10/10/2099 e volta em 15/10/2099, em andamento',
      async () => {
        await tela.idaEVolta("10/10/2099", "15/10/2099");
        await tela.reservar();
      },
      () => {
        quando("chega a resposta", tela.chegaAResposta, () => {
          it("5 confirmação de ida e volta", async () => {
            expect([await tela.situacao(), await tela.abertas()]).toEqual([
              "Você reservou passagens de ida e volta: ida em 10/10/2099 e volta em 15/10/2099.",
              0,
            ]);
          });
        });
      },
    );

    dado(
      'o envio de "Só ida", ida em 10/10/2099, em andamento, com a ida editada para 11/10/2099',
      async () => {
        await tela.digitarIda("10/10/2099");
        await tela.reservar();
        await tela.digitarIda("11/10/2099");
      },
      () => {
        quando("chega a resposta", tela.chegaAResposta, () => {
          it("6 confirmação só de ida", async () => {
            expect(await tela.situacao()).toBe(SO_DE_IDA);
          });
        });
      },
    );
  });

  requisito("Falha do envio", (it) => {
    dado(
      '"Só ida", ida em 31/12/2099 e "xx" na volta desabilitada',
      async () => {
        await tela.idaEVolta("10/10/2099", "xx");
        await tela.escolherTipo("ida");
        await tela.digitarIda("31/12/2099");
      },
      () => {
        quando(
          "o usuário clica em Reservar e chega a resposta",
          async () => {
            await tela.reservar();
            await tela.chegaAResposta();
          },
          () => {
            it("7 falha mantém os dados", async () => {
              expect([
                await tela.situacao(),
                await tela.valor("tipo"),
                await tela.valor("ida"),
                await tela.erro("ida"),
                await tela.valor("volta"),
                await tela.botaoDesabilitado(),
                await tela.abertas(),
              ]).toEqual([
                "Não foi possível reservar. Tente de novo.",
                "ida",
                "31/12/2099",
                null,
                "xx",
                false,
                0,
              ]);
            });
            e(
              'o usuário digita "10/10/2099" na ida, clica em Reservar e chega a resposta',
              async () => {
                await tela.digitarIda("10/10/2099");
                await tela.reservar();
                await tela.chegaAResposta();
              },
              () => {
                it("7 envio seguinte funciona", async () => {
                  expect(await tela.situacao()).toBe(SO_DE_IDA);
                });
              },
            );
          },
        );
      },
    );
  });

  requisito("Situação anunciada", (it) => {
    let daAbertura: Awaited<ReturnType<Tela["guardar"]>>;
    dado(
      "a situação que mudou de texto desde a abertura",
      async () => {
        daAbertura = await tela.guardar(".situacao");
        await tela.digitarIda("31/12/2099");
        await tela.reservar();
        await tela.chegaAResposta();
        await tela.digitarIda("10/10/2099");
        await tela.reservar();
        await tela.chegaAResposta();
      },
      () => {
        quando(
          "o teste a procura na tela",
          async () => {},
          () => {
            it("8 a situação é a mesma região de status", async () => {
              expect([
                await tela.mesmo(daAbertura, ".situacao"),
                await tela.atributo(".situacao", "role"),
              ]).toEqual([true, "status"]);
            });
          },
        );
      },
    );
  });

  requisito("Limpeza ao sair da tela", (it) => {
    let noEnvio: number;
    dado(
      "o envio em andamento, com a requisição aberta",
      // De ida e volta, com a volta fora da data de hoje, para o
      // "voltar começa do zero" conferir que o tipo e a volta voltam ao
      // início.
      async () => {
        await tela.idaEVolta("10/10/2099", "15/10/2099");
        await tela.reservar();
        noEnvio = await tela.abertas();
      },
      () => {
        // Confere antes do tempo da resposta: a requisição esquecida
        // terminaria sozinha nos 500 ms.
        quando(
          'a página vai à rota "#/", sem a interface',
          tela.sairDaTela,
          () => {
            it("9 sair durante o envio cancela a requisição", async () => {
              expect([
                noEnvio,
                await tela.abertas(),
                await tela.inscricoes(),
              ]).toEqual([1, 0, 0]);
            });
            it("9 sair tira a reserva da página", async () => {
              expect(await tela.existe(".formulario")).toBe(false);
            });
            e(
              "passa o tempo da resposta, e a página volta à rota com a interface",
              async () => {
                await tela.chegaAResposta();
                await tela.voltarATela();
              },
              () => {
                it("9 voltar começa do zero", async () => {
                  const hoje = await tela.hoje();
                  expect([
                    await tela.valor("tipo"),
                    [await tela.valor("ida"), await tela.valor("volta")],
                    [await tela.erro("ida"), await tela.erro("volta")],
                    await tela.botaoDesabilitado(),
                    await tela.situacao(),
                  ]).toEqual(["ida", [hoje, hoje], [null, null], false, ""]);
                });
              },
            );
          },
        );
      },
    );
  });
}
