// O Vitest roda o teste de conformidade de cada interface
// (<interface>/conformidade.test.ts) no Node, e o teste dirige o Chromium
// pela biblioteca do Playwright.

import { defineConfig } from "vitest/config";

export default defineConfig({
  test: {
    include: ["*/conformidade.test.ts"],
    // Cada implementação se constrói no beforeAll, com o vite build.
    hookTimeout: 180_000,
    testTimeout: 30_000,
    reporters: ["tree"],
    // O cenário focado, em qualquer forma escrita (it.only, it!.only, as
    // opções numa variável), falha, em vez de pular os outros.
    allowOnly: false,
  },
});
