// Teste de conformidade do Placar ao Vivo, igual para todas as
// implementações web: cada it é um cenário de
// interfaces-graficas/openspec/specs/placar-ao-vivo/spec.md, com um lote a
// cada 1 s. O relógio falso troca também o Date.now e começa às 10:00:00 UTC
// de 2026-10-12: o placar depende do segundo do relógio, e o "Atualizado
// há", da hora da chegada do lote e da hora do tique.

import { expect, it } from "vitest";
import {
  Tela,
  dado,
  e,
  emCadaImplementacao,
  quando,
  requisito,
} from "../conformidade/tela.ts";

class Placar extends Tela {
  situacao = () => this.texto(".situacao");
  botao = () => this.texto(".pausa");
  atualizacao = () => this.texto(".atualizacao");
  conexoes = () => this.contar("contarConexoes");
  relogios = () => this.contar("contarRelogios");
  pausar = () => this.clicar(".pausa");
  linhas = () =>
    this.avaliar(
      (s) =>
        [...document.querySelectorAll<HTMLTableRowElement>(s)].map((tr) =>
          [...tr.cells]
            .map((td) =>
              td.hidden
                ? null
                : (td.textContent ?? "").replace(/\s+/g, " ").trim(),
            )
            .join(" | "),
        ),
      ".painel tbody tr",
    );
  destacadas = () =>
    this.avaliar(
      (s) =>
        [...document.querySelectorAll<HTMLTableRowElement>(s)].map((tr) =>
          (tr.cells[0].textContent ?? "").replace(/\s+/g, " ").trim(),
        ),
      ".painel tbody tr.alerta",
    );
  // A seleção: as linhas com aria-current, o tabindex de cada linha, o
  // painel de detalhe e os dois botões da barra.
  selecionadas = () =>
    this.avaliar(
      (s) =>
        [...document.querySelectorAll<HTMLTableRowElement>(s)]
          .filter((tr) => tr.getAttribute("aria-current") === "true")
          .map((tr) =>
            (tr.cells[0].textContent ?? "").replace(/\s+/g, " ").trim(),
          ),
      ".painel tbody tr",
    );
  tabindices = () =>
    this.avaliar(
      (s) =>
        [...document.querySelectorAll(s)].map((tr) =>
          tr.getAttribute("tabindex"),
        ),
      ".painel tbody tr",
    );
  // O código do jogo e, se houver jogo selecionado, os quatro valores; o
  // <dl> fora da página ou com hidden é a falta deles.
  detalhe = () =>
    this.avaliar((s) => {
      const texto = (el: Element) =>
        (el.textContent ?? "").replace(/\s+/g, " ").trim();
      const jogo = document.querySelector(`${s}-jogo`);
      const dados = document.querySelector<HTMLElement>(`${s} dl`);
      return [
        jogo ? texto(jogo) : null,
        !dados || dados.hidden
          ? null
          : [...dados.querySelectorAll("dd")].map(texto).join(" | "),
      ];
    }, ".detalhe");
  // Os rótulos dos valores do painel de detalhe, na ordem.
  rotulos = () =>
    this.avaliar(
      (s) => [...document.querySelectorAll(s)].map((dt) => dt.textContent),
      ".detalhe dt",
    );
  desabilitados = () =>
    this.avaliar(
      (seletores) =>
        seletores.map(
          (s) => document.querySelector<HTMLButtonElement>(s)?.disabled ?? null,
        ),
      [".anterior", ".proximo"],
    );
  // Os botões do elemento logo depois da tabela, cada um com o texto que
  // mostra, o nome sem o que tem aria-hidden="true" e se a seta o tem.
  barra = () =>
    this.avaliar(
      (s) =>
        [
          ...(document
            .querySelector(s)
            ?.nextElementSibling?.querySelectorAll("button") ?? []),
        ].map((botao) => {
          const texto = (el: Element) =>
            (el.textContent ?? "").replace(/\s+/g, " ").trim();
          const nome = botao.cloneNode(true) as HTMLElement;
          nome
            .querySelectorAll('[aria-hidden="true"]')
            .forEach((el) => el.remove());
          return [texto(botao), texto(nome)];
        }),
      ".painel table",
    );
  anterior = () => this.clicar(".anterior");
  proximo = () => this.clicar(".proximo");
  focar = (seletor: string) =>
    this.avaliar(
      (s) => document.querySelector<HTMLElement>(s)?.focus(),
      seletor,
    );
  // Qual dos dois botões tem o foco, ou null quando é outro elemento.
  foco = () =>
    this.avaliar(
      (nomes) =>
        nomes.find((nome) => document.activeElement?.matches(`.${nome}`)) ??
        null,
      ["anterior", "proximo"],
    );
  async clicarNaLinha(codigo: string) {
    await this.avaliar(
      ([s, codigo]) => {
        const linha = [...document.querySelectorAll<HTMLElement>(s)].find(
          (tr) => tr.textContent?.includes(codigo),
        );
        if (!linha) throw new Error(`nenhuma linha com ${codigo}`);
        linha.click();
      },
      [".painel tbody tr", codigo] as const,
    );
    await this.escoar();
  }
  // Tecla com o foco na linha; devolve se a ação padrão do navegador
  // seguiria, isto é, se ninguém chamou preventDefault().
  async teclarNaLinha(codigo: string, key: string): Promise<boolean> {
    const seguiu = await this.avaliar(
      ([s, codigo, key]) => {
        const linha = [...document.querySelectorAll<HTMLElement>(s)].find(
          (tr) => tr.textContent?.includes(codigo),
        );
        if (!linha) throw new Error(`nenhuma linha com ${codigo}`);
        linha.focus();
        return linha.dispatchEvent(
          new KeyboardEvent("keydown", {
            key,
            bubbles: true,
            cancelable: true,
          }),
        );
      },
      [".painel tbody tr", codigo, key] as const,
    );
    await this.escoar();
    return seguiu;
  }
  // A tela que volta, ou abre, sem lote: o que os cenários 3 e 9 conferem.
  async aguardando() {
    return [
      await this.situacao(),
      await this.botao(),
      await this.linhas(),
      await this.atualizacao(),
      await this.conexoes(),
      await this.relogios(),
    ];
  }
}
const tela = new Placar();

const semLote = [
  "FLA × PAL | — | — | — | 1 × 0",
  "COR × SAO | — | — | — | 2 × 0",
  "GRE × INT | — | — | — | 1 × 0",
  "CAM × CRU | — | — | — | 2 × 1",
];
const primeiroLote = [
  "FLA × PAL | 0 × 0 | 1' | — | 1 × 0",
  "COR × SAO | 1 × 0 | 21' | — | 2 × 0",
  "GRE × INT | 1 × 0 | 41' | — | 1 × 0",
  "CAM × CRU | 2 × 0 | 61' | — | 2 × 1",
];
const segundoLote = [
  "FLA × PAL | 1 × 0 | 2' | +1 × 0 | 1 × 0",
  "COR × SAO | 1 × 0 | 22' | = | 2 × 0",
  "GRE × INT | 1 × 1 | 42' | 0 × +1 | 1 × 0",
  "CAM × CRU | 2 × 0 | 62' | = | 2 × 1",
];
// O lote que sai 8 s depois do segundo, com os gols marcados na pausa.
const loteDepoisDaPausa = [
  "FLA × PAL | 1 × 1 | 10' | 0 × +1 | 1 × 0",
  "COR × SAO | 1 × 0 | 30' | = | 2 × 0",
  "GRE × INT | 1 × 1 | 50' | = | 1 × 0",
  "CAM × CRU | 2 × 1 | 70' | 0 × +1 | 2 × 1",
];
const aguardando = ["Aguardando placares…", "Pausar", semLote, "", 1, 1];

const passa = (segundos: number) => () => tela.avancar(segundos * 1000);
// Os dados que vários requisitos partem deles.
const comOSegundoLote = passa(2);
async function pausadoHa7s() {
  await comOSegundoLote();
  await tela.pausar();
  await tela.avancar(7000);
}
const selecionado = (codigo: string) => () => tela.clicarNaLinha(codigo);
async function comOPrimeiroLoteEOGreSelecionado() {
  await passa(1)();
  await tela.clicarNaLinha("GRE × INT");
}
async function comOSegundoLoteE(codigo: string) {
  await comOSegundoLote();
  await tela.clicarNaLinha(codigo);
}
const semJogo = ["Nenhum jogo selecionado.", null];

await emCadaImplementacao(
  "placar-ao-vivo",
  tela,
  { inicio: Date.UTC(2026, 9, 12, 10) },
  () => {
    requisito("Abertura", () => {
      it("1 abre com o painel e uma conexão", async () => {
        expect([
          await tela.existe(".painel"),
          await tela.botao(),
          await tela.conexoes(),
        ]).toEqual([true, "Pausar", 1]);
      });

      dado("o painel fora da tela", tela.sairDaTela, () => {
        quando("a página volta à rota com o painel", tela.voltarATela, () => {
          it("3 voltar começa aguardando", async () => {
            expect(await tela.aguardando()).toEqual(aguardando);
          });
        });
      });
    });

    requisito("Lotes da partida", () => {
      dado(
        "o painel mostrado às 10:00:00 UTC de 2026-10-12, sem lote",
        async () => {},
        () => {
          quando("passa 1 s", passa(1), () => {
            it("4 primeiro lote mostra os placares, sem gols novos", async () => {
              expect([await tela.situacao(), await tela.linhas()]).toEqual([
                "",
                primeiroLote,
              ]);
            });
            e("passa mais 1 s", passa(1), () => {
              it("5 lote seguinte mostra os gols desde o anterior", async () => {
                expect(await tela.linhas()).toEqual(segundoLote);
              });
            });
          });
        },
      );
    });

    requisito("Destaque do palpite", () => {
      dado(
        "o painel mostrado às 10:00:00, sem lote",
        async () => {},
        () => {
          quando("chega o primeiro lote", passa(1), () => {
            it("4 jogo no palpite fica destacado", async () => {
              expect(await tela.destacadas()).toEqual(["GRE × INT"]);
            });
            e("chega o segundo lote, com o gol do INT", passa(1), () => {
              it("5 jogo que sai do palpite perde o destaque", async () => {
                expect(await tela.destacadas()).toEqual(["FLA × PAL"]);
              });
            });
          });
        },
      );
    });

    requisito("Seleção do jogo", () => {
      dado("o painel fora da tela", tela.sairDaTela, () => {
        quando("a página volta à rota com o painel", tela.voltarATela, () => {
          it("3 voltar começa sem jogo selecionado", async () => {
            expect([
              await tela.selecionadas(),
              await tela.tabindices(),
            ]).toEqual([[], ["0", "0", "0", "0"]]);
          });
        });
      });

      dado("o primeiro lote na tela, sem jogo selecionado", passa(1), () => {
        quando(
          "o usuário clica na linha do GRE × INT",
          selecionado("GRE × INT"),
          () => {
            it("4 clique na linha seleciona o jogo", async () => {
              expect(await tela.selecionadas()).toEqual(["GRE × INT"]);
            });
          },
        );
      });

      dado("o GRE × INT selecionado", comOPrimeiroLoteEOGreSelecionado, () => {
        quando(
          "o usuário clica de novo na linha dele",
          selecionado("GRE × INT"),
          () => {
            it("4 clique na linha selecionada a mantém", async () => {
              expect(await tela.selecionadas()).toEqual(["GRE × INT"]);
            });
          },
        );
      });

      dado("o FLA × PAL selecionado", selecionado("FLA × PAL"), () => {
        quando(
          "o usuário tecla Enter com o foco na linha do COR × SAO",
          () => tela.teclarNaLinha("COR × SAO", "Enter"),
          () => {
            it("5 Enter na linha seleciona o jogo", async () => {
              expect(await tela.selecionadas()).toEqual(["COR × SAO"]);
            });
          },
        );
      });

      let espacoSeguiu: boolean;
      dado("o COR × SAO selecionado", selecionado("COR × SAO"), () => {
        quando(
          "o usuário tecla Espaço com o foco na linha do FLA × PAL",
          async () => {
            espacoSeguiu = await tela.teclarNaLinha("FLA × PAL", " ");
          },
          () => {
            it("5 Espaço na linha seleciona o jogo, sem rolar a página", async () => {
              expect([await tela.selecionadas(), espacoSeguiu]).toEqual([
                ["FLA × PAL"],
                false,
              ]);
            });
          },
        );
      });

      dado(
        "o FLA × PAL selecionado, fora da tela em seguida",
        async () => {
          await tela.clicarNaLinha("FLA × PAL");
          await tela.sairDaTela();
        },
        () => {
          quando("a página volta à rota com o painel", tela.voltarATela, () => {
            it("9 voltar depois de sair esquece a seleção", async () => {
              expect([
                await tela.selecionadas(),
                (await tela.detalhe())[0],
              ]).toEqual([[], "Nenhum jogo selecionado."]);
            });
          });
        },
      );
    });

    requisito("Painel de detalhe", () => {
      dado("o painel fora da tela", tela.sairDaTela, () => {
        quando("a página volta à rota com o painel", tela.voltarATela, () => {
          it("3 o painel de detalhe começa sem jogo", async () => {
            expect(await tela.detalhe()).toEqual(semJogo);
          });
        });
      });

      dado("o primeiro lote na tela", passa(1), () => {
        quando(
          "o usuário clica na linha do GRE × INT",
          selecionado("GRE × INT"),
          () => {
            it("4 o painel de detalhe mostra o jogo selecionado", async () => {
              expect(await tela.detalhe()).toEqual([
                "GRE × INT",
                "1 × 0 | 41' | — | 1 × 0",
              ]);
              expect(await tela.rotulos()).toEqual([
                "Placar",
                "Tempo",
                "Gols novos",
                "Palpite",
              ]);
            });
          },
        );
      });

      dado(
        "o GRE × INT selecionado, com o primeiro lote na tela",
        comOPrimeiroLoteEOGreSelecionado,
        () => {
          quando("chega o segundo lote", passa(1), () => {
            it("5 o painel de detalhe acompanha o lote", async () => {
              expect([await tela.selecionadas(), await tela.detalhe()]).toEqual(
                [["GRE × INT"], ["GRE × INT", "1 × 1 | 42' | 0 × +1 | 1 × 0"]],
              );
            });
          });
        },
      );

      dado(
        "o painel pausado com o segundo lote na tela e o FLA × PAL selecionado",
        async () => {
          await comOSegundoLoteE("FLA × PAL");
          await tela.pausar();
        },
        () => {
          quando("passam 7 s", passa(7), () => {
            it("6 em pausa o painel de detalhe não muda", async () => {
              expect(await tela.detalhe()).toEqual([
                "FLA × PAL",
                "1 × 0 | 2' | +1 × 0 | 1 × 0",
              ]);
            });
          });
        },
      );

      dado(
        "o painel retomado 7 s depois de pausar, com o FLA × PAL selecionado",
        async () => {
          await comOSegundoLoteE("FLA × PAL");
          await tela.pausar();
          await tela.avancar(7000);
          await tela.pausar();
        },
        () => {
          quando(
            "passa 1 s, e o lote sai 8 s depois do segundo",
            passa(1),
            () => {
              it("7 o painel de detalhe mostra os gols da pausa", async () => {
                expect([
                  await tela.selecionadas(),
                  await tela.detalhe(),
                ]).toEqual([
                  ["FLA × PAL"],
                  ["FLA × PAL", "1 × 1 | 10' | 0 × +1 | 1 × 0"],
                ]);
              });
            },
          );
        },
      );
    });

    requisito("Anterior e próximo", () => {
      dado("o painel fora da tela", tela.sairDaTela, () => {
        quando("a página volta à rota com o painel", tela.voltarATela, () => {
          it("3 sem jogo selecionado anterior e próximo ficam desabilitados", async () => {
            expect(await tela.desabilitados()).toEqual([true, true]);
          });
        });
      });

      it("3 anterior e próximo ficam na barra depois da tabela", async () => {
        expect(await tela.barra()).toEqual([
          ["↑ Anterior", "Anterior"],
          ["↓ Próximo", "Próximo"],
        ]);
      });

      dado(
        "o GRE × INT selecionado, com o segundo lote na tela",
        () => comOSegundoLoteE("GRE × INT"),
        () => {
          quando('o usuário clica no "Próximo"', tela.proximo, () => {
            it("5 próximo seleciona o jogo de baixo", async () => {
              expect([await tela.selecionadas(), await tela.detalhe()]).toEqual(
                [["CAM × CRU"], ["CAM × CRU", "2 × 0 | 62' | = | 2 × 1"]],
              );
            });
          });
        },
      );

      dado(
        "o CAM × CRU, o último jogo, selecionado",
        selecionado("CAM × CRU"),
        () => {
          quando(
            "o teste lê os botões da barra",
            async () => {},
            () => {
              it("5 no último jogo o próximo fica desabilitado", async () => {
                expect(await tela.desabilitados()).toEqual([false, true]);
              });
            },
          );
        },
      );

      dado("o CAM × CRU selecionado", selecionado("CAM × CRU"), () => {
        quando(
          'o usuário clica três vezes no "Anterior"',
          async () => {
            for (let i = 0; i < 3; i++) await tela.anterior();
          },
          () => {
            it("5 anterior seleciona o jogo de cima", async () => {
              expect(await tela.selecionadas()).toEqual(["FLA × PAL"]);
            });
          },
        );
      });

      dado(
        "o FLA × PAL, o primeiro jogo, selecionado",
        selecionado("FLA × PAL"),
        () => {
          quando(
            "o teste lê os botões da barra",
            async () => {},
            () => {
              it("5 no primeiro jogo o anterior fica desabilitado", async () => {
                expect(await tela.desabilitados()).toEqual([true, false]);
              });
            },
          );
        },
      );

      dado(
        'o GRE × INT selecionado, com o foco no "Próximo"',
        async () => {
          await tela.clicarNaLinha("GRE × INT");
          await tela.focar(".proximo");
        },
        () => {
          quando(
            'o usuário clica no "Próximo", e o CAM × CRU, o último jogo, fica selecionado',
            tela.proximo,
            () => {
              it("5 o próximo que fica desabilitado passa o foco ao anterior", async () => {
                expect([await tela.selecionadas(), await tela.foco()]).toEqual([
                  ["CAM × CRU"],
                  "anterior",
                ]);
              });
            },
          );
        },
      );

      dado(
        'o COR × SAO selecionado, com o foco no "Anterior"',
        async () => {
          await tela.clicarNaLinha("COR × SAO");
          await tela.focar(".anterior");
        },
        () => {
          quando(
            'o usuário clica no "Anterior", e o FLA × PAL, o primeiro jogo, fica selecionado',
            tela.anterior,
            () => {
              it("5 o anterior que fica desabilitado passa o foco ao próximo", async () => {
                expect([await tela.selecionadas(), await tela.foco()]).toEqual([
                  ["FLA × PAL"],
                  "proximo",
                ]);
              });
            },
          );
        },
      );
    });

    requisito("Pausa", () => {
      dado("o segundo lote na tela", comOSegundoLote, () => {
        quando('o usuário clica no "Pausar"', tela.pausar, () => {
          it("6 pausar fecha a conexão", async () => {
            expect([
              await tela.situacao(),
              await tela.botao(),
              await tela.conexoes(),
            ]).toEqual(["Pausado.", "Retomar", 0]);
          });
          e("passam 7 s", passa(7), () => {
            it("6 em pausa a tabela não muda", async () => {
              expect(await tela.linhas()).toEqual(segundoLote);
            });
          });
        });
      });
    });

    requisito("Retomada com os gols da pausa", () => {
      dado(
        "o painel pausado há 7 s, com o segundo lote na tela",
        pausadoHa7s,
        () => {
          quando('o usuário clica no "Retomar"', tela.pausar, () => {
            it("7 retomar abre a conexão de novo", async () => {
              expect([
                await tela.situacao(),
                await tela.botao(),
                await tela.conexoes(),
              ]).toEqual(["", "Pausar", 1]);
            });
            // O lote sai 8 s depois do segundo; os gols da pausa contam
            // desde ele.
            e("passa 1 s, e o lote sai 8 s depois do segundo", passa(1), () => {
              it("7 gols novos contam desde o último lote mostrado", async () => {
                expect([await tela.linhas(), await tela.destacadas()]).toEqual([
                  loteDepoisDaPausa,
                  ["CAM × CRU"],
                ]);
              });
            });
          });
        },
      );

      dado(
        "o painel que acaba de ser mostrado, pausado antes do primeiro lote",
        tela.pausar,
        () => {
          quando('o usuário clica no "Retomar"', tela.pausar, () => {
            it("10 retomar antes do primeiro lote volta a aguardar", async () => {
              expect([await tela.situacao(), await tela.conexoes()]).toEqual([
                "Aguardando placares…",
                1,
              ]);
            });
          });
        },
      );
    });

    requisito("Atualizado há", () => {
      dado(
        'o painel mostrado às 10:00:00, sem lote, com o "Atualizado há" vazio',
        async () => {
          expect(await tela.atualizacao()).toBe("");
        },
        () => {
          quando("passa 1 s, e chega o primeiro lote", passa(1), () => {
            it("4 o primeiro lote mostra atualizado há 0 s", async () => {
              expect(await tela.atualizacao()).toBe("Atualizado há 0 s");
            });
          });
        },
      );

      dado(
        "o painel pausado com o segundo lote na tela, chegado às 10:00:02",
        async () => {
          await comOSegundoLote();
          await tela.pausar();
        },
        () => {
          quando("passam 7 s", passa(7), () => {
            it("6 em pausa o atualizado há conta os segundos", async () => {
              expect(await tela.atualizacao()).toBe("Atualizado há 7 s");
            });
          });
        },
      );

      dado(
        'o painel pausado há 7 s, com "Atualizado há 7 s"',
        pausadoHa7s,
        () => {
          quando('o usuário clica no "Retomar"', tela.pausar, () => {
            it("7 retomar não zera o atualizado há", async () => {
              expect(await tela.atualizacao()).toBe("Atualizado há 7 s");
            });
            // O tique do relógio e o lote saem no mesmo instante, 10:00:10.
            e(
              "passa 1 s, e o lote sai no mesmo instante do tique",
              passa(1),
              () => {
                it("7 o lote seguinte volta o atualizado há a 0 s", async () => {
                  expect(await tela.atualizacao()).toBe("Atualizado há 0 s");
                });
              },
            );
          });
        },
      );
    });

    requisito("Situação anunciada", () => {
      let daEntrada: Awaited<ReturnType<Tela["guardar"]>>;
      dado(
        "a situação que mudou de texto desde a entrada do painel na página",
        async () => {
          daEntrada = await tela.guardar(".situacao");
          await pausadoHa7s();
          await tela.pausar();
          await tela.avancar(1000);
        },
        () => {
          quando(
            "o teste a procura na tela",
            async () => {},
            () => {
              it("8 a situação é a mesma região de status", async () => {
                expect([
                  await tela.mesmo(daEntrada, ".situacao"),
                  await tela.atributo(".situacao", "role"),
                ]).toEqual([true, "status"]);
              });
            },
          );
        },
      );
    });

    requisito("Limpeza ao sair da tela", () => {
      dado(
        "o painel na página, com a conexão e o relógio abertos",
        async () => {},
        () => {
          quando(
            'a página vai à rota "#/", sem o painel',
            tela.sairDaTela,
            () => {
              it("2 sair fecha a conexão e para o relógio", async () => {
                expect([
                  await tela.existe(".painel"),
                  await tela.conexoes(),
                  await tela.relogios(),
                ]).toEqual([false, 0, 0]);
              });
            },
          );

          quando(
            'a página vai à rota "#/" e volta à rota com o painel três vezes',
            async () => {
              for (let i = 0; i < 3; i++) {
                await tela.sairDaTela();
                await tela.voltarATela();
              }
            },
            () => {
              it("11 sair e voltar três vezes deixa uma conexão e um relógio", async () => {
                expect([await tela.conexoes(), await tela.relogios()]).toEqual([
                  1, 1,
                ]);
              });
            },
          );
        },
      );

      dado(
        "o painel pausado com um lote na tela, fora da tela em seguida",
        async () => {
          await tela.avancar(1000);
          await tela.pausar();
          await tela.sairDaTela();
        },
        () => {
          quando("a página volta à rota com o painel", tela.voltarATela, () => {
            it("9 voltar depois de sair em pausa começa sem pausa", async () => {
              expect(await tela.aguardando()).toEqual(aguardando);
            });
          });
        },
      );
    });
  },
);
