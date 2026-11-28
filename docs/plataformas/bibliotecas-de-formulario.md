# Bibliotecas de formulário da terceira rodada

Referência. A biblioteca de formulário de cada tecnologia da análise na
Reserva de Passagem, na terceira rodada, com a medida pública do
registro, a janela e a fonte, pela regra do ADR 0031. Em 31/10/2026, a
biblioteca do ecossistema foi aos trabalhos futuros (ADR 0029), e o ADR
0031 saiu (`docs/processo/historico-dos-adrs.md`); as citações dele
nesta nota valem para a medida de 25/10/2026. Cada afirmação
sobre ferramenta ou versão leva a data em que foi observada; medidas de
12/10/2026, que refazem as de 11/10/2026 com a janela registrada. As das
tecnologias que saíram da análise estão na seção "Tecnologias fora da
análise (medida de 12/10/2026)".

**Conclusão.** Pela regra do ADR 0031, de 25/10/2026, a maioria dos
downloads depois do filtro de manutenção, na janela de 12/09/2026 a
11/10/2026, a Reserva de Passagem da vertente do ecossistema usa o
`final-form` 5.0.1 no Web Component, o TanStack Solid Form 1.33.5 no
Solid e o TanStack React Form 1.33.5 no React, pela regra do par. O Lit
e o Web Component com *signals* seguem o Web Component por decisão do
autor, e não pela medida, para o passo até cada um, que já muda a
ligação do estado com a tela, não mudar também a biblioteca (ADRs 0013
e 0031). A medida de 08/11/2026, com eixos a mais e três janelas, está
na seção "Medida de 08/11/2026: eixos a mais e janelas". A de
12/10/2026, sem o filtro, dava o `react-hook-form` 7.90.0 ao React
(84,6% das candidatas) e a API de validação de restrições da plataforma
ao Web Component, porque nenhuma candidata sem *framework* somava a
maioria; as seções "Tecnologia → biblioteca e versão" e "Candidatas
medidas" são dela.

## A regra

Pelo ADR 0031, conta como candidata a biblioteca que guarda o estado do
formulário ou mostra o erro no campo, compatível com a plataforma da
tecnologia; o validador de objetos (zod, yup) fica fora. Domina a
candidata com mais da metade dos downloads somados das candidatas da
tecnologia na janela. Sem maioria, vale a API da plataforma. O Web
Component com *signals* não se mede: segue o Web Component.

Janela: no npm, de 12/09/2026 a 11/10/2026, 30 dias, pela API pública
`https://api.npmjs.org/downloads/point/2026-09-12:2026-10-11/<pacote>`;
versão e data pelo `https://registry.npmjs.org/<pacote>`.

## Tecnologia → biblioteca e versão

A tabela é a da medida de 12/10/2026, sem o filtro de manutenção. Pela
regra de 25/10/2026 (ADR 0031), ficam o `final-form` 5.0.1 no Web
Component, no Lit e no Web Component com *signals*, o TanStack Solid
Form 1.33.5 no Solid e o TanStack React Form 1.33.5 no React.

| Tecnologia | Biblioteca e versão (publicação) | Medida | Janela | Fonte |
|---|---|---|---|---|
| Web Component | API de validação de restrições da plataforma (`setCustomValidity`, `checkValidity`) | sem maioria: a maior candidata sem *framework*, o `final-form`, tem no máximo 49,2% | npm, 12/09/2026 a 11/10/2026 | api.npmjs.org; MDN, *Constraint validation* (12/10/2026) |
| Web Component com *signals* | API de validação de restrições da plataforma, como no Web Component | por decisão (ADR 0031) | — | ADR 0031 |
| React | `react-hook-form` 7.90.0 (11/10/2026) | 255.298.395 downloads, 84,6% das candidatas, 12,6 vezes o `formik` | npm, 12/09/2026 a 11/10/2026 | api.npmjs.org |
| Solid | `@tanstack/solid-form` 1.33.5 (11/08/2026) | 213.307 downloads, 52,9% das candidatas, 1,74 vez o `@modular-forms/solid` | npm, 12/09/2026 a 11/10/2026 | api.npmjs.org |

As versões entram no `package.json` de cada implementação quando a
terceira rodada começar (tcc-0yjr). No Web Component e no Web Component
com *signals*, a API é a do navegador.

## Candidatas medidas

Janela de 12/09/2026 a 11/10/2026, no npm.

Downloads na janela; versão `latest` e data dela no registro em
12/10/2026. A fração é sobre a soma das candidatas da tecnologia.

| Tecnologia | Pacote | Versão (data) | Downloads | Fração |
|---|---|---|---|---|
| React | `react-hook-form` | 7.90.0 (11/10/2026) | 255.298.395 | 84,6% |
| React | `formik` | 2.4.9 (10/11/2025) | 20.301.562 | 6,7% |
| React | `@tanstack/react-form` | 1.33.5 (11/08/2026) | 14.950.345 | 5,0% |
| React | `@rc-component/form` (o do Ant Design) | 1.8.6 (27/07/2026) | 5.496.573 | 1,8% |
| React | `react-final-form` | 7.0.1 (05/05/2026) | 2.446.029 | 0,8% |
| React | `redux-form` | 8.3.10 (28/03/2023) | 2.251.900 | 0,7% |
| React | `@conform-to/react` | 1.21.2 (11/10/2026) | 1.198.726 | 0,4% |
| Solid | `@tanstack/solid-form` | 1.33.5 (11/08/2026) | 213.307 | 52,9% |
| Solid | `@modular-forms/solid` (em manutenção; o README indica o Formisch) | 0.25.1 (01/03/2025) | 122.737 | 30,5% |
| Solid | `@formisch/solid` | 1.1.0 (08/09/2026) | 28.310 | 7,0% |
| Solid | `@solid-primitives/form` | 1.0.0-next.3 (30/08/2026) | 26.621 | 6,6% |
| Solid | `@felte/solid` | 1.2.14 (29/10/2024) | 11.998 | 3,0% |

Web Component, sem *framework*, na mesma janela:

| Pacote | Versão (data) | Downloads | Uso direto |
|---|---|---|---|
| `@tanstack/form-core` | 1.33.5 (11/08/2026) | 16.396.448 | nenhum medível: os adaptadores (`react-form` 14.950.345, `vue-form` 270.453, `solid-form` 213.307, `svelte-form` 138.008, `angular-form` 13.409, `lit-form` 9.823) e o `@tanstack/form-devtools` (1.102.954), que dependem dele, somam mais |
| `final-form` | 5.0.1 (05/05/2026) | 2.979.315 | no máximo 533.286, descontado o `react-final-form` |
| `vest` | 6.3.4 (03/10/2026) | 236.222 | — |
| `hyperform` | 0.12.1 (26/07/2022) | 172.977 | — |
| `@conform-to/dom` | 1.21.2 (11/10/2026) | 1.255.082 | no máximo 56.356, descontado o `@conform-to/react` |
| `just-validate` | 4.3.0 (13/11/2023) | 51.706 | — |
| `pristinejs` | 1.1.0 (01/04/2023) | 17.797 | — |
| `form-associated-helpers` | 0.0.11 (13/07/2024) | 16.209 | — |
| `@felte/element` | 0.5.14 (29/10/2024) | 347 | — |

O `jquery-validation` (1.22.1, 996.493) depende do jQuery e não entra.
Tomando os resíduos como uso direto, as candidatas somam cerca de 1,09
mi, e o `final-form` fica com no máximo 49,2%.

Downloads das tecnologias na mesma janela, para a escala: `react`
815.576.763 (19.3.0); `solid-js` 26.673.877 (1.9.17, 07/10/2026).

## Ressalvas

- **Download não é uso.** O registro conta integração contínua, espelhos e
  dependências transitivas; a medida compara pacotes entre si, não conta
  projetos.
- **Maioria estreita no Solid.** Os 52,9% do TanStack Solid Form mudam com
  a lista de candidatas; a linhagem Modular Forms e Formisch, somada, tem
  37,5%.

## Medida de 08/11/2026: eixos a mais e janelas

Medida de 08/11/2026, sobre as mesmas candidatas da seção "Candidatas
medidas", pelo método de `medida-das-bibliotecas.md` (os eixos, as
janelas, o filtro e as variantes de regra estão lá; os scripts e as
tabelas, em `scripts-da-medida/`). Três janelas de
downloads: a nova, 09/10/2026 a 07/11/2026, que a API do npm zera em 5
dos 30 dias; a do ADR, 12/09/2026 a 11/10/2026 (2 dias zerados); e a
limpa, 27/07/2026 a 25/08/2026 (nenhum dia zerado). A mediana é das
quatro semanas inteiras da janela nova. Dependentes publicados e
repositórios dependentes pelo ecosyste.ms, *hits* do mês no jsDelivr,
versão e data pelo registro, tudo no retrato de 08/11/2026. O filtro
marca `24m` a candidata sem versão há mais de 24 meses; nenhuma está
depreciada ou arquivada.

**O que muda.** No React, nada: o `react-hook-form` tem a maioria dos
downloads nas três janelas (80,9%, 84,6% e 85,8%) e dos *hits* do
jsDelivr (77,8%); só não a tem pelos dependentes publicados (42,9%) nem
pelos repositórios dependentes, em que o `formik` lidera por 106.319 a
105.160 (42,8%). Na janela nova, o `@tanstack/react-form` passa o
`formik` por 1.780 downloads. No Solid, a maioria do TanStack Solid
Form depende da janela: 52,7% na do ADR, 52,0% na limpa e 26,6% na
nova, em que o `@solid-primitives/form` subiu de 28.088 para 272.824
downloads e lidera com 48,4%, sem maioria; pelos repositórios
dependentes a maioria é do `@modular-forms/solid` (60,1%), e pelos
dependentes publicados, do `@felte/solid` (70,0%, 7 pacotes). No Web
Component, o resíduo refeito na janela nova dá ao `final-form` 53,2%
(523.935 de 985.764), a maioria; na do ADR, 49,2% (49,2% em 12/10/2026,
e 49,2% com os downloads da janela do ADR baixados de novo em
08/11/2026), e a API da plataforma fica só nessa janela; na janela
limpa, o resíduo do `final-form` é 51,1% (502.973 de 983.819), e,
tirando as cinco candidatas sem versão há mais de 24 meses
(`hyperform`, `just-validate`, `pristinejs`, `form-associated-helpers`
e `@felte/element`), 66,8% na janela nova (523.935 de 784.070), 64,6%
na do ADR e 60,9% na limpa: a API da plataforma no Web Component
depende da janela e do filtro tanto quanto o TanStack Solid Form no
Solid. Os adaptadores e o
devtools do TanStack (21.582.391) somam mais que o `@tanstack/form-core`
(21.448.112), de modo que o resíduo dele é zero nas três janelas. O eixo
que mais diverge é o jsDelivr: o `just-validate` e o `pristinejs`, sem
versão desde 2023, têm 3.021.858 e 2.539.827 *hits* por mês com 71.424 e
18.352 downloads, que é o uso em páginas sem *bundler* que o npm não vê.

### React

| Pacote | Downloads nova (fração) | ADR | Limpa | Mediana semanal | Dep. pacotes | Repos dependentes | jsDelivr mês | Última versão (data) | Versões 12/24 m | Estrelas | Filtro |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `react-hook-form` | 216.446.337 (80,9%) | 255.298.395 | 255.814.825 | 52.269.350 | 3.937 | 105.160 | 631.744 | 7.91.0 (23/10/2026) | 37/73 | 44.898 | |
| `@tanstack/react-form` | 19.557.798 (7,3%) | 14.950.345 | 11.605.978 | 4.546.476 | 0 | 1.835 | 31.979 | 1.33.5 (11/08/2026) | 36/145 | 6.760 | |
| `formik` | 19.556.018 (7,3%) | 20.301.562 | 19.779.789 | 4.791.322 | 3.368 | 106.319 | 14.492 | 2.4.9 (10/11/2025) | 1/2 | 34.303 | |
| `@rc-component/form` | 6.089.362 (2,3%) | 5.496.573 | 4.850.817 | 1.351.980 | 0 | 0 | 123.580 | 1.8.6 (27/07/2026) | 14/21 | 1.028 | |
| `react-final-form` | 2.285.510 (0,9%) | 2.446.029 | 2.697.733 | 558.522 | 698 | 10.605 | 3.191 | 7.0.1 (05/05/2026) | 1/3 | 7.438 | |
| `redux-form` | 2.172.750 (0,8%) | 2.251.900 | 2.237.940 | 531.770 | 1.158 | 23.023 | 6.153 | 8.3.10 (28/03/2023) | 0/0 | 12.472 | 24m |
| `@conform-to/react` | 1.312.637 (0,5%) | 1.198.726 | 1.064.381 | 307.944 | 6 | 1.471 | 825 | 1.21.3 (31/10/2026) | 20/43 | 2.587 | |

O `react` teve 836.594.751 downloads na janela nova: o `react-hook-form` é
25,9% dele. O Snyk Advisor dá 90/100 ao `react-hook-form` ("Key ecosystem
project"; manutenção "Sustainable"; comunidade "Active"). A tag
`react-hook-form` tem 2.560 perguntas no Stack Overflow (1.677 desde
08/11/2021, 10 no último ano) e a `formik`, 2.838 (978, 0); o tópico
`react-hook-form` no GitHub tem 6.384 repositórios (5.934 criados desde
08/11/2021) e `formik`, 2.977 (2.060); no dev.to, 50 artigos com a tag
`reacthookform` (39 desde 08/11/2021) e 52 com `formik` (30). O State of React 2024 e 2025 pergunta
pelas bibliotecas de formulário (`react_hook_form`, `formik`,
`react_final_form`, `redux_form`, `react_json_schema_form`, `formily`,
`mantine_forms`; em 2025, também `conform` e `tanstack_form`), e o
`page-data.json` da página *Component Libraries* traz os resultados: o
`react-hook-form` foi usado por 74,3% dos que responderam em 2025 e
70,8% em 2024, o `formik` por 41,4% e 46,3%, o TanStack Form por 21,5%
e 0,7%; entre as escolhas das candidatas, o `react-hook-form` tem 47,8%
em 2025 e 51,6% em 2024 (`medida-das-bibliotecas.md`, seção "Pesquisa
de uso: o State of React"). O Developer Survey do Stack Overflow não
pergunta por nenhuma. No OpenAlex,
"react-hook-form" devolve 60 trabalhos desde 2021 e "formik form
library", 2.

### Solid

| Pacote | Downloads nova (fração) | ADR | Limpa | Mediana semanal | Dep. pacotes | Repos dependentes | jsDelivr mês | Última versão (data) | Versões 12/24 m | Estrelas | Filtro |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `@solid-primitives/form` | 272.824 (48,4%) | 28.088 | 1.987 | 50.524 | 0 | 1 | 288 | 1.0.0-next.5 (14/10/2026) | 5/5 | 1.563 | |
| `@tanstack/solid-form` | 149.825 (26,6%) | 213.307 | 204.215 | 37.320 | 0 | 39 | 974 | 1.33.5 (11/08/2026) | 36/131 | 6.762 | |
| `@modular-forms/solid` | 98.893 (17,6%) | 122.737 | 144.697 | 18.874 | 3 | 137 | 715 | 0.25.1 (01/03/2025) | 0/2 | 1.211 | |
| `@formisch/solid` | 29.184 (5,2%) | 28.310 | 12.428 | 7.168 | 0 | 1 | 616 | 1.3.0 (31/10/2026) | 24/33 | 1.216 | |
| `@felte/solid` | 12.434 (2,2%) | 11.998 | 29.323 | 2.966 | 7 | 50 | 329 | 1.2.14 (29/10/2024) | 0/0 | 1.088 | 24m |

O `solid-js` teve 35.607.313 downloads na janela nova: o TanStack Solid
Form é 0,4% dele. O Snyk Advisor não dá nota ao `@tanstack/solid-form`.
Nenhuma candidata tem tag própria no Stack Overflow (consultadas em
08/11/2026 `tanstack-form`, `modular-forms`, `felte`, `formisch` e
`solid-primitives`; só a tag genérica `tanstack` existe, com 184
perguntas); o tópico `tanstack-form` no GitHub tem 160 repositórios (158 criados desde 08/11/2021), sem separar
o adaptador do Solid; no dev.to, 1 artigo com `tanstackform`. No
OpenAlex, "TanStack Form" devolve 0 trabalhos.

### Web Component

| Pacote | Downloads nova (fração bruta) | ADR | Limpa | Resíduo na janela nova | Dep. pacotes | Repos dependentes | jsDelivr mês | Última versão (data) | Versões 12/24 m | Estrelas | Filtro |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `@tanstack/form-core` | 21.448.112 (82,4%) | 16.396.448 | 12.959.711 | 0 (os adaptadores e o devtools somam 21.582.391) | 2 | 835 | 10.814 | 1.33.5 (11/08/2026) | 36/130 | 6.762 | |
| `final-form` | 2.809.445 (10,8%) | 2.979.315 | 3.200.706 | 523.935 (descontado o `react-final-form`), 53,2% | 704 | 11.066 | 5.522 | 5.0.1 (05/05/2026) | 1/6 | 3.049 | |
| `@conform-to/dom` | 1.388.583 (5,3%) | 1.255.082 | 1.123.299 | 75.946 (descontado o `@conform-to/react`) | 3 | 1.098 | 840 | 1.21.3 (31/10/2026) | 20/43 | 2.587 | |
| `vest` | 184.189 (0,7%) | 236.222 | 264.020 | 184.189, 18,7% | 18 | 104 | 28.040 | 6.3.4 (03/10/2026) | 303/309 | 2.669 | |
| `hyperform` | 95.742 (0,4%) | 172.977 | 52.150 | 95.742 | 18 | 560 | 1.174 | 0.12.1 (26/07/2022) | 0/0 | 733 | 24m |
| `just-validate` | 71.424 (0,3%) | 51.706 | 52.137 | 71.424 | 4 | 475 | 3.021.858 | 4.3.0 (13/11/2023) | 0/0 | 591 | 24m |
| `pristinejs` | 18.352 (0,1%) | 17.797 | 16.211 | 18.352 | 6 | 135 | 2.539.827 | 1.1.0 (01/04/2023) | 0/0 | 436 | 24m |
| `form-associated-helpers` | 15.745 (0,1%) | 16.209 | 37.050 | 15.745 | 0 | 1 | 295 | 0.0.11 (13/07/2024) | 0/0 | 11 | 24m |
| `@felte/element` | 431 (0,0%) | 347 | 360 | 431 | 1 | 2 | 211 | 0.5.14 (29/10/2024) | 0/0 | 1.088 | 24m |

O resíduo total é 985.764. Os adaptadores na janela nova:
`@tanstack/react-form` 19.557.798, `@tanstack/vue-form` 292.764,
`@tanstack/solid-form` 149.825, `@tanstack/svelte-form` 116.325,
`@tanstack/lit-form` 16.115, `@tanstack/angular-form` 12.648 e
`@tanstack/form-devtools` 1.436.916. Pelos dependentes publicados o
`final-form` tem 93,1% das nove candidatas e pelos repositórios
dependentes, 77,5%; pelo jsDelivr, o `just-validate` tem 53,9% e,
tirando os pacotes sem versão há 24 meses, o `vest`, 62,0%.

### Sensibilidade

O resultado da regra do ADR 0031 e das variantes de
`medida-das-bibliotecas.md`, por tecnologia; "API" é a API da
plataforma.

| Tecnologia | Downloads, nova | Downloads, ADR | Downloads, limpa | Mediana semanal | Dependentes publicados | Repositórios dependentes | jsDelivr | Com filtro (24 m) |
|---|---|---|---|---|---|---|---|---|
| React | `react-hook-form` 80,9% | 84,6% | 85,8% | 81,2% | API (42,9%) | API (`formik` 42,8%) | `react-hook-form` 77,8% | `react-hook-form` 81,6% |
| Solid | API (`@solid-primitives/form` 48,4%) | `@tanstack/solid-form` 52,7% | `@tanstack/solid-form` 52,0% | API (`@solid-primitives/form` 43,2%) | `@felte/solid` 70,0% | `@modular-forms/solid` 60,1% | API (`@tanstack/solid-form` 33,3%) | API (`@solid-primitives/form` 49,5%) |
| Web Component (pelo resíduo) | `final-form` 53,2% | API (`final-form` 49,2%) | `final-form` 51,1% | — | `final-form` 93,1% | `final-form` 77,5% | `just-validate` 53,9% | `final-form` 66,8% |

### Busca de código e Google Trends

Medidos em 08/11/2026 pelo método de `medida-das-bibliotecas.md`
(seção "Busca de código e Google Trends"). Os `package.json` do GitHub
que declaram cada candidata (`gh api search/code`, sem janela) dão a
maioria ao `react-hook-form` no React (983.040 de 1.143.268 arquivos,
86,0%; o `formik`, 130.816, 11,4%), a ninguém no Solid (o
`@modular-forms/solid` tem 225 dos 535, 42,1%, e o TanStack Solid Form,
196, 36,6%) e ao `final-form` no Web Component (3.704 de 5.063, 73,2%).
Sem as candidatas sem versão há 24 meses, o `@modular-forms/solid`
passa a ter a maioria no Solid (225 de 445, 50,6%), e o `final-form`
fica com 88,8% no Web Component (3.704 de 4.169). No Google Trends, o
`react hook form` tem 51,8% do grupo das cinco do React em cinco anos e
47,7% em doze meses, em que o `tanstack form` sobe a 15,5%; o termo
junta o TanStack Form de todos os *frameworks*, e sem ele o `react hook
form` tem 56,5%. Os termos do Solid ficam no ruído (médias abaixo de 2,
salvo o `modular forms solid` em doze meses, 4,9, que vem de três
semanas isoladas; "modular forms" sozinho é assunto de matemática). Os
do Web Component dão a maioria ao `vest validation` em doze meses
(51,7%) e a ninguém em cinco anos, com o `final-form` em 9,1% e 12,0%,
atrás de `hyperform` e `vest validation`, que não se conferiu buscarem
os pacotes.

## Tecnologias fora da análise (medida de 12/10/2026)

O Lit, o Angular com *signals*, as Views, o Compose, o Windows Forms e o
WPF saíram da análise (ADRs 0001 e 0013), e as medidas deles ficam
aqui, sem mudança, para os trabalhos futuros da conclusão (decisão do
autor de 19/10/2026; tcc-dpci). O Lit voltou à análise nas sete
interfaces em 25/10/2026 (tcc-cp6c), e a lista dele, com duas candidatas
fora do critério, se corrige na subseção "Lit: a lista corrigida". Pela
mesma regra, ganhavam biblioteca o
Angular com *signals*, os *Signal Forms* do `@angular/forms`, e o WPF, o
CommunityToolkit.Mvvm. Ficavam com a API da plataforma o Lit, em que
nenhuma candidata somava a maioria; as Views e o Compose, porque o Maven
não publica contagem; e o Windows Forms, em que a maioria das candidatas
compatíveis são 177 downloads em seis semanas. No .NET e no Kotlin, os
validadores de objetos que a regra deixa fora são o FluentValidation e o
Konform; sem contagem pública, vale a API da plataforma.

Janelas, além da do npm:

- **NuGet**: as seis semanas que o nuget.org publica por pacote
  (`https://www.nuget.org/stats/reports/packages/<id>?groupby=Version`),
  relatórios atualizados em 12/10/2026 por volta das 20h UTC; o nuget.org
  não diz as datas exatas da janela. O total desde a publicação, da busca
  (`azuresearch-usnc.nuget.org/query`), vai como contexto.
- **Maven**: sem contagem pública de downloads (o Maven Central só mostra
  as estatísticas ao publicador); como contexto, os dependentes publicados
  no deps.dev e as estrelas no GitHub.

| Tecnologia | Biblioteca e versão (publicação) | Medida | Janela | Fonte |
|---|---|---|---|---|
| Lit | API de validação de restrições da plataforma, como no Web Component; Lit 3.3.3 (14/05/2026) | sem maioria: a líder, `@vaadin/hilla-lit-form`, tem 28,5% | npm, 12/09/2026 a 11/10/2026 | api.npmjs.org |
| Angular com *signals* | `@angular/forms` 22.2.0 (23/09/2026), a mesma do `@angular/core` então em `implementacoes/`, com os *Signal Forms* (`form()` de `@angular/forms/signals`) | 23.793.794 downloads, 95,9% das candidatas; a API escolhida pelo ADR 0031, porque a medida não separa as APIs do pacote | npm, 12/09/2026 a 11/10/2026 | api.npmjs.org; `types/_structure-chunk.d.ts` do pacote, `@publicApi 22.0` |
| Views | API da plataforma: o erro no campo do Material Components (`TextInputLayout.setError`), já em `libs.versions.toml` (`material` 1.14.0) | sem contagem pública | — | developer.android.com, `TextInputLayout` (12/10/2026) |
| Compose | API da plataforma: `isError` e `supportingText` do `TextField` do Material 3, do BOM 2026.09.00 de `libs.versions.toml` | sem contagem pública | — | `androidx/androidx`, `material3/.../TextField.kt` (ramo `androidx-main`, 12/10/2026) |
| Windows Forms | API da plataforma: `ErrorProvider` e o evento `Validating` | a maioria das candidatas compatíveis são 177 downloads, sem ecossistema (seção "NuGet") | NuGet, seis semanas até 12/10/2026 | learn.microsoft.com, `ErrorProvider` (12/10/2026); `dotnet/winforms`, `ErrorProvider.cs` |
| WPF | `CommunityToolkit.Mvvm` 8.4.2 (25/03/2026), com o `ObservableValidator` (`INotifyDataErrorInfo`) | 3.329.052 downloads, 98,6% das candidatas | NuGet, seis semanas até 12/10/2026 | nuget.org/stats; learn.microsoft.com, *ObservableValidator* (12/10/2026) |

A versão do WPF entraria no `.csproj` dele. A plataforma não ganharia
dependência nova no Android, e no Lit a API é a do navegador.

### npm: Lit e Angular

Janela de 12/09/2026 a 11/10/2026; versão `latest` e data dela no
registro em 12/10/2026. A fração é sobre a soma das candidatas da
tecnologia.

| Tecnologia | Pacote | Versão (data) | Downloads | Fração |
|---|---|---|---|---|
| Lit | `@vaadin/hilla-lit-form` (presa ao *backend* do Vaadin Hilla) | 25.2.12 (12/10/2026) | 39.293 | 28,5% |
| Lit | `@open-wc/form-control` | 1.0.0 (02/10/2023) | 37.294 | 27,0% |
| Lit | `@lion/ui` (biblioteca de componentes inteira) | 0.22.0 (12/10/2026) | 31.703 | 23,0% |
| Lit | `@lion/form-core` | 0.18.3 (08/09/2022) | 19.954 | 14,5% |
| Lit | `@tanstack/lit-form` | 1.25.5 (11/08/2026) | 9.823 | 7,1% |
| Angular | `@angular/forms` | 22.2.2 (08/10/2026) | 23.793.794 | 95,9% |
| Angular | `@ngx-formly/core` | 9.0.0 (07/10/2026) | 976.284 | 3,9% |
| Angular | `@ngneat/reactive-forms` | 5.0.2 (04/12/2022) | 30.152 | 0,1% |
| Angular | `@tanstack/angular-form` | 1.33.5 (11/08/2026) | 13.409 | 0,1% |
| Angular | `ngx-vest-forms` | 2.7.0 (06/05/2026) | 1.170 | 0,0% |

Downloads das tecnologias na mesma janela, para a escala:
`@angular/core` 27.227.175 (22.2.2); `lit` 31.952.129 (3.3.3).

### Lit: a lista corrigida

Conclusão (25/10/2026): duas das cinco candidatas do Lit medidas em
12/10/2026 estão fora do critério da regra, a biblioteca que guarda o
estado do formulário ou mostra o erro no campo, e saem da lista; com a
regra I, a maioria dos downloads depois do filtro de manutenção, que o
autor decidiu em 25/10/2026 e que conta a depreciação dita na
documentação (`medida-das-bibliotecas.md`, seção "O filtro de
depreciação e manutenção"), sobra só o `@tanstack/lit-form`. Se o Lit
segue essa medida, ou o Web Component, como o Web Component com
*signals*, é decisão do ADR 0031, ainda não tomada.

Saem da lista:

- o `@open-wc/form-control` ("Base class for creating form-participating
  custom elements", no registro): serve para escrever um controle de
  formulário, o elemento personalizado que participa do `<form>` pelo
  `ElementInternals` (o FACE), e não para coordenar o estado e os erros
  de um formulário; pelo mesmo motivo fica fora o `@lit-labs/forms`
  0.1.0 (23/12/2025), dos *mixins* para escrever esse controle no Lit,
  com 25 downloads na janela;
- o `@lion/ui` 0.25.0 (19/10/2026), biblioteca de componentes inteira,
  como as coleções de *hooks* que o ADR 0031 tira do Placar ao Vivo: os
  downloads vêm dos outros componentes; o *form-core* do Lion, sem
  versão própria desde 08/09/2022, continua dentro dele, em
  `components/form-core`.

Ficam três, na janela do ADR, de 12/09/2026 a 11/10/2026, com a fração
sobre as que ficam em cada coluna:

| Candidata | Downloads | Sem filtro | Sem a de 24 meses | Regra I |
|---|---|---|---|---|
| `@vaadin/hilla-lit-form` 25.2.13 (21/10/2026) | 39.293 | 56,9% | 80,0% | sai: "Hilla with Lit is deprecated and is removed in Vaadin 26" (vaadin.com/docs, Form Binding Reference, lida em 25/10/2026) |
| `@lion/form-core` 0.18.3 (08/09/2022) | 19.954 | 28,9% | sai (24m) | sai (24m) |
| `@tanstack/lit-form` 1.25.5 (11/08/2026) | 9.823 | 14,2% | 20,0% | 100% (candidata única) |

O Hilla prende o formulário ao *backend*: os modelos que o `Binder`
recebe são gerados de classes Java ("The model classes aren't intended
to be instantiated manually", mesma página). Os dados de 25/10/2026
estão em `tmp/pesquisas/2026-10-25-formulario-no-lit/` (fora do git).

### NuGet

Seis semanas até 12/10/2026.

| Tecnologia | Pacote | Versão | Seis semanas | Total desde a publicação | Fração |
|---|---|---|---|---|---|
| WPF | `CommunityToolkit.Mvvm` | 8.4.2 (25/03/2026) | 3.329.052 | 29.287.276 | 98,6% |
| WPF | `ReactiveUI.Validation` | 8.1.0 | 27.015 | 820.876 | 0,8% |
| WPF | `MvvmValidation` | 3.1.2 | 12.011 | 585.639 | 0,4% |
| WPF | `Validar.Fody` | 1.9.0 | 6.534 | 342.607 | 0,2% |
| Windows Forms | `EnterpriseLibrary.Validation.Integration.WinForms` | 6.0.1304 (26/04/2013), alvo só `.NETFramework4.5` | 3.436 | 115.969 | incompatível |
| Windows Forms | `Kimtoo.ValidationProvider` (vendido no Gumroad) | 1.0.8 (14/04/2022) | 177 | 30.140 | 70,5%, sem ecossistema (ADR 0031) |
| Windows Forms | `Tools.ControlValidation` | 1.0.6 (06/07/2015) | 74 | 12.284 | 29,5% |
| fora (valida objetos) | `FluentValidation` | 12.2.0 | 55.952.979 | 1.072.947.795 | — |

O `ObservableValidator` do CommunityToolkit.Mvvm implementa o
`INotifyDataErrorInfo`, que a ligação do WPF mostra no campo; o
`ErrorProvider` do Windows Forms só lê `IDataErrorInfo` (`dotnet/winforms`,
`ErrorProvider.cs`, ramo `main`, 12/10/2026), e por isso o toolkit não é
candidata ali. Das duas candidatas compatíveis que sobram, o
Kimtoo.ValidationProvider tem a maioria, mas com 177 downloads em seis
semanas, o que não indica ecossistema; o ADR 0031 declara o caso, e o
Windows Forms fica com a API da plataforma.

### Maven, Android

Sem contagem pública. Dependentes publicados no deps.dev (só pacotes do
Maven Central, não aplicativos) e repositório no GitHub, em 12/10/2026:

| Pacote | Tipo | Última versão | Dependentes (deps.dev) | GitHub |
|---|---|---|---|---|
| `io.konform:konform-jvm` | valida objetos | 0.11.1 (31/03/2025) | 110 (14 diretos) | `konform-kt/konform`, 822 estrelas, *push* em 08/10/2026 |
| `com.mobsandgeeks:android-saripaar` | anotações nos campos das Views | 2.0.3 (18/09/2015) | 0 | `ragunathjawahar/android-saripaar`, 3.186 estrelas, *push* em 03/12/2020 |
| `org.valiktor:valiktor-core` | valida objetos | 0.12.0 | 18 (12 diretos) | `valiktor/valiktor`, 446 estrelas, *push* em 16/12/2021 |

### Ressalvas destas tecnologias

- **Pacote não é API.** O `@angular/forms` reúne os Reactive Forms, os
  *template-driven* e os *Signal Forms*; o CommunityToolkit.Mvvm conta
  também quem o usa sem validação.
- **Janela do NuGet.** São as seis semanas que o nuget.org publica, sem
  datas exatas; a do npm é fixa e se refaz pela mesma URL.

## Fontes

API de downloads do npm (`api.npmjs.org/downloads/point`) e registro npm
(`registry.npmjs.org`), consultados em 12/10/2026; busca do npm
(`registry.npmjs.org/-/v1/search`) para levantar as candidatas;
NUGET, relatórios por pacote (`nuget.org/stats/reports/packages`), busca
(`azuresearch-usnc.nuget.org/query`), *nuspec* e registro
(`api.nuget.org/v3`), 12/10/2026; deps.dev (`api.deps.dev/v3` e
`v3alpha`, dependentes) e `api.github.com`, 12/10/2026; README de
`fabian-hiller/modular-forms` (12/10/2026); MDN, *Constraint validation*
(12/10/2026); MICROSOFT, learn.microsoft.com, `ErrorProvider` e
*ObservableValidator* (12/10/2026); `dotnet/winforms`, `ErrorProvider.cs`;
ANDROID, developer.android.com, `TextInputLayout` (12/10/2026);
`androidx/androidx`, `TextField.kt` do Material 3; angular.dev,
*Forms* (12/10/2026); `@angular/forms` 22.2.0 instalado em
`implementacoes/node_modules` (12/10/2026; o Angular saiu do
repositório em 25/10/2026).

## Histórico

- 12/10/2026: criada como `docs/bibliotecas-de-formulario.md` com a
  medida da tcc-di3a, nas nove tecnologias de então, pelo npm, pelo
  NuGet e pelo Maven, com a regra do ADR 0031.
- 16/10/2026: veio para `docs/plataformas/`.
- 19/10/2026: a conclusão, a regra, a janela e a tabela por tecnologia
  passaram às quatro tecnologias da análise (ADR 0013), com a linha do
  Web Component com *signals*, que segue o Web Component por decisão
  (ADR 0031); as medidas do Lit, do Angular, do NuGet e do Maven, com as
  ressalvas que só valem para elas, foram sem mudança para a seção
  "Tecnologias fora da análise (medida de 12/10/2026)".
- 23/10/2026: a conclusão passou a dar como motivo de o Web Component
  com *signals* seguir o Web Component que o passo entre os dois, que
  já muda a ligação do estado com a tela e a orquestração (ADR 0013),
  não mude também a biblioteca; antes, dizia que o par continuaria
  diferindo só na ligação. A decisão ficou (decisão do autor).
- 25/10/2026: ganhou a seção "Medida de 25/10/2026: eixos a mais e
  janelas", com as mesmas candidatas medidas em três janelas e pelos
  eixos de `medida-das-bibliotecas.md`, e a frase da conclusão que
  aponta para ela; a regra, a janela e as tabelas de 12/10/2026 ficaram.
  Depois, no mesmo dia, a subseção "Busca de código e Google Trends" e
  os resultados do State of React na seção do React.
- 25/10/2026, depois: com o Lit de volta à análise, ganhou a subseção
  "Lit: a lista corrigida", que tira da lista de 12/10/2026 o
  `@open-wc/form-control` (controle de formulário) e o `@lion/ui`
  (biblioteca de componentes inteira) e mede as três que ficam pela
  regra I; a tabela de 12/10/2026 ficou como estava.
- 26/10/2026: a conclusão e a seção "Tecnologia → biblioteca e versão"
  passaram à regra do ADR 0031 de 25/10/2026 (o `final-form` no Web
  Component, no Lit e no Web Component com *signals*, o TanStack Form no
  Solid e no React); antes, a conclusão dava o `react-hook-form` ao
  React e a API da plataforma ao Web Component, pela medida de
  12/10/2026, que ficou nas tabelas.
- 08/11/2026: a medida foi refeita pelos mesmos scripts, e os números
  de 25/10/2026 passaram aos de 08/11/2026; os de 25/10/2026 estão em
  `scripts-da-medida/2026-10-25/tabelas.md`. Na janela nova, o
  `final-form` passou a ter a maioria do resíduo no Web Component (de
  49,3% a 53,2%), e a API da plataforma ficou só na janela do ADR; no
  Solid, a líder passou do TanStack Solid Form (47,0%) ao
  `@solid-primitives/form` (48,4%), ainda sem maioria; no jsDelivr do
  Web Component, a líder passou do `pristinejs` ao `just-validate`; no
  Google Trends, o `vest validation` passou a ter a maioria do grupo do
  Web Component em doze meses. As decisões de 25/10/2026 ficaram.
