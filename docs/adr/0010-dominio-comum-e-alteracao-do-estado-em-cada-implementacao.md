# 0010. O domínio comum e a alteração do estado em cada implementação

20/10/2026, revisto em 17/11/2026. A análise só atribui ao modelo de
programação a diferença entre as implementações de uma interface se as
regras forem as mesmas, e perde parte do que compara se a alteração de
estado ou o derivado, partes da notação, forem para um código comum. Em
16/11/2026, os contratos do Login, do Placar ao Vivo e da Reserva de
Passagem diziam que os derivados saíam "pelas funções do domínio", e
parte deles saía de expressões escritas no componente, iguais nas quatro
tecnologias.

Critérios:

- as implementações diferem só na coordenação e na tela;
- a alteração de estado fica à vista em cada tecnologia;
- o caminho do estado até o derivado e a tela fica à vista em cada
  tecnologia;
- a regra que a especificação dá se escreve num lugar só.

O domínio é comum, e a alteração do estado se escreve em cada
implementação. As regras e o que a interface simula (as datas, as
fórmulas, os prazos, os servidores, a contagem do que fica aberto) ficam
num `dominio.ts` por interface, comum às tecnologias do núcleo (ADR
0013); o servidor do Placar ao Vivo fala SSE em
todas as implementações (ADR 0029). A alteração do estado fica
em cada implementação, no idioma da tecnologia (a propagação da
Planilha; criar, ajustar, desfazer e refazer no Desenhador de Círculos, ADR
0040), porque, numa função do domínio que devolve o estado novo, a
diferença entre alterar no lugar e trocar por uma cópia, que Kiss (2014,
p. 46) aponta no Desenhador de Círculos, sairia da análise. Decisões do autor em
19/10/2026 e 20/10/2026.

No derivado, a linha passa entre a regra e o caminho do estado até a
tela. O domínio guarda as funções e as tabelas de valores fixos; as que
nomeiam valores (as mensagens, o rótulo que muda com o estado, os tipos
de viagem) vão em objeto literal com `as const`, que o TypeScript
Handbook põe no lugar do `enum`. Entra no domínio, numa função, a regra
que a especificação dá, para se escrever num lugar só, como a soma dos
pontos do bolão ou o erro da volta, que some com o campo desabilitado; a
função que só daria nome a um `!`, a um `===` ou a um `.some(Boolean)`
não entra. A escolha entre os valores pelo estado
(`MENSAGENS[situacao]`), a conversão do resultado para a tela (o
`!podeEntrar(...)` do `disabled`, a classe do alerta) e a junção de
resultados já calculados (`[erroIda, erroNaVolta].some(Boolean)`) se
escrevem no componente: o `GLOSSARY.md` põe os valores derivados na
notação, e a escolha que o Web Component escreve em cada tratador, e as
outras três tecnologias pelo índice da tabela ou num ternário, é a
diferença da propagação. Decisões do autor em 16/11/2026 e 17/11/2026.

Em vez de: cada implementação escrever o próprio domínio; mais perto de
um programa real, mas a análise compararia as regras (falha o primeiro
critério).
Em vez de: as transições no domínio, no formato do redutor (protótipo do
Quadro de tarefas, 12/10/2026); a alteração ficaria num lugar só,
testável sem a tela, mas o `useReducer` do React ficaria
imposto às quatro tecnologias que não o usam (falha o segundo).
Em vez de: toda expressão do derivado repetida nas quatro tecnologias
numa função do domínio; a regra ficaria num lugar só, mas funções como
`entrarDesabilitado` só dariam nome a um `!`, e o ternário da situação
que cresce com a reconexão do Placar sairia dos `.diff` que a
viscosidade compara (ADR 0050), atrás de uma troca de nome (falha o
terceiro).
Em vez de: a soma dos pontos do bolão e o erro da volta escritos em
cada componente, como a junção dos erros e a conversão para a tela; o
derivado ficaria inteiro à vista na notação de cada tecnologia, sem uma
função do domínio no meio, mas o "O total soma os pontos dos quatro
jogos" do bolão e o requisito "Campo desabilitado não conta" da Reserva
se escreveriam outra vez em cada pasta que os usa (falha o quarto, que
o autor fixou em 17/11/2026).

Custo: o domínio comum esconde como as regras se escreveriam em cada
tecnologia, e põe nele servidores simulados que nenhum programa real tem
no navegador; a alteração se repete em cada implementação, e um erro
numa delas só o teste de conformidade pega; a guarda que uma função do
domínio daria (o limite, o índice que não existe) passa a depender de
cada implementação; o compilador não avisa da cópia esquecida, porque o
tipo do estado não é só de leitura: no Desenhador de Círculos, o círculo do
domínio tem campos alteráveis, e só a lista do React se declara assim
(errata `89eef7e6`); a linha entre a regra e a alteração se traça em
cada especificação; o domínio do Placar ao Vivo simula o servidor SSE.
No derivado, a linha entre a regra e a expressão que só a junta ou a
converte pede julgamento caso a caso (o erro da volta vai ao domínio, e
o `vizinho(...) === undefined` fica no componente); a regra do
Reservar, que fica desabilitado com um erro, se escreve nas quatro
tecnologias pelo `.some(Boolean)`; e a revisão de 17/11/2026 mudou
pastas já escritas do Placar e da Reserva e regravou os `.diff` delas.

Fontes: Kiss (2014, §3.8, p. 46); `interfaces-graficas/AGENTS.md`,
regra do `dominio.ts`; tarefas tcc-i7qx, tcc-wtt6 e tcc-z6tg;
TypeScript Handbook, *Enums*, seção "Objects vs Enums", lida em
16/11/2026; `GLOSSARY.md`, verbete Notação.
