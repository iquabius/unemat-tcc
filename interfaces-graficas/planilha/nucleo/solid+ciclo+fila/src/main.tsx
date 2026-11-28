import {
  batch,
  createMemo,
  createSignal,
  For,
  getOwner,
  onCleanup,
  runWithOwner,
  type Accessor,
  type Setter,
} from "solid-js";
import { render } from "solid-js/web";
import {
  CELULAS,
  CICLO,
  ERRO,
  MENSAGEM_DE_CICLO,
  MENSAGEM_DE_ERRO,
  MENSAGENS,
  avaliar,
  formatar,
  referencias,
  salvar,
  type Edicao,
  type Valor,
} from "../../../dominio";
import "../../../estilo.css";
import { hospedar } from "../../../../pagina";

function OrcamentoDoMes() {
  // A fórmula de cada célula, num signal, no Map pelo nome da célula, como
  // os mapas do React e do Lit, e ao lado dela a marca do ciclo, noutro
  // signal, que a aplicação atualiza junto da fórmula.
  const celulas = new Map<
    string,
    {
      formula: Accessor<string>;
      alterar: Setter<string>;
      ciclo: Accessor<boolean>;
      marcar: Setter<boolean>;
    }
  >();
  for (const { nome, inicial } of CELULAS) {
    const [formula, alterar] = createSignal(inicial);
    const [ciclo, marcar] = createSignal(false);
    celulas.set(nome, { formula, alterar, ciclo, marcar });
  }

  // O valor de cada célula é um memo que relê as células que a avaliação
  // leu: o Solid guarda os dependentes, que mudam sozinhos com a fórmula,
  // e o memo para no valor igual. O memo se cria na primeira leitura,
  // porque avalia ao ser criado, e o de A7 lê o de A8; o dono é o
  // componente, e não o memo que o leu primeiro, para não ser descartado
  // quando aquele reavaliar.
  const dono = getOwner();
  const memos = new Map<string, Accessor<Valor>>();
  const valor = (nome: string): Valor => {
    if (!memos.has(nome)) {
      const memo = runWithOwner(dono, () =>
        createMemo(() => {
          const celula = celulas.get(nome)!;
          return celula.ciclo() ? CICLO : avaliar(celula.formula(), valor);
        }),
      )!;
      memos.set(nome, memo);
    }
    return memos.get(nome)!();
  };

  const [selecionada, setSelecionada] = createSignal(CELULAS[0].nome);
  const formula = () => celulas.get(selecionada())!.formula();
  const [rascunho, setRascunho] = createSignal(formula());

  // O salvamento: o andamento e a última célula cuja gravação falhou, que
  // a tela mostra, em signals; as edições à espera e o controlador que
  // cancela o pedido ao sair da tela, que ela não mostra, em variáveis do
  // componente, criadas a cada montagem.
  const [andamento, setAndamento] = createSignal<
    "nenhum" | "salvando" | "terminado"
  >("nenhum");
  const [falha, setFalha] = createSignal<string>();
  let fila: Edicao[] = [];
  const sessao = new AbortController();
  // Sair da tela cancela o pedido em andamento e descarta a fila.
  onCleanup(() => {
    sessao.abort();
    fila = [];
  });

  // A célula está num ciclo quando, seguindo as que ela cita, com a
  // fórmula nova na origem, se volta a ela. As marcas e a fórmula mudam
  // num batch, para os memos lerem as duas já atualizadas.
  function aplicar() {
    const origem = selecionada();
    const nova = rascunho();
    if (nova === formula()) return;
    const emCiclo = (nome: string) => {
      const visitadas = new Set<string>();
      const volta = (atual: string): boolean => {
        if (visitadas.has(atual)) return false;
        visitadas.add(atual);
        const citadas = referencias(
          atual === origem ? nova : celulas.get(atual)!.formula(),
        );
        return citadas.some((citada) => citada === nome || volta(citada));
      };
      return volta(nome);
    };
    batch(() => {
      for (const [nome, celula] of celulas) celula.marcar(emCiclo(nome));
      celulas.get(origem)!.alterar(nova);
    });
    enfileirar({ nome: origem, formula: nova });
  }

  // A edição que encontra a fila parada começa outra rodada, sem a falha
  // da anterior.
  function enfileirar(edicao: Edicao) {
    fila.push(edicao);
    if (andamento() === "salvando") return;
    setFalha(undefined);
    void salvarFila();
  }

  // Um pedido por vez, na ordem da fila. A falha não se refaz; o pedido
  // cancelado ao sair da tela para a fila sem mexer na tela.
  async function salvarFila() {
    setAndamento("salvando");
    while (fila.length > 0) {
      const edicao = fila.shift()!;
      try {
        await salvar(edicao, sessao.signal);
      } catch {
        if (sessao.signal.aborted) return;
        setFalha(edicao.nome);
      }
    }
    setAndamento("terminado");
  }

  // Mostrar a fórmula da célula descarta o rascunho.
  function selecionar(nome: string) {
    setSelecionada(nome);
    setRascunho(formula());
  }

  return (
    <main class="planilha">
      <h1>Orçamento do mês</h1>
      <div class="barra">
        <label for="formula">{selecionada()}</label>
        <input
          id="formula"
          autocomplete="off"
          value={rascunho()}
          onInput={(evento) => setRascunho(evento.currentTarget.value)}
          onKeyDown={(evento) => {
            if (evento.key === "Enter") aplicar();
            else if (evento.key === "Escape") setRascunho(formula());
          }}
        />
      </div>
      <table>
        <thead>
          <tr>
            <th>Célula</th>
            <th>Item</th>
            <th>Valor</th>
          </tr>
        </thead>
        <tbody>
          <For each={CELULAS}>
            {({ nome, item }) => (
              <tr>
                <th>
                  <button
                    type="button"
                    aria-pressed={nome === selecionada()}
                    onClick={() => selecionar(nome)}
                  >
                    {nome}
                  </button>
                </th>
                <td>{item}</td>
                <td class="valor">{formatar(valor(nome))}</td>
              </tr>
            )}
          </For>
        </tbody>
      </table>
      <p class="mensagem" role="status">
        {valor(selecionada()) === CICLO
          ? MENSAGEM_DE_CICLO
          : valor(selecionada()) === ERRO
            ? MENSAGEM_DE_ERRO
            : ""}
      </p>
      <p class="salvamento" role="status">
        {andamento() === "salvando"
          ? falha()
            ? `${MENSAGENS.falha(falha()!)} ${MENSAGENS.salvando}`
            : MENSAGENS.salvando
          : andamento() === "terminado"
            ? falha()
              ? MENSAGENS.falha(falha()!)
              : MENSAGENS.salvo
            : ""}
      </p>
    </main>
  );
}

hospedar((conteiner) => render(() => <OrcamentoDoMes />, conteiner));
