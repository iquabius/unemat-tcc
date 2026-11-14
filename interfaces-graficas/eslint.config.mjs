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
    files: [
      "*.mts",
      "conformidade/*.ts",
      "*/conformidade.test.ts",
      "*/cenarios/*.ts",
    ],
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
    files: ["*/conformidade.test.ts", "*/cenarios/*.ts"],
    plugins: { vitest },
    rules: {
      "vitest/no-focused-tests": "error",
      "vitest/no-disabled-tests": "error",
    },
  },
  {
    files: ["*/cenarios/*.ts"],
    rules: {
      // Nos módulos, o it recebido por parâmetro não é visto pelo plug-in
      // como uma importação do Vitest.
      "no-restricted-properties": [
        "error",
        { object: "it", property: "only" },
        { object: "it", property: "skip" },
      ],
    },
  },
  {
    // Também em conformidade/, porque o teste pode passar ao it uma
    // function* declarada ali.
    files: ["conformidade/*.ts", "*/conformidade.test.ts", "*/cenarios/*.ts"],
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
  {
    files: ["*/cenarios/*.ts"],
    rules: {
      "no-restricted-syntax": [
        "error",
        {
          selector:
            "FunctionExpression[generator=true], FunctionDeclaration[generator=true]",
          message: "O Vitest aprova a function* sem rodar o corpo.",
        },
        {
          selector: "CallExpression[callee.name='it'][arguments.length<2]",
          message: "Cada cenário precisa de uma função.",
        },
        {
          selector:
            "CallExpression[callee.name='it'] > ObjectExpression.arguments > Property[key.name='only'][value.value=true], CallExpression[callee.name='it'] > ObjectExpression.arguments > Property[key.value='only'][value.value=true]",
          message: "Cada cenário precisa rodar junto dos demais.",
        },
      ],
    },
  },
);
