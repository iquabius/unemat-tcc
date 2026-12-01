# IDEs: o uso na web e as ações que editam vários lugares

Referência. As IDEs que quem programa em JavaScript mais usa, pelas
pesquisas, e as ações de cada uma que editam vários lugares numa ação
só ou em poucas (vários cursores, todas as ocorrências, substituição
com regex, renomear símbolo), com o rótulo, o atalho padrão e a página
oficial. Serve à leitura da viscosidade e a um anexo futuro com as
ações e os atalhos. Tudo observado em 01/12/2026, nas fontes oficiais
de cada IDE e nos relatórios das pesquisas, salvo onde a data vem
dita.

**Conclusão (01/12/2026).** O VS Code é a IDE padrão do TCC quando o
assunto são os rótulos das ações e os atalhos de teclado: é a mais usada
nas duas pesquisas (70,9% no Stack Overflow 2026 e 9.186 das 10.947
respostas no State of JS 2025). A nota cobre as cinco mais citadas no
State of JS: o VS Code, o Cursor, o WebStorm, o Vim (com o Neovim) e o
Zed (decisões do autor de 01/12/2026). Para o capítulo, a viscosidade é
"do sistema, que o ambiente de edição agrava ou atenua"
(`texto/comparacao.org`, seção das dimensões), e a de repetição se conta
pelos trechos que repetem a mesma edição (ADR 0050): as ações abaixo são
o que atenua a repetição, e o renomear símbolo e os *imports*
automáticos fazem sozinhos parte das edições de efeito dominó.

## O uso, pelas pesquisas

As duas perguntas aceitam mais de uma IDE por pessoa, e nenhuma das
duas cruza a IDE com o cargo de desenvolvedor web. O State of JS fica
mais perto da web, porque quem responde programa em JavaScript.

| Pesquisa | Recorte | IDE | Uso |
|---|---|---|---|
| State of JS 2025, "Text Editors" | quem respondeu à pergunta, 10.947 | VS Code | 9.186 (≈ 84%) |
| | | Cursor | 2.797 (≈ 26%) |
| | | WebStorm | 2.238 (≈ 20%) |
| | | Vim | 2.195 (≈ 20%) |
| | | Zed | 1.387 (≈ 13%) |
| | | Sublime Text | 889 (≈ 8%) |
| Stack Overflow 2026, "Dev IDEs" (uso regular no último ano) | quem respondeu à pergunta, 13.193 | Visual Studio Code | 70,9% |
| | | Notepad++ | 27,8% |
| | | Visual Studio | 27,6% |
| | | Vim | 27,2% |
| | | IntelliJ IDEA | 24,3% |
| | | Cursor | 14,9% |
| | | Neovim | 14,7% |
| | | Zed | 11,4% |
| | | Sublime Text | 9,8% |
| | | WebStorm | 6,7% |

Fontes:
[State of JS 2025, Text Editors](https://2025.stateofjs.com/en-US/other-tools/#text_editors)
(as porcentagens são as contagens sobre 10.947; o rodapé do bloco dá
"10,947" e "84%"; o Neovim só aparece em texto livre, 276 respostas);
[Stack Overflow Developer Survey 2026, Dev IDEs](https://survey.stackoverflow.co/2026/technology/data#dev-ides)
("Which development environments and code editors did you use regularly
over the past year? [...] Please check all that apply").

O Cursor deriva do código do VS Code e, pela documentação dele, usa os
mesmos atalhos padrão, mais os das funções de IA ("Cursor uses the same
default shortcuts as VS Code, plus shortcuts for AI features",
[Keyboard shortcuts](https://prod.cursor.com/help/customization/keyboard-shortcuts);
"Cursor is based upon the VS Code codebase",
[VS Code Migration](https://cursor.com/docs/configuration/migrations/vscode)).
Por isso as ações do Cursor são as do VS Code nas tabelas abaixo.

## As ações no VS Code, a IDE padrão

Rótulo e id do comando como na referência de atalhos; o atalho do
Linux e o do macOS (no Windows, igual ao do Linux, salvo onde vem
dito).

| Ação | Rótulo | Id do comando | Linux | macOS | Alcance |
|---|---|---|---|---|---|
| Cursor acima ou abaixo | Insert Cursor Above / Below | `editor.action.insertCursorAbove` / `Below` | `Shift+Alt+↑/↓` (Windows `Ctrl+Alt+↑/↓`) | `Option+Cmd+↑/↓` | arquivo |
| Cursor no clique | (gesto) | — | `Alt+Click` | `Option+Click` | arquivo |
| Próxima ocorrência | Add Selection To Next Find Match | `editor.action.addSelectionToNextFindMatch` | `Ctrl+D` | `Cmd+D` | arquivo |
| Todas as ocorrências da seleção | Select All Occurrences of Current Selection | `editor.action.selectHighlights` | `Ctrl+Shift+L` | `Cmd+Shift+L` | arquivo |
| Todas as ocorrências da palavra | Change All Occurrences | `editor.action.changeAll` | `Ctrl+F2` | `Cmd+F2` | arquivo |
| Resultados da busca em cursores | Select All Occurrences of Find Match | `editor.action.selectAllMatches` | `Alt+Enter` | `Option+Enter` | arquivo, com regex se ligada |
| Seleção em coluna | Column Selection Mode | `cursorColumnSelectUp` (e as outras direções) | `Shift+Alt+arrastar` | `Shift+Option+arrastar` | arquivo |
| Cursores no fim das linhas | Insert Cursor at End of Each Line Selected | `editor.action.insertCursorAtEndOfEachLineSelected` | `Shift+Alt+I` | `Shift+Option+I` | arquivo |
| Buscar e substituir | Find / Replace, Regular Expression | `actions.find` / `editor.action.startFindReplaceAction` | `Ctrl+F` / `Ctrl+H`, regex `Alt+R` | `Cmd+F` / `Cmd+Option+F` | arquivo, com `$1` na troca |
| Substituir no projeto | Replace in Files | `workbench.action.replaceInFiles` | `Ctrl+Shift+H` | `Cmd+Shift+H` | *workspace*, com regex e `$1` |
| Renomear símbolo | Rename Symbol | `editor.action.rename` | `F2` | `F2` | as referências do símbolo, em todos os arquivos |
| Refatorações | Refactor | — | `Ctrl+Shift+R` | `Ctrl+Shift+R` | conforme a ação |
| Correção rápida | Quick Fix | `editor.action.quickFix` | `Ctrl+.` | `Cmd+.` | conforme a correção |
| Organizar os *imports* | Organize Imports | (Code Action `source.organizeImports`) | `Shift+Alt+O` | `Shift+Option+O` | arquivo |

Fontes:
[Default keyboard shortcuts](https://code.visualstudio.com/docs/reference/default-keybindings)
(os atalhos de `addSelectionToNextFindMatch`, `selectHighlights`,
`changeAll`, `selectAllMatches`, `rename`, `replaceInFiles` e
`insertCursorAbove` conferidos de novo na página em 01/12/2026);
[Basic editing](https://code.visualstudio.com/docs/editing/codebasics)
(vários cursores, seleção em coluna, buscar e substituir, busca nos
arquivos);
[Refactoring TypeScript](https://code.visualstudio.com/docs/typescript/typescript-refactoring)
(renomear, refatorações, correções, organizar os *imports*, atualizar os
*imports* ao mover um arquivo).

## As mesmas ações nas outras IDEs

O atalho do Linux; o Cursor, como o VS Code. "—" quando a IDE não tem a
ação ou a fonte oficial não a diz.

| Ação | WebStorm | Zed | Vim e Neovim |
|---|---|---|---|
| Cursor acima ou abaixo | Clone Caret Above / Below: `Ctrl` duas vezes, segurando, e `↑/↓` | `editor::AddSelectionAbove` / `Below`: `Alt+Shift+↑/↓` | Neovim, em desenvolvimento depois da 0.12: `Q` (`:help multicursor`); Vim: — |
| Cursor no clique | `Alt+Click` | `Alt+Click` | Neovim depois da 0.12: `Ctrl+LeftClick`; Vim: — |
| Próxima ocorrência | Add Selection for Next Occurrence: `Alt+J` | `editor::SelectNext`: `Ctrl+D` | `cgn` e `.` repetem a troca na próxima ocorrência da busca (`:help gn`) |
| Todas as ocorrências | Select All Occurrences: `Ctrl+Alt+Shift+J` | `editor::SelectAllMatches`: `Ctrl+Shift+L` ou `Ctrl+F2` | `:%s/padrão/troca/g` (`:help :s`) |
| Seleção em coluna | Column Selection Mode: `Alt+Shift+Insert`, ou `Alt+Shift+arrastar` | só no modo Vim: `Ctrl+V` | `Ctrl-V`, e `I` ou `A` inserem em todas as linhas do bloco (`:help v_b_I`) |
| Buscar e substituir no arquivo, com regex | Find / Replace: `Ctrl+F` / `Ctrl+R`, `$1` na troca | `Ctrl+F` / `Ctrl+H`, regex `Alt+R` | `:%s/\(a\)/b_\1/gc`, com `c` para confirmar cada troca |
| Substituir no projeto | Replace in Path: `Ctrl+Shift+R` | `Ctrl+Shift+H`, regex `Ctrl+Alt+X` | `:vimgrep` e depois `:cdo s/a/b/ge \| update` (`:help :cdo`) |
| Repetir a última mudança | — | — | `.` (`:help .`); macros com `q` e `@` |
| Renomear símbolo | Rename: `Shift+F6` | `editor::Rename`: `F2` | Neovim 0.11: `grn` (`vim.lsp.buf.rename()`) |
| Refatorações e correções | Refactor This: `Ctrl+Alt+Shift+T`; Show Context Actions: `Alt+Enter` | `editor::ToggleCodeActions`: `Ctrl+.` | Neovim 0.11: `gra` (`vim.lsp.buf.code_action()`) |
| Organizar os *imports* | Optimize Imports: `Ctrl+Alt+O` | `editor::OrganizeImports`: `Alt+Shift+O` | — |

Fontes: WebStorm,
[Multiple cursors](https://www.jetbrains.com/help/webstorm/multicursor.html),
[Find and replace in a file](https://www.jetbrains.com/help/webstorm/finding-and-replacing-text-in-file.html),
[Find and replace in project](https://www.jetbrains.com/help/webstorm/finding-and-replacing-text-in-project.html),
[TypeScript refactorings](https://www.jetbrains.com/help/webstorm/specific-typescript-refactorings.html)
e o [cartão de atalhos](https://resources.jetbrains.com/storage/products/webstorm/docs/WebStorm_ReferenceCard.pdf);
Zed, os *keymaps* padrão do repositório
([Linux](https://github.com/zed-industries/zed/blob/main/assets/keymaps/default-linux.json),
[macOS](https://github.com/zed-industries/zed/blob/main/assets/keymaps/default-macos.json))
e [Project Search](https://zed.dev/docs/finding-navigating#project-search);
Vim e Neovim, o `:help` em [vimhelp.org](https://vimhelp.org/) e
[neovim.io/doc](https://neovim.io/doc/user/), seções citadas na tabela,
e as [novidades da 0.11](https://neovim.io/doc/user/news-0.11/).

O Vim não tem vários cursores: repete a edição pelo `.`, pela macro, pela
substituição com regex e pelo bloco visual. O WebStorm tem ainda a
busca e a troca estruturais (Search Structurally / Replace Structurally),
que acham trechos pela forma do código, e não pelo texto.

## As ações que restauram a consistência sozinhas

Estas ações fazem, de uma vez, edições que a mudança obriga em outros
lugares, as de efeito dominó (Blackwell e Green 2003, p. 115):

- renomear símbolo, que troca o nome nas referências que o serviço da
  linguagem acha, também nos arquivos que importam o símbolo (VS Code,
  Cursor e Zed `F2`; WebStorm `Shift+F6`; Neovim `grn`);
- atualizar os *imports* ao mover ou renomear um arquivo: no VS Code, a
  configuração `js/ts.updateImportsOnFileMove.enabled`, que pergunta por
  padrão; no WebStorm, a opção "Search for references" do Move (`F6`);
- inserir o *import* do símbolo sugerido ou colado (VS Code, "Auto
  imports"; WebStorm, "Add TypeScript imports automatically");
- organizar os *imports*, que tira os que perderam o uso;
- a correção rápida de um diagnóstico, como o nome de uma propriedade
  errado.

A substituição com regex aplica a vários trechos uma regra que quem
edita escreve; o renomear símbolo recebe só o nome novo, e o serviço da
linguagem calcula os lugares. A diferença importa para a contagem: no
primeiro caso a repetição continua visível na regra, e no segundo ela
some da vista de quem edita.

## O que falta conferir

- O link de atalhos do Cursor (`prod.cursor.com`) e o de migração
  (`cursor.com/docs`) redirecionaram, em 01/12/2026, para outro domínio
  (`docs.grok.com`); a frase sobre os atalhos veio do levantamento do
  Codex e não se releu na página.
- Os vários cursores do Neovim estão na documentação das mudanças
  posteriores à 0.12, ainda sem versão estável que os traga.
- O Zed não tem, fora do modo Vim, atalho documentado para a seleção em
  coluna.
- Os ids das ações do WebStorm não estão nas páginas de ajuda.
- O State of JS 2026 ainda estava aberto em 01/12/2026, e o State of
  HTML e o State of CSS não perguntam pela IDE.

## Histórico

Criada em 01/12/2026, quando a viscosidade de repetição passou a se
contar pelos trechos que repetem a mesma edição (ADR 0050), para dizer
que ações das IDEs editam vários desses trechos numa ação só.
