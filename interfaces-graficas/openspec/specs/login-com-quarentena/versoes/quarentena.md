O Entrar depende da validade dos campos e da ausência de quarentena.
Nas duas primeiras recusas, vale a mensagem de falha da base. Na
terceira recusa consecutiva, vale a mensagem da quarentena.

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
