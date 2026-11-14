import { emCadaImplementacao } from "../conformidade/tela.ts";
import base, { criarTela } from "./cenarios/base.ts";

await emCadaImplementacao("login-com-quarentena", criarTela(), {}, base);
