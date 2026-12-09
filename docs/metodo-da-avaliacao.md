# Método da avaliação: rótulo, DCs e tamanho das interfaces

Fontes. Reúne as fontes que sustentam como a metodologia da introdução
descreve a avaliação: o rótulo do método, o 7GUIs como origem de três
interfaces, as DCs, o limite das interfaces pequenas, o histórico das
rodadas e como aplicar as DCs a código, com o trecho e a página. O que
o delineamento controla está em `docs/delineamento.md`; a forma da
introdução, em `docs/bibliografia/escrita-da-introducao.md`.

**Conclusão.** Em 10/10/2026, quanto aos meios, o trabalho é uma
avaliação qualitativa, pelas DCs, de implementações de um mesmo conjunto
de interfaces, e não um estudo de caso (seção "O rótulo do método:
avaliação de um conjunto de interfaces, não estudo de caso"); o rótulo é
uma pergunta ao orientador numa nota de `texto/intro.org`. A avaliação é
analítica, feita por especialista (Blandford e Green 2008), como a de
Kiss (2014): o autor aplica as DCs ao código, dimensão a dimensão, sem
participantes (`GLOSSARY.md`, verbete Avaliação). Ela percorre as 14
DCs canônicas, e não um subconjunto escolhido antes (seção "As 14 DCs
canônicas"; ADR 0017); as oito de 09/10/2026, as seis de Kiss mais a
expressividade de papel e as operações mentais difíceis, deram lugar às
14 em 11/10/2026 (seção "Expressividade e operações mentais difíceis nas
fontes"). As interfaces pequenas isolam uma escolha de projeto, mas não
mostram o que só aparece em programa grande (seção "Programas de
brinquedo: isolar uma escolha e o limite do tamanho").

Em 06/12/2026, a análise passou a uma leitura só, sem rodadas (ADR
0029): na web, as 26 implementações do núcleo, as 16 com a orquestração
por atribuição, em quatro tecnologias (Web Component, Lit, React e
Solid) nas quatro interfaces, e as 10 colunas novas na Reserva de
Passagem e no Placar ao Vivo, se leem como código pronto, por
interface, e todas respondem à QP (ADR 0014). De 02/12/2026 a
06/12/2026, as 16 (ADRs 0002 e 0013; cinco interfaces e 20
implementações até 05/12/2026, quando o Login com Quarentena saiu) se
liam em duas rodadas: a primeira construía as quatro; a segunda mudava
só a forma do código da primeira, na Reserva de Passagem e no Placar ao
Vivo (até 05/12/2026, no Login com Quarentena e no Placar), em seis
passos por interface, cinco pela orquestração e um pela propagação dos
derivados (cinco desde 05/12/2026, quando o Web Component com Effect
saiu, quatro pela orquestração e um pela propagação), e respondia à
QP1.1 (ADR 0014). A descrição desta nota da antiga rodada da
refatoração, pela biblioteca que o ecossistema de cada tecnologia mais
usa, é de 29/10/2026, anterior à rodada pelo eixo da orquestração,
de 31/10/2026, e à leitura só, de 06/12/2026 (ADR 0029; seção "A
antiga rodada da refatoração e os trabalhos futuros").
A rodada do código que cresce,
com 12 mudanças de comportamento entre funcionalidades e requisitos de
combinação de fluxos de eventos, ficava entre as duas de 10/11/2026 a
02/12/2026; saiu da avaliação pelo prazo e vai aos trabalhos futuros, e
o código dela fica na tag v0.13. Nas passagens datadas de antes de
02/12/2026, a "segunda rodada" é a dela, e a "terceira", a da
refatoração. Antes,
em 11/10/2026, o autor decidiu avaliar em três rodadas e percorrer as 14
DCs; em 12/10/2026, trocou as interfaces e levou a segunda rodada, a do
código que cresce, às cinco de então, pela realidade de cada uma (seção
"*Benchmark* de notação e requisitos do código que cresce"). As fontes
estão nas seções de "Precedentes do desenho em rodadas e do crescimento
do código" a "*Benchmark* de notação e requisitos do código que
cresce", e as decisões, nos ADRs
0002, 0013, 0014, 0017, 0029 e 0050.
Em 13/10/2026, a seção "Como as fontes aplicaram as DCs a código,
e as armadilhas" juntou como as fontes aplicaram as DCs a código e as
armadilhas, que a skill `avaliacao-pelas-dcs` usa.

**Fontes centrais.** Para o rótulo, Sim, Easterbrook e Holt (2003,
`sim2003`), Runeson e Höst (2009, `runeson2009`) e Kitchenham (1996,
`kitchenham1996`); para as DCs, Green (1989, `green1989`), Green e Petre
(1996, `green1996d`), Blackwell et al. (2001, `blackwell2001`) e
Blackwell e Green (2003, `blackwell2003`); como precedentes, Kiss (2014,
`kiss2014`) e Mernik et al. (2009, `mernik2009`). Easterbrook et al.
(2008, `easterbrook2008`), sobre o tipo da pergunta, também é central e
ainda não tem trecho em nota: está na `annotation` e em
`texto/fontes/easterbrook2008.org`.

## O rótulo do método: avaliação de um conjunto de interfaces, não estudo de caso

Fontes lidas em 28/09/2026.

"*Benchmark*" só explica o conjunto de interfaces (Sim, Easterbrook e Holt
2003; Kiss 2014): fora de Sim et al., *benchmark* é medida objetiva
(Tichy 2014; Silva-Junior et al. 2023; DESMET). Runeson e Höst (2009)
sustentam por que não é estudo de caso, no lugar de `yin2001`. Em
10/10/2026, `sim2003`, `runeson2009` e `kitchenham1996` estão no
`refs.bib`, e os dois primeiros em `texto/intro.org`; das demais fontes
da tabela, só `blackwell2003`, `green1996d` e `kiss2014` estão no
`refs.bib`.

Em 14/10/2026, cada item do conjunto passou a se chamar interface, e o
conjunto, *benchmark* de notação, nome que Kiss (2014, p. 114) dá ao
repositório dele (`GLOSSARY.md`, verbetes Interface e *Benchmark* de
notação; linha de Kiss na tabela abaixo).

Em 12/11/2026, o rótulo voltou à discussão pela Tabela 5 de Stol e
Fitzgerald (2018, p. 11:13), que põe os estudos de *benchmarking* no
experimento de laboratório e o propósito exploratório no estudo de
campo. A pesquisa continua exploratória quanto aos objetivos, e os
meios passam a "avaliação analítica e qualitativa", com Blandford e
Green (2008) e Kiss (2014, p. 8). O experimento de laboratório não
cabe: a definição de Stol e Fitzgerald pede uma relação quantitativa
(p. 11:15), o experimento controlado pede uma hipótese a testar
(Easterbrook et al. 2008, p. 294), e o experimento qualitativo da
DESMET pede um grupo de usuários (Kitchenham 1996, p. 15). De Stol e
Fitzgerald, o texto usa o ambiente montado, nas limitações (p. 11:13),
e a separação entre a estratégia e o propósito, no delineamento
(p. 11:6). Desde 29/11/2026, o delineamento também diz que o ambiente se
parece com o do experimento de laboratório e que a avaliação não é um,
pela relação quantitativa da p. 11:15.

As fontes foram lidas no texto completo, salvo onde a tabela diz outra
coisa.

| Fonte | O que sustenta | Onde |
|---|---|---|
| SIM, S. E.; EASTERBROOK, S.; HOLT, R. C. *Using benchmarking to advance research: a challenge to software engineering*. ICSE 2003, p. 74-83. DOI 10.1109/icse.2003.1201189 | *Benchmark* é "um teste ou conjunto de testes usado para comparar o desempenho de ferramentas ou técnicas alternativas", com três componentes: comparação motivadora, amostra de tarefas ("representativa" das tarefas da prática, como substitutas) e medidas de desempenho, que "podem ser quantitativas ou qualitativas", feitas "por um computador ou por uma pessoa". Um conjunto de testes sem medida de desempenho é um proto-*benchmark*, às vezes chamado de "estudos de caso ou exemplares" | §3.2; a cópia do autor (cs.toronto.edu) e a do ResearchGate são o mesmo arquivo, sem a paginação dos anais (p. 74-83); a do IEEE (`acervo/sim2003-benchmarking.publicada.pdf`) também não a imprime, mas tem as dez páginas dos anais, e a p. 3 dela, com a *Task Sample*, é a p. 76 (conferido em 14/10/2026) |
| idem | **Ressalva a declarar nas limitações:** a teoria trata de *benchmarks* criados e usados por uma comunidade de pesquisa; os "criados por um único indivíduo ou laboratório e pouco usados" tendem a não ter o mesmo impacto. Em 09/11/2026, as cinco interfaces do TCC são de um só autor; três partem do 7GUIs, que tem implementações de terceiros, e duas não (ADR 0002) | §3.1 |
| STOL, K.-J.; FITZGERALD, B. *The ABC of software engineering research*. ACM TOSEM, v. 27, n. 3, art. 11, 2018. DOI 10.1145/3241743 | Estudos de *benchmarking* que comparam técnicas por critérios predefinidos pertencem à estratégia de experimento de laboratório, porque o pesquisador monta um ambiente artificial (*contrived*); limitações inerentes: contexto abstrato ou irreal e validade interna à custa da externa. Serve para enquadrar o delineamento e as limitações, não como rótulo: os autores pensam em dados quantitativos | p. 11:15 e Tabela 5, p. 11:13-14 (versão publicada; na aceita, p. 1:13 e 1:15-16) |
| RUNESON, P.; HÖST, M. *Guidelines for conducting and reporting case study research in software engineering*. Empirical Software Engineering, v. 14, n. 2, 2009. DOI 10.1007/s10664-008-9102-8 | As definições de estudo de caso que reúnem (Robson, Yin, Benbasat et al.) concordam em método empírico sobre fenômeno contemporâneo no seu contexto; estudos com "*toy programs*" ficam excluídos "por falta de contexto real" | p. 134 (§2.1) e p. 139 |
| KITCHENHAM, B. A. *Evaluating software engineering methods and tool, part 1: the evaluation context and evaluation methods*. ACM SIGSOFT Software Engineering Notes, v. 21, n. 1, p. 11-15, 1996. DOI 10.1145/381790.381795 | Na DESMET, toda avaliação é comparativa (p. 11). *Benchmarking* é rodar testes padronizados com ferramentas alternativas e medir o desempenho relativo; a escolha dos testes é subjetiva, as medidas costumam ser objetivas, e é mais útil quando a ferramenta "não exige perícia humana" (p. 14). Por esse critério, o TCC não é *benchmarking*. A avaliação qualitativa ou subjetiva (p. 12), característica por característica, é a *feature analysis*, que "pode ser feita por uma única pessoa" (p. 14); nessa forma é a triagem (*qualitative screening*): um só indivíduo escolhe as características e a escala e avalia, em geral com base na literatura sobre as ferramentas, e não no uso delas (p. 15). O TCC fica entre a triagem e o estudo de caso qualitativo, feito após o uso num projeto real (p. 15): o avaliador usa as notações, mas em interfaces pequenas | p. 11, 12, 14 e 15; partes 2 e 3 (v. 21, n. 2 e n. 4) tratam da escolha do método |
| TICHY, W. F. *Where's the science in software engineering?* Ubiquity, mar. 2014. DOI 10.1145/2590528.2590529 | *Benchmarks* "consistem de um ou mais problemas de amostra com uma métrica de sucesso" e podem ser testados "sem exigir participantes humanos" (p. 5): sentido objetivo, como a DESMET | p. 5 |
| SILVA-JUNIOR, D. et al. *A systematic mapping of the proposition of benchmarks in the software testing and debugging domain*. Software (MDPI), v. 2, n. 4, p. 447-475, 2023. DOI 10.3390/software2040021 | *Benchmark* como grupo de programas para comparar técnicas "*according to pre-established parameters*" (p. 447); cita a definição do IBM Dictionary of Computing, ponto de referência para aplicar medidas (p. 450). Sentido objetivo | p. 447 e 450 |
| CHARPENTIER, A. et al. *Raters' reliability in clone benchmarks construction*. Empirical Software Engineering, v. 22, n. 1, p. 235-258, 2017. DOI 10.1007/s10664-015-9419-z | *Benchmark* construído com julgamento humano: avaliadores sem conhecimento do código raramente concordam entre si e com o especialista, e seus juízos nem sempre se repetem (resumo). Sustenta a limitação do juízo de uma pessoa, não o rótulo | resumo (manuscrito do HAL, sem a paginação publicada) |
| DE SOUZA, C. S. et al. *Can inspection methods generate valid new knowledge in HCI?* International Journal of Human-Computer Studies, v. 68, p. 22-40, 2010. DOI 10.1016/j.ijhcs.2009.08.006 | Métodos de inspeção podem gerar conhecimento científico válido, sob condições (p. 22); a inspeção pode ser feita por um inspetor ou por um grupo, e a validação é por triangulação (p. 26); resultados qualitativos não se generalizam, mas a triangulação os torna amplamente aplicáveis (p. 38). Sustenta a triangulação como mitigação do avaliador único (tcc-y4q, item 2) | p. 22, 26 e 38 |
| BLACKWELL, A.; GREEN, T. (2003), `blackwell2003` | O arcabouço das DCs "*is not an analytic method*", e sim um conjunto de "*discussion tools*"; oferece avaliação *broad-brush* | p. 106 (versão publicada, conferida em 04/10/2026) |
| GREEN, T. R. G.; PETRE, M. (1996), JVLC 7, p. 131-174. DOI 10.1006/jvlc.1996.0009 | As DCs são uma "*broad-brush evaluation technique*"; precedente do delineamento (`docs/trabalhos-relacionados-e-lacuna.md`, seção "Precedentes internacionais do delineamento") | p. 131 (resumo) da versão publicada, conferida em 10/10/2026; p. 3 da pré-publicação |
| KISS, E. *Comparison of object-oriented and functional programming for GUI development*. Dissertação (mestrado), Leibniz Universität Hannover, 2014 (`kiss2014`) | Chama o método de "abordagem analítica" pelas DCs, em oposição a experimentos, "caros" e de resultado "estreito" (p. 8); compara implementações pela usabilidade do código, e não por tempo e memória, como num *benchmark* tradicional (p. 11). Chama cada item de *case study* (p. 11) e o repositório com as soluções de todos de *notational benchmark* ("*is structured in a way as to be a notational benchmark for languages and/or libraries/frameworks/toolkits with respect to GUI programming*", p. 114); na p. 104, o TodoMVC é o *notational benchmark* de um item só ("*a single and bigger one instead of a set of case studies*"). Daí o nome do conjunto, *benchmark* de notação (`GLOSSARY.md`) | p. 8, 11, 104 e 114 (estas duas conferidas em 14/10/2026, p. 110 e 120 do PDF); o PDF saiu do ar e está no Wayback Machine (captura de 06/05/2018) |

## O 7GUIs e as interfaces

- O 7GUIs saiu da dissertação (eugenkiss.github.io/7guis, página *More*,
  28/09/2026); na dissertação, as sete tarefas são os *case studies* do
  capítulo 3, escolhidos para refletir desafios "fundamentais" da
  programação de interfaces, simples e baseados em exemplos existentes
  (p. 11).
- Em 09/11/2026, três das cinco interfaces vêm do 7GUIs (ADR 0002): o
  Contador, o *Counter* (§3.3, p. 17), a base em que a primeira leitura
  registra o básico de cada tecnologia; a Reserva de Passagem, o *Flight
  Booker* (§3.5, p. 25) levado à passagem de ônibus; e a planilha, o
  *Cells* (§3.9, p. 49) em oito células numa coluna. O Login com
  Quarentena e o Placar ao Vivo não vêm do 7GUIs: o Login adapta Berry e
  Serrano (2020), e o Placar, Meijer (2012). Em 05/12/2026, o Login
  saiu, e ficaram quatro, três delas do 7GUIs. De 22/10/2026 a 09/11/2026,
  eram sete, com o Desenhador de Círculos (§3.8, p. 40), do 7GUIs, e a
  Busca com Sugestões, sem fonte única. De 19/10/2026 a 22/10/2026, o
  conversor de moedas, o *Temperature Converter* (§3.4, p. 21), ocupava
  o lugar do Contador; a coordenação nos dois sentidos dele passou ao
  campo do diâmetro do Desenhador de Círculos e, com a saída do
  Desenhador, à duração da viagem na Reserva de Passagem, na rodada do
  código que cresce, que saiu da avaliação em 02/12/2026 (ADR 0029). Até
  11/10/2026, três interfaces
  partiam do 7GUIs: o Contador, o *Counter* (§3.3, p. 17); o Formulário,
  do *Flight Booker*; e a Lista filtrável, com o filtro por prefixo do
  *Crud* (§3.7, p. 34); de 12/10/2026 a 19/10/2026, só o Formulário.
- Assincronia: o *Timer* (§3.6, p. 30) trata de concorrência entre o
  relógio e o usuário; nenhuma das sete do 7GUIs tem requisição com
  respostas fora de ordem e cancelamento, como o filtro dos jogos do
  Placar ao Vivo, a mudança comparada até 06/12/2026 (ADRs 0029 e
  0050; a Busca até 09/11/2026), e o próprio
  Kiss sugere trocar o *Timer* por uma interface assíncrona (p. 77, nota
  26).
- Estado compartilhado: o *Cells* (§3.9, p. 49) propaga alterações entre
  células; na planilha, a barra de fórmula lê e altera a célula
  selecionada junto com a grade (ADR 0002). Até 11/10/2026, o estado
  compartilhado vinha do Carrinho e, de 12/10/2026 a 19/10/2026, do
  Quadro de tarefas.
- Desfazer e controle de diálogo: o Desenhador de Círculos (§3.8, p. 40)
  trazia o desfazer e o refazer e o diálogo que ajusta o diâmetro do
  círculo escolhido; saiu do conjunto em 09/11/2026 (ADR 0002), e o
  desfazer não está nas exigências das quatro interfaces
  (`docs/exigencias-de-coordenacao.md`); antes dele, o desfazer estava no
  Carrinho e no Quadro.

## As DCs de Kiss e as 14 do TCC

O TCC percorre as 14 DCs canônicas desde 11/10/2026 (ADR 0017; seção
"As 14 DCs canônicas"), e Kiss, um subconjunto de seis (p. 12-14); até
11/10/2026, seis das oito DCs de `cases.org` eram as de Kiss. Kiss deixou
de fora compromisso prematuro, expressividade de papel, consistência,
operações mentais difíceis e notação secundária, que "provavelmente
teriam sido úteis" se as linguagens e os *toolkits* fossem "muito mais
diferentes"; e visibilidade, avaliação progressiva e provisoriedade,
que serviriam se o foco fosse o processo e as ferramentas (p. 15). Na
comparação principal dele, o ScalaFX "is a wrapper around JavaFX",
escolhido para que a comparação não fosse "dominated by unimportant toolkit differences"
(p. 11), e o Scala é "syntactically not too distant from Java" (p. 12).
Em 19/10/2026, a lista das dimensões de `cases.org` (depois do
comentário da linha 284) ainda é tradução de Kiss (p. 12-15) sem
atribuição impressa, só num comentário Org.

## Expressividade e operações mentais difíceis nas fontes

Lidas em 28/09/2026.

Conclusão: com as 14 DCs, desde 11/10/2026 (ADR 0017), nenhuma dimensão
fica de fora, e as fontes desta seção sustentam três pontos: percorrer
todas, porque a escolha prévia de um subconjunto pode atrapalhar
(Blackwell et al. 2001; Britton e Kutar 2001) e a omissão sem razão clara
parece escolha a dedo (Ledo et al. 2018); a vagueza da expressividade de
papel e das operações mentais difíceis (Green 2006); e o peso das duas na
compreensão, no mesmo domínio (Mernik et al. 2009). Em 19/10/2026, a
introdução cita Blackwell et al. (2001, p. 332) e Green (2006, p. 334)
nas limitações da metodologia. Até 11/10/2026, as mesmas fontes
justificavam as duas DCs que o TCC somava às seis de Kiss: a condição do
próprio Kiss (as cinco que ele deixou de fora serviriam se as notações
fossem muito mais diferentes, e as dele eram próximas de propósito), o
esforço mental que ele descreve nas bibliotecas reativas sem uma
dimensão para isso, e Mernik et al. (2009); compromisso prematuro,
consistência e notação secundária ficavam de fora com razões
declaradas, e o compromisso prematuro era a exclusão mais frágil.
Levantamento feito por quatro subagentes.

| Fonte | O que sustenta | Onde | Leitura |
|---|---|---|---|
| Kiss 2014 (`kiss2014`) | As cinco "would probably have been useful" se "the languages and toolkits were much more different"; o ScalaFX é "a wrapper around JavaFX"; o toolkit "played the most crucial role" | p. 15, 11, 56 | conferido |
| idem, cap. 4 (Scala.Rx, ReactFX, Elm) | Custo mental sem dimensão própria: "mental effort", "higher conceptual costs" (p. 97), "rethinking effort" (p. 98); a explicação do Elm "worsens the Abstraction Level drastically" (p. 87). "Restricted expressivity" (p. 98) é poder de expressão, não role-expressiveness | p. 87, 97, 98 | conferido |
| MERNIK, M. et al. INForum 2009 (`mernik2009`) | XAML (declarativo) × C# Forms (imperativo), 36 programadores: RE e HMO entre as mais influentes na compreensão; diferenças RE 0,296, HMO 0,105, imposed guess-ahead 0,146, consistency 0,028, secondary notation 0,018 | Tabela 6 | conferido |
| Green 1989 (`green1989`) | HMO não é questão da relação entre notação e ambiente | p. 11 da cópia | conferido |
| Green e Petre 1996 (`green1996d`) | HMO "at the notational level, not solely at the semantic level" (p. 150); RE = "what is this bit for?" (p. 158); HMO: "resort to fingers or pencilled annotation" (p. 138); compromisso prematuro vem do ambiente que "constrains the order" (p. 155), mas também da escolha de construção, "while should be changed to for" (p. 157); consistência é "guessability", avaliada por introspecção (p. 147); notação secundária é "idiosyncratic and private" (p. 159) | versão publicada (conferida em 04/10/2026) | conferido |
| Blackwell e Green 2003 (`blackwell2003`) | "not an analytic method" (p. 106, seção 1); aplica-se a todo artefato de informação, com destaque na programação visual (p. 112) | versão publicada (conferida em 04/10/2026) | conferido |
| Britton e Kutar 2001, PPIG 13 (`britton2001`) | Um perfil com só um subconjunto das DCs pode deixar de fora aspectos importantes; o perfil de compreensão incluía RE e HMO, mas também consistência e notação secundária. Citados pela escolha das duas na metodologia desde 04/10/2026 | p. 265 (resumo); p. 267 (p. 3 da cópia) | conferido |
| Blackwell et al. 2001 (`blackwell2001`) | Relata o mesmo estudo: "prior selection of a subset of CDs may be unhelpful" | p. 332 (p. 5 da cópia dos autores; conferida na versão publicada em 10/10/2026) | conferido |
| Ledo et al. 2018 (`ledo2018`) | Avaliações feitas pelos autores "may have an implicit bias"; omitir heurísticas sem razão clara parece "cherry picking" | p. 9 (o artigo ocupa p. 1-17) | conferido |
| Hertzum e Jacobsen 2003 (`hertzum2003`) | Efeito do avaliador: concordância entre dois avaliadores de 5% a 65% | resumo (pré-publicação) | conferido |
| Clarke e Becker 2003 (`clarke2003`) | Usa as DCs para avaliar uma API orientada a objetos: "using the Cognitive Dimensions framework to evaluate the usability of an object oriented (OO) application programming interface (API)", adaptado ao caso | p. 359 (resumo) | conferido |
| Sadowski e Kurniawan 2011 (`sadowski2011`) | Avalia recursos de linguagem (anotações atomic e yield) por avaliação heurística; das 11 heurísticas, "the first 7 started with the cognitive dimensions framework" | p. 10 | conferido |
| Green 2006 (`green2006`) | Vagueza das duas DCs: HMO melhor chamada "potentially-explosive mental processes"; HMO e RE "have always been poorly described". No `refs.bib` desde 04/10/2026, nas limitações da metodologia | p. 334 (p. 8 da pré-publicação) | conferido |
| Green 2006 | HMO cresce com o tamanho: "small examples are easy, even facile, but [...] the difficulty rises explosively as the examples increase in size" (04/10/2026). Pesa sobre a limitação das interfaces pequenas: as operações mentais difíceis podem aparecer menos nelas | p. 334 | conferido |
| Kutar, Britton e Wilson 2000 (`kutar2000`) | RE depende de quem escreve: "generally dependent on the way in which the specifier uses the notation" | p. ix da cópia | conferido |
| Green 2000 (`green2000`) | RE como leitura em planos: "how easily the code can be parsed into 'plans' or 'schemas'" | p. 5 da cópia | conferido |
| Borowski et al. 2022 (`borowski2022`) | Compromisso prematuro no estado de UIs: "introduced a premature commitment by requiring every concept to be reified as an interface element" | p. 4 da cópia | conferido |
| Bellingham et al. 2014 (`bellingham2014`) | Fluxo explícito reduz HMO: patching "reduces the hard mental operations [...] by making the signal flow clear" | p. 1 (resumo) | conferido |
| Hadhrawi et al. 2017 (`hadhrawi2017`) | Subconjuntos de DCs são comuns: 208 artigos focam uma dimensão só, e "more often, authors simply named specific dimensions as being relevant" | p. 8 da cópia | conferido |
| Dagit et al. 2006 (`dagit2006`) | Compromisso prematuro numa interface: o editor de jogadas obriga o técnico a fixar a formação antes do cenário, "This creates a premature commitment" | p. 8 da cópia | conferido |

Objeções que o texto enfrenta: a vagueza da expressividade de papel e
das operações mentais difíceis (Green 2006) e as quatro DCs que pesam no
ambiente de edição, lidas só pela face notacional (seção "As 14 DCs
canônicas"), ambas nas limitações. Até 11/10/2026, com as oito DCs, eram
a escolha prévia do subconjunto (Britton e Kutar; Ledo) e o compromisso
prematuro deixado de fora.

## Programas de brinquedo: isolar uma escolha e o limite do tamanho

Lidos em 08/10/2026.

Conclusão: o programa pequeno serve para isolar uma escolha de projeto e
comparar as versões (Green e Blackwell 1998), mas é artificial e não
mostra o que só aparece em programa grande (Stol e Fitzgerald 2018;
Runeson e Höst 2009), e fora do brinquedo o programa pede abstrações
acima dos conceitos da linguagem núcleo (Van Roy e Haridi 2004). Achados
na checagem adversarial da introdução, ao procurar "toy" nas fontes de
`acervo/`. Todos os trechos lidos no PDF pelo agente principal; a
página é a impressa.

| Fonte | Trecho | Onde | Uso |
|---|---|---|---|
| Green e Blackwell 1998 (tutorial, fora do `.bib`) | "Toy applications (widgets) have been used for several reasons: a single design choice can be isolated and its consequences compared in alternative versions; [...] exploring and analysing a full-scale application would take too long for class use." | p. 62 | método: interfaces pequenas isolam a notação (intro.org, §16 e §21); candidata depois da checagem de 08/10/2026 |
| Green e Blackwell 1998 | a parte 3 traz "interactive toy examples, designed to illustrate differences between design decisions and how one cognitive dimension can be traded against another" | p. 2 | idem |
| Stol e Fitzgerald 2018 (`stol2018`, citada nas limitações em 02/11/2026; seção "O rótulo do método: avaliação de um conjunto de interfaces, não estudo de caso") | a artificialidade situacional "refers to the elements of the experimental design, such as the subjects (e.g., the use of students) and tasks and settings (e.g., toy systems)" | p. 11:10 | limitações: "As tarefas são pequenas" (intro.org, §29); candidata |
| Runeson e Höst 2009 (`runeson2009`) | os estudos "range from very ambitious and well organized studies in the field, to small toy examples that claim to be case studies" | p. 132 | por que o trabalho não é estudo de caso |
| Runeson e Höst 2009 | "Studies on 'toy programs' or similarly are of course excluded due to its lack of real-life context." | p. 139 | idem; em 10/10/2026, fora de `texto/intro.org`, que cita Runeson e Höst só na p. 135 |
| Van Roy e Haridi 2004 (`vanroy2004`) | "This approach, defining new concepts and their proof rules, is the way to go for practical reasoning about stateful programs. Always staying at the kernel language level is much too verbose for all but toy programs." | p. 448 | abstração acima dos conceitos; o CTM chama aqui de "new concepts" as construções que na p. 38-40 são abstrações linguísticas (`docs/paradigma-modelo-e-notacao.md`, seção "Van Roy: conceito, paradigma, modelo") |
| Van Roy 2009 (`vanroy2009`) | "All but the smallest toy problems require different sets of concepts for different parts." | p. 10 | já citado em intro.org (§9) |

## Blackwell, Petre e Church 2019 (`blackwell2019`)

Lidas em 03/10/2026 só as partes sobre as DCs, a avaliação de notações e
os paradigmas (o artigo inteiro foi varrido pelo subagente). Página
impressa = página do PDF mais 51. Não falam de *callbacks*, eventos nem
PR (busca por "reactive", "callback" e "event-driven" sem resultado);
não usam "discussion tools", a expressão de Blackwell e Green (2003).

| Trecho | Onde | Leitura | Uso |
|---|---|---|---|
| "the first empirical studies emerged to compare procedural and declarative paradigms (Gilmore and Green, 1984)" | p. 53 | conferido | comparar paradigmas é tema antigo da área |
| Estudos comparativos "extending beyond the vogue for object-oriented programming to include logic and functional programming paradigms" | p. 54 | conferido | idem |
| Green et al. (1991) contra o "superlativism", "in favour of a 'match-mismatch' position that takes account of information accessibility for a given task" | p. 54 | conferido | nenhuma notação é melhor em tudo: base do "o que facilita e o que dificulta em cada problema" |
| Na fase da programação visual, a área "relied mainly on theories of pop psychology, folk wisdom, or personal subjective intuition" | p. 57 | conferido | contexto |
| Revisitar os experimentos "to counter the claims of 'superlativism' by those who imagined that any particular language or language feature would be universally superior" | p. 58 | conferido | origem das DCs |
| As DCs relacionam os recursos das ferramentas "to the particular kinds of tasks for which they were beneficial or not (with associated tradeoffs)"; Green e Petre (1996) "has become the most widely cited work in the field" | p. 58 | conferido | origem e alcance das DCs |
| O legado está na teoria de uso de notações e nos métodos "employed for formative and summative critique", embora a parte "cognitive" da teoria "is not nearly so relevant as the implicit theory of design that it embodies" | p. 58 | conferido | método: as DCs como crítica de projeto, não como teoria cognitiva |
| A psicologia da programação dá "'tools for thinking with', rather than a search for a universal language" (atribuído a Clarke) | p. 60 | conferido | método; ecoa "discussion tools" |
| "Clarke's application of Cognitive Dimensions of Notations to the design of languages (Clarke, 2006) and APIs (Stylos et al., 2001) at Microsoft" | p. 60 | conferido | precedente de DCs aplicadas a linguagens e APIs; o trecho não diz se houve usuários |
| O apelo por "randomised control trials" (Stefik e Hanenberg 2017) e o ceticismo (Lewis 2017) "about the appropriateness of underpinning a complex design process with this naive empiricism" | p. 60 | conferido | limitações: por que análise e não experimento, com as duas posições |

## O alcance das DCs

Trechos que saíram da introdução em 03/10/2026, guardados em
`docs/fundamentacao.md` até 15/10/2026.

| Fonte | Trecho | Onde | Leitura | Uso |
|---|---|---|---|---|
| Blackwell e Green 2003 (`blackwell2003`) | "Despite being applicable to all types of information artifacts, this framework has come to prominence [...] in visual programming languages and environments" | p. 112 | conferido; era a nota fn:infoArtifactis | fundamentação das DCs; saiu da introdução em 03/10/2026 |
| Blackwell 2026 (`blackwell2026`) | sítio de recursos sobre as DCs | — | — | saiu da nota fn:infoArtifactis em 03/10/2026 |

## Precedentes do desenho em rodadas e do crescimento do código

Lidas em 11/10/2026.

Conclusão: o desenho em rodadas, que o TCC usou até 06/12/2026, quando a
análise passou a uma leitura só (ADR 0029), tem precedente direto em
Kiss (2014), que avaliou em três rodadas e propôs, como trabalho
futuro, estender as interfaces com requisitos novos, que o TCC também
deixa aos trabalhos futuros desde 02/12/2026 (ADR 0029); e o teste de
viscosidade de Green e Petre (1996), a mesma mudança, preparada antes,
em cada versão, foi o precedente da mudança comparada, que saiu em
06/12/2026 (ADR 0050). Trechos conferidos no PDF; página impressa.

Desde 06/12/2026, a viscosidade se conta pela repetição no código
pronto, em quantos lugares uma mesma decisão aparece, e o efeito dominó
vai aos trabalhos futuros (ADR 0050). De 02/12/2026 a 06/12/2026, ela
comparava a mudança comparada, a volta empurrada pela ida na Reserva de
Passagem (até 05/12/2026, a quarentena no Login) e o filtro dos jogos
no Placar ao Vivo, só em duas notações: feita sobre o código da
primeira rodada, nas colunas de origem, e na coluna nova de cada passo
da segunda rodada (ADR 0050). A comparação em duas notações tinha o
desenho de Prechelt et al. (2001), Vokáč et al. (2004) e Ammerlaan et
al. (2015), a mesma tarefa de
manutenção em versões de comportamento igual, com as páginas no ADR
0050. De 09/11/2026 a 02/12/2026, ela comparava também dois tamanhos,
sobre o código da primeira rodada e sobre o da rodada do código que
cresce; Green e Petre (1996, p. 162) esperam o crescimento sem medi-lo,
e as buscas de 06/11/2026 não acharam, pelo título e pelo resumo, fonte
que faça a mesma mudança em dois tamanhos do mesmo programa.

| Fonte | Trecho | Onde | Uso |
|---|---|---|---|
| Kiss 2014 | método em rodadas: cap. 3, JavaFX × ScalaFX; cap. 4, "extending the solutions for the case studies in ScalaFX with Scala.Rx and ReactFX"; depois o Elm numa "selection of the case studies" | p. 3 | precedente das rodadas, que a análise teve até 06/12/2026 |
| Kiss 2014 | a lacuna da 2.ª rodada abre o capítulo dela: a FRP é jovem, e "not enough experience applying it to GUI programming has been gathered" | p. 58 | onde ficava a lacuna de cada rodada, até 06/12/2026 |
| Kiss 2014 | "The time unfortunately ran out for the other case studies" | p. 96 | risco das rodadas, que a avaliação teve até 06/12/2026: o prazo escolher as interfaces da rodada estreita; o ADR 0029 fixa antes da análise o que o prazo corta |
| Kiss 2014 | trabalho futuro: requisito assíncrono, animações, arrastar e soltar; "the difficulty lies in incorporating these additional aspects [...] without bloating them up too much"; tarefas maiores "would not be examined comprehensively in detail" | p. 103-104 | precedente da rodada do código que cresce e o limite dela; desde 02/12/2026, trabalho futuro também do TCC (ADR 0029) |
| Kiss 2014 | "none of them really tests such an asynchronous behavior which is a fair criticism"; propõe trocar o Timer | p. 77, nota 26 | a troca de interfaces; a Busca respondia a ela até 09/11/2026 (ADR 0002) |
| Kiss 2014 | "the toolkit in general played the most crucial role"; "A good toolkit can cover potential deficits in the paradigm and/or language"; o *toolkit* dominou Counter, Temperature Converter, Flight Booker e Timer, o paradigma o Circle Drawer | p. 56 | Kiss mede num tamanho dado, e o TCC também, desde 02/12/2026; acompanhar o crescimento fica aos trabalhos futuros (ADR 0029) |
| Kiss 2014 | os construtos especiais do *toolkit* "would probably not sustain more complex interactions" | p. 57 | hipótese da rodada do código que cresce, hoje nos trabalhos futuros |
| Kiss 2014 | EasyBind evitado, porque "we would have needed to introduce another library" | p. 55, nota 32 | controle das dependências (ADR 0013) |
| Kiss 2014 | interações "from sensors and remote internet services court for the GUI's attention" | p. 2-3 | requisito de combinação de fluxos de eventos |
| Green e Petre 1996 | "As a straw test of viscosity, we made the same change to each version"; a mudança foi preparada antes, para medir a edição | p. 162 | método da mudança comparada, até 06/12/2026 (ADR 0050) |
| Green e Petre 1996 | "if the programs were larger we would expect them to increase proportionately (i.e. to increase faster for LabVIEW; slower for Basic)" | p. 162 | a diferença que se amplia |
| Green e Petre 1996 | "Nobody can do big, hard problems in their heads [...] those are the ones where the effects of viscosity will be most apparent" | p. 161 | por que crescer o código, argumento da rodada que saiu em 02/12/2026 (ADR 0029) |
| Green e Petre 1996 | dependência oculta: "the dependency is not fully visible"; a planilha; o fluxo de dados "makes the dependencies visible but increases the viscosity" | p. 153-154 | por que não contar arestas; a troca com a viscosidade |
| Blackwell e Green 2003 | "A viscous system needs many user actions to accomplish one goal"; viscosidade de repetição e de efeito dominó, "where further actions are required to restore consistency" | p. 115 | a repetição, contada no código pronto desde 06/12/2026 e, até então, nos trechos da saída do `git diff` (ADR 0050) |
| Blackwell e Green 2003 | o redesenho que "would lower the viscosity but could readily introduce problems such as hidden dependencies" | p. 109 | a troca a observar nas colunas novas, lidas como código pronto desde 06/12/2026 (ADR 0029); até então, na rodada da refatoração, a terceira até 02/12/2026 e a segunda depois |
| Blackwell e Green 2003 | seis atividades: incrementação, transcrição, modificação, *design* exploratório, busca, compreensão exploratória (tabela 5.1) | p. 113 | desde 06/12/2026, a análise lê o código pronto (ADR 0029); até então, a primeira rodada lia, e as outras modificavam; de 02/12/2026 a 06/12/2026, a segunda, a da refatoração, modificava só na mudança comparada, com o passo sem atividade nomeada |
| Berry e Serrano 2020 | quarentena acrescentada ao login; em JavaScript, "Almost all the initial implementation components need to be modified and re-tested" | p. 539 | um requisito de combinação de fluxos de eventos acrescentado depois |

## A antiga rodada da refatoração e os trabalhos futuros

Achadas na busca de 27/10/2026, em três eixos (bibliotecas e APIs;
padrões de projeto e máquinas de estados; o *toolkit* e o ecossistema
web), e lidas em lote no Codex em 28/10/2026; os trechos abaixo foram
conferidos pelo agente no PDF em 28/10/2026 e 29/10/2026. As cópias
estão em `acervo/artigos/`, com a procedência em
`acervo/procedencia.tsv`, menos as de Ammerlaan et al. e de Myers,
Hudson e Pausch, na raiz de `acervo/`, e o livro de Ford et al., em
`acervo/livros/`.

Conclusão: a rodada da refatoração e a QP1.1 saíram da avaliação em
06/12/2026, e as colunas novas se leem como código pronto, com as outras
implementações (ADR 0029). Em 29/10/2026, a subpergunta da refatoração,
então a P1.2, de 01/12/2026 a 02/12/2026 a QP1.2 e de 02/12/2026 a
06/12/2026 a QP1.1 (ADR 0014), perguntava só pela biblioteca que o
ecossistema de cada tecnologia mais usa, e a introdução a justificava
pelo custo de adotar a solução pronta no lugar da própria abstração, com
Kiss (2014, p. 56), cujo trecho está em `texto/fontes/kiss2014.org`, e
Ammerlaan, Veninga e Zaidman (2015, p. 507), cujo trecho saiu de
`texto/fontes/ammerlaan2015.org` em 06/12/2026, com a frase da
introdução que o citava (ADR 0029, decisão do autor em 29/10/2026). Em
31/10/2026, a rodada da refatoração passou da biblioteca do ecossistema
ao eixo da orquestração, e a biblioteca foi também aos trabalhos futuros
(ADR 0029). A propagação teve dois passos até 06/11/2026, o do Web
Component com RxJS ao React com RxJS e o dos derivados, e desde então só
o dos derivados; desde 05/12/2026, quando o Web Component com Effect
saiu, são quatro passos pela orquestração e um pela propagação (ADR
0029). A máquina de estados tipada, a API nova da plataforma e os
padrões de projeto vão aos trabalhos futuros da conclusão; as fontes da
tabela sustentam ali os *statecharts*, sem a tipagem, e os padrões de
projeto, e a API nova da plataforma fica sem fonte na tabela. Nenhuma
das fontes mede a diferença entre modelos de programação depois de uma
refatoração, e nenhuma sustenta que a biblioteca oficial ajude mais que
a de terceiros ou que a biblioteca facilite a entrada de quem chega ao
projeto. O custo de manter a dependência e o tempo de aprender a
biblioteca ficam no custo da decisão, como o que a análise pela notação
não mede (ADR 0029).

| Fonte | Trecho | Onde | Uso |
|---|---|---|---|
| Ammerlaan, Veninga e Zaidman 2015 | uma pergunta só: "Is the productivity of developers influenced by code that is refactored for understandability when performing small coding tasks?"; cinco experimentos com 30 desenvolvedores, três a favor do código original, um do refatorado, um sem diferença | p. 504; preprint sem número impresso | a subpergunta da refatoração na introdução (P1.2 até 01/12/2026, QP1.2 até 02/12/2026, QP1.1 de 02/12/2026 a 06/12/2026); o terceiro experimento, o ContractProlongation, não é uma terceira pergunta |
| Vokáč et al. 2004 | "each design pattern tested has its own nature, so that it is not valid to characterize design patterns as useful or harmful in general" | p. 191 | padrões de projeto: o efeito depende do padrão |
| Prechelt et al. 2001 | "We found evidence of both cases, depending on the situation" (padrões mais flexíveis que o problema pede, úteis ou prejudiciais) | p. 1142 | padrões de projeto contra a solução mais simples |
| Ng et al. 2006 | "the time spent on using the refactoring approach is much shorter than that of using the direct approach even after including the duration of our refactoring process" | p. 9 do PDF, sem número impresso | refatorar para padrões uma GUI (o JHotDraw) antes de mudanças previstas |
| Krein et al. 2016 | "Our analysis of moderators (including developer experience and pattern knowledge) resolves the differences" | p. 1 do PDF, resumo | a experiência e o conhecimento do padrão moderam o efeito |
| Kistner e Nuernberger 2014 | "Separating our interface development from interaction logic has simplified the development of complex applications" | p. 7 do PDF, sem número impresso | *statecharts* em SCXML numa GUI de produção; relato, sem controle |
| Ferreira, Borges e Valente 2024 | "Replace HTML/JS code with third-party components", 1 ocorrência, e "Replace third-party component with own", 5, em commits de dez projetos React | tabela da p. 13 do manuscrito | a troca por biblioteca existe nos dois sentidos, e é rara |
| Ferreira, Borges e Valente 2022 | "a larger talent pool to draw from, a larger pool of supporting libraries in the ecosystem, more tutorials" (respondente RA26) | p. 9 do manuscrito | o lado de quem chega ao projeto, como percepção |
| Myers, Hudson e Pausch 2000 | "some techniques for achieving the power needed for high-ceiling systems seem to have the effect of raising the threshold" | p. 14 | abstração mais poderosa, aprendizado mais caro |
| Clarke 2005 | classes "at a higher level of abstraction that represented the task in the way that participants thought of it": a tarefa sem conclusão em duas horas coube em vinte minutos | p. 1, sem número impresso | as DCs aplicadas a uma API; relato |
| Stylos e Myers 2008 | "the dependencies between a class and a class that acts on it are effectively hidden by the tools and documentation" | p. 110 | dependência oculta criada pelo desenho da API |
| Ford et al. 2023 | "understanding suffers when you must call a Factory to get a proxy to a remote interface to a Thing" (p. 176); "Make sure the benefits outweigh the cost in updates, dependency management" (p. 177); "We prefer libraries because they introduce less coupling to your application" (p. 180) | p. do PDF, sem paginação impressa | o custo da abstração e da dependência, como opinião dos autores |

Os que citam Ammerlaan et al. e que a tarefa da subpergunta da
refatoração (tcc-wx05) lista,
como Sellitto et al. (2022), Palomba et al. (2017) e Ljung e
Gonzalez-Huerta (2022), foram lidos só pelo Codex, online, e não têm
cópia nem trecho conferido. A leitura em lote e a repriorização estão em
`tmp/pesquisas/2026-10-27-fontes-da-p12/` (fora do git).

## As 14 DCs canônicas

Levantadas em 11/10/2026.

Conclusão: o conjunto canônico tem 14 DCs, as 13 de Green e Petre (1996,
p. 138-139) mais a provisoriedade, do tutorial de 1998 (p. 11); o "13"
sobrevive em Green (2000, p. 3) e no "13 or so" do tutorial (p. 10), e
nenhuma fonte conta visibilidade e justaposição como duas. As fontes
primárias pedem todas, e não um subconjunto escolhido antes: "prior
selection of a subset of CDs may be unhelpful" (Blackwell et al. 2001,
p. 332, conferido); Blackwell e Green (2003, p. 107-108) mandam perguntar
por todas a cada passo. **Erro a corrigir:** `texto/cases.org:281` (em 19/10/2026) diz que
"os autores recomendam usar um subconjunto", frase de Kiss (2014, p. 12)
sem fonte primária; o mais próximo é um "CDs-lite" para iniciantes
(Blackwell et al. 2001, p. 336-337). Contagens conferidas; o resto por
subagente.

- Da notação: nível de abstração, proximidade de descrição, consistência,
  prolixidade, operações mentais difíceis, dependências ocultas,
  expressividade de papel (*role-expressiveness*, nome decidido em
  12/10/2026) e notação secundária.
- Do sistema, que o ambiente agrava ou protege: viscosidade (só o sistema
  inteiro é viscoso, Green e Blackwell 1998, p. 8) e propensão a erros
  (Blackwell e Green 2003, p. 116).
- Com peso no ambiente e face notacional citada: compromisso prematuro
  (a escolha de construção, Green e Petre 1996, p. 157), avaliação
  progressiva (a regra que impede executar código incompleto, p. 157),
  visibilidade (a dispersão do código, p. 162), provisoriedade (a marca de
  provisório na notação, Green et al. 2006, p. 332). Os próprios
  autores suspeitam que há uma zona cinzenta entre as dimensões da notação
  e as do ambiente ("the division is not clean", Green et al. 2006,
  p. 357).
- Candidatas propostas depois, todas declaradas candidatas: *creative
  ambiguity*, *specificity*, *detail in context*, *indexing*, *synopsie*,
  *free rides*, *lability*, *permissiveness* (Blackwell et al. 2001,
  p. 335-336); *penetrability* (Green et al. 2006, p. 336-337).

## Requisitos típicos de interface para o código que cresce

Pesquisa de 11/10/2026, com os números e as páginas reconferidos na
fonte em 25/10/2026.

Conclusão: literatura, repositórios e comunidades convergem nos
requisitos de combinação de fluxos de eventos da Busca: esperar a pausa, cancelar
a requisição em andamento, mostrar só a resposta mais recente, tratar
falha e nova tentativa e guardar respostas. A Busca saiu do conjunto em
09/11/2026, e a espera e o cancelamento passaram ao filtro dos jogos do
Placar ao Vivo (ADR 0002), que de 02/12/2026 a 06/12/2026 foi a
mudança comparada, feita sobre o código da primeira rodada e em cada
coluna nova da segunda, e saiu da análise com ela (ADRs 0029 e 0050).
O desfazer e o controle de
diálogo têm apoio na literatura e nos repositórios, e pouco nas
comunidades. A pesquisa foi de três subagentes; em 25/10/2026, cada
número se releu na fonte e cada página no PDF de `acervo/`.

A pesquisa escolhia os requisitos da rodada do código que cresce, que
saiu da avaliação em 02/12/2026 (ADR 0029); desde 06/12/2026, quando o
filtro saiu com a mudança comparada (ADR 0050), todos os requisitos
daqui servem aos trabalhos futuros da conclusão; até então, serviam
todos menos o filtro.

- Literatura: Meijer (2012, p. 71-73), *dictionary suggest* com
  `Throttle` e `Switch`; Kiss (2014, p. 77-78); Oney e Myers (2012,
  p. 231); controle de diálogo em Karagkasidis (2008, PDF p. 7) e Kiss
  (2014, p. 6, 40); arrastar e soltar em Maier et al. (2010, PDF p. 1) e
  Kiss (2014, p. 47, 103); desfazer em Kiss (2014, p. 56-57) e Myers
  (1994, p. 75).
- Repositórios (API do GitHub e do npm, 11/10/2026): o próprio 7GUIs admite
  que não trata assincronia (página "More"); Kiss (2018, "Towards a better
  GUI programming benchmark", Hackernoon, literatura cinzenta) lista API
  lenta e instável, atualização otimista, assistentes, paginação; TanStack
  Query (cancelamento, tentativas, deduplicação, paginação); React Hook
  Form ("Wizard Form / Funnel"); a *issue* de tipagem dos Reactive Forms do
  Angular ("Reactive forms are not strongly typed",
  angular/angular#13721, fechada em 02/06/2022), 1.189 reações, 953
  delas 👍, em 25/10/2026.
- Comunidades, em 25/10/2026: "State Management", 34,5% no State of JS
  2025 (3.461 dos 10.038 que responderam à pergunta das dificuldades com
  o JavaScript, atrás de "Code Architecture", 37,6%); "abortar Ajax" no
  jQuery, 2.006 votos no Stack Overflow ("Abort Ajax requests using
  jQuery"); 86,6% usam biblioteca de formulário (State of React 2025:
  13,4% dos 2.643 que responderam marcaram nenhuma); combobox/autocompletar,
  32,1% no State of HTML 2025 (1.249 dos 3.887 que responderam à pergunta
  dos elementos que faltam ao HTML); desfazer, no máximo 35 votos no Stack
  Overflow, na pergunta mais votada sobre implementar desfazer e refazer
  em JavaScript ("How to make a undo/redo function"). Os resultados da
  Devographics vêm do `page-data.json` de cada página, em
  `pageData.dataAPI` (`docs/plataformas/medida-das-bibliotecas.md`, seção
  "Os eixos", eixo 7), e os votos, da API do Stack Exchange.

## Vocabulário da comparação e o histórico dele

Levantado em 12/10/2026.

Conclusão: nenhuma fonte do TCC tem uma palavra só para "o resultado
mudou entre condições", e por isso o trabalho descreve, com particípios:
desde 06/12/2026, na linha de cada DC da tabela-síntese, a diferença de
propagação entre o React e o Solid, de um lado a outro do quadrado, fica
mantida, ampliada, reduzida, anulada, invertida ou surgida (ADR 0017).
Até 06/12/2026, a linha dizia o mesmo da diferença entre os modelos de
uma rodada a outra, e a célula dizia se a posição do modelo subia,
descia ou ficava igual (decisão do autor em 12/10/2026, com os nomes de
14/10/2026, ADR 0017), salvo na rodada da refatoração desde 07/11/2026:
nela, a linha já dizia a diferença de um lado a outro do quadrado, e a
célula comparava também a coluna a que cada passo chegava com a de que
ele partia (ADR 0017; decisão do autor em 07/11/2026). Os três primeiros
valores da lista original ("persiste, encolhe ou desaparece") são do
autor; "cresce", "se inverte" e "surge" foram acrescentados na
discussão, e nenhuma fonte define a lista.

Desde 06/12/2026, a viscosidade ocupa uma linha, a da repetição,
contada pelos lugares em que uma mesma decisão aparece no código
pronto, e o efeito dominó fica sem leitura e vai aos trabalhos futuros
(ADRs 0017 e 0050; decisão do autor de 06/12/2026). Até 06/12/2026, ela
levava dois rótulos, um por viscosidade de Blackwell e Green (2003,
p. 115), relatados em linhas separadas: a de repetição, contada na
saída do `git diff` da mudança comparada pelos trechos que repetem a
mesma edição, e não pelas linhas, e a de efeito dominó, lida no
registro das edições na ordem em que se fizeram, com a condição
que cada uma deixou falsa e o que a acusou, porque a saída do `git
diff` apaga a ordem e as duas podem andar em sentidos opostos (ADRs
0017 e 0050; decisões do autor em 07/11/2026, os dois rótulos, em
08/11/2026, as linhas separadas, e em 01/12/2026, a contagem pelos
trechos da mesma edição, com a edição que se repete para restaurar a
consistência contada nas duas).

Desde 06/12/2026, fica só a linha, que compara a diferença entre o
React e o Solid nos lados do quadrado com a mesma orquestração, por
atribuição, por mensagem e por acumulação (ADR 0017). De 07/11/2026 a
06/12/2026, na rodada da refatoração, a terceira até 02/12/2026 e a
segunda depois, a célula comparava também a coluna a que cada passo
chegava com a de que ele partia, que entrava com a posição que já
tinha (ADR 0017; decisão do autor em 07/11/2026).

De 07/11/2026 a 02/12/2026, os rótulos tinham duas bases: na rodada do
código que cresce, a primeira rodada, e, na da refatoração, a coluna de origem com a posição da do código que cresce,
para o rótulo não misturar o crescimento do código com a refatoração
do passo. Nas outras 13 DCs, a posição da rodada do código que cresce
saía da releitura da listagem final de cada implementação, o mesmo
objeto da primeira, e o movimento comparava as duas listagens, para o
rótulo não medir também a troca de objeto (ADR 0029; decisão do autor
em 09/11/2026, que repesou a de 07/11/2026).

- Nas fontes: "still holds" (Salvaneschi et al. 2014); "still true today"
  e "can cover potential deficits" (Kiss 2014, p. 56); "would probably not
  sustain" (p. 57); "made a difference" (p. 100); "increase
  proportionately" (Green e Petre 1996, p. 162); "grows with the
  complexity of the problem" (Berry e Serrano 2020, p. 535); "did not
  yield the same result" (Kutar et al. 2002). Nada para "se inverte".
- Fora: a interação cruzada e não cruzada da estatística nomeia "se
  inverte" e "cresce ou encolhe", mas a fonte achada é bioestatística de
  ensaio clínico com teste estatístico (Gail e Simon 1985), e fica de
  fora; "interação entre modelo e rodada", do método em rodadas que a
  análise teve até 06/12/2026, só entraria com fonte de
  experimentação em engenharia de software lida (candidatas não lidas:
  Wohlin et al. 2012; Juristo e Moreno 2001). "Convergência" e
  "divergência" colidem com os *reflexion models* (Murphy, Notkin e
  Sullivan 1995). A replicação em engenharia de software só tem
  "confirma", "confirma em parte" e "não confirma".

## *Benchmark* de notação e requisitos do código que cresce

Protótipos de 12/10/2026.

Conclusão: a rodada do código que cresce saiu da avaliação em
02/12/2026 e vai aos trabalhos futuros, com o código na tag v0.13 (ADR
0029); das mudanças dela, ficaram de 02/12/2026 a 06/12/2026 só a
volta empurrada pela ida na Reserva de Passagem e o filtro dos jogos no
Placar ao Vivo, como mudança comparada da viscosidade (até 05/12/2026,
a quarentena no Login com Quarentena no lugar da volta), e desde
06/12/2026 nenhuma fica na análise (ADR 0050). De 09/11/2026 a
02/12/2026, a rodada, então a
segunda, tinha as 12 mudanças do ADR 0029 nas cinco interfaces do ADR
0002: a lista de contadores e a
reordenação deles no Contador; a volta empurrada pela ida e a duração
da viagem na Reserva de Passagem; o "lembrar meu nome" e a quarentena
no Login com Quarentena; a reconexão, o bolão, a frequência de
atualização e o filtro dos jogos, com a espera de 300 ms, no Placar ao
Vivo; e a referência circular e o salvamento de cada célula na
planilha. De 22/10/2026 a 09/11/2026, eram 13, com a espera de 300 ms
e o *combobox* na Busca e o arrastar, o salvar e o campo do diâmetro no
Desenhador de Círculos; até 22/10/2026, 12, com a escolha da moeda no
conversor de moedas. A Reserva de Passagem perdeu o
assistente, a verificação do e-mail e as poltronas, e o Quadro de
tarefas saiu do conjunto. Os protótipos de 12/10/2026 sustentaram o
passo anterior: o conjunto de então deixava a orquestração de eventos só
na Busca, e o Contador e a Lista não traziam exigência própria;
protótipos em Web Component, React e Solid, medidos pelo mesmo critério
de linhas (montagem da tela, coordenação, ligação), sustentaram a troca
por Login com Quarentena, Quadro de tarefas e Dados ao Vivo e a escolha
de 11 requisitos da segunda rodada pela realidade de cada interface
(versão de 15/10/2026 do ADR 0029). Das medidas da tabela, a do Login
com Quarentena, a da limpeza ao sair da tela e a dos placares, do bolão
e da frequência tratam de regras e mudanças que seguem em 19/10/2026; as
outras ficam como registro, com o que saiu marcado na coluna Uso. A
interface que continua leva o nome de 19/10/2026, com o de então entre
parênteses. Medidas de subagentes, com `tsc` estrito e testes em
Playwright passando; os trechos de fonte com página foram conferidos por
eles e não reconferidos. Código e números em
`tmp/prototipos/2026-10-12-mergulho-tarefas/`,
`tmp/prototipos/2026-10-12-tarefas/` e `tmp/prototipos/2026-10-12-p2/`
(fora do git).

| Achado | Medida | Uso |
|---|---|---|
| Densidade de coordenação nas interfaces antigas (coordenação / total) | Busca 0,52; Reserva de Passagem (então Formulário) 0,29; Contador 0,24; Carrinho 0,22; Lista 0,12 | o Contador e a Lista saem (ADR 0002); o Contador volta em 22/10/2026 como a base, e não por uma exigência própria |
| Assistente da Reserva de Passagem (então Formulário), acréscimo em Web Component e React | montagem +22 e +25, coordenação +13 e +11, ligação +21 e +18; o React reindenta 67 linhas | a montagem é o maior balde, mas não domina; o assistente saiu da segunda rodada no ADR 0029 de 19/10/2026 |
| *Timer* do 7GUIs | coordenação de 6 a 9 linhas contra montagem de 15 e 16; a pausa da segunda rodada não separa React de Solid | descartado |
| Login com Quarentena (Berry e Serrano 2020, p. 534-539) | a quarentena custa +20 a +21 linhas nos três; a saída do `git diff` tem o mesmo tamanho, e muda o tipo: o Web Component repete, os declarativos acrescentam uma condição | desmente em parte "Almost all the initial implementation components need to be modified" (p. 539); a quarentena segue na segunda rodada de 19/10/2026 (ADR 0029) |
| Placar ao Vivo (então Dados ao Vivo, com as cotações de Meijer 2012, p. 66-67) | sem a limpeza, o vazamento é silencioso no Web Component e aparece na tela, ou nem ocorre, nos declarativos | a regra comum da limpeza ao sair da tela |
| Quadro com desfazer, contra o desfazer no Carrinho | +43/+79/+64 contra +36/+57/+50; no Carrinho, "Finalizar compra" teve de apagar o histórico; no Solid, guardar o próprio *store* no histórico falhou em 8 verificações | o Quadro entra no lugar do Carrinho; a diferença que Kiss aponta entre comando e cópia do estado some quando as transições ficam no domínio; o Quadro saiu do conjunto em 19/10/2026, e o desfazer passou ao Desenhador de Círculos (ADR 0002) |
| Carteira no Placar ao Vivo (então Dados ao Vivo) | +27/+23/+23; 10 linhas da primeira rodada mudam no Web Component, nenhuma no React e no Solid; nenhum *glitch* no sentido de Kiss (2014, p. 104) com a fonte por ativo | entrou na segunda rodada e foi trocada pelo bolão (linha seguinte) |
| Placares no lugar das cotações (Placar ao Vivo, então Dados ao Vivo; protótipos de 13/10/2026, `tmp/prototipos/2026-10-13-placar/`) | primeira rodada +5/+2/+4, sem mudar a coordenação; na base formatada pelo Prettier, o bolão custa +40/+29/+34 e a carteira +45/+33/+38; o bolão altera 9/2/3 linhas da primeira rodada, porque o palpite decide o destaque, e a carteira 7/0/1, em que a linha do Solid é só o import que o Prettier quebra; a frequência controlável é a mesma mudança nos dois domínios (+19/+14/+14) | o placar entra no lugar das cotações, e o bolão no da carteira (ADRs 0002 e 0029); o bolão e a frequência seguem na segunda rodada de 19/10/2026 |
| Atualização otimista no Quadro | +32/+51/+40 sobre a primeira rodada; o `useOptimistic` do React aplica as respostas na ordem em que chegam | entrou na segunda rodada e saiu com o Quadro em 19/10/2026 (ADRs 0002 e 0029); as regras da fila são do protótipo |
| Passageiros dinâmicos na Reserva de Passagem (então Formulário) | +55/+61/+61; uma armadilha de identidade diferente por notação, invisível ao `tsc` | fica fora (ADR 0029) |
| Filtro no Quadro | +25/+30/+24; não interfere no desfazer | fica fora (ADR 0029); o Quadro saiu do conjunto em 19/10/2026 (ADR 0002) |

Acessibilidade: desde 06/12/2026, só a regra comum das mensagens de
status vem da WCAG 2.2 (W3C, 12/12/2024), o critério 4.1.3, nas 26
implementações, e as colunas novas não mudam o comportamento (ADR
0029); de 02/12/2026 a 06/12/2026, era a regra da primeira rodada, e a
segunda não mudava o comportamento. De 09/11/2026 a
02/12/2026, vinham dela também os dois requisitos de acessibilidade da
rodada do código que cresce: 2.5.7 e o *listbox* reordenável do
WAI-ARIA APG na reordenação dos contadores e 2.2.2 na frequência de
atualização do Placar ao Vivo. De
19/10/2026 a 09/11/2026, o primeiro era 2.1.1 e o padrão *Combobox* do
APG na Busca, que saiu com ela. O terceiro de 12/10/2026, 2.4.3 e 3.3.1
no assistente com foco gerenciado da Reserva de Passagem (então
Formulário), saiu com o assistente. Nos protótipos, o foco foi o ponto
em que os declarativos voltam ao imperativo (`useRef` com `useEffect` no
React, `ref` com `createEffect` no Solid; `FocusRequester` com
`LaunchedEffect` no Compose, fora da análise pelo ADR 0001).

Demonstração: o capítulo 4 de Kiss (2014) não é só demonstração; avalia
Scala.Rx, ReactFX e Elm pelas mesmas dimensões do capítulo 3, o Elm em 4
das 7 tarefas (p. 80-96), e fecha com um veredito por dimensão (p. 97:
nível de abstração mais exigente, prolixidade e viscosidade "slightly
higher", dependências ocultas e propensão a erros "reduced"). Foi
considerado e recusado como molde para tirar tecnologias da análise
principal (ADR 0013).

## Como as fontes aplicaram as DCs a código, e as armadilhas

Lidas em 13/10/2026.

Conclusão: nenhuma fonte traz um protocolo para um especialista ler
código-fonte de interface gráfica dimensão por dimensão. O mais próximo
é Clarke (2004), que aplica as DCs a amostras de código de uma API, sem
usuários, com perguntas abertas por dimensão presas a um cenário; Kiss
(2014) dá o molde por interface (critério antes do código, dimensão a
dimensão, as versões lado a lado); Blackwell e Green (2003) dão os passos
e a regra de que nenhuma dimensão é boa ou má fora da atividade. O
procedimento da skill `avaliacao-pelas-dcs` (tcc-4a9) sai daqui, e as
armadilhas dela, das seções "Armadilhas declaradas pelas fontes" e
"Armadilhas do próprio trabalho". Levantamento de quatro subagentes;
todos os trechos da tabela foram conferidos no PDF pelo agente
principal, com a página impressa. Cópias em `acervo/`, fora do git:
as publicadas são `green1996d-cds-vpl.pdf` (JVLC, p. 131-174;
`green1996d-cds-vpl.preprint.pdf` é o manuscrito, com outra paginação)
e `blackwell2003-notational-systems.livro.pdf` (p. 103-133;
`blackwell2003-notational-systems.pdf` é o manuscrito).

### Procedimento

| Fonte | Trecho | Onde | Uso na skill |
|---|---|---|---|
| Blackwell e Green 2003 | os passos: "Get to know your system"; "Decide what the user will be doing with the notation"; "Choose some representative tasks"; para cada passo de cada tarefa, perguntar por todas as dimensões, o que gera "an observed profile"; comparar com o perfil ideal da atividade | p. 107-108 | o plano da leitura (passo 1) |
| idem | a avaliação "em poucas palavras": "classifying the intended activities, analyzing the cognitive dimensions, and deciding whether the requirements of the activities are met" | p. 112 | idem |
| idem | seis atividades (tabela 5.1); a busca é "hunting for a known target, such as where a function is called", e a compreensão exploratória, "discovering structure or algorithm" | p. 113 | as atividades da adequação, lidas no código pronto desde 06/12/2026 (ADRs 0014 e 0029); até então, a atividade da primeira rodada (busca e compreensão) e a das outras (modificação); de 02/12/2026 a 06/12/2026, a da mudança comparada da segunda, com o passo dela sem atividade nomeada |
| Green e Blackwell 1998 | a figura 19, "desirable profiles of dimensions for each of the types of user activity", cobre só seis dimensões e quatro atividades (transcrição, incrementação, modificação, exploração); na modificação, viscosidade e dependências ocultas "harmful", visibilidade "important" | p. 42 | não há perfil publicado para a busca nem para a compreensão exploratória: a adequação não tem perfil ideal a comparar nelas, e o critério é do trabalho (ADR 0014); até 06/12/2026, era a primeira rodada que não o tinha |
| Kiss 2014 | critério da boa solução fixado antes do código: "A good solution will have very minimal scaffolding" | p. 17 | a pergunta de cada exigência de coordenação, antes da leitura |
| idem | "this first evaluation is focused on the very basics", para que as seguintes "do not have to repeat these basic observations" | p. 18 | a primeira interface lida concentra o básico, que as seguintes não repetem: o Contador, que voltou em 22/10/2026 como primeira das sete (ADR 0002), depois de sair da análise em 12/10/2026 |
| idem | "We concentrate on the behavior related code as the layout and initialization code is in essence similar" | p. 22 | ler a coordenação; a montagem da tela só onde difere |
| idem | omite a dimensão "when there was nothing particularly worthwhile to mention" | p. 12 | "nenhum trecho achado", dito, e não omitido |
| idem | o "system" é "the amalgamation of paradigm, language, toolkit and IDE" | p. 12, nota 2 | atribuir cada achado a um dos quatro baldes do sinal escrito (orquestração, propagação, montagem da tela, modelo de componente), com a causa pela regra do ADR 0021, ou deixá-lo fora da notação |
| idem | "pretend to have a mostly ideal integration [...] to focus more on conceptual differences" | p. 62 | não fazer: o TCC registra a integração como ela é |
| idem | as dimensões deram "a stable platform for discussion" | p. 103 | método |
| Green e Petre 1996 | o teste de viscosidade: a mudança preparada antes e dada a "an experienced user the original program" com o resultado, medindo o tempo de edição | p. 162 | até 06/12/2026, a saída do `git diff` da mudança comparada, feita dos dois lados de cada comparação; desde então, a viscosidade se conta pela repetição no código pronto (ADR 0050) |
| Bayrak, Ocker e Vogel-Heuser 2017 | viscosidade de repetição medida como "the length of the minimal action sequence for a program modification"; a de efeito dominó "is harder to examine" | p. 467 | a viscosidade só na face de repetição, contada no código pronto desde 06/12/2026 (ADR 0050); até então, a contagem de trechos da saída do `git diff`, com a regra da menor saída que se achou no uso recomendado |
| Clarke 2004 (Dr. Dobb's, espelho sem paginação) | "You can use the framework to analyze a set of code samples before the API has even been implemented"; para o cenário, "we ask a set of questions for each dimension", como "When reading code that uses the API, is it easy to tell what each section of code does? Why?" | sem página | a pergunta de cada DC presa ao trecho, no guia |
| idem | o que interessa é "the comparison between what developers expect and what the API provides"; alguns achados "require a better understanding of what users expect" | sem página | limite da leitura sem usuários |
| Clarke e Becker 2003 | "We go through each of the dimensions and describe the major findings from the study in terms of these dimensions" | p. 365 | a revisão por DC; lá sobre dados de participantes gravados ("We videotape each participant", p. 365) |
| Sadowski e Kurniawan 2011 | cinco avaliadores, "a short lecture on heuristic evaluation" e uma planilha (p. 10); a escala de severidade de Nielsen descartada, porque os avaliadores "did not find the scale to be helpful" (p. 11) | p. 10-11 | a revisão registra apontamentos em texto, sem nota |
| Mernik et al. 2009 | os autores ligaram depois cada pergunta do questionário de compreensão às dimensões: "The next step was to connect cognitive dimensions with our questions" | p. 188 | o número por dimensão de Mernik não mede a dimensão (seção "Expressividade e operações mentais difíceis nas fontes") |

### A API como notação

Para a tarefa tcc-fua.

Clarke e Becker (2003, p. 359) adaptam as DCs a uma biblioteca de
classes e reescrevem cada dimensão como pergunta sobre a API (p. 364-365),
com duas novas, *Work-Step Unit* e *Working Framework*, porque "Many of
the results from the studies weren t easily described as being artifacts
of one or more of the cognitive dimensions" (p. 362); a lista "is
definitely not complete" (p. 365), e os nomes novos não têm dados além
de "a couple of random straw man polls" (p. 364). Clarke (2005, p. 2 do
PDF, sem paginação)
cria para cada persona "a profile that describes the ideal 'measurement'
of each dimension". Stylos, Clarke e Myers (2006, p. 137) registram que o
arcabouço "has previously been adapted to evaluate API usability" e
recusam um conjunto reduzido de dimensões como "too simplistic for our
purposes" (p. 138). Zimmerle e Gama (2025, p. 1508) tomam a premissa
numa frase, as DCs valem para "all sorts of notations including APIs",
mas medem por questionário de cinco dimensões agrupadas (p. 1513), em que
"higher values indicate better usability" (p. 1520). Narechania et al.
(2025, p. 7, pré-publicação) e Verma et al. (2026, p. 6 do PDF) fazem uma
autoavaliação ("self-assess") da própria biblioteca num subconjunto
escolhido para "comparing our work with existing tools".

Para a tcc-fua: as fontes da família Clarke tratam cada API como uma
notação com dimensões próprias, o que dá precedente à alternativa "uma
notação por tecnologia", recusada pelo ADR 0021; nenhuma delas avalia
*framework* de interface gráfica. Onde isso entra no texto é decisão do
autor. Blackwell, Petre e Church (2019, p. 60) citam "Clarke, 2006" para
linguagens e "Stylos et al., 2001" para APIs, mas a lista de referências
deles dá às duas o título de Clarke (2001), *Evaluating a new programming
language* (PPIG 13), e as p. 131-139 do PPIG 2006 são de Stylos, Clarke e
Myers: citar os originais. Clarke (2001), no questionário com usuários de
C#: "The questionnaire, by its very nature, is task neutral", e os dados
"cannot be viewed as a list of usability problems" (p. 6 do PDF; o
cabeçalho diz p. 275-289, e o PDF tem oito páginas).

Nenhuma das fontes lidas usa modelo de linguagem para aplicar as DCs.

### Armadilhas declaradas pelas fontes

| Armadilha | Trecho | Onde |
|---|---|---|
| ler a dimensão como boa ou má fora da atividade | "None of these dimensions is evaluative when considered on its own"; "Nothing in what follows is good or bad, except with reference to an activity" | Blackwell e Green 2003, p. 115 e 113 |
| idem | "how good a representation is depends on what you want to use it for" | Green e Petre 1996, p. 134 |
| tratar a lista como *checklist* ou métrica | "simply as a checklist"; "rough and sketchy evaluation" | Blackwell e Green 2003, p. 109 |
| idem | evita "overall difficulty measure" | Green e Blackwell 1998, p. 6 |
| atribuir à notação o que é do sistema | "only a system, comprising all three, can be viscous"; o risco de "analysing the wrong level of interaction" | Green e Blackwell 1998, p. 8 e 9 |
| esquecer o subdispositivo | as dimensões dos subdispositivos "must be analyzed separately" | Blackwell e Green 2003, p. 115 |
| operação mental difícil que é do problema, e não da notação | "the problematic mental operations must lie at the notational level"; o teste: "combining two or three of the offending objects" piora muito | Green e Petre 1996, p. 150 |
| confundir prolixidade com proximidade de descrição | a prolixidade "independently of closeness-of-mapping" | Green e Petre 1996, p. 148 |
| confundir visibilidade com dependência oculta | "Visibility measures the number of steps needed to make a given item visible, hidden dependencies describes whether relationships are manifest" | Green e Petre 1996, p. 162 |
| confiar na primeira impressão da viscosidade | o fluxo de dados parece pouco viscoso: "That is not so" | Green e Petre 1996, p. 161 |
| idem | a mudança de baixo nível dá "a misleading impression of low viscosity" | Green e Blackwell 1998, p. 12 |
| esperar a solução sem troca | "Fixing a problem with one dimension will usually entail a change in some other dimension" | Green e Petre 1996, p. 164 |
| concluir sem familiaridade ou sem evidência | a análise "requires close familiarity with the device or notation" | Green e Blackwell 1998, p. 46 |
| idem | a análise do Prograph é "purely speculative"; a consistência se avalia por "introspection" | Green e Petre 1996, p. 152 e 148 |
| tomar a expressividade de papel por poder de expressão | "restricted expressivity" é poder de expressão | Kiss 2014, p. 98 |
| idem | a expressividade de papel pede "a reasonable conjecture about cognitive representations" | Blackwell e Green 2003, p. 116 |
| escolher as dimensões por quem projetou o artefato | o questionário que filtra as dimensões é "particularly dangerous when the questionnaire designer is also the designer of the system" | Blackwell e Green 2003, p. 120 |
| atribuir ao modelo o que é da tecnologia | "Counter showed that tiny programs are dominated by the toolkit" | Kiss 2014, p. 56 |
| pesar as dimensões sem dizer o peso | a melhora "depends on which dimensions one places the most value" | Kiss 2014, p. 74 |
| contar o mesmo fato em várias dimensões | a lista do `createXBinding` "must be listed explicitly which makes them visible" nas dependências ocultas (p. 28) e é a "subtle repition of dependencies" da viscosidade (p. 29) | Kiss 2014, p. 28-29 |
| tomar o idioma de quem escreveu pelo da notação | a expressividade de papel é "generally dependent on the way in which the specifier uses the notation" | Kutar, Britton e Wilson 2000, p. ix da cópia (seção "Expressividade e operações mentais difíceis nas fontes") |
| a dimensão deixada de fora volta por outra porta | Kiss tira a consistência (p. 15) e depois julga o nível de abstração melhor porque a solução "is more consistent" | Kiss 2014, p. 76 |
| autoavaliação do próprio artefato | Narechania et al. e Verma et al. avaliam a própria biblioteca num subconjunto que eles escolhem | Narechania et al. 2025, p. 7; Verma et al. 2026, p. 6 do PDF |
| conclusão pela média de uma pergunta | "can be extremely risky" | Mernik et al. 2009, p. 187 |
| familiaridade desigual com as notações | "Uneven knowledge on both notations could have influence on comparison results" | Mernik et al. 2009, p. 184 |

### Armadilhas do próprio trabalho

Leitura do agente, sem fonte que as declare; a skill as lista como do
trabalho:

- atribuir a uma DC uma diferença sem sinal escrito (ADR 0021);
- atribuir ao modelo de programação uma escolha de projeto que qualquer
  tecnologia aceita, como o número de campos do estado: o contrato de
  responsabilidades a iguala antes da leitura (ADR 0048), e o que ele
  deixa diferente se declara;
- medir a interface especificada em vez da notação, como contar
  dependências que a especificação impõe a todas as tecnologias;
- misturar nas colunas novas (até 06/12/2026, na rodada da refatoração)
  o efeito da biblioteca (o RxJS e, até 05/12/2026, o Effect) com o do
  modelo de programação (de 29/10/2026 a 31/10/2026, quando a rodada da
  refatoração media a biblioteca do ecossistema, o ADR 0029 dizia que a
  conclusão dela se lia "nessa forma");
- tomar os comentários das implementações por notação secundária da
  tecnologia: são de quem implementou, e o código de
  `interfaces-graficas/` foi escrito com agentes (Co-Authored-By em quase
  todos os commits);
- ancoragem: o guia do agente que diz a conclusão antes da leitura do
  autor (decisão de 13/10/2026 na tcc-4a9, a pré-análise em duas etapas).

## Histórico

Veio de `docs/literatura.md` (índice até `ff620ad`), seções 9, 11, 13.2,
14.2 e 16, em 10/10/2026. Em 15/10/2026, a seção sobre a escrita da
introdução foi para `docs/escrita-da-introducao.md`, que passou a
`docs/bibliografia/` em 16/10/2026, e vieram de `docs/fundamentacao.md`
os trechos de Blackwell e Green da seção "O alcance das DCs".

De 28/09/2026 a 08/10/2026, a avaliação de um só avaliador, critério a
critério, se rotulava como a *feature analysis* da DESMET, na forma de
triagem (Kitchenham 1996); o rótulo saiu em 08/10/2026 (`GLOSSARY.md`,
verbete Avaliação), e `kitchenham1996` não está em `texto/intro.org` em
10/10/2026.

Errata de 29/09/2026: a seção "As DCs de Kiss e as oito do TCC" (desde
19/10/2026, "As DCs de Kiss e as 14 do TCC") dizia que "as notações do
TCC diferem mais que JavaFX e ScalaFX", sem fonte; a razão das duas DCs
a mais estava na seção "Expressividade e operações mentais difíceis nas
fontes".

Em 19/10/2026, a nota passou às decisões de 18/10/2026 e 19/10/2026: a
análise só na web, com quatro tecnologias nas sete interfaces, 28
implementações (ADRs 0002 e 0013), as 14 DCs (ADR 0017) e as 12
mudanças da segunda rodada (ADR 0029). Os trechos das fontes não
mudaram; mudou o que a nota afirmava sobre o conjunto de antes:

- o cabeçalho e a conclusão: quatro interfaces do 7GUIs, e não três, as
  14 DCs no lugar das "duas a mais" e o estado de 19/10/2026;
- a ressalva de Sim et al., na tabela do rótulo: sete interfaces, quatro
  do 7GUIs;
- a seção "O 7GUIs e as interfaces": as quatro adaptações no lugar do
  Contador, da Lista e do Carrinho;
- a seção das DCs de Kiss, com o título novo, e a conclusão e as
  objeções da seção "Expressividade e operações mentais difíceis nas
  fontes", que justificavam as oito DCs;
- a seção "*Benchmark* de notação e requisitos da segunda rodada": a
  conclusão passa às 12 mudanças, a tabela guarda as medidas dos
  protótipos com o que saiu marcado e os nomes novos da Reserva de
  Passagem e do Placar ao Vivo, e a acessibilidade perde o assistente;
- a primeira leitura, no procedimento: a nota ainda punha ali o
  Contador, que saíra da análise em 12/10/2026 (ADR 0002), e a
  interface que faz esse papel ficou por decidir.

Em 22/10/2026, o Contador voltou como primeira das sete interfaces, no
lugar do conversor de moedas, e a segunda rodada passou a 13 mudanças,
com a lista de contadores e o campo do diâmetro do Desenhador de Círculos (ADRs
0002 e 0029); "O 7GUIs e as interfaces", a conclusão do *benchmark* e a
linha da primeira leitura no procedimento mudaram com isso.

Em 25/10/2026, a seção "Requisitos típicos de interface para a segunda
rodada" teve cada número relido na fonte e cada página no PDF de
`acervo/`, e perdeu a ressalva de que os números de repositórios e
comunidades não tinham sido reconferidos. Dois mudaram, e um ganhou a
página:

- "State Management", no State of JS 2025, de 34,3% a 34,5%: os dados
  publicados mudaram entre a captura de 05/07/2026 e a cópia de
  25/10/2026, e a página não diz por quê. As capturas do
  `page-data.json` da página *Usage* no Internet Archive de 03/02/2026 e
  05/07/2026 trazem 3.490 de 10.171 (34,31%), o valor que a nota
  registrou em 12/10/2026, sem cópia dessa data, e o arquivo de
  25/10/2026, 3.461 de 10.038 (34,48%); a ordem das dificuldades é a
  mesma, e o valor de 2024 (31,0%) não mudou;
- Meijer (2012), de p. 72 a p. 71-73: o *dictionary suggest* se
  apresenta no fim da p. 71, o `Switch` e o `Throttle` se explicam na
  p. 72, e a consulta final com os dois está na p. 73;
- Maier et al. (2010) ganhou a página do PDF em que o exemplo do
  arrastar começa.

Os outros conferem: 1.189 reações na *issue* do Angular, 2.006 votos,
86,6%, 32,1% e 35 votos, e as páginas de Kiss (2014), Oney e Myers
(2012), Karagkasidis (2008) e Myers (1994). Os arquivos baixados estão
em `tmp/pesquisas/2026-10-25-requisitos-tipicos/` (fora do git).

Em 26/10/2026, o parágrafo do estado da análise passou às decisões de
25/10/2026: cinco tecnologias, com o Lit num ramo do Web Component, 35
implementações (ADR 0013), 13 mudanças na segunda rodada e a terceira
em quatro vertentes, na Reserva de Passagem, no Placar ao Vivo e no
Desenhador de Círculos (ADR 0029). Antes, dizia o estado de 19/10/2026.

Em 29/10/2026, a terceira rodada passou a só a vertente do ecossistema,
na Reserva de Passagem e no Placar ao Vivo (ADR 0029), e o parágrafo do
estado da análise mudou com ela. Entrou a seção "A terceira rodada e os
trabalhos futuros", com as fontes da busca de 27/10/2026 que a P1.2 não
cita e que a conclusão pode usar.

Em 10/11/2026, a nota passou às cinco interfaces de 09/11/2026, sem a
Busca com Sugestões e o Desenhador de Círculos (ADR 0002), e às rodadas
do ADR 0029 de 10/11/2026: o parágrafo do estado da análise, a ressalva
de Sim et al. na tabela do rótulo, a seção "O 7GUIs e as interfaces", a
conclusão de "Requisitos típicos de interface para a segunda rodada", a
conclusão e a acessibilidade de "*Benchmark* de notação e requisitos da
segunda rodada" e a linha da nota 26 de Kiss. As tabelas dos protótipos
e as entradas deste histórico ficam como estavam.

Em 02/12/2026, a nota passou às duas rodadas do ADR 0029, com a rodada
do código que cresce fora da avaliação, à QP1.1 do ADR 0014, que é a
subpergunta da refatoração, e à viscosidade só entre duas notações (ADR
0050). Três seções mudaram de título: "A terceira rodada e os trabalhos
futuros" passou a "A rodada da refatoração e os trabalhos futuros",
"Requisitos típicos de interface para a segunda rodada" a "Requisitos
típicos de interface para o código que cresce", e "*Benchmark* de
notação e requisitos da segunda rodada" a "*Benchmark* de notação e
requisitos do código que cresce". As duas últimas ficam como registro
das fontes e dos protótipos da rodada que saiu, que servem aos
trabalhos futuros. Mudaram o parágrafo do estado da análise, a
conclusão de "Rodadas e crescimento do código" e os usos da tabela
dela, a conclusão de "A rodada da refatoração e os trabalhos futuros",
as bases dos rótulos em "O que muda entre rodadas: vocabulário", as
conclusões e a acessibilidade das duas seções do código que cresce, a
atividade de cada rodada no procedimento e a armadilha da biblioteca.
As tabelas dos protótipos e as entradas anteriores deste histórico
ficam como estavam, e nelas a "segunda rodada" é a do código que
cresce, e a "terceira", a da refatoração.

Em 05/12/2026, a Reserva de Passagem passou ao lugar do Login com
Quarentena na segunda rodada, e a volta empurrada pela ida, ao da
quarentena na mudança comparada (ADRs 0029 e 0050). Mudaram o parágrafo
do estado da análise, o da viscosidade e a conclusão de "*Benchmark* de
notação e requisitos do código que cresce"; as tabelas dos protótipos
ficam como estavam.

Em 05/12/2026, o Login com Quarentena saiu do delineamento (ADR
0002): a primeira rodada passou a quatro interfaces e 16
implementações. Mudaram o parágrafo do estado da análise, a origem
das interfaces e o desfazer fora das exigências; as tabelas dos
protótipos e as entradas anteriores deste histórico, que contam o
Login, ficam como estavam.

Em 07/12/2026, a nota passou à leitura só, sem rodadas nem mudança
comparada (ADR 0029), e à viscosidade pela repetição no código pronto
(ADR 0050), ambas de 06/12/2026: as passagens do desenho em rodadas
ficam datadas até 06/12/2026, com a regra vigente ao lado. Três seções
mudaram de título: "Rodadas e crescimento do código" passou a
"Precedentes do desenho em rodadas e do crescimento do código", "A
rodada da refatoração e os trabalhos futuros" a "A antiga rodada da
refatoração e os trabalhos futuros", e "O que muda entre rodadas:
vocabulário" a "Vocabulário da comparação e o histórico dele". As
entradas anteriores deste histórico citam os títulos de então.
