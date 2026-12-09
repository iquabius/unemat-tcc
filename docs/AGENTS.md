# Instruções para agentes: as notas de `docs/`

O ponto de entrada é `docs/README.md`: o mapa das notas pelo elo do
argumento, as fontes centrais (o `peso` do `refs.bib`), onde guardar um
trecho novo e a legenda das notas de fontes. Nota nova entra nele, e a
tabela das centrais muda com o peso. Na raiz de `docs/` ficam as notas
que seguram um elo do argumento ou se leem em toda a análise; as de apoio
ficam numa pasta por tipo de material: `docs/bibliografia/` (fontes de
apoio e as buscas), `docs/plataformas/` (uma nota por plataforma, com as
tecnologias) e `docs/processo/` (o projeto e as ferramentas), decisão
de 16/10/2026. A fonte que serve a dois assuntos fica na nota de um
deles, e a outra aponta para ela. Cada nota
é de um tipo só, dito na primeira linha depois do título:

- **Fontes** (`docs/estado-eventos-e-complexidade.md`): as fontes de um
  assunto, com o que cada uma sustenta e o trecho conferido; abre pela
  conclusão e pelas fontes centrais e fecha pela seção "Histórico", com a
  origem e as mudanças de lugar. O trecho que o texto passa a citar vai
  para `texto/fontes/<chave>.org` (ADR 0035), e a nota guarda o link.
- **Referência** (`docs/plataformas/web.md`): tabelas e listas para
  consulta, atualizadas quando o fato muda; cada afirmação sobre
  ferramenta ou versão leva a data em que foi observada.
- **Achados** (`docs/achados-das-implementacoes.md`): observações feitas ao
  implementar, com data e commit, à espera de entrar na análise do texto.
- **Registro da avaliação** (`docs/avaliacao/<interface>/`, com o nome
  da pasta da interface em `interfaces-graficas/`): o plano, o guia de
  leitura e a revisão que o agente entrega na leitura da interface pelas
  DCs, escritos uma vez e não atualizados depois; o que muda vai
  num arquivo novo ou no texto.

As seções das notas não têm número, salvo as das DCs no guia de leitura
da avaliação, numeradas de 1 a 14 na ordem delas, e a referência cita o
título: `docs/x.md`, seção "Título"; a data da busca ou da leitura vai
na primeira frase da seção. Nota nova só quando o conteúdo não cabe num
ADR, numa tarefa nem no texto.

O README de uma pasta (`docs/README.md`, `docs/plataformas/README.md`)
tem um título de até 50 caracteres que diz o que a pasta guarda, e a
primeira frase diz o que o leitor vem fazer ali, com o nome técnico da
segunda frase em diante.
