// Teste de conformidade do Login com Quarentena, igual para todas as
// implementações web: cada it é um cenário de
// interfaces-graficas/openspec/specs/login-com-quarentena/spec.md, com a
// latência de 1 s e a sessão de 10 s do domínio, no relógio falso.

import { expect, it } from "vitest";
import {
  Tela,
  dado,
  e,
  emCadaImplementacao,
  quando,
  requisito,
} from "../conformidade/tela.ts";

const EXIBIR = 'button[role="switch"][aria-label="Exibir senha"]';

class Login extends Tela {
  situacao = () => this.texto(".situacao");
  tempo = () => this.texto(".relogio");
  abertos = () => this.contar("contarAbertos");
  async estado() {
    return {
      situacao: await this.situacao(),
      tempo: await this.tempo(),
      sair: (await this.texto(".sair")) !== null,
      entrar: await this.avaliar(
        (s) => !document.querySelector<HTMLButtonElement>(s)!.disabled,
        ".entrar",
      ),
    };
  }
  valor = (campo: string) =>
    this.avaliar(
      (s) => document.querySelector<HTMLInputElement>(s)!.value,
      `[name="${campo}"]`,
    );
  digitarNome = (texto: string) => this.digitar('[name="nome"]', texto);
  digitarSenha = (texto: string) => this.digitar('[name="senha"]', texto);
  async preencher(nome: string, senha: string) {
    await this.digitarNome(nome);
    await this.digitarSenha(senha);
  }
  entrar = () => this.clicar(".entrar");
  // A tentativa de "ana" com a senha, ainda sem a resposta.
  async tentar(senha: string) {
    await this.preencher("ana", senha);
    await this.entrar();
  }
  // Uma sessão de "ana" que já dura os segundos dados.
  async sessaoDe(segundos: number) {
    await this.tentar("segredo");
    await this.avancar(1000 + segundos * 1000);
  }
  tipoDaSenha = () => this.atributo('[name="senha"]', "type");
  // O Exibir se acha pelo papel e pelo nome que a especificação pede, para
  // o botão sem eles não passar.
  exibida = () => this.atributo(EXIBIR, "aria-checked");
  exibir = () => this.clicar(EXIBIR);
}
const tela = new Login();
const desconectado = {
  situacao: "Desconectado.",
  tempo: null,
  sair: false,
};

await emCadaImplementacao("login-com-quarentena", tela, {}, () => {
  requisito("Começa desconectado", () => {
    it("1 começa desconectado", async () => {
      expect(await tela.estado()).toEqual({ ...desconectado, entrar: false });
    });
  });

  requisito("Senha oculta ou visível", () => {
    it("15 senha começa oculta", async () => {
      expect([await tela.tipoDaSenha(), await tela.exibida()]).toEqual([
        "password",
        "false",
      ]);
    });
    dado(
      'o nome "ana" e a senha "segredo"',
      () => tela.preencher("ana", "segredo"),
      () => {
        quando('o usuário clica no "Exibir"', tela.exibir, () => {
          it("15 Exibir mostra a senha", async () => {
            expect([await tela.tipoDaSenha(), await tela.exibida()]).toEqual([
              "text",
              "true",
            ]);
          });
          e('o usuário clica de novo no "Exibir"', tela.exibir, () => {
            it("15 Exibir de novo oculta a senha", async () => {
              expect([await tela.tipoDaSenha(), await tela.exibida()]).toEqual([
                "password",
                "false",
              ]);
            });
          });
          e('o usuário clica no "Entrar"', tela.entrar, () => {
            it("15 Entrar oculta a senha", async () => {
              expect([
                await tela.tipoDaSenha(),
                await tela.valor("senha"),
                await tela.exibida(),
                await tela.situacao(),
              ]).toEqual(["password", "segredo", "false", "Conectando…"]);
            });
          });
        });
      },
    );
  });

  requisito("Entrar habilitado", () => {
    const entrar = async () => (await tela.estado()).entrar;
    quando(
      'o usuário digita o nome "a" e a senha "bb"',
      () => tela.preencher("a", "bb"),
      () => {
        it("2 nome com 1 caractere desabilita o Entrar", async () => {
          expect(await entrar()).toBe(false);
        });
      },
    );
    quando(
      'o usuário digita o nome "ana" e a senha "s"',
      () => tela.preencher("ana", "s"),
      () => {
        it("2 senha com 1 caractere desabilita o Entrar", async () => {
          expect(await entrar()).toBe(false);
        });
      },
    );
    quando(
      'o usuário digita o nome "ana" e a senha "errada"',
      () => tela.preencher("ana", "errada"),
      () => {
        it("2 nome e senha com 2 caracteres ou mais habilitam o Entrar", async () => {
          expect(await entrar()).toBe(true);
        });
      },
    );
  });

  requisito("Tentativa", () => {
    dado(
      'o nome "ana" e a senha "errada"',
      () => tela.preencher("ana", "errada"),
      () => {
        quando('o usuário clica no "Entrar"', tela.entrar, () => {
          it("3 conectando", async () => {
            expect(await tela.situacao()).toBe("Conectando…");
          });
        });
      },
    );

    dado(
      'a tentativa com a senha "errada" em andamento há 500 ms',
      async () => {
        await tela.tentar("errada");
        await tela.avancar(500);
      },
      () => {
        quando(
          'o usuário digita a senha "segredo" e clica no "Entrar"',
          async () => {
            await tela.digitarSenha("segredo");
            await tela.entrar();
          },
          () => {
            it("5 tentativa nova cancela a anterior", async () => {
              expect(await tela.abertos()).toBe(1);
            });
            e(
              "passam 600 ms, quando a primeira teria respondido",
              () => tela.avancar(600),
              () => {
                it("5 resposta da tentativa substituída não aparece", async () => {
                  expect(await tela.situacao()).toBe("Conectando…");
                });
              },
            );
          },
        );
      },
    );

    dado(
      'uma sessão de 3 s, com a senha "segredo"',
      () => tela.sessaoDe(3),
      () => {
        quando('o usuário clica no "Entrar"', tela.entrar, () => {
          it("8 Entrar na sessão a encerra", async () => {
            const { situacao, tempo, sair } = await tela.estado();
            expect({ situacao, tempo, sair }).toEqual({
              situacao: "Conectando…",
              tempo: null,
              sair: false,
            });
          });
          e(
            "passam 900 ms, antes da resposta",
            () => tela.avancar(900),
            () => {
              it("8 relógio da sessão encerrada não volta", async () => {
                expect([
                  await tela.situacao(),
                  await tela.tempo(),
                  await tela.abertos(),
                ]).toEqual(["Conectando…", null, 1]);
              });
            },
          );
        });
      },
    );
  });

  requisito("Falha", () => {
    dado(
      'a tentativa com o nome "ana" e a senha "errada"',
      () => tela.tentar("errada"),
      () => {
        quando(
          "passa 1 s",
          () => tela.avancar(1000),
          () => {
            it("4 falha", async () => {
              expect(await tela.estado()).toEqual({
                situacao: "Nome ou senha incorretos.",
                tempo: null,
                sair: false,
                entrar: true,
              });
            });
            e(
              'o usuário digita a senha "segredo", clica no "Entrar" e passa 1 s',
              async () => {
                await tela.digitarSenha("segredo");
                await tela.entrar();
                await tela.avancar(1000);
              },
              () => {
                it("16 tentativa seguinte funciona", async () => {
                  const { situacao, tempo, sair } = await tela.estado();
                  expect({ situacao, tempo, sair }).toEqual({
                    situacao: "Conectado.",
                    tempo: "Tempo de sessão: 0 s",
                    sair: true,
                  });
                });
              },
            );
          },
        );
      },
    );
  });

  requisito("Sessão", () => {
    dado(
      'a tentativa com o nome "ana" e a senha "segredo"',
      () => tela.tentar("segredo"),
      () => {
        quando(
          "a resposta chega",
          () => tela.avancar(1000),
          () => {
            it("6 sucesso", async () => {
              const { situacao, tempo, sair } = await tela.estado();
              expect({ situacao, tempo, sair }).toEqual({
                situacao: "Conectado.",
                tempo: "Tempo de sessão: 0 s",
                sair: true,
              });
            });
            e(
              "passam 3 s",
              () => tela.avancar(3000),
              () => {
                it("6 tempo de sessão soma 1 por segundo", async () => {
                  expect(await tela.tempo()).toBe("Tempo de sessão: 3 s");
                });
              },
            );
          },
        );
      },
    );

    dado(
      "a tentativa que encerrou uma sessão de 3 s",
      async () => {
        await tela.sessaoDe(3);
        await tela.entrar();
      },
      () => {
        quando(
          "a resposta chega",
          () => tela.avancar(1000),
          () => {
            it("8 sessão nova começa em 0 s", async () => {
              expect([await tela.situacao(), await tela.tempo()]).toEqual([
                "Conectado.",
                "Tempo de sessão: 0 s",
              ]);
            });
          },
        );
      },
    );
  });

  requisito("Edição", () => {
    dado(
      "uma sessão de 3 s",
      () => tela.sessaoDe(3),
      () => {
        quando(
          'o usuário digita a senha "x"',
          () => tela.digitarSenha("x"),
          () => {
            it("7 edição na sessão só muda o Entrar", async () => {
              expect(await tela.estado()).toEqual({
                situacao: "Conectado.",
                tempo: "Tempo de sessão: 3 s",
                sair: true,
                entrar: false,
              });
            });
          },
        );
      },
    );

    dado(
      'uma tentativa com a senha "errada", substituída por outra com a senha "segredo"',
      async () => {
        await tela.tentar("errada");
        await tela.digitarSenha("segredo");
        await tela.entrar();
      },
      () => {
        quando(
          'o usuário digita a senha "outra" e passa 1 s',
          async () => {
            await tela.digitarSenha("outra");
            await tela.avancar(1000);
          },
          () => {
            it("9 edição na tentativa não a muda", async () => {
              expect([await tela.situacao(), await tela.tempo()]).toEqual([
                "Conectado.",
                "Tempo de sessão: 0 s",
              ]);
            });
          },
        );
      },
    );
  });

  requisito("Sair", () => {
    dado(
      "uma sessão em andamento",
      () => tela.sessaoDe(0),
      () => {
        quando(
          'o usuário clica no "Sair"',
          () => tela.clicar(".sair"),
          () => {
            it("10 Sair", async () => {
              const { situacao, tempo, sair } = await tela.estado();
              expect({
                situacao,
                tempo,
                sair,
                abertos: await tela.abertos(),
              }).toEqual({
                ...desconectado,
                abertos: 0,
              });
            });
            e(
              "passam 5 s",
              () => tela.avancar(5000),
              () => {
                it("10 relógio parado depois de Sair", async () => {
                  expect([await tela.situacao(), await tela.tempo()]).toEqual([
                    "Desconectado.",
                    null,
                  ]);
                });
              },
            );
          },
        );
      },
    );
  });

  requisito("Expiração", () => {
    dado(
      "uma sessão que acaba de começar",
      () => tela.sessaoDe(0),
      () => {
        quando(
          "passam 9 s",
          () => tela.avancar(9000),
          () => {
            it("11 aos 9 s ainda conectado", async () => {
              expect([await tela.situacao(), await tela.tempo()]).toEqual([
                "Conectado.",
                "Tempo de sessão: 9 s",
              ]);
            });
            e(
              "passa 1 s",
              () => tela.avancar(1000),
              () => {
                it("11 expira aos 10 s", async () => {
                  const { situacao, tempo, sair } = await tela.estado();
                  expect({
                    situacao,
                    tempo,
                    sair,
                    abertos: await tela.abertos(),
                  }).toEqual({
                    ...desconectado,
                    abertos: 0,
                  });
                });
              },
            );
          },
        );
      },
    );
  });

  requisito("Situação anunciada", () => {
    let daAbertura: Awaited<ReturnType<Tela["guardar"]>>;
    dado(
      "a situação que mudou de texto desde a abertura",
      async () => {
        daAbertura = await tela.guardar(".situacao");
        await tela.tentar("errada");
        await tela.avancar(1000);
        await tela.digitarSenha("segredo");
        await tela.entrar();
        await tela.avancar(1000);
        await tela.clicar(".sair");
      },
      () => {
        quando(
          "o teste a procura na tela",
          async () => {},
          () => {
            it("12 a situação é a mesma região de status", async () => {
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

  requisito("Limpeza ao sair da tela", () => {
    let naSessao: number;
    dado(
      "uma sessão em andamento, com o relógio aberto",
      async () => {
        await tela.sessaoDe(0);
        naSessao = await tela.abertos();
      },
      () => {
        quando(
          'a página vai à rota "#/", sem a interface',
          tela.sairDaTela,
          () => {
            it("13 sair na sessão fecha o relógio", async () => {
              expect([
                naSessao,
                await tela.existe(".painel"),
                await tela.abertos(),
              ]).toEqual([1, false, 0]);
            });
            e(
              "passam 2 s, e a página volta à rota com a interface",
              async () => {
                await tela.avancar(2000);
                await tela.voltarATela();
              },
              () => {
                it("13 voltar começa do zero", async () => {
                  expect([
                    await tela.estado(),
                    await tela.valor("nome"),
                    await tela.valor("senha"),
                  ]).toEqual([{ ...desconectado, entrar: false }, "", ""]);
                });
              },
            );
          },
        );
      },
    );

    let naTentativa: number;
    dado(
      "uma tentativa em andamento, com a requisição aberta",
      async () => {
        await tela.tentar("segredo");
        naTentativa = await tela.abertos();
      },
      () => {
        // Confere antes de o relógio andar: com 1 s, a requisição esquecida
        // terminaria sozinha.
        quando(
          'a página vai à rota "#/", sem a interface',
          tela.sairDaTela,
          () => {
            it("14 sair na tentativa cancela a requisição", async () => {
              expect([naTentativa, await tela.abertos()]).toEqual([1, 0]);
            });
          },
        );
      },
    );
  });
});
