// O lint de interfaces-graficas/ (npm run lint): as regras do
// typescript-eslint que leem os tipos, nos testes de conformidade e nos
// scripts. As implementações ficam de fora: são o código que a análise lê,
// e a regra mudaria o que se compara.
//
// O arquivo é .mjs, e não .mts como os scripts, porque o ESLint 10 só lê a
// configuração em TypeScript com a biblioteca jiti ou com uma opção
// marcada como instável.

import { defineConfig } from "eslint/config";
import tseslint from "typescript-eslint";

export default defineConfig(
  // Sem isto, o ESLint leria também os .js do build e de autorais/.
  { ignores: ["**/dist/", "autorais/"] },
  {
    files: ["*.mts", "conformidade/*.ts", "*/conformidade.test.ts"],
    extends: [tseslint.configs.recommendedTypeChecked],
    languageOptions: {
      parserOptions: {
        projectService: true,
        tsconfigRootDir: import.meta.dirname,
      },
    },
    linterOptions: { reportUnusedDisableDirectives: "error" },
  },
);
