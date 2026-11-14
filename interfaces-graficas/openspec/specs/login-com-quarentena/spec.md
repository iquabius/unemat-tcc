# Login com Quarentena

## Purpose

Painel de login com nome, senha, "Entrar" e "Sair", cuja sessão expira
sozinha (o *login panel* de Berry e Serrano, 2020, p. 534-535): uma
tentativa nova cancela a anterior e encerra a sessão, e o relógio da sessão
vive só enquanto ela vive.

## Requirements

### Requirement: Começa desconectado

A interface deve abrir com a situação "Desconectado.", o campo "Senha" vazio, o "Entrar" desabilitado e sem tempo de sessão nem "Sair". O campo "Nome" abre vazio quando não há nome salvo.

#### Scenario: 1 começa desconectado

- **QUANDO** a interface abre
- **ENTÃO** a situação mostra "Desconectado."
- **E** não há tempo de sessão nem "Sair" na tela
- **E** o "Entrar" está desabilitado

### Requirement: Senha oculta ou visível

O botão "Exibir", ao lado do campo "Senha", com `aria-label` "Exibir
senha" e `role="switch"`, deve alternar o campo entre o texto oculto e o
visível e dizer em `aria-checked` se a senha está visível
(`@govbr-ds/core` 3.7.0, *input-buttons*). A senha começa oculta, e o
"Entrar" a oculta de novo, para o navegador não a guardar como valor já
digitado e não a oferecer no preenchimento automático de campos que não
são de senha (GOV.UK Design System, *Password input*).

#### Scenario: 15 senha começa oculta

- **QUANDO** a interface abre
- **ENTÃO** o campo "Senha" é do tipo `password`
- **E** o "Exibir" tem `aria-checked` "false"

#### Scenario: 15 Exibir mostra a senha

- **DADO** o nome "ana" e a senha "segredo"
- **QUANDO** o usuário clica no "Exibir"
- **ENTÃO** o campo "Senha" é do tipo `text`
- **E** o "Exibir" tem `aria-checked` "true"

#### Scenario: 15 Exibir de novo oculta a senha

- **DADO** a senha "segredo" visível
- **QUANDO** o usuário clica no "Exibir"
- **ENTÃO** o campo "Senha" é do tipo `password`
- **E** o "Exibir" tem `aria-checked` "false"

#### Scenario: 15 Entrar oculta a senha

- **DADO** a senha "segredo" visível
- **QUANDO** o usuário clica no "Entrar"
- **ENTÃO** o campo "Senha" é do tipo `password`, com o texto "segredo"
- **E** o "Exibir" tem `aria-checked` "false"
- **E** a situação mostra "Conectando…"

### Requirement: Entrar habilitado

O "Entrar" deve ficar habilitado só quando o nome e a senha têm 2 caracteres ou mais cada um e a interface está fora da quarentena, também durante a tentativa e a sessão.

#### Scenario: 2 nome com 1 caractere desabilita o Entrar

- **QUANDO** o usuário digita o nome "a" e a senha "bb"
- **ENTÃO** o "Entrar" está desabilitado

#### Scenario: 2 senha com 1 caractere desabilita o Entrar

- **QUANDO** o usuário digita o nome "ana" e a senha "s"
- **ENTÃO** o "Entrar" está desabilitado

#### Scenario: 2 nome e senha com 2 caracteres ou mais habilitam o Entrar

- **QUANDO** o usuário digita o nome "ana" e a senha "errada"
- **ENTÃO** o "Entrar" está habilitado

### Requirement: Tentativa

Clicar no "Entrar" deve encerrar a sessão em andamento, se houver, cancelar
pelo `AbortSignal` a tentativa anterior, se houver, e mostrar
"Conectando…": a resposta de uma tentativa cancelada nunca aparece. O
servidor simulado (`autenticar` do domínio) responde em 1 s e só aceita o
nome "ana" com a senha "segredo".

#### Scenario: 3 conectando

- **DADO** o nome "ana" e a senha "errada"
- **QUANDO** o usuário clica no "Entrar"
- **ENTÃO** a situação mostra "Conectando…"

#### Scenario: 5 tentativa nova cancela a anterior

- **DADO** a tentativa com a senha "errada" em andamento há 500 ms, com a requisição aberta
- **QUANDO** o usuário digita a senha "segredo" e clica no "Entrar"
- **ENTÃO** `contarAbertos()` dá 2, o canal e a requisição da tentativa nova

#### Scenario: 5 resposta da tentativa substituída não aparece

- **DADO** a tentativa com a senha "errada" substituída agora por outra, com a senha "segredo"
- **QUANDO** passam 600 ms, quando a primeira tentativa teria respondido
- **ENTÃO** a situação mostra "Conectando…"

#### Scenario: 8 Entrar na sessão a encerra

- **DADO** uma sessão em andamento, com a senha "segredo"
- **QUANDO** o usuário clica no "Entrar"
- **ENTÃO** a situação mostra "Conectando…"
- **E** não há tempo de sessão nem "Sair" na tela

#### Scenario: 8 relógio da sessão encerrada não volta

- **DADO** a sessão encerrada por uma tentativa nova
- **QUANDO** passam 900 ms, antes da resposta
- **ENTÃO** a situação continua "Conectando…", sem tempo de sessão
- **E** `contarAbertos()` dá 2, o canal e a requisição da tentativa

### Requirement: Falha

Com o nome ou a senha recusados fora da terceira falha consecutiva, a situação deve mostrar "Nome ou senha incorretos.", e a tentativa seguinte segue como a primeira, para o usuário que errou a senha corrigi-la e entrar.

#### Scenario: 4 falha

- **DADO** a tentativa com o nome "ana" e a senha "errada"
- **QUANDO** passa 1 s
- **ENTÃO** a situação mostra "Nome ou senha incorretos."
- **E** não há tempo de sessão nem "Sair" na tela
- **E** o "Entrar" está habilitado

#### Scenario: 16 tentativa seguinte funciona

- **DADO** a tentativa com a senha "errada" recusada
- **QUANDO** o usuário digita a senha "segredo", clica no "Entrar" e passa 1 s
- **ENTÃO** a situação mostra "Conectado."
- **E** a tela mostra "Tempo de sessão: 0 s" e o "Sair"

### Requirement: Sessão

Com o nome e a senha aceitos, a situação deve mostrar "Conectado.", e devem
aparecer o "Sair" e "Tempo de sessão: 0 s", que soma 1 a cada segundo. Cada
sessão começa em 0 s.

#### Scenario: 6 sucesso

- **DADO** a tentativa com o nome "ana" e a senha "segredo"
- **QUANDO** a resposta chega
- **ENTÃO** a situação mostra "Conectado."
- **E** a tela mostra "Tempo de sessão: 0 s" e o "Sair"

#### Scenario: 6 tempo de sessão soma 1 por segundo

- **DADO** uma sessão que acaba de começar
- **QUANDO** passam 3 s
- **ENTÃO** a tela mostra "Tempo de sessão: 3 s"

#### Scenario: 8 sessão nova começa em 0 s

- **DADO** a tentativa que encerrou uma sessão de 3 s
- **QUANDO** a resposta chega
- **ENTÃO** a situação mostra "Conectado."
- **E** a tela mostra "Tempo de sessão: 0 s"

### Requirement: Edição

Mudar o nome ou a senha deve mudar só o "Entrar": não cancela a tentativa
nem encerra a sessão.

#### Scenario: 7 edição na sessão só muda o Entrar

- **DADO** uma sessão de 3 s
- **QUANDO** o usuário digita a senha "x"
- **ENTÃO** a situação continua "Conectado.", com "Tempo de sessão: 3 s" e o "Sair"
- **E** o "Entrar" está desabilitado

#### Scenario: 9 edição na tentativa não a muda

- **DADO** uma tentativa com a senha "errada", substituída por outra com a senha "segredo"
- **QUANDO** o usuário digita a senha "outra" e passa 1 s
- **ENTÃO** a situação mostra "Conectado."
- **E** a tela mostra "Tempo de sessão: 0 s"

### Requirement: Sair

O "Sair" deve encerrar a sessão: a situação volta a "Desconectado.", o
tempo de sessão e o "Sair" somem, e o relógio da sessão para.

#### Scenario: 10 Sair

- **DADO** uma sessão em andamento
- **QUANDO** o usuário clica no "Sair"
- **ENTÃO** a situação mostra "Desconectado."
- **E** não há tempo de sessão nem "Sair" na tela
- **E** `contarAbertos()` dá 1, o canal

#### Scenario: 10 relógio parado depois de Sair

- **DADO** a sessão encerrada pelo "Sair"
- **QUANDO** passam 5 s
- **ENTÃO** a situação continua "Desconectado.", sem tempo de sessão

### Requirement: Sair noutra aba

O "Sair" deve avisar as outras abas da mesma origem por um
`BroadcastChannel` de nome fixo no domínio, "login-com-quarentena". A
aba em sessão que recebe o aviso a encerra como no "Sair" e mostra
"Sessão encerrada noutra aba.", para o usuário que saiu num computador
compartilhado não deixar outra aba conectada. O aviso não muda a aba sem
sessão nem a tentativa em andamento, e não volta à aba que o enviou. A
expiração e o "Entrar" não avisam.

#### Scenario: 17 Sair noutra aba encerra a sessão desta

- **DADO** uma sessão em andamento nesta aba e noutra
- **QUANDO** o usuário clica no "Sair" da outra aba
- **ENTÃO** a situação desta mostra "Sessão encerrada noutra aba."
- **E** não há tempo de sessão nem "Sair" nesta aba
- **E** `contarAbertos()` desta dá 1, o canal

#### Scenario: 17 a aba que saiu mostra Desconectado

- **DADO** uma sessão em andamento nesta aba e noutra
- **QUANDO** o usuário clica no "Sair" da outra aba
- **ENTÃO** a situação da outra mostra "Desconectado."

#### Scenario: 17 Sair noutra aba não muda a tentativa desta

- **DADO** uma tentativa com a senha "segredo" em andamento nesta aba e uma sessão noutra
- **QUANDO** o usuário clica no "Sair" da outra aba
- **ENTÃO** a situação desta continua "Conectando…"
- **E** `contarAbertos()` desta dá 2, o canal e a requisição

#### Scenario: 17 a tentativa conecta depois do aviso

- **DADO** a tentativa desta aba, que recebeu o aviso do "Sair" da outra
- **QUANDO** passa 1 s
- **ENTÃO** a situação desta mostra "Conectado."

#### Scenario: 17 Sair noutra aba não muda esta desconectada

- **DADO** esta aba desconectada, como abriu, e uma sessão noutra
- **QUANDO** o usuário clica no "Sair" da outra aba
- **ENTÃO** a situação desta continua "Desconectado."

#### Scenario: 17 Sair noutra aba não muda a falha desta

- **DADO** a tentativa desta aba com a senha "errada", recusada, e uma sessão noutra
- **QUANDO** o usuário clica no "Sair" da outra aba
- **ENTÃO** a situação desta continua "Nome ou senha incorretos."

#### Scenario: 17 expiração não avisa as outras abas

- **DADO** uma sessão de 9 s
- **QUANDO** passa 1 s
- **ENTÃO** a situação mostra "Desconectado."
- **E** nenhum aviso sai pelo canal "login-com-quarentena"

#### Scenario: 17 Entrar na sessão não avisa as outras abas

- **DADO** uma sessão em andamento, com a senha "segredo"
- **QUANDO** o usuário clica no "Entrar"
- **ENTÃO** a situação mostra "Conectando…"
- **E** nenhum aviso sai pelo canal "login-com-quarentena"

### Requirement: Expiração

Aos 10 s de sessão, a sessão deve se encerrar como no "Sair".

#### Scenario: 11 aos 9 s ainda conectado

- **DADO** uma sessão que acaba de começar
- **QUANDO** passam 9 s
- **ENTÃO** a situação mostra "Conectado."
- **E** a tela mostra "Tempo de sessão: 9 s"

#### Scenario: 11 expira aos 10 s

- **DADO** uma sessão de 9 s
- **QUANDO** passa 1 s
- **ENTÃO** a situação mostra "Desconectado."
- **E** não há tempo de sessão nem "Sair" na tela
- **E** `contarAbertos()` dá 1, o canal

### Requirement: Situação anunciada

A situação deve ficar num mesmo elemento com `role="status"`, presente
desde a abertura, que só muda de texto, para o leitor de tela anunciá-la
sem que ela receba o foco (WCAG 2.2, critério 4.1.3).

#### Scenario: 12 a situação é a mesma região de status

- **DADO** a situação que mudou de texto desde a abertura
- **QUANDO** o teste a procura na tela
- **ENTÃO** ela está no mesmo elemento da abertura, com `role="status"`

### Requirement: Limpeza ao sair da tela

Ao sair da tela, a interface deve sair da página sem deixar requisição, relógio nem canal aberto. O canal abre com a tela. Ao voltar, a interface abre como da primeira vez e restaura o nome salvo, se houver. A rota "#/" é a página sem a interface, e qualquer outra rota, inclusive sem hash, a tem.

#### Scenario: 13 sair na sessão fecha o relógio e o canal

- **DADO** uma sessão em andamento, com o relógio e o canal abertos
- **QUANDO** a página vai à rota "#/", sem a interface
- **ENTÃO** a interface não está na página
- **E** `contarAbertos()` dá 0

#### Scenario: 13 voltar começa do zero

- **DADO** a interface fora da tela há 2 s
- **QUANDO** a página volta à rota com a interface
- **ENTÃO** a situação mostra "Desconectado.", com os campos vazios e o "Entrar" desabilitado
- **E** não há tempo de sessão nem "Sair" na tela

#### Scenario: 14 sair na tentativa cancela a requisição

- **DADO** uma tentativa em andamento, com a requisição e o canal abertos
- **QUANDO** a página vai à rota "#/", sem a interface
- **ENTÃO** `contarAbertos()` dá 0

### Requirement: Lembrar meu nome

A opção "Lembrar meu nome" deve guardar somente o nome enviado numa tentativa aceita, se estiver marcada quando a resposta chegar. Ao desmarcar, a interface apaga o nome salvo. Ao abrir com um nome salvo, restaura-o com a opção marcada e com a senha vazia.

#### Scenario: restaura só o nome

- **DADO** a tentativa com "ana" e "segredo", com a opção inicialmente desmarcada
- **QUANDO** o usuário troca o nome para "bia", marca a opção antes da resposta e abre outra aba após a aceitação
- **ENTÃO** o nome é "ana", a opção está marcada e a senha está vazia

#### Scenario: senha basta com nome restaurado

- **DADO** a página reaberta com "ana" restaurado
- **QUANDO** o usuário digita "segredo"
- **ENTÃO** o "Entrar" está habilitado e permite iniciar a sessão

#### Scenario: desmarcar esquece o nome

- **DADO** o nome restaurado "ana"
- **QUANDO** o usuário desmarca a opção e a página é reaberta
- **ENTÃO** o nome está vazio e a opção está desmarcada

#### Scenario: falha não salva o nome

- **DADO** a opção marcada e a tentativa recusada de "ana"
- **QUANDO** a página é reaberta
- **ENTÃO** o nome está vazio

### Requirement: Quarentena por falhas seguidas

A terceira resposta recusada seguida deve bloquear o "Entrar" por 5 s, com a situação "Muitas tentativas. Tente de novo em 5 s." e um segundo a menos a cada tique. Ao terminar, volta a "Desconectado." e volta a valer a habilitação pelos campos. O sucesso e o fim da quarentena zeram as falhas. Tentativas canceladas não contam. Sair da tela para o relógio.

#### Scenario: terceira falha inicia a quarentena

- **DADO** duas respostas recusadas
- **QUANDO** chega a terceira resposta recusada
- **ENTÃO** a situação mostra "Muitas tentativas. Tente de novo em 5 s." no mesmo elemento de status
- **E** o "Entrar" fica desabilitado mesmo após editar os campos

#### Scenario: relógio libera o Entrar

- **DADO** o início da quarentena
- **QUANDO** passam 4 s
- **ENTÃO** falta 1 s e o "Entrar" continua desabilitado
- **E** no tique seguinte o "Entrar" é liberado e a próxima falha segue como a primeira

#### Scenario: sucesso zera as falhas

- **DADO** duas falhas e uma tentativa aceita
- **QUANDO** chega outra resposta recusada
- **ENTÃO** a situação mostra "Nome ou senha incorretos."

#### Scenario: cancelamento não conta

- **DADO** duas falhas
- **QUANDO** a terceira tentativa é substituída por outra antes da resposta
- **ENTÃO** a quarentena só começa com a resposta recusada da nova tentativa

#### Scenario: sair da tela para a quarentena

- **DADO** a quarentena em andamento
- **QUANDO** a página vai à rota sem a interface
- **ENTÃO** `contarAbertos()` dá 0 e, ao voltar, a interface está desconectada
