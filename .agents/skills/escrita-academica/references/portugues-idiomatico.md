# Português idiomático do Brasil nas reescritas

Vale para o texto que você propõe ao autor (frases do Modo 3, correções e
costuras de corte, a sugestão de cada comentário e o exemplo de revisão
do Modo 1) e para o que você escreve com o nome dele: notas `\todo`,
ADRs, tarefas, notas de projeto. Entre duas formas corretas, prefira a que um texto técnico
brasileiro usa. A forma genérica ("grandes aplicações") ou decalcada do
inglês passa na norma culta e soa traduzida; `portugues-academico.md`
cuida do que é erro, e este arquivo, da escolha entre formas certas. No
texto do autor, a troca é "considerar", nunca "corrigir".

## Quando houver dúvida

Procure a expressão em fontes brasileiras da área antes de propô-la:

- artigos da SBC na SOL (sol.sbc.org.br; `scripts/buscar_literatura.py
  buscar "termo" --sbc`);
- dissertações e teses na BDTD (`scripts/buscar_literatura.py bdtd
  "termo"`) e repositórios de universidades;
- blogs técnicos brasileiros, que mostram o uso corrente, mas pesam menos
  que um título ou resumo acadêmico.

A tradução de uma fonte é o caso em que a dúvida não aparece: o cognato
existe e passa na norma culta ("dominant" vira "dominante", "robust"
vira "robusto"). Antes de propor a frase traduzida, confira a palavra
que carrega a afirmação, em geral o adjetivo ou o substantivo central,
contra a que o texto brasileiro usa para a mesma ideia.

O caso que se repetir entra na tabela abaixo, com a fonte lida e a data,
ou marcado como preferência do autor. Exemplo sem uma das duas não entra.

## Decalque

Decalque é a palavra portuguesa usada no sentido da inglesa parecida,
que o português não tem: "empurrar" por *push*, "suportar" por
*support*. A palavra existe, então passa na norma culta e no corretor, e
uma lista de palavras proibidas não o pega: a mesma palavra é decalque
numa frase e termo da área em outra. Em cada palavra suspeita, três
perguntas:

1. **O sentido existe em português?** Num dicionário, ou num uso corrente
   que se confere nas fontes da seção anterior.
2. **Quem é o sujeito do verbo no sentido português?** A palavra pode
   existir com um sentido vizinho e falhar no sujeito: quem cruza dados é
   quem os compara, e não o valor que resulta.
3. **A área ou o usuário final já adotou o termo?** Documentação em
   português, a especificação do projeto, fóruns de usuário, as telas
   brasileiras. O termo adotado fica, mesmo quando o dicionário dá outro
   sentido.

O resultado é um de três:

- **decalque**: o sentido não existe em português e a área não o adotou.
  Troca-se pela palavra que diz a mesma coisa; no texto do autor,
  "considerar", como todo o resto deste arquivo;
- **área cinzenta**: a palavra existe com um sentido vizinho, ou o sujeito
  não bate. Propõe-se ao autor, com as duas versões e o que cada uma
  implica;
- **termo adotado**: fica, e entra na tabela com a fonte, para não ser
  proposto de novo.

### Exemplos trabalhados

**Área cinzenta: "Derivado que cruza partes".** Origem: o tipo de
exigência de coordenação "um valor que lê várias partes da tela", num
mapa do TCC; o verbo já estava num ADR do mesmo projeto, "o limite de
'Fazendo', que cruza colunas". Leitura de decalque: "cruzar" no sentido
do inglês *to cut across* ou *to span*, de *cross-cutting concern* e
*state that crosses components*. Em português, "cruzar" é atravessar
("cruzar a rua"), interceptar ("as linhas se cruzam"), comparar ou
combinar informações ("cruzar dados") e cruzar raças. Nenhum desses é
"abranger várias partes". O reparo: "cruzar dados" chega perto, porque o
valor combina informações de várias partes, e o trabalho é sobre estado
e dados derivados. A diferença está no sujeito: quem cruza os dados é
uma pessoa ou o programa que os compara, e não o valor que resulta. Por
isso a expressão não está errada; é menos natural. A proposta foi
"Derivado de várias partes", e o autor a aprovou em 16/10/2026; a pedido
dele, a frase do ADR passou de "que cruza colunas" a "que vale para as
tarefas das outras colunas". Por que é um bom exemplo: a palavra existe em português com
um sentido vizinho, e o vizinho é justamente o da área (dados). O
revisor tem de olhar o sujeito, e não só o dicionário (Michaelis).

**Decalque trocado:** "a fonte que empurra lotes", do inglês *push*,
virou "a fonte que envia um lote por segundo". Para o leitor, "empurrar"
não diz enviar dados. Preferência do autor (16/10/2026); em 10/11/2026,
"manda" passou a "envia", porque "mandar" é informal e também quer dizer
ordenar.

**Decalque de *scratchpad*: "O rascunho é a árvore de trabalho".**
Origem: o título de um ADR do TCC, que tirou de `tmp/` o texto ainda não
aprovado e o deixou na árvore de trabalho do git; o autor leu ali, em
01/11/2026, a tradução de *scratchpad* ou *scratch*, o lugar onde se
escreve à vontade e se joga fora. As três perguntas: o verbete do
Michaelis dá três acepções (a primeira redação antes da versão final, o
escrito com emendas antes de passado a limpo, o delineamento do que se
vai fazer), e nenhuma é o lugar; a do sujeito não se aplica ao
substantivo, e o que falha é o referente, porque no título "rascunho" é
a árvore de trabalho; e a área tem termo para esse lugar: a tradução do
git para o português do Brasil diz "árvore de trabalho" em 105
mensagens e "rascunho" em nenhuma. No parágrafo da decisão, que retoma
a frase do título, "O rascunho do autor vai para o índice" está certo,
porque ali o rascunho é o texto. O autor pediu a reescrita do título e do corpo do ADR
(01/11/2026). Por que é um bom exemplo: "rascunho" não se parece com
*scratch*, e a procura por cognatos não o acha; e o mesmo parágrafo usa
a palavra nos dois sentidos, o português e o decalcado.

**Fora do dicionário: "o aprovo do autor".** Origem:
as skills de escrita e o `AGENTS.md` do TCC chamavam assim o momento em
que o autor lê o `git diff` de uma correção do agente e autoriza o commit; o
autor estranhou a palavra em 01/11/2026. As três perguntas: nenhum
dicionário registra o substantivo (o VOLP não acha "aprovo", o Michaelis
e o Aulete não têm o verbete, e o Priberam só dá a forma do verbo), e na
Coleção CHAVE, das 19 ocorrências, três são substantivo, todas da Folha:
uma numa fala citada ("dar o meu aprovo ao documento") e duas entre
aspas ('receber o "aprovo"'), que marcam a palavra como fora do comum;
a do sujeito não se aplica ao substantivo; e a área diz "aprovação" (o
GitHub em português: "antes da aprovação"). O resultado é o do decalque,
e a palavra se troca; o que o corpus mostra é a forma do verbo em
posição de substantivo. A troca foi
"aprovação" (Michaelis, acepção 3: "manifestação favorável a respeito de
algo; consentimento"), escolha do autor entre ela, "confirmação", "aval"
e "visto" (01/11/2026); a pergunta a ele apontou que "confirmar" já quer
dizer, nas skills de fatos, conferir uma afirmação na fonte, e que
"visto" se lê como o do passaporte. Por que é um bom exemplo: a palavra existe como verbo, e o
corretor e o dicionário a aceitam; só a pergunta 1, feita ao
substantivo, a pega.

**Área cinzenta: "a busca larga".** Origem: numa sessão do TCC, em
02/11/2026, o autor apontou que "larga", em "buscas em larga escala", é
decalque do inglês *large*. As instruções de agente do autor tinham a
forma vizinha, "a busca larga", que se lê como *broad search*. As três
perguntas: o sentido existe, porque o Aulete dá a
"largo" a acepção "Que não é restrito; que tem limites bem amplos;
AMPLO", e o Michaelis, "Que é irrestrito ou não tem limitações"
("largos poderes"); mas na Coleção CHAVE nenhuma busca, pesquisa,
procura, investigação ou levantamento é "larga" na Folha, antes ou
depois do nome (no Público, uma "larga procura", que é demanda), e a
Folha diz "ampla pesquisa" 19 vezes; a do sujeito não se aplica ao
adjetivo; e a área não adotou a expressão: no título e no resumo das
publicações da SBC com DOI, pelo OpenAlex, "busca larga" não aparece, e
"varredura" nomeia a busca que percorre portas, vulnerabilidades ou uma
área. "Em larga escala" é outro caso: o Michaelis a registra como "em
grande quantidade ou em abundância", e a Folha a usa 86 vezes; o
registro não diz se, em "buscas em larga escala", o que é grande é o
número de buscas ou o que cada uma percorre. A troca foi "a varredura" (Michaelis, acepção 8,
informática: "Busca minuciosa nos arquivos, na tentativa de localizar um
item determinado"), escolha do autor entre ela, "a busca ampla", "a
busca extensa" e "a busca em muitos arquivos" (02/11/2026); a pergunta
a ele apontou que "varredura" puxa para a minúcia e, em segurança, é
também a de portas, e que "extensa" se lê como longa. Por que é um bom
exemplo: o dicionário aceita o adjetivo no sentido certo, e só o corpus
mostra que a junção não tem uso; e a expressão vizinha, "em larga
escala", é locução registrada, noutro sentido.

**Decalque técnico trocado pelo termo da especificação:** "montar e
desmontar" (*mount*, *unmount*) virou "esconder e mostrar", que é o que a
especificação da tela diz. Quando o projeto tem um termo, ele ganha do
termo da tecnologia. Troca do agente na revisão que o autor pediu,
mantida por ele (16/10/2026).

**Termo da especificação trocado:** "assinatura" (*subscription*) da
fonte de dados virou "inscrição", e "assinar", "inscrever". Para o
usuário final, assinatura é a mensalidade de um serviço. Preferência do
autor (16/10/2026).

**Mesma conferência, sem decalque:** "em curso" e "no ar" viraram "em
andamento", a forma das telas brasileiras; "por que uma operação passa"
virou "pelos quais", por concordância. Correções do agente na revisão
que o autor pediu (16/10/2026); o "em andamento" o autor levou depois às
especificações.

## Exemplos

| Evitar | Preferir | Nota | Fonte |
|---|---|---|---|
| grandes aplicações (*large-scale applications*) | aplicações de grande porte, sistemas de grande porte | "Em larga escala" aparece mais para processo e organização ("desenvolvimento ágil em larga escala", SAFe, LeSS) que para o tamanho de uma aplicação. "Computador de grande porte" é o mainframe. | SBSI; UTFPR; UFRPE; Tecnoblog |
| p. ex., clique em um botão | por exemplo, o clique em um botão | Abreviatura no meio da prosa sai por extenso. O substantivo "clique" pede o artigo. | Senado; correção do agente (07/10/2026) |
| uma só pessoa | uma pessoa só | | preferência do autor (28/09/2026) |
| o aprovo do autor, antes do aprovo | a aprovação do autor, antes da aprovação | "Aprovo" só existe como forma do verbo. Exemplo trabalhado na seção "Decalque". | VOLP; Michaelis, aprovo; CHAVE; GitHub Docs; escolha do autor (01/11/2026) |
| a busca larga (*broad search*) | a varredura, a busca ampla | "Largo" tem o sentido de amplo, mas a Folha não junta "larga" a busca nem a pesquisa, e diz "ampla pesquisa". "Em larga escala" é locução registrada, no sentido de quantidade. Exemplo trabalhado na seção "Decalque". | Michaelis, largo; Aulete, largo; CHAVE, busca larga; SBC, varredura; escolha do autor (02/11/2026) |
| o brief do subagente, escreva o brief | o pedido do subagente, escreva o pedido | Estrangeirismo cru, e não decalque: o VOLP só registra "briefing", entre os estrangeirismos, e a Folha não usa "brief". "Resumo", que o autor considerou primeiro, é a condensação de um texto mais longo, e nas skills de fatos "um resumo" do agente é relato, que nunca prova sozinho. "Instruções", a escolha de 02/11/2026, esbarra em "instruções para agentes", o AGENTS.md; "pedido" é a palavra do dia a dia e já nomeava, nas regras, o texto que abre a sessão ("o pedido da sessão"). | VOLP, brief; Michaelis, briefing e resumo; CHAVE, brief; escolha do autor (02/11/2026, trocada em 08/11/2026) |
| a forma dominante de propagar eventos (*the dominant way of propagating events*) | o recurso predominante para propagar eventos | Para "mais usado, que prevalece", o texto técnico brasileiro diz "predominante" ("o uso de simuladores é predominante", "a arquitetura de microsserviços tornou-se predominante"). "Dominante" também aparece na SOL ("técnica dominante", "padrão dominante"), mas puxa para domínio e poder, e lido ao lado de "dominant" soa decalque; "conjunto dominante" é o termo de grafos. | WSCAD; WTF; preferência do autor (08/10/2026) |
| a correção do programa (*correctness*), como em "dão mais importância ao poder de expressão do que à correção" | a corretude do programa | No sentido de *correctness*, a garantia de que o programa está correto, "correção" se lê como o ato de corrigir, que é a acepção 1 do Michaelis; "atributo do que é correto" vem só na 2. Na BDTD, "correção de programas" sem aspas abre pela correção de exercícios e de erros (Martini, USP, 2012; Jesus, UFS, 2018) e segue pelos programas de correção de fluxo escolar; entre aspas, quatro dos 11 resultados mostram no trecho o sentido de *correctness*, de 1989 a 2004 ("provas de correção dos programas", Zavaleta Gavidia, 1997). "Corretude" dá 185 resultados, e os primeiros estão no sentido técnico ("raciocinar sobre sua corretude", Cardoso, UFPel, 2023; "a corretude de um sistema robótico", Mendonça, UFPE, 2025). O VOLP, o Michaelis e o Aulete não registram "corretude"; o Priberam, sim. | BDTD, corretude; Michaelis, correção; VOLP, corretude; escolha do autor (26/11/2026) |

## Fontes

- SBSI: SOUZA, F. F.; BRAGA, R. T. V. Um método de desenvolvimento de
  sistemas de grande porte baseado no processo RUP. SBSI, 2004.
  https://sol.sbc.org.br/index.php/sbsi/article/view/6359. Título
  conferido em 08/10/2026.
- UTFPR: "Redução de desperdícios no desenvolvimento de software de grande
  porte por meio de ferramentas Lean".
  https://portaldeinformacao.utfpr.edu.br/Record/riut-1-3059/Description.
  O resumo em inglês diz "large applications" para o "grande porte" do
  título. Conferido em 08/10/2026.
- UFRPE: "Como comunidades de práticas apoiam o desenvolvimento ágil em
  larga escala?", TCC, 2022.
  https://www.repository.ufrpe.br/bitstream/123456789/3163/1/tcc_iurytavaresdomonte.pdf.
  Título conferido em 08/10/2026.
- Tecnoblog: "O que é um mainframe? Veja exemplos de uso de um computador
  de grande porte". https://tecnoblog.net/responde/o-que-e-mainframe/.
  Título conferido em 08/10/2026.
- WSCAD: GIRELLI, V. S.; MOREIRA, F. B.; SERPA, M. S.; NAVAUX, P. O. A.
  Impacto do prefetcher na precisão de simulações de arquiteturas
  paralelas. WSCAD, 2019. https://doi.org/10.5753/wscad.2019.8684. O
  resumo abre com "o uso de simuladores é predominante em todos os grupos
  de pesquisa". Conferido na SOL em 08/10/2026.
- WTF: PEREIRA, I. J. S.; CALLOU, G. R. A. Avaliação experimental de
  tolerância a falhas e resiliência em microsserviços na nuvem privada
  com Engenharia do Caos, NetEm e Scaphandre. WTF, 2026.
  https://doi.org/10.5753/wtf.2026.24158. O resumo abre com "a
  arquitetura de microsserviços tornou-se predominante devido à sua
  escalabilidade e agilidade". Conferido na SOL em 08/10/2026.
- Michaelis: verbete "cruzar", Michaelis Moderno Dicionário da Língua
  Portuguesa.
  https://michaelis.uol.com.br/moderno-portugues/busca/portugues-brasileiro/cruzar/.
  Quinze acepções: dispor em cruz, ter pontos de interseção, colocar
  atravessado, atravessar, perambular, passar através de, ver-se diante
  de, comparar dados ("o delegado cruzou as informações"), acasalar,
  benzer-se, cruzar cheque, cruzar a bola e outras; nenhuma é abranger, e
  na de comparar dados o sujeito é quem compara. Conferido em
  16/10/2026.
- Michaelis, rascunho: verbete "rascunho", Michaelis Dicionário
  Brasileiro da Língua Portuguesa.
  https://michaelis.uol.com.br/moderno-portugues/busca/portugues-brasileiro/rascunho/.
  Três acepções: primeira redação de um documento, antes da versão
  final; escrito com emendas e rasuras antes de ser passado a limpo;
  delineamento do que se vai fazer. Nenhuma é o lugar onde se escreve.
  Conferido em 01/11/2026.
- git pt_BR: a tradução do git 2.56.0 para o português do Brasil
  (`/usr/share/locale/pt_BR/LC_MESSAGES/git.mo`). "working tree clean"
  é "árvore de trabalho limpa"; "árvore de trabalho" aparece em 105
  mensagens, e "rascunho", em nenhuma. Conferido em 01/11/2026.
- VOLP: ACADEMIA BRASILEIRA DE LETRAS. Busca no Vocabulário.
  https://www.academia.org.br/nossa-lingua/busca-no-vocabulario. Para
  "aprovo", "Nenhum resultado encontrado"; "aprovação" aparece como
  "s.f.". Conferido em 01/11/2026.
- Michaelis, aprovo: busca do verbete "aprovo" no Michaelis Dicionário
  Brasileiro da Língua Portuguesa.
  https://michaelis.uol.com.br/moderno-portugues/busca/portugues-brasileiro/aprovo/.
  "O verbete não foi encontrado". O de "aprovação"
  (https://michaelis.uol.com.br/moderno-portugues/busca/portugues-brasileiro/aprovação/)
  dá seis acepções; a 3 é "Manifestação favorável a respeito de algo;
  consentimento, voto". Aulete (https://aulete.com.br/aprovo/): "Não foi
  encontrado o verbete". Priberam, para contraste com o português
  europeu (https://dicionario.priberam.org/aprovo): só a forma do verbo
  aprovar. Conferidos em 01/11/2026.
- CHAVE: Coleção CHAVE 11.5 no AC/DC da Linguateca (Folha de S.Paulo de
  1994 e 1995, 43,1 milhões de palavras, e Público, 64,1 milhões).
  https://www.linguateca.pt/acesso/corpus.php?corpus=CHAVE. "aprovo": 19
  casos (10 do Brasil), todos etiquetados como verbo; três são
  substantivo, todos da Folha: F940327-247, numa fala citada ("dar o meu
  aprovo ao documento"), e F950202-019 e F951007-083, entre aspas
  ('receber o "aprovo"', 'o reiterado e simples "aprovo" do Congresso').
  No Brasil, "aprovação" tem
  3.564 casos, "aval" 559, "confirmação" 462. Consultado em 01/11/2026.
- GitHub Docs: "Aprovar uma pull request com as revisões necessárias".
  https://docs.github.com/pt/pull-requests/collaborating-with-pull-requests/reviewing-changes-in-pull-requests/approving-a-pull-request-with-required-reviews.
  "aprovar as alterações ou solicitar melhorias antes da aprovação".
  Lido em 01/11/2026.
- Michaelis, largo: verbetes "largo", "escala" e "varredura" no
  Michaelis Dicionário Brasileiro da Língua Portuguesa.
  https://michaelis.uol.com.br/moderno-portugues/busca/portugues-brasileiro/largo/:
  acepção 10, "Que é irrestrito ou não tem limitações: Ele deu ao filho
  largos poderes na empresa".
  https://michaelis.uol.com.br/moderno-portugues/busca/portugues-brasileiro/escala/:
  "Em grande escala: em grande quantidade ou em abundância; em larga
  escala"; "Em larga escala: V em grande escala".
  https://michaelis.uol.com.br/moderno-portugues/busca/portugues-brasileiro/varredura/:
  acepção 8, "INFORM Busca minuciosa nos arquivos, na tentativa de
  localizar um item determinado; rastreio". Conferidos em 02/11/2026.
- Aulete, largo: https://aulete.com.br/largo. Acepção 7, "Que não é
  restrito; que tem limites bem amplos; AMPLO; IRRESTRITO". Priberam,
  para contraste com o português europeu
  (https://dicionario.priberam.org/largo): acepção 2, "Que ocupa muito
  espaço. = AMPLO, ESPAÇOSO, VASTO". Conferidos em 02/11/2026.
- CHAVE, busca larga: a mesma coleção. "busca", "pesquisa", "procura",
  "investigação", "varredura" ou "levantamento", no singular ou no
  plural, junto de "largo" em qualquer flexão, antes ou depois: nenhum
  caso na Folha, e um no Público (P950116-097-1035, "um produto com
  larga procura"). "ampla pesquisa", antes do nome: 19 casos na Folha
  (F940228-030-281, "uma ampla pesquisa de saúde nacional"); "busca
  ampla" e "pesquisa ampla", depois: nenhum. "em larga escala": 86 na
  Folha e 146 no Público; "busca em larga escala" ou "pesquisa em larga
  escala": nenhum. Consultado em 02/11/2026.
- SBC, varredura: busca no título e no resumo pelo OpenAlex, só o que
  tem DOI da SBC (`scripts/buscar_literatura.py buscar '"busca larga"'
  --sbc`). "busca larga", "busca ampla" e "busca extensa": nenhum
  resultado; "varredura": 31, entre eles "Detecção de Varreduras de
  Portas pela Análise Inteligente de Tráfego de Rede IoT" (SBSeg, 2024,
  https://doi.org/10.5753/sbseg.2024.241769). Consultado em 02/11/2026.
- VOLP, brief: a mesma busca no vocabulário. Para "brief", só
  "briefing s.m. ing.", marcado como do Vocabulário de Estrangeirismos;
  "instrução" aparece como "s.f.". Conferido em 02/11/2026.
- Michaelis, briefing e resumo:
  https://michaelis.uol.com.br/moderno-portugues/busca/portugues-brasileiro/brief/
  abre o verbete "briefing": acepção 1, "JORN, PUBL Ato de transmitir
  informações básicas, instruções, normas etc., elaborado de forma
  concisa, para orientar a execução de um determinado trabalho".
  https://michaelis.uol.com.br/moderno-portugues/busca/portugues-brasileiro/resumo/:
  acepção 2, "Condensação, em poucas palavras, do que foi dito ou
  escrito mais extensamente". Conferidos em 02/11/2026.
- CHAVE, brief: a mesma coleção. "brief" ou "briefs": nenhum caso na
  Folha, e um no Público, num título de canção em inglês
  (P950110-131-1347). "briefing" ou "briefings": 15 na Folha e 73 no
  Público (F940109-088-889, "o briefing diário do Departamento de
  Estado para jornalistas estrangeiros"). Consultado em 02/11/2026.
- Senado: SENADO FEDERAL. Manual de comunicação, "Abreviatura".
  https://www12.senado.leg.br/manualdecomunicacao/estilos/abreviatura.
  Manda evitar abreviaturas no texto corrido; o termo que se repete pode
  ser abreviado depois da primeira ocorrência por extenso. Lido em
  08/10/2026.
- BDTD, corretude: Biblioteca Digital Brasileira de Teses e
  Dissertações, busca em todos os campos.
  https://bdtd.ibict.br/vufind/Search/Results?lookfor=corretude&type=AllFields:
  185 resultados; os dois primeiros são "Um Formalismo de Gramática de
  Grafos para Corretude de Memória Transacional de Software" (Cardoso,
  UFPel, 2023), cujo resumo diz "raciocinar sobre sua corretude", e
  "Investigando a corretude de um sistema robótico via RoboChart"
  (Mendonça, UFPE, 2025). "correção de programas" sem aspas: 5.691
  resultados, abertos por "Ferramenta para correção automática de
  exercícios de programação" (Martini, USP, 2012) e "Uma abordagem para
  auxiliar a correção de erros de programadores iniciantes" (Jesus,
  UFS, 2018), seguidos de programas de correção de fluxo escolar. Entre
  aspas: 11 resultados; quatro mostram no trecho o sentido de
  *correctness*, de 1989 a 2004 (Zavaleta Gavidia, 1997, "as provas de
  correção dos programas são mais fáceis que nas linguagens
  imperativas"), e um quinto, sobre lógica de Hoare (Imperial, 2004),
  traz o termo só no assunto. Os 185 de "corretude" não foram
  classificados pelo sentido. Consultado em
  26/11/2026.
- Michaelis, correção: verbetes "correção" e "corretude" no Michaelis
  Dicionário Brasileiro da Língua Portuguesa.
  https://michaelis.uol.com.br/moderno-portugues/busca/portugues-brasileiro/correção/:
  acepção 1, "Ação de corrigir"; acepção 2, "Atributo do que é
  correto"; antônimo, nas acepções 1 a 4, "incorreção".
  https://michaelis.uol.com.br/moderno-portugues/busca/portugues-brasileiro/corretude/:
  "O verbete não foi encontrado". Conferidos em 26/11/2026.
- VOLP, corretude: a mesma busca no vocabulário. Para "corretude",
  "Nenhum resultado encontrado". Aulete (https://aulete.com.br/corretude):
  'Não foi encontrado o verbete "corretude"'. Priberam
  (https://dicionario.priberam.org/pt-br/corretude): substantivo
  feminino, "Qualidade do que é ou está correto", de correto + -ude.
  Conferidos em 26/11/2026.
