import { useEffect, useRef, useState, type FormEvent } from "react";
import { createRoot } from "react-dom/client";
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
  const [tipo, setTipo] = useState<TipoDeViagem>(TIPOS_DE_VIAGEM.ida);
  const [ida, setIda] = useState(hoje);
  const [volta, setVolta] = useState(hoje);
  const [dias, setDias] = useState("0");
  const [situacao, setSituacao] = useState("");
  // O envio em andamento, que ignora o reenvio.
  const controlador = useRef<AbortController | null>(null);

  // Sem isto, o envio continua fora da página.
  useEffect(() => () => controlador.current?.abort(), []);

  // Os erros são derivados do estado a cada renderização.
  const idaEVolta = tipo === TIPOS_DE_VIAGEM.idaEVolta;
  const erroIda = erroDaData(ida);
  const erroVolta = idaEVolta ? erroDaData(volta) : null;
  const erroOrdem = idaEVolta ? erroDaOrdem(ida, volta) : null;
  const erroNaVolta = erroVolta ?? erroOrdem;
  const erroDias = idaEVolta ? erroDosDias(ida, dias) : null;
  const temErro = [erroIda, erroVolta, erroOrdem, erroDias].some(Boolean);

  // Com as duas datas válidas, a ida que passa da volta empurra a volta
  // para o dia seguinte, se ele couber no formato.
  function tratarIda(texto: string) {
    setIda(texto);
    const dataDeIda = parsearData(texto);
    const dataDeVolta = parsearData(volta);
    let novaVolta = volta;
    if (idaEVolta && dataDeIda && dataDeVolta && dataDeIda > dataDeVolta) {
      novaVolta = somarDias(dataDeIda, 1) ?? volta;
      setVolta(novaVolta);
    }
    if (idaEVolta) recalcularDias(texto, novaVolta);
  }

  // As datas em ordem dão os dias; as outras os deixam como estão. O
  // estado só muda na renderização seguinte: as datas vêm do tratador.
  function recalcularDias(ida: string, volta: string) {
    const calculados = diasEntreDatas(ida, volta);
    if (calculados !== null) setDias(calculados);
  }

  // O idaEVolta desta renderização ainda é o do tipo de antes.
  function tratarTipo(novoTipo: TipoDeViagem) {
    setTipo(novoTipo);
    if (novoTipo === TIPOS_DE_VIAGEM.idaEVolta) recalcularDias(ida, volta);
  }

  function tratarVolta(texto: string) {
    setVolta(texto);
    recalcularDias(ida, texto);
  }

  // Os dias válidos dão a volta; os inválidos a deixam como está.
  function tratarDias(texto: string) {
    setDias(texto);
    const calculada = idaEVolta ? voltaPelosDias(ida, texto) : null;
    if (calculada !== null) setVolta(calculada);
  }

  // O clique durante o envio é ignorado; editar não cancela o envio, e a
  // confirmação é da reserva que saiu.
  function reservar(evento: FormEvent) {
    evento.preventDefault();
    if (controlador.current) return;
    const reserva = { tipo, ida, volta };
    const atual = new AbortController();
    controlador.current = atual;
    setSituacao(MENSAGENS.enviando);
    enviarReserva(reserva, atual.signal)
      .then(
        () => setSituacao(confirmacaoDaReserva(reserva)),
        (erro) => {
          if (!foiCancelado(erro)) setSituacao(MENSAGENS.falha);
        },
      )
      .finally(() => (controlador.current = null));
  }

  return (
    <section className="painel">
      <form className="formulario" noValidate onSubmit={reservar}>
        <label>
          Tipo de viagem
          <select
            name="tipo"
            value={tipo}
            onChange={(e) => tratarTipo(e.target.value as TipoDeViagem)}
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
            value={ida}
            aria-invalid={Boolean(erroIda)}
            onChange={(e) => tratarIda(e.target.value)}
          />
        </label>
        {erroIda && <p className="erro">{erroIda}</p>}

        <div className="volta-e-dias">
          <div>
            <label>
              Data de volta
              <input
                name="volta"
                placeholder="DD/MM/AAAA"
                value={volta}
                disabled={!idaEVolta}
                aria-invalid={Boolean(erroNaVolta)}
                onChange={(e) => tratarVolta(e.target.value)}
              />
            </label>
            {erroNaVolta && <p className="erro">{erroNaVolta}</p>}
          </div>
          <div>
            <label>
              Dias
              <input
                name="dias"
                inputMode="numeric"
                value={dias}
                disabled={!idaEVolta}
                aria-invalid={Boolean(erroDias)}
                aria-describedby={erroDias ? "erro-dias" : undefined}
                onChange={(e) => tratarDias(e.target.value)}
              />
            </label>
            {erroDias && (
              <p id="erro-dias" className="erro">
                {erroDias}
              </p>
            )}
          </div>
        </div>

        <button type="submit" disabled={temErro}>
          Reservar
        </button>
      </form>
      <p className="situacao" role="status">
        {situacao}
      </p>
    </section>
  );
}

hospedar((conteiner) => {
  const raiz = createRoot(conteiner);
  raiz.render(<ReservaDePassagem />);
  return () => raiz.unmount();
});
