// Teste de conformidade do Login com Quarentena, igual para todas as
// implementações web: cada it é um cenário de
// interfaces-graficas/openspec/specs/login-com-quarentena/spec.md, com a
// latência de 1 s e a sessão de 10 s do domínio, no relógio falso.

import { expect } from "vitest";
import { Tela, dado, e, quando } from "../../conformidade/tela.ts";
import type { RegistrarRequisito } from "../../conformidade/tela.ts";

const EXIBIR = 'button[role="switch"][aria-label="Exibir senha"]';
// O prazo do aviso do "Sair" no sairNa, contado no Node.
const PRAZO_DO_AVISO_MS = 2000;

class Login extends Tela {
  situacao = () => this.texto(".situacao");
  tempo = () => this.texto(".relogio");
  abertos = () => this.contar("contarAbertos");
  inscricoes = () => this.contar("contarInscricoes");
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
  // Conta, daqui em diante, as mensagens que a página envia pelo canal do
  // aviso: o postMessage do protótipo do BroadcastChannel, que o canal da
  // interface herda, passa a somar antes de enviar.
  async contarAvisos() {
    await this.avaliar((nome) => {
      const pagina = globalThis as unknown as { avisos: number };
      pagina.avisos = 0;
      // O original se chama com o canal de this, pelo call.
      // eslint-disable-next-line @typescript-eslint/unbound-method
      const enviar = BroadcastChannel.prototype.postMessage;
      BroadcastChannel.prototype.postMessage = function (mensagem: unknown) {
        if (this.name === nome) pagina.avisos++;
        enviar.call(this, mensagem);
      };
    }, "login-com-quarentena");
  }
  avisos = () =>
    this.avaliar(
      () => (globalThis as unknown as { avisos: number }).avisos,
      null,
    );
  // Abre na página um canal do teste, depois do da interface, que guarda a
  // chegada do próximo aviso.
  async ouvirAviso() {
    await this.avaliar((nome) => {
      const canal = new BroadcastChannel(nome);
      (globalThis as unknown as { aviso: Promise<void> }).aviso = new Promise(
        (recebeu) => {
          canal.onmessage = () => {
            canal.close();
            recebeu();
          };
        },
      );
    }, "login-com-quarentena");
  }
  // Espera o aviso que o ouvirAviso guardou. O que não chega no
  // PRAZO_DO_AVISO_MS, contado no Node, porque a página tem o relógio falso,
  // falha o passo, sem esperar o prazo do gancho do Vitest.
  async esperarAviso(aba: string) {
    let prazo: ReturnType<typeof setTimeout> | undefined;
    await Promise.race([
      this.avaliar(
        () => (globalThis as unknown as { aviso: Promise<void> }).aviso,
        null,
      ),
      new Promise((_, falhar) => {
        prazo = setTimeout(
          () =>
            falhar(
              new Error(
                `nenhum aviso do "Sair" chegou à ${aba} em ${PRAZO_DO_AVISO_MS} ms`,
              ),
            ),
          PRAZO_DO_AVISO_MS,
        );
      }),
    ]).finally(() => clearTimeout(prazo));
  }
  // O "Sair" da outra aba, e a espera do aviso nas duas. O BroadcastChannel
  // entrega a mensagem aos canais de uma página na ordem em que se criaram,
  // menos ao que a enviou, e o do teste abre depois dos da interface: quando
  // ele recebe, os da interface já receberam. Nesta aba, é o aviso que o
  // cenário confere; na que saiu, o que voltasse a ela por outro canal da
  // interface, que a especificação proíbe. A aba que saiu conta também o
  // que enviou, e o aviso tem de aparecer na contagem: é o controle de que o
  // contarAvisos vê o envio da interface, sem o qual os cenários que esperam
  // 0 passariam com o contador cego. A especificação não diz quantas
  // mensagens o aviso leva, e o controle pede só uma ou mais; a contagem
  // que some da página, undefined, também falha. Depois, as duas escoam,
  // para a tela que o aviso mudou já estar na página quando o cenário a ler.
  async sairNa(outra: Login) {
    await this.ouvirAviso();
    await outra.ouvirAviso();
    await outra.contarAvisos();
    await outra.clicar(".sair");
    await Promise.all([
      this.esperarAviso("aba que fica"),
      outra.esperarAviso("aba que saiu"),
    ]);
    if (!((await outra.avisos()) >= 1))
      throw new Error('a aba que saiu não contou o aviso do "Sair"');
    await this.escoar();
    await outra.escoar();
  }
}
export function criarTela() {
  return new Login();
}

export default function base(tela: Login, requisito: RegistrarRequisito) {
  const desconectado = {
    situacao: "Desconectado.",
    tempo: null,
    sair: false,
  };

  requisito("Começa desconectado", (it) => {
    it("1 começa desconectado", async () => {
      expect(await tela.estado()).toEqual({ ...desconectado, entrar: false });
    });
  });

  requisito("Senha oculta ou visível", (it) => {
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

  requisito("Entrar habilitado", (it) => {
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

  requisito("Tentativa", (it) => {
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
              expect(await tela.abertos()).toBe(2);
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
                ]).toEqual(["Conectando…", null, 2]);
              });
            },
          );
        });
      },
    );
  });

  requisito("Falha", (it) => {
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

  requisito("Sessão", (it) => {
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

  requisito("Edição", (it) => {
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

  requisito("Sair", (it) => {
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
                abertos: 1,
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

  requisito("Sair noutra aba", (it) => {
    let outra: Login;
    dado(
      "uma sessão em andamento nesta aba e noutra",
      async () => {
        outra = await tela.outraAba(() => new Login());
        await outra.sessaoDe(0);
        await tela.sessaoDe(0);
      },
      () => {
        quando(
          'o usuário clica no "Sair" da outra aba',
          () => tela.sairNa(outra),
          () => {
            it("17 Sair noutra aba encerra a sessão desta", async () => {
              const { situacao, tempo, sair } = await tela.estado();
              expect({
                situacao,
                tempo,
                sair,
                abertos: await tela.abertos(),
              }).toEqual({
                situacao: "Sessão encerrada noutra aba.",
                tempo: null,
                sair: false,
                abertos: 1,
              });
            });
            it("17 a aba que saiu mostra Desconectado", async () => {
              expect(await outra.situacao()).toBe("Desconectado.");
            });
          },
        );
      },
    );

    dado(
      'uma tentativa com a senha "segredo" em andamento nesta aba e uma sessão noutra',
      async () => {
        outra = await tela.outraAba(() => new Login());
        await outra.sessaoDe(0);
        await tela.tentar("segredo");
      },
      () => {
        quando(
          'o usuário clica no "Sair" da outra aba',
          () => tela.sairNa(outra),
          () => {
            it("17 Sair noutra aba não muda a tentativa desta", async () => {
              expect([await tela.situacao(), await tela.abertos()]).toEqual([
                "Conectando…",
                2,
              ]);
            });
            e(
              "passa 1 s",
              () => tela.avancar(1000),
              () => {
                it("17 a tentativa conecta depois do aviso", async () => {
                  expect(await tela.situacao()).toBe("Conectado.");
                });
              },
            );
          },
        );
      },
    );

    dado(
      "esta aba desconectada, como abriu, e uma sessão noutra",
      async () => {
        outra = await tela.outraAba(() => new Login());
        await outra.sessaoDe(0);
      },
      () => {
        quando(
          'o usuário clica no "Sair" da outra aba',
          () => tela.sairNa(outra),
          () => {
            it("17 Sair noutra aba não muda esta desconectada", async () => {
              expect(await tela.situacao()).toBe("Desconectado.");
            });
          },
        );
      },
    );

    dado(
      'a tentativa desta aba com a senha "errada", recusada, e uma sessão noutra',
      async () => {
        outra = await tela.outraAba(() => new Login());
        await outra.sessaoDe(0);
        await tela.tentar("errada");
        await tela.avancar(1000);
      },
      () => {
        quando(
          'o usuário clica no "Sair" da outra aba',
          () => tela.sairNa(outra),
          () => {
            it("17 Sair noutra aba não muda a falha desta", async () => {
              expect(await tela.situacao()).toBe("Nome ou senha incorretos.");
            });
          },
        );
      },
    );

    dado(
      "uma sessão de 9 s",
      async () => {
        await tela.sessaoDe(9);
        await tela.contarAvisos();
      },
      () => {
        quando(
          "passa 1 s",
          () => tela.avancar(1000),
          () => {
            it("17 expiração não avisa as outras abas", async () => {
              expect([await tela.situacao(), await tela.avisos()]).toEqual([
                "Desconectado.",
                0,
              ]);
            });
          },
        );
      },
    );

    dado(
      'uma sessão em andamento, com a senha "segredo"',
      async () => {
        await tela.sessaoDe(0);
        await tela.contarAvisos();
      },
      () => {
        quando('o usuário clica no "Entrar"', tela.entrar, () => {
          it("17 Entrar na sessão não avisa as outras abas", async () => {
            expect([await tela.situacao(), await tela.avisos()]).toEqual([
              "Conectando…",
              0,
            ]);
          });
        });
      },
    );
  });

  requisito("Expiração", (it) => {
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
                    abertos: 1,
                  });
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

  requisito("Limpeza ao sair da tela", (it) => {
    let naSessao: number;
    dado(
      "uma sessão em andamento, com o relógio e o canal abertos",
      async () => {
        await tela.sessaoDe(0);
        naSessao = await tela.abertos();
      },
      () => {
        quando(
          'a página vai à rota "#/", sem a interface',
          tela.sairDaTela,
          () => {
            it("13 sair na sessão fecha o relógio e o canal", async () => {
              expect([
                naSessao,
                await tela.existe(".painel"),
                await tela.abertos(),
                await tela.inscricoes(),
              ]).toEqual([2, false, 0, 0]);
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
      "uma tentativa em andamento, com a requisição e o canal abertos",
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
              expect([
                naTentativa,
                await tela.abertos(),
                await tela.inscricoes(),
              ]).toEqual([2, 0, 0]);
            });
          },
        );
      },
    );
  });
}
