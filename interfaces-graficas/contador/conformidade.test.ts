import { emCadaImplementacao } from "../conformidade/tela.ts";
import base, { criarTela } from "./cenarios/base.ts";

await emCadaImplementacao("contador", criarTela(), {}, base);
