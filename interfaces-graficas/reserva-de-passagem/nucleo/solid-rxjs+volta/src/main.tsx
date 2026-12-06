import { createMemo, createStore, from, onSettled, Show } from "solid-js";
import { render } from "@solidjs/web";
import { BehaviorSubject, Observable, Subject, defer, scan } from "rxjs";
import {
  MENSAGENS,
  TIPOS_DE_VIAGEM,
  confirmacaoDaReserva,
  enviarReserva,
  erroDaData,
  erroDaVolta,
  foiCancelado,
  hoje,
  parsearData,
  registrarInscricao,
  somarDias,
  type Reserva,
  type TipoDeViagem,
} from "../../../dominio";
import { hospedar } from "../../../../pagina";
import "../../../estilo.css";

type Estado = {
  tipo: TipoDeViagem;
  ida: string;
  volta: string;
  situacao: string;
};

type Acao =
  | { tipo: "tipo"; valor: TipoDeViagem }
  | { tipo: "ida"; valor: string }
  | { tipo: "volta"; valor: string }
  | { tipo: "enviar" }
  | { tipo: "confirmada"; reserva: Reserva }
  | { tipo: "falha" };

// As datas começam no dia em que a tela se abre, e não no dia em que o
// módulo carregou.
function inicial(): Estado {
  return {
    tipo: TIPOS_DE_VIAGEM.ida,
    ida: hoje(),
    volta: hoje(),
    situacao: "",
  };
}

function reducer(estado: Estado, acao: Acao): Estado {
  switch (acao.tipo) {
    case "tipo":
      return { ...estado, tipo: acao.valor };
    case "ida": {
      // Com as duas datas válidas, a ida que passa da volta empurra a volta
      // para o dia seguinte, se ele couber no formato.
      const dataDeIda = parsearData(acao.valor);
      const dataDeVolta = parsearData(estado.volta);
      if (
        estado.tipo === TIPOS_DE_VIAGEM.idaEVolta &&
        dataDeIda &&
        dataDeVolta &&
        dataDeIda > dataDeVolta
      )
        return {
          ...estado,
          ida: acao.valor,
          volta: somarDias(dataDeIda, 1) ?? estado.volta,
        };
      return { ...estado, ida: acao.valor };
    }
    case "volta":
      return { ...estado, volta: acao.valor };
    case "enviar":
      return { ...estado, situacao: MENSAGENS.enviando };
    case "confirmada":
      return { ...estado, situacao: confirmacaoDaReserva(acao.reserva) };
    case "falha":
      return { ...estado, situacao: MENSAGENS.falha };
  }
}

// A ponte do fluxo de ações à tela: o scan acumula as ações pelo reducer, e
// o BehaviorSubject guarda o último estado, que o store derivado recebe pelo
// from. O scan só corre enquanto a tela está inscrita e recomeça do último
// estado numa inscrição nova; o from desinscreve ao sair da tela.
function criarLoja(inicial: Estado) {
  const acoes$ = new Subject<Acao>();
  const estado$ = new BehaviorSubject(inicial);
  const acumulado$ = defer(() =>
    acoes$.pipe(scan(reducer, estado$.getValue())),
  );
  return {
    despachar: (acao: Acao) => acoes$.next(acao),
    estado$: new Observable<Estado>((assinante) => {
      const inscricao = acumulado$.subscribe((estado) => estado$.next(estado));
      inscricao.add(estado$.subscribe(assinante));
      inscricao.add(registrarInscricao());
      return inscricao;
    }),
  };
}

function ReservaDePassagem() {
  // A loja e o store começam do mesmo estado, com as datas do dia em que a
  // tela se abre.
  const semente = inicial();
  const loja = criarLoja(semente);
  // O store derivado recebe cada estado que o fluxo emite e notifica só as
  // chaves que mudaram. O shallow troca os valores por referência, como o
  // setter do Solid com reducer: sem ele, o store encaixaria os objetos
  // aninhados que chegam do fluxo nos que já guarda.
  const [estado] = createStore<Estado>(() => from(loja.estado$), semente, {
    shallow: true,
  });
  const despachar = loja.despachar;
  // O envio em andamento, que ignora o reenvio.
  let controlador: AbortController | undefined;

  // Sem isto, o envio continua fora da página.
  onSettled(() => () => controlador?.abort());

  // Cada erro é um valor derivado: recalcula só quando as chaves do store que
  // ele lê se alteram, e atualiza só os pontos da tela que o leem.
  const idaEVolta = () => estado.tipo === TIPOS_DE_VIAGEM.idaEVolta;
  const erroIda = createMemo(() => erroDaData(estado.ida));
  const erroNaVolta = createMemo(() =>
    erroDaVolta(idaEVolta(), estado.ida, estado.volta),
  );
  const temErro = createMemo(() => [erroIda(), erroNaVolta()].some(Boolean));

  // O clique durante o envio é ignorado; editar não cancela o envio, e a
  // confirmação é da reserva que saiu.
  function reservar(evento: SubmitEvent) {
    evento.preventDefault();
    if (controlador) return;
    const reserva = { tipo: estado.tipo, ida: estado.ida, volta: estado.volta };
    const atual = new AbortController();
    controlador = atual;
    despachar({ tipo: "enviar" });
    enviarReserva(reserva, atual.signal)
      .then(
        () => despachar({ tipo: "confirmada", reserva }),
        (erro) => {
          if (!foiCancelado(erro)) despachar({ tipo: "falha" });
        },
      )
      .finally(() => (controlador = undefined));
  }

  return (
    <section class="painel">
      <form class="formulario" novalidate onSubmit={reservar}>
        <label>
          Tipo de viagem
          <select
            name="tipo"
            value={estado.tipo}
            onChange={(e) =>
              despachar({
                tipo: "tipo",
                valor: e.currentTarget.value as TipoDeViagem,
              })
            }
          >
            <option value={TIPOS_DE_VIAGEM.ida}>Só ida</option>
            <option value={TIPOS_DE_VIAGEM.idaEVolta}>Ida e volta</option>
          </select>
        </label>

        <label>
          Data de ida
          <input
            name="ida"
            placeholder="DD/MM/AAAA"
            value={estado.ida}
            aria-invalid={erroIda() ? "true" : "false"}
            onInput={(e) =>
              despachar({ tipo: "ida", valor: e.currentTarget.value })
            }
          />
        </label>
        <Show when={erroIda()}>{(erro) => <p class="erro">{erro()}</p>}</Show>

        <label>
          Data de volta
          <input
            name="volta"
            placeholder="DD/MM/AAAA"
            value={estado.volta}
            disabled={!idaEVolta()}
            aria-invalid={erroNaVolta() ? "true" : "false"}
            onInput={(e) =>
              despachar({ tipo: "volta", valor: e.currentTarget.value })
            }
          />
        </label>
        <Show when={erroNaVolta()}>
          {(erro) => <p class="erro">{erro()}</p>}
        </Show>

        <button type="submit" disabled={temErro()}>
          Reservar
        </button>
      </form>
      <p class="situacao" role="status">
        {estado.situacao}
      </p>
    </section>
  );
}

hospedar((conteiner) => render(() => <ReservaDePassagem />, conteiner));
