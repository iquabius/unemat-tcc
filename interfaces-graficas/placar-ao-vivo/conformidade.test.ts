import { emCadaImplementacao } from "../conformidade/tela.ts";
import base, { criarTela } from "./cenarios/base.ts";

await emCadaImplementacao(
  "placar-ao-vivo",
  criarTela(),
  { inicio: Date.UTC(2026, 9, 12, 10) },
  base,
);
