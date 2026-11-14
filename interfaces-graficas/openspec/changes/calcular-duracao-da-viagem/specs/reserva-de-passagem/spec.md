## ADDED Requirements

### Requirement: Duração nos dois sentidos

Em "Ida e volta", o campo editável "Dias", ao lado da volta, deve começar
em "0". Digitar dias calcula a volta (ida + dias). Digitar a volta
calcula os dias (volta − ida). A edição da ida e a ativação de "Ida e
volta" recalculam os dias pelas datas resultantes. O cálculo usa dias de
calendário e só escreve se as entradas da operação forem válidas e o
resultado couber nos formatos dos campos.

#### Scenario: Datas iguais mostram zero dias

- **QUANDO** o usuário ativa "Ida e volta" com as duas datas de hoje
- **ENTÃO** o campo "Dias" está habilitado e mostra "0"

#### Scenario: Editar os dias calcula a volta

- **DADO** "Ida e volta", ida em 28/02/2028 e volta em 28/02/2028
- **QUANDO** o usuário digita "2" em "Dias"
- **ENTÃO** a volta mostra "01/03/2028"
- **E** o botão Reservar está habilitado

#### Scenario: Editar a volta calcula os dias

- **DADO** "Ida e volta", ida em 28/02/2028
- **QUANDO** o usuário digita "01/03/2028" na volta
- **ENTÃO** "Dias" mostra "2"

#### Scenario: Editar a ida recalcula os dias

- **DADO** "Ida e volta", ida em 27/02/2028 e volta em 29/02/2028
- **QUANDO** o usuário digita "28/02/2028" na ida
- **ENTÃO** a volta continua em "29/02/2028" e "Dias" mostra "1"
- **E** ao digitar "01/03/2028" na ida, a volta passa a "02/03/2028" e "Dias" continua em "1"

#### Scenario: Volta inválida conserva os dias

- **DADO** "Ida e volta", ida em 28/02/2028, volta em 01/03/2028 e "Dias" com "2"
- **QUANDO** o usuário digita "xx" e depois "27/02/2028" na volta
- **ENTÃO** "Dias" continua com "2" após cada edição

### Requirement: Duração válida

Em "Ida e volta", "Dias" deve aceitar zero e inteiros positivos em
algarismos decimais. Texto vazio, negativo, fracionário, não numérico ou
que produza uma data fora do formato DD/MM/AAAA deve marcar "Dias" como
inválido e mostrar "Use um número inteiro de dias que resulte em uma
data válida.", desabilitar Reservar e conservar a volta. Em "Só ida",
"Dias" fica desabilitado, sem erro e sem efeito em Reservar.

#### Scenario: Dias inválidos conservam a volta

- **DADO** "Ida e volta", ida em 28/02/2028 e volta em 01/03/2028
- **QUANDO** o usuário digita "-1", "1,5", "xx", "" e "99999999" em "Dias"
- **ENTÃO** após cada edição a volta continua em "01/03/2028"
- **E** "Dias" mostra "Use um número inteiro de dias que resulte em uma data válida." e fica marcado como inválido
- **E** o botão Reservar fica desabilitado

#### Scenario: Zero dias calcula a volta no dia da ida

- **DADO** "Ida e volta", ida em 28/02/2028, volta em 01/03/2028 e "Dias" com "-1"
- **QUANDO** o usuário digita "0" em "Dias"
- **ENTÃO** a volta mostra "28/02/2028"
- **E** "Dias" fica sem erro e o botão Reservar fica habilitado

#### Scenario: Dias desabilitados não contam em só ida

- **DADO** "Ida e volta", ida em 28/02/2028 e "Dias" com "-1"
- **QUANDO** o usuário muda o tipo para "Só ida"
- **ENTÃO** "Dias" fica desabilitado e sem erro
- **E** o botão Reservar fica habilitado
