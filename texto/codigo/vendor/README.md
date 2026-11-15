# Bibliotecas que as listagens carregam

Cópias das bibliotecas que duas listagens de `texto/codigo/` carregam por
`<script src>`, para as páginas rodarem servindo `texto/codigo/` por HTTP
(`python3 -m http.server`); a pré-visualização de arquivo local do
navegador não carrega os scripts. Nenhuma delas é módulo: deixam as
funções no escopo global.

| Arquivo | Usado em | De onde | Versão | Licença |
|---|---|---|---|---|
| `flapjax-2.1.js` | `cronometro-flapjax.html` | <https://www.flapjax-lang.org/download/flapjax-2.1.js>, baixado em 2026-11-14 | 2.1 | BSD de três cláusulas (New BSD), The Flapjax Team; o aviso está no cabeçalho do arquivo |
| `streamasync.js`, `domevents.js` | `cronometro-sequencial.html` | `src/streamasync.js` e `src/domevents.js` de <https://codeberg.org/DonatienGrolaux/StreamAsync>, commit `805742d6fcc0cbe581ee3f4c042c530409227807`, baixados em 2026-11-14 | commit `805742d6` | MIT, Donatien Grolaux; o aviso está em `LICENSE-streamasync.txt`, o `LICENSE.txt` do mesmo commit |

Os arquivos estão como vieram, sem formatação. O `streamasync.min.js` do
mesmo commit lança "Cannot access 'stream' before initialization" ao
carregar, e por isso entram os dois fontes de que as listagens precisam.
