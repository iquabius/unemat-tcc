## ADDED Requirements

### Requirement: Lembrar meu nome

A opção "Lembrar meu nome" deve guardar somente o nome enviado numa tentativa aceita, se estiver marcada quando a resposta chegar. Ao desmarcar, a interface apaga o nome salvo. Ao abrir com um nome salvo, restaura-o com a opção marcada e com a senha vazia.

#### Scenario: restaura só o nome

- **DADO** a opção marcada e uma tentativa aceita de "ana"
- **QUANDO** a página recarrega
- **ENTÃO** o nome é "ana", a opção está marcada e a senha está vazia

#### Scenario: senha basta com nome restaurado

- **DADO** a página reaberta com "ana" restaurado
- **QUANDO** o usuário digita "segredo"
- **ENTÃO** o "Entrar" está habilitado

#### Scenario: desmarcar esquece o nome

- **DADO** o nome restaurado "ana"
- **QUANDO** o usuário desmarca a opção e a página recarrega
- **ENTÃO** o nome está vazio e a opção está desmarcada

#### Scenario: falha não salva o nome

- **DADO** a opção marcada e a tentativa recusada de "ana"
- **QUANDO** a página recarrega
- **ENTÃO** o nome está vazio
