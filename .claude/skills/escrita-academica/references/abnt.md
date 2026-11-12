# Normas ABNT para trabalhos acadêmicos

Guia de verificação. As normas têm edições e a instituição pode ter manual
próprio com adaptações. Quando o texto contrariar algo aqui, aponte como
“verificar com a norma vigente/manual da instituição” se houver dúvida sobre a
edição, e como “corrigir” quando a regra for estável.

## Normas relevantes

| Norma | Assunto |
|---|---|
| NBR 14724:2024 | Estrutura e apresentação de trabalhos acadêmicos |
| NBR 10520:2023 | Citações em documentos |
| NBR 6023:2025 | Referências |
| NBR 6028:2021 | Resumo, resenha e recensão |
| NBR 6024:2012 | Numeração progressiva das seções |
| NBR 6027:2012 | Sumário |

## Citações (NBR 10520)

- **Sistema autor-data**: sobrenome, ano e, para citação direta, página ou
  localização, se houver: (Salvaneschi *et al.*, 2014, p. 3). Na edição de
  2023, a autoria dentro dos parênteses passou a ser grafada em
  maiúsculas e minúsculas, como fora deles (a sigla de entidade segue em
  maiúsculas); textos e estilos bibliográficos anteriores usam
  CAIXA ALTA entre parênteses. Siga a edição e o manual que a instituição
  adota, e use a mesma forma no texto inteiro.
- **Citação direta curta (até 3 linhas)**: entre aspas duplas, no corpo do
  texto, **com página ou localização, se houver** (“local.” antes do
  localizador da publicação eletrônica; no documento sem paginação, a
  localização como consta nele). A página é a da publicação (paginação dos
  anais ou do periódico), não a do PDF: “p. 2” em um artigo que ocupa as
  p. 925–932 dos anais está errado. Compare com o campo `pages` do `.bib`; se
  não bater, peça ao autor que confira — não calcule nem adivinhe a página.
- **Citação direta longa (mais de 3 linhas)**: parágrafo próprio, com recuo
  padronizado em relação à margem esquerda (recomenda-se 4 cm, que deixou de
  ser obrigatório na edição de 2023), fonte menor, espaçamento simples, sem
  aspas.
- **Supressões** com `[...]`; **interpolações** entre colchetes; **destaques**
  com “grifo nosso” ou “grifo próprio”, como último elemento da chamada; o
  destaque que já está no original dispensa a indicação.
- **Tradução** feita pelo autor do trabalho: “tradução nossa” ou “tradução
  própria”, como último elemento da chamada da citação.
- **Citação de citação**: “apud”; use só quando o original for realmente
  inacessível. Só sugira apud se souber, por leitura da fonte, que o dado vem
  de terceiros; do contrário, peça ao autor que confira.
- **Citação indireta** (paráfrase): página opcional; deve ser paráfrase de
  verdade, não cópia com palavras trocadas.
- **Vários trabalhos na mesma citação**: nas citações indiretas, os documentos
  de autores diferentes citados juntos dentro dos parênteses vão separados
  por ponto e vírgula, e recomenda-se a ordem alfabética; os de uma mesma
  autoria em anos diferentes levam as datas em ordem cronológica, separadas
  por vírgula. Em biblatex, `sortcites=true` ordena automaticamente.
- **Autoria**: até três autores, todos são indicados; com quatro ou mais, pode-se
  usar o primeiro seguido de *et al.* Em biblatex, o limiar se configura com
  `maxcitenames=3`; confira no PDF a lista que sai.

## Referências (NBR 6023)

- Todas as obras citadas devem constar nas referências, e só elas; na citação
  de citação (apud), entra só a fonte consultada.
- Documentos on-line: “Disponível em:” com o endereço, sem `< >` nos exemplos
  dos guias da edição de 2025, e “Acesso em:” com a data (“Acesso em: 18 mar.
  2010.”).
- DOI, se houver: é elemento complementar, e não obrigatório, no guia da
  Unicamp; o manual da PUC-SP o acrescenta ao artigo de periódico em meio
  eletrônico. Informe-o quando existir, porque também facilita a verificação.
- Verifique metadados incompletos no .bib pelos elementos essenciais do tipo
  de documento, que variam com ele: editora, local, páginas, volume e
  número, edição. URLs de busca (p. ex., links do Google Books com parâmetros
  de consulta) não são endereço estável: prefira DOI ou URL canônica.

## Estrutura (NBR 14724)

Entre parênteses, os opcionais.

- Parte externa: capa, (lombada).
- Pré-textuais: folha de rosto, (errata), folha de aprovação, (dedicatória,
  agradecimentos, epígrafe), resumo na língua vernácula, resumo em língua
  estrangeira, (listas de ilustrações, de tabelas, de abreviaturas e siglas,
  de símbolos), sumário.
- Textuais: introdução, desenvolvimento, conclusão.
- Pós-textuais: referências, (glossário, apêndices, anexos, índice).
- Siglas: definidas na primeira ocorrência no texto; a lista de abreviaturas
  e siglas é opcional.
- Ilustrações e tabelas: identificação na parte superior (tipo, número,
  título) e fonte na parte inferior, mesmo que seja “elaborado pelo autor”.

## Resumo (NBR 6028:2021)

- Parágrafo único, sequência de frases concisas, sem enumeração de tópicos
  (deve). Terceira pessoa é recomendada ("é conveniente"); a voz ativa deixou
  de ser obrigatória na edição de 2021.
- Trabalhos acadêmicos: convém de 150 a 500 palavras.
- Logo abaixo, "Palavras-chave:", com os termos separados por ponto e
  vírgula e terminados por ponto, iniciados em minúscula, exceto nomes
  próprios e científicos (deve).
- Fonte: guia da UNESP Marília sobre a NBR 6028:2021, p. 5, 10-14 do PDF.
  `scripts/metricas_texto.py --parte resumo` confere o parágrafo único, a
  lista, as 150 a 500 palavras, a linha das palavras-chave e o formato
  dela (lista só com vírgulas, ponto final, inicial maiúscula) e os
  pronomes de primeira pessoa (eu, nós, meu, nosso e flexões); o verbo
  na primeira pessoa sem o pronome ("comparamos") passa, e a terceira
  pessoa se confere lendo.

## Em LaTeX e Org-mode

- Com biblatex/abnTeX2, as citações `\cite` (entre parênteses) e `\textcite`
  (no texto) geram o formato; verifique se o estilo configurado é ABNT
  (`biblatex-abnt` ou a opção correspondente da classe). Se não for, o
  problema é de configuração, não de texto — diga isso ao autor.
- Com org-ref: `cite:chave` ≈ `\cite`, `textcite:chave` ≈ `\textcite`,
  `[[cite:chave][p. 2]]` passa “p. 2” como nota posterior (página).
- Citação direta sem página no argumento de citação é o erro mais fácil de
  detectar: procure aspas seguidas de `cite:` sem `[p. N]`.
- **Um autor, uma vez por frase** (considerar; estilo, não norma): “Kiss (2014)
  aplicou... (KISS, 2014, p. 8)” repete o autor. A citação narrativa com a
  página no argumento resolve: `[[textcite:chave][p. N]]` (org-ref) ou
  `\textcite[p. N]{chave}` imprime “Kiss (2014, p. N)”. Se a frase precisa de
  duas páginas do mesmo autor, divida-a ou proponha alternativas ao autor.
