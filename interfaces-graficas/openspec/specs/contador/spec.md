# Contador

## Purpose

O *Counter* de Kiss (2014, §3.3, p. 17) fornece o contador único da
primeira rodada, preservado em `versoes/base.md`. A segunda rodada
acrescenta a coleção com total e o movimento entre posições.

## Requirements

### Requirement: Coleção de contadores

A lista deve abrir com o contador 1 no valor inicial e permitir acrescentar ao fim contadores em zero, com identificadores crescentes. Cada contador deve ter os botões "+" e "Remover". Remover um contador deve preservar a identidade e o valor dos demais.

#### Scenario: acrescentar e remover preserva os contadores restantes

- **DADO** o contador 1 com valor "0"
- **QUANDO** o usuário acrescenta o contador 2, incrementa-o duas vezes e remove o contador 1
- **ENTÃO** o contador 2 continua na lista, no mesmo elemento, com valor "2"
- **E** o próximo contador acrescentado é o contador 3, com valor "0"

### Requirement: Total derivado

O total deve ser a soma dos valores dos contadores atuais, exibida num mesmo elemento `<output>` desde a abertura. A soma de uma lista vazia é "0".

#### Scenario: total acompanha os incrementos e as remoções

- **DADO** dois contadores com valores "1" e "2"
- **ENTÃO** o total mostra "3"
- **QUANDO** o usuário remove o contador de valor "2" e depois o restante
- **ENTÃO** o mesmo elemento do total mostra "1" e depois "0"

### Requirement: Valores anunciados

O valor de cada contador deve ficar num mesmo elemento `<output>`, que tem o papel `status`, presente desde que a linha aparece, e o total, no `<output>` do requisito anterior, com o mesmo papel. Os dois não se escondem da árvore de acessibilidade nem levam `aria-live="off"`, só mudam de texto e não recebem o foco, para o leitor de tela anunciar cada valor novo (WCAG 2.2, critério 4.1.3). A linha acrescentada nasce com o valor "0", que não precisa de anúncio; os valores seguintes, sim.

#### Scenario: valores e total ficam nas mesmas regiões de status

- **DADO** o valor do contador 1 e o total guardados na abertura
- **QUANDO** o usuário incrementa o contador 1, acrescenta o contador 2, cujo valor se guarda quando a linha aparece, incrementa-o, remove o contador 1 e depois o 2
- **ENTÃO** na abertura e depois de cada ação, cada valor guardado ainda na lista e o total continuam nos elementos guardados, cada um um `<output>` com o papel `status`, sem `aria-live="off"` e sem o foco
- **E** o contador 1, o contador 2 e o total mostram, na abertura e depois de cada ação: "0", nenhum e "0"; "1", nenhum e "1"; "1", "0" e "1"; "1", "1" e "2"; nenhum, "1" e "1"; nenhum, nenhum e "0"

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
