# 0052. As cópias informais têm backup no Wayback e num repositório privado

09/11/2026. O autor lê páginas de documentação, posts de blog e
palestras do YouTube, e a cópia que ele leu só existe no disco dele: se
o site ou o vídeo sair do ar, a matriz de fontes, que cita as cópias
pelo caminho (ADR 0038), aponta para um arquivo que ninguém mais acha,
e quem lê o TCC não tem como conferir o trecho. Em 09/11/2026, o acervo
tinha 253 arquivos fora os PDFs, 29 MB, entre eles 72 páginas e posts
em HTML ou Markdown e 8 transcrições de palestras, e das 7 linhas de
`acervo/procedencia.tsv` que citam `web.archive.org`, 6 são de PDFs
baixados dele e 1 dá o link de uma demonstração arquivada, e nenhuma o
da página lida. O repositório do TCC é público.

Critérios:

- a cópia lida de uma fonte informal sobrevive à saída do site ou do
  vídeo e à perda do disco;
- o leitor da referência acha a página como ela estava quando foi lida;
- o repositório público não republica texto de terceiros;
- os caminhos que a matriz e a procedência citam não mudam.

As cópias informais têm backup no Wayback e num repositório privado.
Cada página ou post que entra no acervo vai, no mesmo passo do download,
ao Save Page Now do Internet Archive, e o link arquivado entra na
coluna `observacao` da linha dela em `acervo/procedencia.tsv`, depois de
"Wayback: "; a página que o arquivo recusa diz ali o porquê. O Wayback
dá ao leitor um endereço público da página lida, e a cópia pública fica
no Internet Archive, e não no repositório do TCC. O vídeo da palestra
não vai a ele: o que a matriz cita é a transcrição, que vai ao
repositório privado.

O acervo é também um repositório git privado,
`iquabius/unemat-tcc-acervo`, com o git em `acervo/.git`, que o
repositório do TCC já ignora (`/acervo/*`). Ele leva tudo menos os PDFs
e o `procedencia.tsv`, que fica no repositório público: as páginas, os
posts, as transcrições, e o `procedencia-local.tsv` e o
`procedencia-scihub.tsv`, que não vão ao repositório público. Leva
também o texto extraído dos PDFs e as poucas cópias em outro formato
(`.ps`, `.ppt`, `.doc`), porque a regra "tudo menos os PDFs" se aplica
sem lista e esses arquivos são pequenos. Os caminhos são os do acervo,
e a cópia não existe duas vezes. O commit
dele sai no mesmo turno do commit da linha da procedência, e o push é do
autor, como no repositório do TCC.

Em vez de: commitar as cópias informais no repositório do TCC; o backup
viria com o resto, sem segundo repositório, mas o repositório público
republicaria posts, páginas e transcrições de palestras, que são obras
de terceiros (falha o terceiro critério).
Em vez de: só o Wayback; nada de privado para manter, mas a transcrição
e a página que o arquivo recusa ficariam só no disco (falha o primeiro).
Em vez de: só o repositório privado; a cópia ficaria inteira, mas o
leitor da referência não teria como abrir a página lida (falha o
segundo).
Em vez de: o repositório privado numa pasta à parte, com um script que
copia do acervo; os dois repositórios ficariam independentes, mas cada
cópia existiria duas vezes, e o backup dependeria de rodar o script
(falha o primeiro, sempre que o script não roda).
Em vez de: o acervo inteiro no repositório privado, com os 416 PDFs
(cerca de 800 MB); o backup seria completo, mas cada PDF pesaria no
histórico para sempre, e o autor escolheu guardar ali as fontes
informais, que somem com o site.
Custo: cada download de página pede uma chamada ao Internet Archive e
um commit noutro repositório, e o PDF continua só no disco.

Fontes: `acervo/procedencia.tsv` e as contagens do acervo (09/11/2026);
ADR 0038; ADR 0039.
