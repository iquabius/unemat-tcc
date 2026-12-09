# 0030. A especificação no OpenSpec, com delta só na interface nova

08/12/2026, no lugar do delta entre rodadas de 16/10/2026. Quem mantém
as interfaces precisa de cada regra escrita numa forma que o teste de
conformidade confira e que se revise antes do código. A especificação
de cada interface era um `README.org` em prosa, sem forma para dizer o
que uma interface nova traz. Desde 06/12/2026, a avaliação se faz numa
leitura só, sem rodadas e sem a mudança comparada (ADR 0029), e o
delta que o texto devia citar como a mudança da segunda rodada não tem mais
onde entrar.

Critérios:

- a interface nova escrita antes do código, numa forma que se revise
  antes dele e que o texto possa citar;
- a especificação viva diz sempre o que o teste de conformidade confere;
- a correção da especificação cabe num commit;
- nenhum fluxo que repita o bd.

A especificação fica no OpenSpec, com delta só na interface nova:
`interfaces-graficas/openspec/specs/<interface>/spec.md`, no OpenSpec
1.14.1 (npm, 05/10/2026), com os requisitos e os cenários em português
e os cabeçalhos que o CLI lê em inglês. A interface nova entra como
*delta spec*, para ser revisada antes do código, e o arquivamento cria
a especificação viva. A mudança que vale em todas as implementações (a
correção, a redação, a regra nova) edita o `spec.md` direto, no commit
que muda o teste de conformidade. A mudança em pasta própria, que
entrava por delta para o texto citar o delta arquivado, saiu com a
mudança comparada (ADR 0029), e nenhuma interface a tem. O formato, os
passos e o CLI estão no `interfaces-graficas/AGENTS.md`, seção
"Especificação: OpenSpec".

Em vez de: o delta só entre rodadas (16/10/2026 a 06/12/2026), em que a
mudança da segunda rodada entrava como *delta spec*, arquivado no
commit que mudava o teste de conformidade e que o texto devia citar como a
mudança da rodada, a interface nova também entrava por delta, e a
mudança dentro de uma rodada editava o `spec.md` direto; separava o que
o texto devia citar do que ele não citava, mas a segunda rodada e a mudança
comparada saíram da avaliação (ADR 0029), e o delta perdeu a mudança
que o texto devia citar.
Em vez de: toda mudança num *delta spec*, inclusive a correção (decisão
de 12/10/2026); guarda a história de cada regra, mas corrigir a
redação de um cenário pedia três commits (falha o terceiro critério).
Em vez de: o `README.org` em prosa, com uma seção por interface;
dispensa ferramenta nova, mas não separa o que a interface nova traz
numa forma que se revise antes do código (falha o primeiro).
Em vez de: arquivar depois da última tecnologia, o fluxo do OpenSpec; o
`tasks.md` acompanharia as tecnologias, mas repetiria o bd, e a
especificação viva ficaria atrás do teste (falha o segundo e o quarto).
Em vez de: os requisitos em inglês, com SHALL ou MUST e WHEN/THEN;
passa no `openspec validate --strict` sem aviso, mas o trabalho, as
mensagens da tela e os nomes das verificações estão em português, e o
texto citaria traduzindo (falha o primeiro).

Custo: uma dependência de 2025 e com versões frequentes, que com as
transitivas soma 70 pacotes no `package-lock.json` de 08/12/2026 (53
pacotes e 18 MB na medida de 12/10/2026); o `openspec validate` avisa
que falta SHALL ou MUST, e o `--strict` não serve; os cabeçalhos ficam
em inglês; cada verificação nova ou renomeada muda o `spec.md` e o
teste de conformidade no mesmo commit; a mudança feita direto fica no
commit que muda o `spec.md` e o teste, sem delta arquivado, com o
porquê na mensagem; entre o commit da especificação e o último commit
de tecnologia, as implementações ainda não mudadas falham nos cenários
da regra nova; a mudança em pasta
própria, se voltar dos trabalhos futuros, pede de novo o delta e a
revisão deste ADR.

Fontes: openspec.dev/docs/schemas/spec-driven (11/10/2026 e
12/10/2026); o CLI 1.14.1 testado em 12/10/2026; tarefa tcc-wlx; ADR
0029.
