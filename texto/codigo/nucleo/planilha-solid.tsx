// Cópia, sem os import, para a listagem do texto, de
// interfaces-graficas/planilha/nucleo/solid/src/main.tsx.
// Não edite: mude a fonte e rode bin/listagens-do-nucleo.py. A fonte
// se confere pelo teste de conformidade da interface
// (interfaces-graficas/planilha/conformidade.test.ts), e a cópia, por
// bin/listagens-do-nucleo.py --conferir, que a compara com a fonte.

// #region listagem
// interfaces-graficas/planilha/nucleo/solid/src/main.tsx
function OrcamentoDoMes() {
  // A fórmula de cada célula, num signal, no Map pelo nome da célula, como
  // os mapas do React e do Lit.
  const celulas = new Map<
    string,
    { formula: Accessor<string>; alterar: Setter<string> }
  >();
  for (const { nome, inicial } of CELULAS) {
    const [formula, alterar] = createSignal(inicial);
    celulas.set(nome, { formula, alterar });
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
        createMemo(() => avaliar(celulas.get(nome)!.formula(), valor)),
      )!;
      memos.set(nome, memo);
    }
    return memos.get(nome)!();
  };

  const [selecionada, setSelecionada] = createSignal(CELULAS[0].nome);
  const formula = () => celulas.get(selecionada())!.formula();
  const [rascunho, setRascunho] = createSignal(CELULAS[0].inicial);

  // Mostrar a fórmula da célula descarta o rascunho.
  function selecionar(nome: string) {
    setSelecionada(nome);
    setRascunho(celulas.get(nome)!.formula());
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
            if (evento.key === "Enter")
              celulas.get(selecionada())!.alterar(rascunho());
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
                    aria-pressed={nome === selecionada() ? "true" : "false"}
                    onClick={() => selecionar(nome)}>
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
        {valor(selecionada()) === ERRO ? MENSAGEM_DE_ERRO : ""}
      </p>
    </main>
  );
}

render(() => <OrcamentoDoMes />, document.getElementById("raiz")!);
// #endregion listagem
