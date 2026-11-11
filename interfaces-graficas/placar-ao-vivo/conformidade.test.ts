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
