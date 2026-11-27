# De onde veio a classe LaTeX do documento

Referência. A classe `texto/latex/unemat-comp.cls` é uma adaptação, de
2017, da `inf-ufg.cls`, do Instituto de Informática da Universidade
Federal de Goiás, copiada de https://gitlab.com/fernandodsf/TCC, que deu
404 em 01/11/2026; o original está em
https://ww2.inf.ufg.br/~longo/classe-inf/classe-inf.html. Em 2026, os
agentes de IA a ajustaram à ABNT vigente e ao regimento de TCC do curso
(ADR 0026). Levantado no `git log` e na página da classe em 01/11/2026.

## A origem

- O commit fb7f1e19, de 08/08/2017 ("Add classe LaTeX unemat-comp,
  modificado de inf-ufg"), traz o `tcc.tex` do modelo, na raiz, e, em
  `tex/`, a classe, o `tocloft.sty`, os brasões e o `biblatex-abnt.bib`.
  A mensagem diz que o template e a classe são "modificações do
  template e classe ‘inf-ufg’, copiados do repositório
  https://gitlab.com/fernandodsf/TCC".
- O cabeçalho de `texto/latex/unemat-comp.cls` confirma: "Adapted from
  `inf-ufg.cls'", "Instituto de Informática - Universidade Federal de
  Goiás", "Author: Humberto Longo".
- Em 01/11/2026, https://gitlab.com/fernandodsf/TCC dá 404. O original
  está na página do autor da classe,
  https://ww2.inf.ufg.br/~longo/classe-inf/classe-inf.html, que liga o
  `classe-inf.zip` (https://www.inf.ufg.br/~longo/classe-inf/classe-inf.zip,
  baixado em 01/11/2026, arquivos de 2018 a 2023). O `inf-ufg.cls` do zip
  tem a mesma versão que a cópia de fb7f1e19 (`\fileversion` 1.8, de
  2008/12/29, e `\uni{UFG}`), e 651 das 872 linhas dele, sem contar
  espaços, estão na cópia. A cópia de 2017 traz ainda um bloco "Minhas
  alterações à Classe" com pacotes de matemática ("usei para obter o
  símbolo de subgrupo normal"), que o original não tem, o que combina
  com a mensagem de 2017: a cópia veio do repositório do GitLab, já
  modificado, e não direto do zip.
- O zip de antes da cópia está no Wayback Machine, capturado em
  08/09/2016:
  http://web.archive.org/web/20160908175250/http://www.inf.ufg.br/~longo/classe-inf/classe-inf.zip;
  o `inf-ufg.cls` dele tem a mesma versão 1.8, de 2008/12/29, e não tem o
  bloco "Minhas alterações".
- A variante com esse bloco circula noutras cópias: o repositório
  https://github.com/wgalvao/modelo-inf ("Atualizações do modelo clássico
  do INF-UFG", um commit de 09/08/2019, posterior à cópia) tem o
  `inf-ufg-modificado.cls`, com o mesmo bloco, o mesmo comentário do
  subgrupo normal e a mesma área de concentração,
  `\concentracao{Otimiza\c c\~ao}`. O repositório do GitLab não está no
  Software Heritage nem no Wayback Machine (consultas de 01/11/2026).
- Em 09/08/2017, 9df9017c e a83c046e põem o `minted` e a lista de
  códigos (`src_code.sty`).
- De 07/03/2019 a 15/03/2019, os commits de formatação mudam a capa e
  a contracapa (as fontes e a posição dos brasões em 9f06a7d5, o
  subtítulo em 3faca426), os títulos de capítulo e de seção (8d5b2663,
  e4693bc2, 60112ee1), o cabeçalho (ea009f67) e as notas de rodapé
  (f5cca43f), centram os capítulos sem número (b9aec241) e põem o
  `todonotes` (aabd5857).
- Em 15/03/2020, 5cb5f755 cria o comando `\apendices`.

## Os ajustes de 2026

- 7279dfde, de 02/10/2026: `maxcitenames=3` e `uniquelist=false`, para
  citar até três autores, como a ABNT indica.
- e6143c54, de 05/10/2026 ("Formata o documento pelas normas ABNT
  vigentes e pelo regimento"): as margens de 3 e 2 cm, os pré-textuais
  sem número, os títulos em 12 pt, o sumário, as legendas com
  travessão, "APÊNDICE A – TÍTULO", a folha de aprovação, o resumo pela
  NBR 6028:2021; sai o `tocloft.sty` de 2002. Até ele, o resumo tinha o
  cabeçalho de referência da UFG.
- 1695ec94, do mesmo dia ("Corrige o que a auditoria do PDF achou fora
  da ABNT na classe"): uma auditoria do PDF página por página contra os
  guias das NBR e o regimento, que achou a Tabela 1 sumida, a letra de
  "2026a" fora das referências, o recuo das citações longas, as cores
  dos links e a quaternária e a quinária fora do Anexo II do regimento.
- f26e9f6f, de 09/10/2026: o "p." que a NBR 6023:2025 pede antes das
  páginas por artigo nas referências.

As cópias do regimento e das normas ficam em `acervo/normas/brasil/`.
