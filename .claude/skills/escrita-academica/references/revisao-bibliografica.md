# Revisão bibliográfica: método e atualização

Método para revisar, atualizar e ampliar a revisão de literatura de um TCC ou
dissertação em Ciência da Computação. Adapta práticas de revisão sistemática a
um trabalho de escopo menor: a ideia é ter um processo explícito e
reprodutível, não cumprir toda a burocracia de uma revisão sistemática completa.

## Fontes

- KITCHENHAM, B.; CHARTERS, S. *Guidelines for performing systematic literature
  reviews in software engineering*. Keele University; Durham University, 2007.
  (Relatório técnico EBSE-2007-01.)
- PETERSEN, K. et al. Systematic mapping studies in software engineering. In:
  EASE, 2008. — e PETERSEN, K.; VAKKALANKA, S.; KUZNIARZ, L. Guidelines for
  conducting systematic mapping studies in software engineering: an update.
  *Information and Software Technology*, v. 64, 2015.
- WOHLIN, C. Guidelines for snowballing in systematic literature studies and a
  replication in software engineering. In: EASE, 2014.
- WOHLIN, C. Second-generation systematic literature studies using snowballing.
  In: EASE, 2016. (Atualização de revisões existentes.)
- MENDES, E. et al. When to update systematic literature reviews in software
  engineering. *Journal of Systems and Software*, v. 167, 2020.
- WEBSTER, J.; WATSON, R. T. Analyzing the past to prepare for the future:
  writing a literature review. *MIS Quarterly*, v. 26, n. 2, 2002.
- GAROUSI, V.; FELDERER, M.; MÄNTYLÄ, M. V. Guidelines for including grey
  literature and conducting multivocal literature reviews in software
  engineering. *Information and Software Technology*, v. 106, 2019.

## 1. Diagnóstico (antes de buscar)

Rode `scripts/auditar_bib.py` e leia o capítulo. Responda:

- Qual a idade mediana das referências? Que fração é anterior à última
  atualização do texto? Referências clássicas antigas são legítimas (definições,
  trabalhos seminais); o problema é quando o **estado da arte** é todo antigo.
- Há chaves citadas no texto sem entrada no .bib, ou entradas nunca citadas?
- Quais entradas não têm DOI? (Candidatas a verificação — metadados podem estar
  errados.)
- Quais afirmações do texto dependem de uma única fonte, ou dizem “recentemente”
  sobre algo de muitos anos atrás? Palavras como “recente”, “atual”, “novo”,
  “moderno” envelhecem: liste-as.

## 2. Matriz de conceitos (Webster & Watson)

Tabela com os conceitos do trabalho nas colunas e as referências nas linhas (ou
vice-versa), marcando quais referências tratam de cada conceito. Ela mostra:

- conceitos com pouca sustentação;
- referências que não sustentam nenhum conceito usado (candidatas a sair);
- se o capítulo está organizado por conceito (bom) ou por autor (ruim).

Apresente a matriz ao autor em Markdown; ela é o mapa da atualização.

## 3. Protocolo enxuto (Kitchenham & Charters, adaptado)

Registre, em poucas linhas, o que depois vai para a metodologia:

- **Perguntas** que a revisão responde (derivadas da pergunta de pesquisa).
- **Bases**: para CC, ACM Digital Library, IEEE Xplore, Scopus, DBLP, arXiv,
  Google Scholar; os scripts consultam OpenAlex (que agrega grande parte disso) e
  Crossref. Para bases brasileiras: BDTD (`bdtd`), anais da SBC na SOL
  (`buscar --sbc`, que só alcança o que tem DOI 10.5753), SciELO e Portal de
  Periódicos CAPES (estes dois, à mão).
- **String de busca**: termos principais, sinônimos, e termos em inglês.
- **Período**: para atualização, a partir do ano da última busca (com margem de
  um ano, porque a indexação atrasa).
- **Critérios de inclusão/exclusão**: idioma, tipo de publicação, relação com as
  perguntas, revisado por pares ou não.
- **Qualidade**: veículo, revisão por pares, citações (com cautela: trabalhos
  recentes têm poucas citações por serem recentes).

## 4. Busca: palavras-chave + snowballing

**Busca por palavras-chave** encontra o que usa os termos esperados.
**Snowballing** (Wohlin 2014) encontra o que a área de fato cita, inclusive com
terminologia diferente, e é particularmente eficaz para atualizar uma revisão
(Wohlin 2016):

1. **Conjunto inicial**: as referências centrais que o texto já usa (surveys,
   trabalhos seminais) e 2–5 trabalhos recentes relevantes da busca por
   palavras-chave.
2. **Para frente** (`citantes`): quem citou o conjunto inicial desde o ano X.
   Para atualizar uma revisão, esta é a direção mais produtiva.
3. **Para trás** (`referencias`): o que os novos trabalhos incluídos citam.
4. Repita até não surgirem trabalhos novos relevantes (saturação). Em
   trabalhos com centenas de citantes, `citantes --todos --filtro "termos"`
   percorre todos, restritos ao tema; olhar só os primeiros N não satura.

Registre números de cada etapa (encontrados, triados, incluídos): o autor pode
relatá-los na metodologia.

## 5. Literatura cinzenta (Garousi et al.)

Em temas ligados a ferramentas, frameworks e prática da indústria, parte
importante do conhecimento está em documentação oficial, especificações, blogs
técnicos de autores reconhecidos, palestras. É legítimo incluir, desde que:

- a fonte seja identificável e datada (autor, organização, data);
- seja priorizada a fonte primária (documentação oficial, repositório, RFC) sobre
  terceiros;
- o texto deixe claro que se trata de literatura cinzenta;
- não substitua literatura revisada por pares quando esta existir.

## 6. O que mudou desde a última versão

Para trabalhos parados há anos, pergunte explicitamente, com buscas reais:

- Surgiram surveys ou revisões sistemáticas novas sobre o tema? (Busque
  “survey”, “systematic review”, “systematic mapping” + tema.) Uma survey recente
  pode substituir várias referências antigas.
- Ferramentas, linguagens ou frameworks descritos no texto mudaram, foram
  descontinuados ou mudaram de abordagem? Verifique nas fontes primárias
  (documentação, notas de versão). Um texto que descreve como atual algo
  abandonado perde credibilidade com a banca.
- Estudos empíricos novos confirmam ou contradizem afirmações do texto?
- Os trabalhos citados como “recentes” têm continuação (versão em periódico de
  um artigo de conferência, por exemplo)?

## 7. Triagem e entrega

Para cada candidato, a partir de título e resumo (e do texto completo quando
necessário), registre: incluir/excluir, critério aplicado, e — se incluído — a
que conceito ou seção do texto ele serve.

Entregue ao autor:

1. **Tabela de candidatos**: referência (autor, ano, título, veículo, DOI), por
   que importa, onde entra no texto, prioridade.
2. **Matriz de conceitos atualizada.**
3. **O que mudou na área**, em poucos parágrafos, com fontes.
4. **Lacunas**: conceitos ainda sem sustentação adequada.
5. **Sugestões de edição por seção** (o que acrescentar, atualizar ou remover).
6. **BibTeX** dos itens aprovados, obtido com `buscar_literatura.py bibtex DOI`.
   Revise o resultado: nomes de chave devem seguir o padrão do .bib existente
   (p. ex., `sobrenomeano`), e campos podem precisar de ajuste para biblatex
   (`date` vs `year`, `journaltitle` vs `journal`).

## Cuidados com IA e verificação

- Toda referência sugerida deve vir de uma consulta real (OpenAlex, Crossref,
  página do editor). Se a busca falhar, diga isso ao autor em vez de sugerir
  referências de memória — referências inventadas são um risco sério e comum.
- Não resuma o conteúdo de um artigo a partir apenas do título. Se só o resumo
  foi lido, diga que foi o resumo.
- Contagem de citações serve para priorizar leitura, não como medida de
  qualidade.
