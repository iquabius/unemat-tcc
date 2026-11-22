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

### Remove Requirement: Abertura

### Remove Requirement: Incremento

### Remove Requirement: Valor anunciado
