## ADDED Requirements

### Requirement: Reordenação por botões

Os botões "Subir" e "Descer" devem mover o contador uma posição, preservando seu identificador e valor. Nos limites, o botão correspondente fica indisponível. Após um movimento, o foco deve ir ao botão de incremento da linha movida.

#### Scenario: botões movem a linha e devolvem o foco após a atualização

- **DADO** dois contadores, com valor "1" no segundo
- **QUANDO** o usuário sobe o segundo e depois o desce
- **ENTÃO** a ordem muda a cada ação e o foco volta ao botão de incremento da linha movida
- **E** a linha movida mantém identidade e valor e os controles dos limites ficam indisponíveis

### Requirement: Reordenação por arraste

Pressionar a alça, mover o ponteiro e soltar sobre outro contador deve mover a linha à posição do alvo. A alça deve funcionar com mouse e toque. Durante o gesto, a origem e o alvo devem ficar visíveis. Soltar fora de uma linha, cancelar o ponteiro ou sair da tela deve descartar o gesto.

#### Scenario: arraste move um contador ao alvo sem mudar o total

- **DADO** dois contadores, com valor "1" no primeiro
- **QUANDO** o usuário pressiona a alça do primeiro e move o ponteiro sobre o segundo
- **ENTÃO** a interface destaca origem e alvo e mantém a ordem
- **QUANDO** o usuário solta sobre o segundo
- **ENTÃO** o primeiro passa à segunda posição, com a mesma linha, valor e total

#### Scenario: soltar fora ou cancelar descarta o gesto

- **DADO** dois contadores e um arraste em andamento
- **QUANDO** o usuário solta fora da lista ou o navegador cancela o ponteiro
- **ENTÃO** a ordem permanece e as marcas do arraste desaparecem

#### Scenario: toque reordena os contadores

- **DADO** dois contadores
- **QUANDO** o usuário toca a alça do segundo, desliza até o primeiro e solta
- **ENTÃO** o segundo passa à primeira posição

#### Scenario: sair da tela descarta o gesto

- **DADO** dois contadores e um arraste em andamento
- **QUANDO** a interface sai da tela e é aberta novamente
- **ENTÃO** abre com um contador e sem marcas de arraste
