// Teste de conformidade da Planilha, igual para todas as implementações web:
// cada it é um cenário de interfaces-graficas/openspec/specs/planilha/spec.md.
//
// A contagem das avaliações vem do contarAvaliacoes() do domínio, e os
// cenários que a conferem medem a ação inteira, com o clique e a
// digitação: selecionar e digitar não avaliam nada.

import { expect } from "vitest";
import { Tela, dado, e, quando } from "../../conformidade/tela.ts";
import type { RegistrarRequisito } from "../../conformidade/tela.ts";

const CAMPO = ".barra input";

class Planilha extends Tela {
  contagem = () => this.contar("contarAvaliacoes");
  // O texto do valor ao lado do botão da célula, vazio quando a célula está.
  valores = (...nomes: string[]) =>
    this.avaliar((nomes) => {
      const texto = (el: Element | null) =>
        el ? (el.textContent ?? "").replace(/\s+/g, " ").trim() : null;
      return nomes.map((nome) => {
        const botao = [...document.querySelectorAll("tbody button")].find(
          (b) => texto(b) === nome,
        )!;
        return texto(botao.closest("tr")!.querySelector(".valor"));
      });
    }, nomes);
  marcado = (nome: string) =>
    this.avaliar((nome) => {
      const botao = [...document.querySelectorAll("tbody button")].find(
        (b) => (b.textContent ?? "").trim() === nome,
      )!;
      return botao.getAttribute("aria-pressed") === "true";
    }, nome);
  barra = () =>
    this.avaliar(
      (campo) => [
        (document.querySelector(".barra label")?.textContent ?? "").trim(),
        document.querySelector<HTMLInputElement>(campo)!.value,
      ],
      CAMPO,
    );
  // A mensagem de erro, "" quando vazia, sem a conferência do hidden.
  aviso = () =>
    this.avaliar(
      (s) => (document.querySelector(s)?.textContent ?? "").trim(),
      ".mensagem",
    );
  async selecionar(nome: string) {
    await this.avaliar((nome) => {
      const botao = [
        ...document.querySelectorAll<HTMLButtonElement>("tbody button"),
      ].find((b) => (b.textContent ?? "").trim() === nome)!;
      botao.click();
    }, nome);
    await this.escoar();
  }
  digitarNoCampo = (conteudo: string) => this.digitar(CAMPO, conteudo);
  teclar = (tecla: string) => super.teclar(CAMPO, tecla);
  // Seleciona, digita e tecla Enter; devolve quantas avaliações a ação fez.
  async aplicar(nome: string, conteudo: string) {
    const antes = await this.contagem();
    await this.selecionar(nome);
    await this.digitarNoCampo(conteudo);
    await this.teclar("Enter");
    return (await this.contagem()) - antes;
  }
}
export function criarTela() {
  return new Planilha();
}

export default function base(tela: Planilha, requisito: RegistrarRequisito) {
  const MENSAGEM =
    "Erro na fórmula ou numa célula citada. Use números, A1 a A8, + e -.";

  // O que a ação de um passo avaliou, para o it conferir; cada beforeEach o
  // reescreve, e o it lê o do passo mais de dentro.
  let avaliadas = 0;
  let antes = 0;
  const aplicar = (nome: string, conteudo: string) => async () => {
    avaliadas = await tela.aplicar(nome, conteudo);
  };
  const medir = async () => {
    antes = await tela.contagem();
  };
  const desdeAMedida = async () => (await tela.contagem()) - antes;

  // As mudanças dos cenários 4 a 8, de que partem o erro e o conteúdo da
  // célula: A4 com "950", A2 com "500", A5 com "350,75", A8 com "=A2-A5", que
  // dá "149,25", e A6 com "=A4+A3", que dá "2.250,00".
  async function depoisDasDependentes() {
    for (const [nome, conteudo] of [
      ["A4", "950"],
      ["A2", "500"],
      ["A6", "=A3+A4"],
      ["A5", "300"],
      ["A8", "=A2-A5"],
      ["A5", "350,75"],
      ["A6", "=A4+A3"],
    ])
      await tela.aplicar(nome, conteudo);
  }

  requisito("Abertura", (it) => {
    it("1 abre com os valores do orçamento", async () => {
      expect([
        await tela.valores("A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8"),
        await tela.marcado("A1"),
        await tela.barra(),
        await tela.aviso(),
        await tela.contagem(),
      ]).toEqual([
        [
          "3.200,00",
          "450,00",
          "1.300,00",
          "900,00",
          "250,00",
          "2.450,00",
          "750,00",
          "450,00",
        ],
        true,
        ["A1", "3200"],
        "",
        8,
      ]);
    });
  });

  requisito("Barra de fórmula", (it) => {
    dado(
      "A1 selecionada",
      async () => {},
      () => {
        quando(
          'o usuário clica no botão "A6"',
          () => tela.selecionar("A6"),
          () => {
            it("2 selecionar mostra a fórmula na barra", async () => {
              expect([
                await tela.barra(),
                await tela.marcado("A6"),
                await tela.marcado("A1"),
              ]).toEqual([["A6", "=A3+A4+A5"], true, false]);
            });
          },
        );
      },
    );
  });

  requisito("Rascunho", (it) => {
    dado(
      'A4 selecionada, com "900"',
      async () => {
        await tela.selecionar("A4");
        await medir();
      },
      () => {
        quando(
          'o usuário digita "950" no campo, sem Enter',
          () => tela.digitarNoCampo("950"),
          () => {
            it("3 rascunho não muda a célula", async () => {
              expect([await tela.valores("A4"), await desdeAMedida()]).toEqual([
                ["900,00"],
                0,
              ]);
            });
          },
        );
      },
    );

    dado(
      'A4 selecionada, com "950" aplicado',
      async () => {
        await tela.aplicar("A4", "950");
        await medir();
      },
      () => {
        quando(
          "o usuário tecla Enter de novo, sem mudar o campo",
          () => tela.teclar("Enter"),
          () => {
            it("4 Enter sem mudar não avalia nada", async () => {
              expect([await tela.valores("A4"), await desdeAMedida()]).toEqual([
                ["950,00"],
                0,
              ]);
            });
          },
        );
      },
    );

    dado(
      'A1 selecionada, com "3200"',
      async () => {
        await medir();
        await tela.selecionar("A1");
      },
      () => {
        quando(
          'o usuário digita "4000" no campo e tecla Esc',
          async () => {
            await tela.digitarNoCampo("4000");
            await tela.teclar("Escape");
          },
          () => {
            it("13 Esc descarta o rascunho", async () => {
              expect([
                await tela.barra(),
                await tela.valores("A1"),
                await desdeAMedida(),
              ]).toEqual([["A1", "3200"], ["3.200,00"], 0]);
            });
          },
        );
        quando(
          'o usuário digita "4000" no campo, clica no botão "A2" e de novo no "A1"',
          async () => {
            await tela.digitarNoCampo("4000");
            await tela.selecionar("A2");
            await tela.selecionar("A1");
          },
          () => {
            it("14 trocar de célula descarta o rascunho", async () => {
              expect([
                await tela.barra(),
                await tela.valores("A1"),
                await desdeAMedida(),
              ]).toEqual([["A1", "3200"], ["3.200,00"], 0]);
            });
          },
        );
      },
    );
  });

  requisito("Conteúdo da célula", (it) => {
    dado('A6 com "=A4+A3"', depoisDasDependentes, () => {
      quando(
        'o usuário aplica "a definir" em A4',
        aplicar("A4", "a definir"),
        () => {
          it("10 texto vira rótulo, e quem o cita dá #ERRO", async () => {
            expect(await tela.valores("A4", "A6", "A7")).toEqual([
              "a definir",
              "#ERRO",
              "#ERRO",
            ]);
          });
        },
      );
    });

    dado(
      'A8 com "=A2-A5", A2 com "500", A6 com "=A4+A3", que dá "2.250,00", e A7 com "=A1+A2-A6-A8"',
      depoisDasDependentes,
      () => {
        quando('o usuário aplica "" em A5', aplicar("A5", ""), () => {
          it("12 célula vazia vale zero", async () => {
            expect(await tela.valores("A5", "A8", "A7")).toEqual([
              "",
              "500,00",
              "950,00",
            ]);
          });
        });
      },
    );
  });

  // Cada cenário parte do estado que o anterior deixou: os valores da
  // especificação só fecham com as mudanças de antes.
  requisito("Só as dependentes", (it) => {
    dado(
      '"950" digitado no campo, com A4 selecionada',
      async () => {
        await tela.selecionar("A4");
        await tela.digitarNoCampo("950");
        await medir();
      },
      () => {
        quando(
          "o usuário tecla Enter",
          () => tela.teclar("Enter"),
          () => {
            it("4 Enter aplica e propaga às dependentes", async () => {
              expect([
                await tela.valores("A4", "A6", "A7", "A8"),
                await tela.marcado("A4"),
                await tela.barra(),
              ]).toEqual([
                ["950,00", "2.500,00", "700,00", "450,00"],
                true,
                ["A4", "950"],
              ]);
            });
            it("4 só as dependentes se avaliam", async () => {
              expect(await desdeAMedida()).toBe(3);
            });

            e('o usuário aplica "500" em A2', aplicar("A2", "500"), () => {
              it("5 a dependente por dois caminhos se avalia uma vez", async () => {
                expect([
                  await tela.valores("A2", "A8", "A7"),
                  avaliadas,
                ]).toEqual([["500,00", "500,00", "700,00"], 3]);
              });

              e(
                'o usuário aplica "=A3+A4" em A6',
                aplicar("A6", "=A3+A4"),
                () => {
                  it("6 fórmula reescrita tira a dependência", async () => {
                    expect([await tela.valores("A6", "A7"), avaliadas]).toEqual(
                      [["2.250,00", "950,00"], 2],
                    );
                  });

                  e(
                    'o usuário aplica "300" em A5',
                    aplicar("A5", "300"),
                    () => {
                      it("6 a célula que saiu da fórmula não propaga", async () => {
                        expect([
                          await tela.valores("A5", "A6"),
                          avaliadas,
                        ]).toEqual([["300,00", "2.250,00"], 1]);
                      });

                      e(
                        'o usuário aplica "=A2-A5" em A8',
                        aplicar("A8", "=A2-A5"),
                        () => {
                          it("7 fórmula reescrita acrescenta a dependência", async () => {
                            expect([
                              await tela.valores("A8", "A7"),
                              avaliadas,
                            ]).toEqual([["200,00", "1.250,00"], 2]);
                          });

                          e(
                            'o usuário aplica "350,75" em A5',
                            aplicar("A5", "350,75"),
                            () => {
                              it("7 a célula que entrou na fórmula propaga", async () => {
                                expect([
                                  await tela.valores("A5", "A8", "A7"),
                                  avaliadas,
                                ]).toEqual([
                                  ["350,75", "149,25", "1.300,75"],
                                  3,
                                ]);
                              });

                              e(
                                'o usuário aplica "=A4+A3" em A6',
                                aplicar("A6", "=A4+A3"),
                                () => {
                                  it("8 valor igual para a propagação", async () => {
                                    expect([
                                      await tela.valores("A6"),
                                      avaliadas,
                                    ]).toEqual([["2.250,00"], 1]);
                                  });
                                },
                              );
                            },
                          );
                        },
                      );
                    },
                  );
                },
              );
            });
          },
        );
      },
    );
  });

  requisito("Erro", (it) => {
    dado('A8 mostrando "149,25"', depoisDasDependentes, () => {
      quando('o usuário aplica "=1300+" em A3', aplicar("A3", "=1300+"), () => {
        it("9 fórmula inválida dá #ERRO e propaga", async () => {
          expect([
            await tela.valores("A3", "A6", "A7", "A8"),
            await tela.aviso(),
          ]).toEqual([["#ERRO", "#ERRO", "#ERRO", "149,25"], MENSAGEM]);
        });

        let comA7 = "";
        e(
          'o usuário clica no botão "A7" e depois no "A1"',
          async () => {
            await tela.selecionar("A7");
            comA7 = await tela.aviso();
            await tela.selecionar("A1");
          },
          () => {
            it("9 a mensagem acompanha a célula selecionada", async () => {
              expect([comA7, await tela.aviso()]).toEqual([MENSAGEM, ""]);
            });
          },
        );

        e('o usuário aplica "1300" em A3', aplicar("A3", "1300"), () => {
          it("9 corrigir a origem volta os valores", async () => {
            expect([
              await tela.valores("A3", "A6", "A7"),
              await tela.aviso(),
            ]).toEqual([["1.300,00", "2.250,00", "1.300,75"], ""]);
          });
        });
      });
    });

    dado(
      'A4 com o rótulo "a definir", e A6 com "=A4+A3", que dá "#ERRO"',
      async () => {
        await depoisDasDependentes();
        await tela.aplicar("A4", "a definir");
      },
      () => {
        quando('o usuário aplica "1400" em A3', aplicar("A3", "1400"), () => {
          it("10 com erro, a fórmula segue dependente das citadas", async () => {
            expect([await tela.valores("A6"), avaliadas]).toEqual([
              ["#ERRO"],
              2,
            ]);
          });
        });
      },
    );

    dado('A4 com "950"', depoisDasDependentes, () => {
      quando('o usuário aplica "=A3+A9" em A6', aplicar("A6", "=A3+A9"), () => {
        it("11 referência fora de A1 a A8 dá #ERRO", async () => {
          expect(await tela.valores("A6", "A7")).toEqual(["#ERRO", "#ERRO"]);
        });
      });
    });
  });

  requisito("Mensagem anunciada", (it) => {
    let daAbertura: Awaited<ReturnType<Tela["guardar"]>>;
    dado(
      "a mensagem que mudou de texto desde a abertura",
      async () => {
        daAbertura = await tela.guardar(".mensagem");
        await tela.aplicar("A3", "=1300+");
        await tela.selecionar("A1");
      },
      () => {
        quando(
          "o teste a procura na tela",
          async () => {},
          () => {
            it("15 a mensagem é a mesma região de status", async () => {
              expect([
                await tela.mesmo(daAbertura, ".mensagem"),
                await tela.atributo(".mensagem", "role"),
              ]).toEqual([true, "status"]);
            });
          },
        );
      },
    );
  });
}
