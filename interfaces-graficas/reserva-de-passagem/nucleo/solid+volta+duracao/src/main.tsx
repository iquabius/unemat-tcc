import { createMemo, createSignal, onCleanup, Show } from "solid-js";
import { render } from "solid-js/web";
import {
  MENSAGENS,
  TIPOS_DE_VIAGEM,
  confirmacaoDaReserva,
  diasEntreDatas,
  enviarReserva,
  erroDaData,
  erroDaOrdem,
  erroDosDias,
  foiCancelado,
  hoje,
  parsearData,
  somarDias,
  voltaPelosDias,
  type TipoDeViagem,
} from "../../../dominio";
import { hospedar } from "../../../../pagina";
import "../../../estilo.css";

function ReservaDePassagem() {
  const [tipo, setTipo] = createSignal<TipoDeViagem>(TIPOS_DE_VIAGEM.ida);
  const [ida, setIda] = createSignal(hoje());
  const [volta, setVolta] = createSignal(hoje());
  const [dias, setDias] = createSignal("0");
  const [situacao, setSituacao] = createSignal("");
  // O envio em andamento, que ignora o reenvio.
  let controlador: AbortController | undefined;

  // Sem isto, o envio continua fora da página.
  onCleanup(() => controlador?.abort());

  // Cada erro é um valor derivado: recalcula só quando os sinais que ele lê
  // se alteram, e atualiza só os pontos da tela que o leem.
  const idaEVolta = () => tipo() === TIPOS_DE_VIAGEM.idaEVolta;
  const erroIda = createMemo(() => erroDaData(ida()));
  const erroVolta = createMemo(() =>
    idaEVolta() ? erroDaData(volta()) : null,
  );
  const erroOrdem = createMemo(() =>
    idaEVolta() ? erroDaOrdem(ida(), volta()) : null,
  );
  const erroNaVolta = () => erroVolta() ?? erroOrdem();
  const erroDias = createMemo(() =>
    idaEVolta() ? erroDosDias(ida(), dias()) : null,
  );
  const temErro = createMemo(() =>
    [erroIda(), erroVolta(), erroOrdem(), erroDias()].some(Boolean),
  );

  // Com as duas datas válidas, a ida que passa da volta empurra a volta
  // para o dia seguinte, se ele couber no formato.
  function tratarIda(texto: string) {
    setIda(texto);
    const dataDeIda = parsearData(texto);
    const dataDeVolta = parsearData(volta());
    if (idaEVolta() && dataDeIda && dataDeVolta && dataDeIda > dataDeVolta)
      setVolta(somarDias(dataDeIda, 1) ?? volta());
    recalcularDias();
  }

  // As datas em ordem dão os dias; as outras os deixam como estão. Os
  // signals já dão o valor que o tratador acabou de escrever.
  function recalcularDias() {
    const calculados = idaEVolta() ? diasEntreDatas(ida(), volta()) : null;
    if (calculados !== null) setDias(calculados);
  }

  function tratarTipo(novoTipo: TipoDeViagem) {
    setTipo(novoTipo);
    recalcularDias();
  }

  function tratarVolta(texto: string) {
    setVolta(texto);
    recalcularDias();
  }

  // Os dias válidos dão a volta; os inválidos a deixam como está.
  function tratarDias(texto: string) {
    setDias(texto);
    const calculada = idaEVolta() ? voltaPelosDias(ida(), texto) : null;
    if (calculada !== null) setVolta(calculada);
  }

  // O clique durante o envio é ignorado; editar não cancela o envio, e a
  // confirmação é da reserva que saiu.
  function reservar(evento: SubmitEvent) {
    evento.preventDefault();
    if (controlador) return;
    const reserva = { tipo: tipo(), ida: ida(), volta: volta() };
    const atual = new AbortController();
    controlador = atual;
    setSituacao(MENSAGENS.enviando);
    enviarReserva(reserva, atual.signal)
      .then(
        () => setSituacao(confirmacaoDaReserva(reserva)),
        (erro) => {
          if (!foiCancelado(erro)) setSituacao(MENSAGENS.falha);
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
            value={tipo()}
            onChange={(e) => tratarTipo(e.currentTarget.value as TipoDeViagem)}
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
            value={ida()}
            aria-invalid={Boolean(erroIda())}
            onInput={(e) => tratarIda(e.currentTarget.value)}
          />
        </label>
        <Show when={erroIda()}>{(erro) => <p class="erro">{erro()}</p>}</Show>

        <div class="volta-e-dias">
          <div>
            <label>
              Data de volta
              <input
                name="volta"
                placeholder="DD/MM/AAAA"
                value={volta()}
                disabled={!idaEVolta()}
                aria-invalid={Boolean(erroNaVolta())}
                onInput={(e) => tratarVolta(e.currentTarget.value)}
              />
            </label>
            <Show when={erroNaVolta()}>
              {(erro) => <p class="erro">{erro()}</p>}
            </Show>
          </div>
          <div>
            <label>
              Dias
              <input
                name="dias"
                inputMode="numeric"
                value={dias()}
                disabled={!idaEVolta()}
                aria-invalid={Boolean(erroDias())}
                aria-describedby={erroDias() ? "erro-dias" : undefined}
                onInput={(e) => tratarDias(e.currentTarget.value)}
              />
            </label>
            <Show when={erroDias()}>
              {(erro) => (
                <p id="erro-dias" class="erro">
                  {erro()}
                </p>
              )}
            </Show>
          </div>
        </div>

        <button type="submit" disabled={temErro()}>
          Reservar
        </button>
      </form>
      <p class="situacao" role="status">
        {situacao()}
      </p>
    </section>
  );
}

hospedar((conteiner) => render(() => <ReservaDePassagem />, conteiner));
