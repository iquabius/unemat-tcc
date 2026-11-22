### Requirement: Filtro de jogos por time

O campo Time deve pedir ao servidor os jogos cuja sigla contém a busca, sem distinguir caixa nem espaços nas pontas, 300 ms após a última edição. Uma nova edição e a saída cancelam o pedido anterior. Campo vazio mostra todos. A seleção que sai é limpa, a navegação percorre só os resultados e os lotes continuam atualizando a lista. Sem resultado, mostra “Nenhum jogo encontrado.”.

#### Scenario: sair cancela a busca pendente

- **DADO** o painel aberto há 300 ms sem enviar pedidos antes da primeira edição
- **DADO** um filtro digitado há 299 ms
- **QUANDO** o painel sai da tela
- **ENTÃO** o servidor simulado não recebe o pedido agendado

#### Scenario: só a última busca chega à tela após 300 ms

- **QUANDO** o usuário digita FLA e, 200 ms depois, GRE
- **ENTÃO** a tabela anterior permanece até 300 ms após a última edição, então mostra só GRE × INT

#### Scenario: o filtro limpa a seleção de um jogo que saiu

- **QUANDO** o usuário seleciona GRE × INT e busca FLA
- **ENTÃO** o painel mostra “Nenhum jogo selecionado.” e os botões ficam desabilitados

#### Scenario: a busca vazia restaura os jogos após uma busca sem resultado

- **QUANDO** o usuário busca XYZ e depois apaga a busca
- **ENTÃO** a mensagem de falta de jogos some e as quatro linhas voltam

#### Scenario: o jogo filtrado continua recebendo placares

- **QUANDO** o usuário digita " fla ", no minuto 0 do FLA × PAL, e chega o lote do minuto 2
- **ENTÃO** a única linha é FLA × PAL e seu placar passa de 0 × 0 a 1 × 0
