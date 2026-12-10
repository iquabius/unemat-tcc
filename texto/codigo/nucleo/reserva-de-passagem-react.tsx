// Cópia, sem os import, para a listagem do texto, de
// interfaces-graficas/reserva-de-passagem/nucleo/react/src/main.tsx.
// Não edite: mude a fonte e rode bin/listagens-do-nucleo.py. A fonte
// se confere pelo teste de conformidade da interface
// (interfaces-graficas/reserva-de-passagem/conformidade.test.ts), e a cópia, por
// bin/listagens-do-nucleo.py --conferir, que a compara com a fonte.

// #region listagem
// interfaces-graficas/reserva-de-passagem/nucleo/react/src/main.tsx
function ReservaDePassagem() {
  const [tipo, setTipo] = useState<TipoDeViagem>(TIPOS_DE_VIAGEM.ida);
  const [ida, setIda] = useState(hoje);
  const [volta, setVolta] = useState(hoje);
  const [situacao, setSituacao] = useState("");
  // O envio em andamento, que ignora o reenvio.
  const controlador = useRef<AbortController | null>(null);

  // Sem isto, o envio continua fora da página.
  useEffect(() => () => controlador.current?.abort(), []);

  // Os erros são derivados do estado a cada renderização.
  const idaEVolta = tipo === TIPOS_DE_VIAGEM.idaEVolta;
  const erroIda = erroDaData(ida);
  const erroNaVolta = erroDaVolta(idaEVolta, ida, volta);
  const temErro = [erroIda, erroNaVolta].some(Boolean);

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
            onChange={(e) => setTipo(e.target.value as TipoDeViagem)}>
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
            onChange={(e) => setIda(e.target.value)}
          />
        </label>
        {erroIda && <p className="erro">{erroIda}</p>}

        <label>
          Data de volta
          <input
            name="volta"
            placeholder="DD/MM/AAAA"
            value={volta}
            disabled={!idaEVolta}
            aria-invalid={Boolean(erroNaVolta)}
            onChange={(e) => setVolta(e.target.value)}
          />
        </label>
        {erroNaVolta && <p className="erro">{erroNaVolta}</p>}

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
// #endregion listagem
