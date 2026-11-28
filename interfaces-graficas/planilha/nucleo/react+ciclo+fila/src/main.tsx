import { useEffect, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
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

type Formulas = ReadonlyMap<string, string>;
type Valores = ReadonlyMap<string, Valor>;
type Dependentes = Map<string, Set<string>>;

const INICIAIS: Formulas = new Map(CELULAS.map((c) => [c.nome, c.inicial]));

// As células que citam cada uma: as arestas do grafo.
function ligar(formulas: Formulas): Dependentes {
  const dependentes: Dependentes = new Map();
  for (const nome of formulas.keys()) dependentes.set(nome, new Set());
  for (const [nome, formula] of formulas) {
    for (const citada of referencias(formula)) {
      dependentes.get(citada)!.add(nome);
    }
  }
  return dependentes;
}

// A célula está num ciclo quando, seguindo as que a citam, se volta a ela.
function emCiclo(dependentes: Dependentes, nome: string) {
  const visitadas = new Set<string>();
  const volta = (atual: string): boolean => {
    for (const dependente of dependentes.get(atual)!) {
      if (dependente === nome) return true;
      if (visitadas.has(dependente)) continue;
      visitadas.add(dependente);
      if (volta(dependente)) return true;
    }
    return false;
  };
  return volta(nome);
}

// Na abertura, cada célula se avalia uma vez: a que cita outra ainda não
// avaliada avalia aquela antes.
function abrir(formulas: Formulas): Valores {
  const valores = new Map<string, Valor>();
  const calcular = (nome: string): Valor => {
    if (!valores.has(nome)) {
      valores.set(nome, avaliar(formulas.get(nome)!, calcular));
    }
    return valores.get(nome)!;
  };
  for (const nome of formulas.keys()) calcular(nome);
  return valores;
}

// Avalia a célula e, na ordem das dependências, cada dependente uma vez, e
// só a que cita uma célula que mudou de valor. Devolve os valores novos,
// sem alterar os de antes.
function propagar(
  formulas: Formulas,
  valores: Valores,
  dependentes: Dependentes,
  origem: string,
): Valores {
  const ordem: string[] = [];
  const visitadas = new Set<string>();
  const visitar = (nome: string) => {
    if (visitadas.has(nome)) return;
    visitadas.add(nome);
    for (const dependente of dependentes.get(nome)!) visitar(dependente);
    ordem.unshift(nome);
  };
  visitar(origem);

  const novos = new Map(valores);
  const mudaram = new Set<string>();
  for (const nome of ordem) {
    // A célula do ciclo não se avalia: vale CICLO.
    if (emCiclo(dependentes, nome)) {
      if (novos.get(nome) === CICLO) continue;
      novos.set(nome, CICLO);
      mudaram.add(nome);
      continue;
    }
    // A que saiu do ciclo se avalia, mesmo sem citada que mudou.
    const formula = formulas.get(nome)!;
    if (
      nome !== origem &&
      novos.get(nome) !== CICLO &&
      !referencias(formula).some((citada) => mudaram.has(citada))
    ) {
      continue;
    }
    const valor = avaliar(formula, (citada) => novos.get(citada)!);
    if (valor === novos.get(nome)) continue;
    novos.set(nome, valor);
    mudaram.add(nome);
  }
  return novos;
}

function OrcamentoDoMes() {
  // Os mapas da fórmula e do valor se trocam por uma cópia a cada
  // alteração. Os valores ficam no estado, e não se derivam a cada
  // renderização: derivados, a renderização avaliaria as oito células, e
  // não só as dependentes da alterada.
  const [formulas, setFormulas] = useState(INICIAIS);
  const [valores, setValores] = useState(() => abrir(INICIAIS));
  // As arestas não aparecem na tela: ficam numa ref, que se altera no
  // lugar sem renderizar de novo, e se criam uma vez, na primeira
  // renderização.
  const dependentes = useRef<Dependentes | null>(null);
  dependentes.current ??= ligar(INICIAIS);
  const [selecionada, setSelecionada] = useState(CELULAS[0].nome);
  const [rascunho, setRascunho] = useState(INICIAIS.get(CELULAS[0].nome)!);

  // O salvamento: o andamento e a última célula cuja gravação falhou, que
  // a tela mostra, e as edições à espera e o controlador que cancela o
  // pedido ao sair da tela, que ela não mostra, em refs.
  const [andamento, setAndamento] = useState<
    "nenhum" | "salvando" | "terminado"
  >("nenhum");
  const [falha, setFalha] = useState<string>();
  const fila = useRef<Edicao[]>([]);
  // Se o laço anda, lido na hora pelo Enter: o andamento da renderização
  // ainda diria "salvando" entre o fim do laço e a renderização seguinte.
  const salvando = useRef(false);
  const sessao = useRef<AbortController | null>(null);
  // Sair da tela cancela o pedido em andamento e descarta a fila.
  useEffect(() => {
    const controlador = new AbortController();
    sessao.current = controlador;
    return () => {
      controlador.abort();
      fila.current = [];
    };
  }, []);

  // Mostrar a fórmula da célula descarta o rascunho.
  function selecionar(nome: string) {
    setSelecionada(nome);
    setRascunho(formulas.get(nome)!);
  }

  function aplicar() {
    if (rascunho === formulas.get(selecionada)) return;
    const arestas = dependentes.current!;
    for (const citada of referencias(formulas.get(selecionada)!)) {
      arestas.get(citada)!.delete(selecionada);
    }
    for (const citada of referencias(rascunho)) {
      arestas.get(citada)!.add(selecionada);
    }
    const novas = new Map(formulas).set(selecionada, rascunho);
    setFormulas(novas);
    setValores(propagar(novas, valores, arestas, selecionada));
    enfileirar({ nome: selecionada, formula: rascunho });
  }

  // A edição que encontra a fila parada começa outra rodada, sem a falha
  // da anterior.
  function enfileirar(edicao: Edicao) {
    fila.current.push(edicao);
    if (salvando.current) return;
    setFalha(undefined);
    void salvarFila();
  }

  // Um pedido por vez, na ordem da fila. A falha não se refaz; o pedido
  // cancelado ao sair da tela para a fila sem mexer na tela.
  async function salvarFila() {
    const sinal = sessao.current!.signal;
    salvando.current = true;
    setAndamento("salvando");
    while (fila.current.length > 0) {
      const edicao = fila.current.shift()!;
      try {
        await salvar(edicao, sinal);
      } catch {
        if (sinal.aborted) return;
        setFalha(edicao.nome);
      }
    }
    salvando.current = false;
    setAndamento("terminado");
  }

  return (
    <main className="planilha">
      <h1>Orçamento do mês</h1>
      <div className="barra">
        <label htmlFor="formula">{selecionada}</label>
        <input
          id="formula"
          autoComplete="off"
          value={rascunho}
          onChange={(evento) => setRascunho(evento.target.value)}
          onKeyDown={(evento) => {
            if (evento.key === "Enter") aplicar();
            else if (evento.key === "Escape")
              setRascunho(formulas.get(selecionada)!);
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
          {CELULAS.map(({ nome, item }) => (
            <tr key={nome}>
              <th>
                <button
                  type="button"
                  aria-pressed={nome === selecionada}
                  onClick={() => selecionar(nome)}
                >
                  {nome}
                </button>
              </th>
              <td>{item}</td>
              <td className="valor">{formatar(valores.get(nome)!)}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <p className="mensagem" role="status">
        {valores.get(selecionada) === CICLO
          ? MENSAGEM_DE_CICLO
          : valores.get(selecionada) === ERRO
            ? MENSAGEM_DE_ERRO
            : ""}
      </p>
      <p className="salvamento" role="status">
        {andamento === "salvando"
          ? falha
            ? `${MENSAGENS.falha(falha)} ${MENSAGENS.salvando}`
            : MENSAGENS.salvando
          : andamento === "terminado"
            ? falha
              ? MENSAGENS.falha(falha)
              : MENSAGENS.salvo
            : ""}
      </p>
    </main>
  );
}

hospedar((conteiner) => {
  const raiz = createRoot(conteiner);
  raiz.render(<OrcamentoDoMes />);
  return () => raiz.unmount();
});
