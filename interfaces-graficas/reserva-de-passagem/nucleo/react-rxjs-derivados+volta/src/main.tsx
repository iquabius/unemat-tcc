import {
  useEffect,
  useRef,
  useState,
  useSyncExternalStore,
  type FormEvent,
} from "react";
import { createRoot } from "react-dom/client";
import { BehaviorSubject, Subject, defer, map, scan } from "rxjs";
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
// o BehaviorSubject guarda o último estado, que o useSyncExternalStore lê. O
// scan só corre enquanto a tela está inscrita e recomeça do último estado
// numa inscrição nova; a desinscrição do React, ao sair da tela, o desliga.
// Os derivados da tela, que o map calcula a cada estado novo do scan.
const derivar = (estado: Estado) => {
  const idaEVolta = estado.tipo === TIPOS_DE_VIAGEM.idaEVolta;
  const erroIda = erroDaData(estado.ida);
  const erroNaVolta = erroDaVolta(idaEVolta, estado.ida, estado.volta);
  return {
    ...estado,
    idaEVolta,
    erroIda,
    erroNaVolta,
    temErro: [erroIda, erroNaVolta].some(Boolean),
  };
};

function criarLoja(inicial: Estado) {
  const acoes$ = new Subject<Acao>();
  // A vista é o estado com os derivados; o scan recomeça dela, e o
  // reducer lê só as chaves do estado.
  const vista$ = new BehaviorSubject(derivar(inicial));
  const acumulado$ = defer(() =>
    acoes$.pipe(scan(reducer, vista$.getValue()), map(derivar)),
  );
  return {
    despachar: (acao: Acao) => acoes$.next(acao),
    inscrever: (aoMudar: () => void) => {
      const inscricao = acumulado$.subscribe((vista) => {
        vista$.next(vista);
        aoMudar();
      });
      inscricao.add(registrarInscricao());
      return () => inscricao.unsubscribe();
    },
    ler: () => vista$.getValue(),
  };
}

function ReservaDePassagem() {
  const [loja] = useState(() => criarLoja(inicial()));
  const vista = useSyncExternalStore(loja.inscrever, loja.ler);
  const despachar = loja.despachar;
  const { tipo, ida, volta, situacao } = vista;
  const { idaEVolta, erroIda, erroNaVolta, temErro } = vista;
  // O envio em andamento, que ignora o reenvio.
  const controlador = useRef<AbortController | null>(null);

  // Sem isto, o envio continua fora da página.
  useEffect(() => () => controlador.current?.abort(), []);

  // O clique durante o envio é ignorado; editar não cancela o envio, e a
  // confirmação é da reserva que saiu.
  function reservar(evento: FormEvent) {
    evento.preventDefault();
    if (controlador.current) return;
    const reserva = { tipo, ida, volta };
    const atual = new AbortController();
    controlador.current = atual;
    despachar({ tipo: "enviar" });
    enviarReserva(reserva, atual.signal)
      .then(
        () => despachar({ tipo: "confirmada", reserva }),
        (erro) => {
          if (!foiCancelado(erro)) despachar({ tipo: "falha" });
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
            onChange={(e) =>
              despachar({
                tipo: "tipo",
                valor: e.target.value as TipoDeViagem,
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
            value={ida}
            aria-invalid={Boolean(erroIda)}
            onChange={(e) => despachar({ tipo: "ida", valor: e.target.value })}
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
            onChange={(e) =>
              despachar({ tipo: "volta", valor: e.target.value })
            }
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
