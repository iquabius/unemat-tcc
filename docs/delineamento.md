# Delineamento: o que se controla, o que os pares isolam e o que fica sem controle

Referência. Diz, variável por variável, o que o delineamento do TCC
mantém fixo, o que um par de tecnologias isola e o que fica sem
controle, com a decisão de onde vem cada linha e a data em que foi
observada. Atualizada quando um fato muda: uma decisão nova, um par
implementado, uma tarefa fechada. O texto resume o que não se controla
nas limitações de `texto/intro.org`, no parágrafo que abre por "O
delineamento tem limitações".

**Conclusão (10/11/2026, revista em 21/11/2026, em 02/12/2026, em
05/12/2026 e em 08/12/2026).** O delineamento fixa a linguagem e o
modelo de computação (TypeScript, só na web), as quatro interfaces (sem
o Login com Quarentena desde 05/12/2026, ADR 0002) e a especificação de
cada uma, o domínio, as duas regras comuns (mensagens de status
anunciadas; limpeza ao sair da tela), a aparência, num `estilo.css`
comum fora da notação, e as dependências: cada implementação usa só o
que a tecnologia traz. O modelo de programação é a célula de dois eixos,
a propagação e a orquestração (ADR 0021), e cada passo do núcleo, que
constrói uma implementação a partir de outra, muda no máximo um modo
(ADR 0013). A avaliação lê as 26 implementações numa leitura só, como
código pronto (ADR 0029): as 16 por atribuição nas quatro interfaces, em
que os passos do Web Component ao Lit e do React ao Solid mudam a
propagação e o do Lit ao React é o passo de controle, e as 10 colunas
novas na Reserva de Passagem e no Placar ao Vivo, construídas pelos
cinco passos do ADR 0029, que levam o código até o declarativo nos dois
eixos; duas leituras sem código novo, com o React contra o Solid, fecham
o quadrado do React e do Solid nas três orquestrações. Até 06/12/2026, a
avaliação tinha rodadas e a mudança comparada (seção "Histórico"). Fora
do núcleo, nenhuma tecnologia se lê: o Cycle.js, o entorno até
10/11/2026, foi aos trabalhos futuros (ADR 0042). Ficam sem controle a
montagem nos passos do Web Component ao Lit e do Lit ao React, o modelo
de componente neste último, o avaliador, que é o autor, a origem das
implementações, geradas com agentes de IA, a representação de cada
célula por uma tecnologia, ou duas na de atribuição × re-renderização, o
realismo do Web Component sem biblioteca e o idioma de estilo de cada
ecossistema.

O termo segue Prodanov e Freitas (2013, p. 54, `prodanov2013`): o
*design* "pode ser traduzido como delineamento", que "refere-se ao
planejamento da pesquisa em sua dimensão mais ampla", incluindo "as
formas de controle das variáveis envolvidas". O texto não diz "desenho",
que se confunde com o desenho da tela (`GLOSSARY.md`, Delineamento).

## O que fica fixo

| Variável | Como se controla | De onde vem | Estado em 31/10/2026, salvo a data na célula |
|---|---|---|---|
| Linguagem e modelo de computação | TypeScript em modo `strict` em todas as tecnologias, só na web | ADRs 0001 e 0021; `GLOSSARY.md`, Modelo de computação | controlado |
| Especificação | as implementações de uma interface seguem o mesmo `spec.md` do OpenSpec, com os mesmos textos, regras e dados | ADRs 0002, 0013 e 0030; `interfaces-graficas/AGENTS.md` | controlado nas quatro interfaces, cada uma com o `spec.md` em `interfaces-graficas/openspec/specs/` (08/12/2026) |
| Teste de conformidade | as mesmas verificações, na mesma ordem, contra cada implementação, cada uma com o nome de um cenário da especificação, conferido por `npm run conferir-especificacao`; executado pelo `npm run conformidade` | `interfaces-graficas/AGENTS.md` | controlado; a exceção do *canvas* do Desenhador de Círculos, sem texto que o teste leia, saiu com ele em 09/11/2026 |
| Regras comuns | em todas as interfaces, as mensagens de status ficam numa região anunciada (`role="status"`, ou o papel implícito do `<output>` no Contador; WCAG 2.2, 4.1.3), e vale a limpeza ao sair da tela; o teste de conformidade confere as duas, a segunda contando no domínio as conexões, os relógios e as inscrições do Placar ao Vivo e as requisições e as inscrições da Reserva de Passagem | ADR 0029 | a região anunciada, nas quatro interfaces; a limpeza, conferida pelo teste na Reserva de Passagem e no Placar ao Vivo, e cumprida sem verificação no Contador e na Planilha, que nada abrem (ADR 0029, 06/12/2026) |
| Dependências | cada implementação usa só o que a tecnologia traz, sem bibliotecas além das que fazem parte dela: o RxJS nas implementações com RxJS | ADR 0029; `GLOSSARY.md`, Tecnologia | controlado |
| Domínio | as regras que não dependem da interface (datas, mensagens, servidores simulados, fontes de dados, a análise das fórmulas) ficam num domínio comum por interface; a propagação da Planilha fica em cada implementação; o Placar ao Vivo fala SSE em todas as implementações | ADRs 0002, 0010 e 0029 | controlado |
| Aparência e comportamento | capturas de cada cena, idênticas entre as tecnologias; o estilo e o *layout* estáticos ficam no `estilo.css` comum da interface, que a tela cita por classes, em *light DOM*, em todas as implementações, e só o valor que depende do estado entra na notação (até 09/11/2026, a posição do menu do Desenhador de Círculos) | ADR 0041 | controlado; nenhuma implementação chama `attachShadow`, e o Lit desenha no próprio elemento, pelo `createRenderRoot()` |
| Versões | fixadas no `package-lock.json`; o `solid-js` na 2.0 desde 03/12/2026 | `texto/comparacao.org`, nota `versoes`, com o Solid 2.0.4 desde 03/12/2026; `docs/achados-das-implementacoes.md`, entrada de 03/12/2026; ADR 0013 | controlado |
| DCs | as 14, percorridas em cada interface | ADR 0017 | controlado desde 11/10/2026 |
| Interfaces por tecnologia | o Web Component, o Lit, o React e o Solid implementam as quatro interfaces, por atribuição; as colunas novas, só a Reserva de Passagem e o Placar ao Vivo; o prazo só corta pela ordem fixada antes | ADRs 0013 e 0029 | 26 implementações nas pastas `nucleo/` das interfaces: 16 por atribuição, 4 em cada interface, e 10 colunas novas, 5 na Reserva de Passagem e 5 no Placar ao Vivo (contadas em 08/12/2026) |

## O que um passo isola

Cada passo do núcleo muda no máximo um modo de um eixo (ADRs 0013 e
0029). O passo é o jeito de construir a implementação, e não o que a
análise lê: cada uma entra inteira, como código pronto (ADR 0029).

| Passo | Onde | Muda | Fica igual | De onde vem |
|---|---|---|---|---|
| Web Component → Lit | as 16 por atribuição, nas quatro interfaces | a propagação, de manual a re-renderização, com a cópia dos mapas das fórmulas e dos valores, que o Web Component altera no lugar, na Planilha; com ela, parte da montagem (o *template* `html` e o `map`) | o modelo de componente (classe que estende `HTMLElement`) e a orquestração por atribuição | ADRs 0013 e 0021 |
| Lit → React | as 16 por atribuição, nas quatro interfaces | nenhum eixo: é o passo de controle, com a montagem do *template* ao JSX e o modelo de componente da classe à função | a célula (atribuição × re-renderização), a especificação, o domínio | ADR 0013 |
| React → Solid | as 16 por atribuição, nas quatro interfaces | a propagação, de re-renderização a granular | o JSX, num dialeto um pouco diferente, e a orquestração por atribuição | ADR 0013; [`plataformas/web.md`](plataformas/web.md#tecnologias-por-modelo-de-programação) |
| React → React com `useReducer` | colunas novas, na Reserva de Passagem e no Placar ao Vivo | a orquestração, de atribuição a mensagem | a propagação, os derivados no corpo | ADR 0029 |
| React com `useReducer` → React com RxJS | colunas novas, na Reserva de Passagem e no Placar ao Vivo | a orquestração, de mensagem a acumulação, o mesmo *reducer* no `scan` | os derivados no corpo | ADR 0029 |
| Solid → Solid com mensagem | colunas novas, na Reserva de Passagem e no Placar ao Vivo | a orquestração, de atribuição a mensagem, com o *reducer* que alimenta um *store* | a propagação granular | ADR 0029 |
| Solid com mensagem → Solid com RxJS | colunas novas, na Reserva de Passagem e no Placar ao Vivo | a orquestração, de mensagem a acumulação, o mesmo *reducer* no `scan` | a propagação granular | ADR 0029 |
| React com RxJS → React com derivados no RxJS | colunas novas, na Reserva de Passagem e no Placar ao Vivo | a propagação dos derivados, do corpo aos combinadores | a orquestração e a ligação com a tela | ADR 0029 |
| React com `useReducer` × Solid com mensagem | leitura sem código novo, na Reserva de Passagem e no Placar ao Vivo | a propagação, de re-renderização a granular | a orquestração por mensagem | ADR 0029 |
| React com RxJS × Solid com RxJS | leitura sem código novo, na Reserva de Passagem e no Placar ao Vivo | a propagação, de re-renderização a granular | a orquestração por acumulação | ADR 0029 |

Os pares de antes saíram da análise e estão nos trabalhos futuros da
conclusão: a cadeia de 25/10/2026 (Web Component → Web Component com
*signals* → Solid → React, com o Lit num ramo) passou ao núcleo e ao
entorno em 31/10/2026, e o Lit e o Solid subiram ao núcleo em 06/11/2026
(ADR 0013); Solid × Angular com *signals*, até
18/10/2026 (tcc-dpci); Views × Compose, no Android, e Swing × JavaFX em
código, no *desktop*, até 17/10/2026, com o que cada um acrescentava em
[`plataformas/android.md`](plataformas/android.md) e
[`plataformas/desktop.md`](plataformas/desktop.md).

## O que fica sem controle

| Variável | Por que não se controla | Onde o texto diz | Em aberto |
|---|---|---|---|
| Montagem nos passos Web Component → Lit e Lit → React, e modelo de componente neste último | o primeiro passo muda a propagação, com a cópia do estado na Planilha, e parte da montagem; o segundo, a montagem e o modelo de componente, sem mudar de célula; o sinal escrito mostra em que balde ele está (orquestração, propagação, montagem ou modelo de componente), e como o contraste nos dois passos e o lugar dão a causa, que pode discordar do lugar, está no ADR 0021 | os dois passos, no delineamento de `texto/comparacao.org` (seção "As tecnologias e os passos"); o primeiro, também nas limitações de `texto/intro.org` e de `texto/comparacao.org` (seção "As limitações") | ADR 0013 |
| Representantes por célula | uma tecnologia por célula no núcleo, salvo o Lit e o React na de atribuição × re-renderização; a conclusão generaliza a partir dela | limitações; `docs/paradigma-modelo-e-notacao.md`, seção "Unidade comparada e evidência: o TCC compara categorias" | ADR 0013 |
| Realismo do Web Component | a plataforma sem biblioteca é o extremo controlado, e não o representante do mercado: o jQuery, na mesma célula, é a terceira tecnologia web mais usada na pesquisa do Stack Overflow de 2025 (23,4% de quem respondeu à questão), mas não tem modelo de componente | delineamento de `texto/comparacao.org` (seção "As tecnologias e os passos") | ADR 0013 |
| Forma do React com RxJS | os derivados no corpo do componente, uma forma que a documentação da tecnologia não mostra, para que o passo seguinte mude só os derivados | delineamento | ADR 0029 |
| Imperativo contra granular com a mesma montagem | o Web Component com *signals*, que isolava esse passo, saiu em 31/10/2026 por ser uma construção rara nos programas reais (11 arquivos TypeScript na busca de código do GitHub em 17/10/2026 que juntava `extends HTMLElement`, `createEffect`, `createRoot` e `solid-js`); o passo React → Solid chega ao granular a partir da re-renderização | ainda não | ADR 0042 |
| Idioma de estilo do ecossistema | o estilo fica fora da notação em todas as tecnologias, e o que cada ecossistema usa não entra: no React, o Tailwind, os CSS Modules e o styled-components (State of React 2025, amostra autosselecionada); nos *widgets* empacotados, o `<style>` no *shadow root*; as DCs não veem a mistura de estilo e componente, nem as dependências ocultas do HTML com o CSS, e o código do React pode parecer pouco realista a quem é do ecossistema | ainda não: a separação entre a estrutura e o estilo por CSS, que no *desktop* o JavaFX faz nos componentes da interface e o Swing só no conteúdo em HTML (as documentações do OpenJFX e do `javax.swing.text.html.StyleSheet`, conferidas em 21/11/2026), e o lugar do estilo vão ao método e às limitações de `texto/intro.org` | ADR 0041; [`plataformas/web.md`](plataformas/web.md#onde-ficam-o-estilo-e-o-layout) |
| Avaliador | uma pessoa só, o autor, que construiu o que avalia, com familiaridade desigual, maior com o React | limitações (Hertzum e Jacobsen 2003, p. 183) e "A avaliação" (Dagit et al. 2006), em `texto/comparacao.org` | — |
| Origem das implementações | as atuais foram geradas com agentes de IA, em parte a partir de implementações que o autor escrevera antes no CodeSandbox, e não se sabe de quais | "Os controles e o teste de conformidade" de `texto/comparacao.org`, numa frase, desde 01/11/2026; a declaração completa, no apêndice `texto/latex/apendices/ia.tex` | `docs/processo/implementacoes-no-codesandbox.md` |
| Tamanho das interfaces | pequenas, num tamanho só: a rodada do código que cresce, que as fazia crescer por mudanças acrescentadas, saiu em 02/12/2026 (ADR 0029), e a análise não diz se a diferença se mantém quando o código cresce; o que só aparece em programa grande continua de fora | limitações | Stol e Fitzgerald (2018, p. 11:10), citados nas limitações de `texto/comparacao.org`, e Green e Blackwell (1998, p. 62), candidata (`docs/metodo-da-avaliacao.md`, seção "Programas de brinquedo: isolar uma escolha e o limite do tamanho") |
| Origem do *benchmark* de notação | três interfaces adaptam o 7GUIs (Contador, Reserva de Passagem, Planilha), e o Placar ao Vivo adapta Meijer (2012); o Login com Quarentena, que adaptava Berry e Serrano (2020), saiu em 05/12/2026 | limitações (Sim et al. 2003, p. 76) | ADR 0002 |

## O que cada par isola, DC a DC

Leitura de 12/10/2026, de dois pares que em 31/10/2026 passaram ao
entorno e em 06/11/2026 voltaram ao núcleo como passos (ADR 0013): Web
Component × Lit e React × Solid. A coluna Web
Component × Lit é a leitura de um protótipo de 12/10/2026, anterior às
implementações de agora.

Conclusão: Web Component × Lit e React × Solid pesam o mesmo número de
DCs, mas não isolam a mesma diferença. Sem o primeiro, os custos dos
*hooks* do React na orquestração da Busca iriam para a conta da
re-renderização; sem o segundo, o *template* e a API do Angular iriam
para a conta do modelo granular, e a Busca da segunda rodada ficaria sem
tecnologia granular. Nenhum par fora da web compensa nenhum dos dois.
Leitura de dois subagentes sobre o código de `casos/` em `2ef10bb` e
sobre um protótipo em Lit não executado
(`tmp/prototipos/2026-10-12-rascunho-lit/`, fora do git); as linhas
citadas não foram reconferidas. Em 17/10/2026 (tcc-z2jq), a espera de
300 ms saiu da Busca da primeira rodada, e com ela o `setTimeout` no
tratador do Web Component e o `useEffect` com o `pedido` do React, que a
tabela cita. A espera voltou no filtro dos jogos do Placar ao Vivo, na
mudança comparada da viscosidade, depois da saída da Busca em
09/11/2026 (ADR 0050), mas sem a diferença que esses trechos
mostravam: o React e o Solid, os dois lados que ficaram na mudança
depois que o Web Component saiu dela em 05/12/2026, agendavam a espera
com o `setTimeout` no tratador. O filtro saiu com a mudança comparada
em 06/12/2026 (ADR 0029).

| | Web Component × Lit | React × Solid |
|---|---|---|
| Fica igual | classe registrada como elemento, esqueleto da tela em HTML num texto e, na Busca, a orquestração (`setTimeout` no tratador) | o JSX, com o dialeto (`className` e `class`, `onChange` e `onInput`) |
| Muda | a ligação do estado com a tela: `validar()` e `mostrarErro` escritos à mão contra `render()` com `${}`; nas partes repetidas (Busca, Placar ao Vivo) e no painel que entra e sai da página (Placar ao Vivo), a montagem: `createElement` contra `map` e condicional no *template* | a coordenação: o componente reexecuta ou executa uma vez; dependências listadas ou rastreadas |
| DCs que só o par atribui | operações mentais difíceis, dependências ocultas, viscosidade | dependências ocultas, consistência, viscosidade continuam atribuíveis sem ele; proximidade de descrição, prolixidade, notação secundária e visibilidade deixam de ser |
| DCs em parte | nível de abstração, proximidade de descrição, expressividade de papel, propensão a erros, compromisso prematuro, visibilidade | nível de abstração, operações mentais difíceis, expressividade de papel, propensão a erros, compromisso prematuro |
| Sem o par | o `useEffect` com a lista de dependências e o truque do `pedido` contam contra a re-renderização | as armadilhas do Solid (o valor que congela, as *props* desestruturadas) somem, e o `$any` e o aborto do `resource` do Angular entram na coluna granular |

Viscosidade simulada, a espera de 300 ms na Busca, em trechos e linhas
acrescentadas e removidas: Web Component 5 trechos (+11/−2); Lit 4
(+5/−1), com o mesmo código de orquestração do Web Component; React, no
idioma do repositório (`useEffect` e `pedido`), 7 (+34/−22), e com
`useRef` para o *timer*, 4 (+6/−1); Solid 4, sem efeito dominó; Angular
com *signals* 4. Na Reserva de Passagem, o protótipo em Lit sai quase
linha a linha igual ao React, dentro de uma classe; por isso o Lit
entrou primeiro só na Busca e, depois, na Reserva de Passagem, como
interface base, e no Placar ao Vivo, onde o imperativo mais sofre na
orquestração (ADR 0013, 12/10/2026).

## Histórico

De 11/10/2026 a 06/12/2026, a avaliação teve rodadas: três até
02/12/2026, quando a do código que cresce saiu, e duas depois; o
delineamento em rodadas que o ADR 0029 trocou em 06/12/2026 pela leitura
só é o de 10/11/2026. Nele, a primeira rodada construía as
implementações por atribuição de cada interface, e as colunas novas
ficavam na rodada da refatoração, a terceira até 02/12/2026 e a segunda
depois. De 09/11/2026 a 05/12/2026, eram cinco interfaces, com o Login
com Quarentena, e de 10/11/2026 a 05/12/2026 as colunas novas iam ao
Login e ao Placar ao Vivo (ADR 0029); em 05/12/2026, o Login saiu, e a
Reserva de Passagem tomou o lugar dele nas colunas novas (ADR 0002). Na
forma de 05/12/2026, a mudança comparada era a volta empurrada pela ida
na Reserva de Passagem e o filtro dos jogos no Placar ao Vivo, sobre o
código do React e do Solid por atribuição e sobre cada coluna nova;
entrava na especificação como *delta spec* (ADR 0030), teve as 14
versões prontas em 05/12/2026 e saiu da análise em 06/12/2026 (ADRs 0029
e 0050).

Em 08/12/2026, a nota passou à leitura só.
