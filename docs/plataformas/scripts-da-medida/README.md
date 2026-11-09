# Scripts da medida das bibliotecas de 2026-10-25

Referência. Cópia do código que mediu, em 2026-10-25, o uso das
candidatas a forma de cada vertente da terceira rodada (tcc-l7qe), com
o registro das consultas e as tabelas que as notas copiaram. As
conclusões estão em `docs/plataformas/medida-das-bibliotecas.md` e nas
seções de 2026-10-25 de `bibliotecas-de-formulario.md` e de
`bibliotecas-de-inscricao-e-reconexao.md`.

Os scripts ficam como rodaram em 2026-10-25: as janelas, as candidatas e
os termos estão no topo do `coletar.py`, e o eixo `openalex` chama o
`buscar_literatura.py` pelo caminho da skill pessoal de então
(`~/.claude/skills/escrita-academica/`). As APIs devolvem os números do
dia da consulta: rodar de novo dá outros números, e o que prova os de
2026-10-25 são o `consultas.tsv` e o `tabelas.md`. As respostas brutas
(`dados/`, 257 MB) ficaram fora do git, em
`tmp/pesquisas/2026-10-25-medida-das-bibliotecas/dados/` do checkout
principal.

## Os arquivos

- `coletar.py`: baixa cada fonte e grava a resposta bruta em
  `dados/<eixo>/`, com uma linha em `consultas.tsv` por consulta;
  `python3 coletar.py <eixo>...`, só biblioteca padrão. Os eixos
  `repetir`, `repetir_repos`, `devto2` e `npm_limpa` refazem as
  consultas que voltaram 429, 500 ou 403, e o `trends` é a tentativa
  direta no Google Trends, que voltou 429.
- `coletar_gh_code.py`: a busca de código do GitHub (os `package.json`
  que declaram cada candidata), pelo `gh` autenticado do host
  (`distrobox-host-exec python3 coletar_gh_code.py`).
- `coletar_trends.py`: o Google Trends pelo `pytrends` 4.9.2, biblioteca
  não oficial, num ambiente próprio no host
  (`distrobox-host-exec .venv-trends/bin/python coletar_trends.py
  [grupo...]`).
- `analisar.py`: lê `dados/` e imprime as tabelas
  (`python3 analisar.py > tabelas.md`).
- `consultas.tsv`: uma linha por consulta: a data-hora UTC, o eixo, a
  URL (ou o comando do `buscar_literatura.py`), o arquivo gravado e o
  status HTTP (ou `rc=` e `n=`, para o script). 1.400 consultas.
- `tabelas.md`: a saída do `analisar.py` em 2026-10-25, de onde as
  notas copiaram os números.

## De onde veio cada pasta de `dados/`

| Pasta | Fonte | Consulta |
|---|---|---|
| `npm/` | api.npmjs.org | `downloads/range/<ini>:<fim>/<pacote>` nas janelas `nova` (2026-09-25 a 2026-10-24), `adr` (2026-09-12 a 2026-10-11) e `limpa` (2026-07-27 a 2026-08-25); `versions/<pacote>/last-week` |
| `registry/` | registry.npmjs.org | `/<pacote>`: versões, datas, `deprecated`, repositório |
| `ecosystems/` | packages.ecosyste.ms | `/api/v1/registries/npmjs.org/packages/<pacote>` e `/dependent_packages?per_page=100&sort=downloads&order=desc` |
| `repos/` | repos.ecosyste.ms | `/api/v1/usage/npm/<pacote>` e `/dependencies?per_page=100&page=N`, até 3 páginas |
| `cdn/` | data.jsdelivr.com; api.cdnjs.com | `/v1/stats/packages/npm/<pacote>?period=month\|year`; `/libraries/<nome>` |
| `openalex/` | OpenAlex, pelo `buscar_literatura.py buscar` | `--desde 2021`, `--desde 2017` e sem janela, com `--n 3 --sem-resumo`; a contagem é o "N resultados no OpenAlex" da primeira linha |
| `crossref/` | api.crossref.org | `works?query.bibliographic=<termo>&rows=0[&filter=from-pub-date:AAAA]`; a contagem casa qualquer termo e ficou só como registro |
| `so/` | api.stackexchange.com | `tags/<nomes>/info` e `questions?tagged=<tag>&fromdate&todate&filter=total`, 5 anos e 1 ano |
| `devto/` | dev.to/api | `articles?tag=<tag>&per_page=100&page=N` |
| `github/` | api.github.com, sem token | `search/repositories?q=topic:<t>[+created:>=2021-10-25\|+pushed:>=2021-10-25]&per_page=1` |
| `github-meta/` | api.github.com, sem token | `repos/<dono>/<repo>` e `contributors?per_page=1&anon=true`, com a contagem pelo cabeçalho `Link` |
| `trends/` | trends.google.com | o `coletar_trends.py`: um CSV semanal por grupo e período (5 anos e 12 meses) |
| `gh-code/` | api.github.com, busca de código | o `coletar_gh_code.py`: `total_count` de arquivos, não de repositórios |
| `surveys/` | State of JS e State of React (2024 e 2025), pesquisa do Stack Overflow, api.devographics.com | o HTML e o `page-data.json` de cada seção; a API GraphQL voltou 502 |
| `snyk/` | snyk.io/advisor | `npm-package/<pacote>`: a nota de saúde no `__NUXT_DATA__` |
| `plataforma/` | chromestatus.com, chromiumdash.appspot.com, api.github.com, raw.githubusercontent.com, unpkg.com | os contadores de uso do Observable, o calendário do Chrome 135, as posições da Mozilla e do WebKit e o `@mdn/browser-compat-data` 8.1.7 |

## Onde os números entraram

Os commits que levaram às notas o que saiu destes dados:

- 767edb55 ("Mede as candidatas das vertentes por eixos além dos
  downloads"): a nota `medida-das-bibliotecas.md` e as seções de
  2026-10-25 das duas notas do ecossistema, pelos eixos do
  `coletar.py`;
- 3abef708 ("Mede as candidatas pela busca de código do GitHub e pelo
  Trends"): a subseção "Busca de código e Google Trends" das três
  notas, pelo `coletar_gh_code.py` e pelo `coletar_trends.py`;
- 7aa5a464 ("Lê os resultados do State of React e do State of JS do
  page-data"): os resultados das pesquisas de uso, pelo eixo
  `surveys2`;
- 3efc5640 ("Conta no filtro da medida a depreciação dita na
  documentação"): o filtro de depreciação, pelo campo `deprecated` do
  eixo `registry`;
- 1bc5b3d3 ("Tira da lista do Lit as candidatas fora do critério da
  regra"): a lista corrigida do Lit, conferida no registro do npm.

As tarefas: a medida serviu à decisão das vertentes da terceira rodada
(tcc-l7qe) e à escolha do protocolo do Placar ao Vivo (tcc-jjzc). Em
2026-10-31, as vertentes foram aos trabalhos futuros (ADR 0029), e a
nota fica como a medida que a conclusão cita.
