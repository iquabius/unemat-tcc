## ADDED Requirements

### Requirement: Salvamento em fila

Cada Enter que altera uma fórmula deve atualizar a Planilha e enfileirar
o salvamento da célula e da fórmula no servidor simulado. Os pedidos
saem na ordem das edições, um por vez. Cada pedido demora 500 ms e o
servidor rejeita a fórmula literal "falhar".

#### Scenario: salva edições em ordem

- **QUANDO** o usuário aplica "3300" e "3400" em A1 e "500" em A2
- **ENTÃO** o servidor recebe as fórmulas na ordem, uma a cada 500 ms
- **E** a região de salvamento mostra "Salvando…" durante a fila e "Salvo" ao terminar

#### Scenario: a falha mantém a edição local e a fila continua

- **QUANDO** o usuário aplica "falhar" em A1 e "500" em A2
- **ENTÃO** A1 mantém o valor local, a região anuncia "Falha ao salvar A1." e A2 é salva em seguida
- **E** o pedido com falha não é refeito

### Requirement: Saída durante o salvamento

Ao sair da tela, a Planilha deve cancelar o pedido em andamento e
descartar a fila. Ao voltar ou recarregar, abre com os valores iniciais.

#### Scenario: sair cancela o pedido e a fila

- **DADO** um pedido em andamento e outro na fila
- **QUANDO** o usuário sai da tela e volta
- **ENTÃO** nenhum dos dois pedidos grava a fórmula no servidor
- **E** a Planilha mostra os valores iniciais e a região de salvamento está vazia
