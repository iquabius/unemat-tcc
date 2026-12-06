## ADDED Requirements

### Requirement: Volta empurrada pela ida

Em "Ida e volta", editar a ida para uma data válida posterior à volta
válida deve mover a volta para o dia seguinte à nova ida, quando esse dia
couber no formato DD/MM/AAAA. Nos demais casos, a edição da ida deve
preservar o texto da volta.

#### Scenario: Ida posterior empurra a volta pelo calendário

- **DADO** "Ida e volta", ida em 26/02/2028 e volta em 27/02/2028
- **QUANDO** o usuário digita "28/02/2028" na ida
- **ENTÃO** a volta mostra "29/02/2028"
- **E** o botão Reservar está habilitado

#### Scenario: Ida anterior ou igual conserva a volta

- **DADO** "Ida e volta", ida em 26/02/2028 e volta em 28/02/2028
- **QUANDO** o usuário digita "27/02/2028" e depois "28/02/2028" na ida
- **ENTÃO** a volta mostra "28/02/2028" após cada edição

#### Scenario: Edição da ida conserva uma volta inválida

- **DADO** "Ida e volta", ida em 26/02/2028 e volta com "xx"
- **QUANDO** o usuário digita "28/02/2028" na ida
- **ENTÃO** a volta continua com "xx" e marcada como inválida

#### Scenario: Ida inválida conserva a volta

- **DADO** "Ida e volta", ida em 26/02/2028 e volta em 27/02/2028
- **QUANDO** o usuário digita "31/02/2028" na ida
- **ENTÃO** a volta continua com "27/02/2028"

#### Scenario: Só ida conserva a volta desabilitada

- **DADO** "Só ida", com a volta em 27/02/2028
- **QUANDO** o usuário digita "28/02/2028" na ida
- **ENTÃO** a volta continua desabilitada e mostra "27/02/2028"

#### Scenario: Ida no último dia representável conserva a volta

- **DADO** "Ida e volta", ida em 26/02/2028 e volta em 27/02/2028
- **QUANDO** o usuário digita "31/12/9999" na ida
- **ENTÃO** a volta continua com "27/02/2028"
- **E** mostra "A volta não pode ser antes da ida."
- **E** o botão Reservar fica desabilitado
