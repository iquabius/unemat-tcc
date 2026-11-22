# Marcas de texto gerado por IA

Checagem do texto que **você**, o agente, escreve: frases propostas no
Modo 3, correções de sentido e costuras de corte que o projeto aplica por
cima do rascunho (no TCC, a porta aberta da `revisao-de-texto`), notas
`\todo` para o orientador, ADRs, tarefas, mensagens de commit e o próprio
relatório de feedback. Essas frases chegam ao PDF ou ao histórico com o nome
do autor, e o leitor que reconhece as marcas desconfia do resto.

A lista não serve para revisar nem reescrever o texto do autor. Uma marca
no rascunho dele não é prova de nada: quem julga pelo ouvido acerta pouco
mais que o acaso, e gente escreve assim desde antes dos modelos. Se a mesma
construção atrapalha a leitura no texto do autor, comente-a pelo princípio
de `principios-escrita.md` que a explica (palavra morta, adjetivo de valor,
afirmação sem suporte), como qualquer outro comentário, e nunca diga que
"parece IA".

Origem: resumo adaptado do humanizer (Siqi Chen, github.com/blader/humanizer,
v3.0.0, commit 9862685, licença MIT, em `LICENSE-humanizer`, lido em
2026-10-06), que parte de
"Signs of AI writing", da WikiProject AI Cleanup da Wikipédia. Os exemplos
abaixo foram escritos para esta lista. Ficaram de fora as marcas que só
valem em inglês (hífen em todo composto, aspas curvas) e as de texto
enciclopédico (linguagem de folheto turístico, seção "Desafios e legado").

## Como usar

1. Escrito o trecho, leia-o inteiro e marque as ocorrências, das fortes
   para as fracas. Olhe também a forma do parágrafo: três exemplos
   paralelos ou o mesmo fecho ao fim de cada seção são a mesma marca em
   escala maior.
2. **Forte:** uma ocorrência basta para refazer. **Fraca:** só conta com
   companhia, quer dizer, outra marca (forte ou fraca, ou a mesma
   repetida) no mesmo parágrafo.
3. Refaça a frase pelo ponto que ela tem a dizer, em vez de trocar a
   expressão marcada por um sinônimo. Ao refazer, nenhum fato, nome,
   número, data, citação ou página entra nem sai: se falta um dado, use o
   marcador (`p. N`, "precisa de fonte").
4. Depois, procure de novo as cinco que mais sobrevivem a uma reescrita:
   "não X, mas Y", fecho de uma linha, travessão, trinca e negrito.

Não vale como marca: a expressão dentro de citação direta, título ou nome
próprio, nem o trecho que discute a expressão em vez de usá-la.

## Fortes

**1. "Não X, mas Y".** Também "não apenas X, mas também Y", "não se trata
de X, e sim de Y", "X, e não Y", o contraste partido em duas frases ("Isso
não quer dizer X. Quer dizer Y.") e a cauda negativa ("..., sem
adivinhação"). A metade negativa nega algo que ninguém afirmou, só para a
positiva parecer maior.
> "O problema não está nos callbacks em si, mas no estado que eles
> compartilham." → "Os defeitos vêm do estado que os callbacks
> compartilham."

Fica o contraste em que o leitor de fato pensa X, ou em que as duas metades
informam ("O Elm não usa o DOM virtual do React, e sim uma implementação
própria"). O "Em vez de" de um ADR nomeia uma alternativa considerada, e
por isso não é marca.

**2. Fecho de uma linha e fragmentos.** O parágrafo de uma frase que repete
o anterior ("E é isso que importa."), o mesmo fecho ao fim de cada seção, a
fileira de fragmentos.
> "Sem estado global. Sem efeitos escondidos. Sem surpresas." → "O exemplo
> não usa estado global nem efeitos fora do modelo."

Corte o fecho que repete; termine no último fato. Na mensagem de commit,
o último parágrafo não é "Com isso, o processo fica mais claro.", e sim o
que ficou de fora ou como se testou.

**3. Máxima que soa profunda.** "A verdadeira questão é", "no fundo", "o
cerne da questão", "o que realmente importa", "X é a linguagem de Y", "X
vira uma armadilha". Troque pela afirmação específica.
> "No fundo, a verdadeira questão é quanto código cada caso exige." → "A
> questão é quanto código cada caso exige."

**4. Anúncio antes do ponto.** "Vale ressaltar que", "É importante destacar
que", "Vejamos agora", "Eis o ponto:", "Em suma,". Comece pelo ponto. São
as palavras mortas de Sainani (`principios-escrita.md`, seção 4), que no
texto do agente contam como marca já na primeira vez.
> "Vale ressaltar que os três casos seguem a mesma especificação." → "Os
> três casos seguem a mesma especificação."

**5. Discussão com ninguém.** "Isso não significa que", "Não se trata de
desprezar", "Seria tentador", "Poder-se-ia pensar que", contra uma objeção
ou alternativa que o texto não traz. Corte a defesa; se ela guarda uma
afirmação, diga-a. Fica a objeção atribuída a alguém e respondida, e a
alternativa que o leitor de fato pesaria.
> "Isso não significa que o React seja inadequado. A comparação mede só o
> código dos casos." → "A comparação mede só o código dos casos."

**6. Importância inflada.** "Marca um momento decisivo", "desempenha um
papel crucial", "evidencia a relevância", "reflete uma tendência mais
ampla", "abre caminho para", "cenário em constante evolução", o fecho
"o futuro é promissor". Vem muitas vezes num gerúndio pendurado no fim da
frase ("..., consolidando", "..., contribuindo para", "..., refletindo").
Fica o fato; sai o significado que a fonte não dá.
> "O React foi lançado em 2013, marcando um momento decisivo no
> desenvolvimento web e consolidando a abordagem declarativa." → "O React
> foi lançado em 2013."

**7. Autoridade emprestada.** "Diversos autores apontam", "estudos
recentes mostram", "especialistas consideram", a lista de fontes que só
mostra que a pesquisa foi feita. No texto acadêmico é também a afirmação
sem suporte de Zobel (`principios-escrita.md`, seção 6). Diga quem disse o
quê, com a página; sem fonte lida, "precisa de fonte". Nunca invente a
fonte.
> "Diversos autores apontam que callbacks dificultam a manutenção." →
> "Callbacks dificultam a manutenção (Autor, ano, p. N)." ou "precisa de
> fonte".

**8. Resíduo do chat.** "Espero que ajude", "Claro!", "Ótima pergunta",
"Você tem toda razão", "Quer que eu...?", "Segue abaixo", "conforme
solicitado", "como conversamos". Numa nota `\todo`, num ADR ou numa tarefa,
é também alusão à conversa que gerou o texto. Corte o invólucro e fique
com o conteúdo.
> `\todo{Conforme conversamos, reescrevi o parágrafo. Espero que fique
> mais claro!}` → `\todo{Parágrafo reescrito: a pergunta vem antes do
> objetivo.}`

**9. Limite de conhecimento e palpite.** "Até onde se sabe", "com base nas
informações disponíveis", "não há muitos dados sobre", seguido de
"provavelmente" ou "é provável que". Diga o que a fonte consultada mostra,
ou corte; o palpite nunca vira fato.
> "Há poucas informações sobre a adoção do Elm, mas ela provavelmente é
> pequena." → "precisa de fonte", ou o dado com a fonte lida.

**10. Escrever sobre a versão anterior.** Em ADR, skill, `AGENTS.md`,
nota ou corpo de tarefa, a frase que descreve o que mudou ("O texto não
passa mais por `tmp/`") em vez do que vale agora. Diga o que vale. A
versão anterior pertence à mensagem de commit e ao "Em vez de" do ADR.

## Fracas: só contam acompanhadas

**11. Trinca forçada.** Três itens para soar completo, quando a fonte
sustenta um ou dois: "mais simples, previsível e testável". Fique com os
que a fonte sustenta; três quando há três. Na escala do parágrafo: três
exemplos paralelos seguidos de uma lição.

**12. Travessão como conectivo.** O travessão (`---` no LaTeX e no Org)
poupa decidir a relação entre as orações. Um num parágrafo é fraco; dois
ou mais no mesmo parágrafo, ou um em quase todo parágrafo, contam como
forte. Troque por vírgula, dois-pontos, parênteses ou ponto.
> "O Elm --- ao contrário do React --- impõe a arquitetura." → "O Elm, ao
> contrário do React, impõe a arquitetura."

**13. Negrito e rótulo decorativos.** Negrito em cada item, lista em que
cada item abre com "**Rótulo:**" que só repete o conteúdo, emoji ou seta
(→) de enfeite, título com Maiúscula Em Cada Palavra. No `texto/*.org` e
nas notas `\todo`, negrito de ênfase não entra. Tire o negrito; lista de
rótulos sem informação própria vira prosa.

**14. Palavra da moda.** "Crucial", "fundamental", "robusto" (figurado),
"cenário" e "panorama" (abstratos), "destacar", "ressaltar" e "evidenciar"
como verbo de comentário, "potencializar", "alavancar", "fomentar",
"aprofundar", "nesse sentido". A lista muda a cada modelo; por isso é
fraca. Coincide com os adjetivos de valor de Sainani.

**15. Ressalva empilhada.** "Pode, possivelmente, sugerir alguma
influência." Fica a ressalva que a fonte sustenta, uma vez: "sugere
influência" (Zobel, força proporcional à evidência).

**16. Rodeio no lugar de "é" e "tem".** "Se configura como", "atua como",
"constitui-se em", "conta com", "apresenta" por "tem". Use "é" e "tem".

**17. Relação vaga.** "Associado a", "relacionado a", "ligado a", sem dizer
como. Diga a relação que a fonte dá; se ela não diz, fica a forma vaga, e
não uma relação inventada.
