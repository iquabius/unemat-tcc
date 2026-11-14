## MODIFIED Requirements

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

## ADDED Requirements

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
