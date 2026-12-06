# 0050. A viscosidade se conta pela repetição no código pronto

06/12/2026, no lugar da mesma mudança feita em duas notações, de
09/11/2026 a 06/12/2026. O leitor da viscosidade precisa saber de onde
vem a diferença entre as tecnologias, e a avaliação deixou de fazer
mudança no código: as 26 implementações se leem como código pronto, sem
a mudança comparada (ADR 0029). Sem a mudança feita, falta a edição
registrada que a regra anterior media, e a edição imaginada pelo
avaliador ficaria no lugar dela.

Critérios:

- a viscosidade se lê no código escrito, e não numa edição imaginada
  pelo avaliador;
- as 14 DCs ficam na leitura e na tabela-síntese (ADR 0017);
- a forma que quem implementou escolheu pesa o menos possível na
  conta, e o que dela não se separa se declara;
- a mesma regra nas 26 implementações, sem especificação nem teste
  novo (ADR 0029);
- a regra decide antes da leitura, e não pelo resultado dela.

A viscosidade se conta pela repetição no código pronto: em quantos
lugares uma mesma decisão aparece no código escrito, só na face de
repetição (decisão do autor de 06/12/2026). A contagem é uma
aproximação do trabalho à repetição que Blackwell e Green (2003, p.
115) exemplificam pelas ações que uma mudança pede, "one action per
heading". Bayrak et al. (2017, p. 466-467) também limitam a medida à
repetição, porque a de efeito dominó é mais difícil de examinar, mas a
medem pela sequência mínima de ações de uma modificação. Na adequação
à atividade, na modificação, a viscosidade entra só por essa face (ADR
0014), e na tabela-síntese a viscosidade ocupa uma
linha, a da repetição (ADR 0017).

O efeito dominó fica sem leitura, declarado, e vai aos trabalhos
futuros da conclusão, junto da mudança comparada: ele depende da ordem
das edições, que a regra anterior mandava registrar durante a mudança e
que a saída do `git diff` apaga (`docs/duas-comparacoes.md`, seção "O que o `git diff`
apaga: a ordem").

A base é fixa: o código de cada implementação, com o contrato de
responsabilidades (ADR 0048), no uso que a documentação da tecnologia
recomenda, e nenhum se reescreve para mudar a contagem; nas três
colunas novas com forma de controle (`GLOSSARY.md`), que a documentação
não mostra, essa forma fica como o passo a fixou. O que conta como uma
mesma decisão se fixa no plano da leitura, antes dela.

Em vez de: a mesma mudança em duas notações (09/11/2026 a 06/12/2026),
a volta empurrada na Reserva de Passagem e o filtro dos jogos no Placar
ao Vivo, feita sobre o código do React e do Solid por atribuição e em
cada coluna nova, 14 versões, cada uma com a repetição contada na saída
do `git diff` e o efeito dominó no registro da ordem das edições; lia
as duas viscosidades numa edição feita, a mesma tarefa de manutenção
em versões de comportamento igual, como em Prechelt et al. (2001, p.
1135), Vokáč et al. (2004, p. 151) e Ammerlaan et al. (2015, p. 505),
mas as 14 versões custavam ≈ 41 páginas no PDF sem anexo, ≈ 230 contra
≈ 189 nas variantes medidas em 06/12/2026, e saíram com a mudança
comparada (falha o quarto, e o terceiro critério do ADR 0029).
Em vez de: a mudança imaginada, como em Kiss (2014, p. 47), que supõe
o arrastar e o salvar como requisitos novos e descreve a edição nas
duas soluções sem fazê-la; permitiria discutir edições hipotéticas sem
código novo, mas o juízo do avaliador fica no lugar da edição (falha o
primeiro).
Em vez de: a viscosidade fora da tabela, com 13 DCs; a tabela não teria
uma linha lida por outra regra, mas Blackwell e Green (2003, p.
107-108) mandam perguntar por todas as dimensões (falha o segundo).
Em vez de: deixar a regra para a conversa com o orientador; ele
poderia escolher entre a repetição, a mudança imaginada e a
viscosidade fora da tabela, mas a regra ficaria em aberto até a
conversa, com o risco de a leitura começar antes da decisão (falha o
quinto).
Em vez de: a menor edição de cada mudança, no código em que ela se faz,
para as duas viscosidades (06/11/2026); não pedia versão a mais, mas
pedia a mudança feita, que saiu (falha o quarto).

Custo: o efeito dominó fica sem leitura, e as duas viscosidades podem
andar em sentidos opostos (Roast e Siddiqi 1996, p. 9), o que um
rótulo só esconde; a contagem diz em quantos lugares a decisão aparece,
uma aproximação da repetição numa mudança que não se faz, e o que conta como uma mesma decisão é escolha do
avaliador, declarada no plano; a leitura num tamanho só não testa se a
diferença de viscosidade muda com o tamanho do programa, como Green e
Petre (1996, p. 162) esperam no programa que compararam, e o código que cresce vai aos
trabalhos futuros; outro desenho do programa muda a conta, como o
Prolog de 13 a 9 inserções ou trocas de linha (Roast e Siddiqi 1996,
p. 7); a modificação, na adequação, perde a face de efeito dominó; as
14 versões da mudança comparada ficam fora da análise, e o destino das
pastas delas se decide com o código.

Fontes: Blackwell e Green (2003, p. 107-108 e 115); Bayrak et al.
(2017, p. 466-467); Green e Petre (1996, p. 162); Roast e Siddiqi
(1996, p. 7 e 9), em
`acervo/roast1996-formally-assessing-modifiability.pdf`;
Prechelt et al. (2001, p. 1135), Vokáč et al. (2004, p. 151) e
Ammerlaan et al. (2015, p. 505); Kiss (2014, p. 47);
`tmp/revisao/2026-11-05-elos-da-cadeia/elo-4.md` (fora do git);
`docs/duas-comparacoes.md`; ADRs 0014, 0017, 0029 e 0048.
