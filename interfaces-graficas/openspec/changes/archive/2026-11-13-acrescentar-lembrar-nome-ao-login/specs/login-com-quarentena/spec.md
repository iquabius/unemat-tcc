## MODIFIED Requirements

### Requirement: Começa desconectado

A interface deve abrir com a situação "Desconectado.", o campo "Senha" vazio, o "Entrar" desabilitado e sem tempo de sessão nem "Sair". O campo "Nome" abre vazio quando não há nome salvo.

#### Scenario: 1 começa desconectado

- **QUANDO** a interface abre
- **ENTÃO** a situação mostra "Desconectado."
- **E** não há tempo de sessão nem "Sair" na tela
- **E** o "Entrar" está desabilitado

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

## ADDED Requirements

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
