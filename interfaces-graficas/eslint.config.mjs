// O lint de interfaces-graficas/ (npm run lint): as regras do
// typescript-eslint que leem os tipos, nos testes de conformidade e nos
// scripts, e as regras do @vitest/eslint-plugin que reprovam o cenário
// focado ou pulado. As implementações ficam de fora: são o código que a
// análise lê, e a regra mudaria o que se compara.
//
// O arquivo é .mjs, e não .mts como os scripts, porque o ESLint 10 só lê a
// configuração em TypeScript com a biblioteca jiti ou com uma opção
// marcada como instável.

import vitest from "@vitest/eslint-plugin";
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
  {
    files: ["*/conformidade.test.ts"],
    plugins: { vitest },
    rules: {
      "vitest/no-focused-tests": "error",
      "vitest/no-disabled-tests": "error",
    },
  },
  {
    // Também em conformidade/, porque o teste pode passar ao it uma
    // function* declarada ali.
    files: ["conformidade/*.ts", "*/conformidade.test.ts"],
    rules: {
      // O Vitest aprova a function* sem rodar o corpo, porque ela só
      // devolve um iterador, e nada na execução distingue esse teste.
      "no-restricted-syntax": [
        "error",
        {
          selector:
            "FunctionExpression[generator=true], FunctionDeclaration[generator=true]",
          message: "O Vitest aprova a function* sem rodar o corpo.",
        },
      ],
    },
  },
);
