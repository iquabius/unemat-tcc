import { createMemo, createStore, onSettled, Show, snapshot } from "solid-js";
import { render } from "@solidjs/web";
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

function ReservaDePassagem() {
  // O setter troca o primeiro nível pelo objeto que o reducer devolve e
  // notifica só as chaves que mudaram; a chave que o objeto omitisse sairia
  // do store.
  const [estado, setEstado] = createStore(inicial());
  const despachar = (acao: Acao) =>
    setEstado(() => reducer(snapshot(estado), acao));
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
