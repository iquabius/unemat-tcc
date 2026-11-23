# Scripts da medida das bibliotecas

Referência. Aqui se refaz ou se confere a medida do uso das candidatas
a forma de cada vertente da terceira rodada: o código, e o registro das
consultas e as tabelas que as notas copiaram, de 2026-10-25 e de
2026-11-08. A medida serviu à tarefa tcc-l7qe. As conclusões estão em
`docs/plataformas/medida-das-bibliotecas.md`, em
`bibliotecas-de-formulario.md` e em
`bibliotecas-de-inscricao-e-reconexao.md`.

Cada medida tem uma pasta com a data dela: o `consultas.tsv`, o
`tabelas.md` e, fora do git, as respostas brutas em `dados/`. As APIs
devolvem os números do dia da consulta: rodar de novo dá outros
números, e o que prova os de uma data são o `consultas.tsv` e o
`tabelas.md` dela. As respostas brutas de 2026-10-25 (257 MB) estão em
`tmp/pesquisas/2026-10-25-medida-das-bibliotecas/dados/` do checkout
principal; com um link para lá em `2026-10-25/dados`, o `analisar.py
--data 2026-10-25` refaz o `tabelas.md` daquela data igual, salvo
quatro linhas. A do título. A do título do dev.to e a da tag `react`,
que passa de 4.000 a 3.990 artigos, porque o `analisar.py` conta uma
vez o artigo que a paginação devolve em duas páginas. E, na
"Sensibilidade: v2-maquina / solid", a dos dependentes publicados sem
as paradas há 24 meses, que dizia "API da plataforma" com 0,0% e passa
a dizer que a métrica soma zero nas candidatas.

## Como medir

As janelas que dependem da data (a janela nova, de 30 dias até a
véspera, as quatro semanas da mediana e os cortes de um, dois e cinco
anos) saem do `--data`; a janela do ADR 0031 e a janela limpa, de
2026-10, são as mesmas em toda medida. As candidatas, os termos, as
tags e os tópicos estão no topo do `coletar.py`.

```sh
python3 coletar.py --data AAAA-MM-DD          # todos os eixos de PADRAO
python3 coletar.py --data AAAA-MM-DD repetir  # o que ainda falhou
distrobox-host-exec python3 coletar_gh_code.py --data AAAA-MM-DD
distrobox-host-exec .venv-trends/bin/python coletar_trends.py --data AAAA-MM-DD
python3 analisar.py --data AAAA-MM-DD > AAAA-MM-DD/tabelas.md
python3 -m unittest discover -s docs/plataformas/scripts-da-medida
```

- `coletar.py`: baixa cada fonte, só com a biblioteca padrão; o eixo
  `openalex` chama o `buscar_literatura.py` da skill `escrita-academica`
  do repositório.
- `coletar_gh_code.py`: a busca de código do GitHub (os `package.json`
  que declaram cada candidata), pelo `gh` autenticado do host.
- `coletar_trends.py`: o Google Trends pelo `pytrends` 4.9.2, biblioteca
  não oficial, num ambiente próprio no host (`.venv-trends/`, fora do
  git).
- `analisar.py`: lê `<data>/dados/` e imprime as tabelas.
- `test_medida.py`: os testes sem rede; um deles confere que as janelas
  de 2026-10-25 saem do `--data` iguais às que estavam fixas no código.

O `consultas.tsv` tem uma linha por consulta: a data-hora UTC, o eixo, a
URL (ou o comando do `buscar_literatura.py`), o arquivo gravado, relativo
à pasta da data, e o status HTTP (ou `rc=` e `n=`, para os scripts).

## As medidas

- `2026-10-25/`: 1.400 consultas. Os scripts de então estão no commit
  06141b52 ("Guarda no repositório os scripts da medida das
  bibliotecas"), com as janelas fixas no código; os eixos `npm_limpa`,
  `devto2`, `repetir` e `repetir_repos` refizeram as consultas que
  voltaram 429, 500 ou 403, e o `trends` direto voltou 429.
- `2026-11-08/`: 1.488 linhas no registro, com as tentativas de novo e
  os eixos `devto`, `so`, `surveys2` e `plataforma` rodados duas vezes
  (a segunda já com as consultas que em 2026-10-25 foram à mão); janela
  nova de 2026-10-09 a 2026-11-07. Das consultas sem 200 na última
  tentativa, a da API GraphQL da Devographics voltou 400 (502 em
  2026-10-25), e as outras, 404 (`cdn`, `repos`, `ecosystems` e
  `plataforma`); os resultados das pesquisas vêm do `page-data.json`,
  nas duas medidas.

## De onde vem cada pasta de `dados/`

As datas da tabela são as da medida de 2026-10-25.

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
