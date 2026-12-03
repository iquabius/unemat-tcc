### Requirement: Filtro de jogos por time

O campo Time deve pedir ao servidor os jogos cuja sigla contém a busca, sem distinguir caixa nem espaços nas pontas, 300 ms após a última edição, e o servidor responde em 500 ms. Uma nova edição e a saída cancelam a espera e o pedido em andamento, e a tabela anterior fica até a resposta. Campo vazio mostra todos. A seleção que sai é limpa, a navegação percorre só os resultados e os lotes continuam atualizando a lista. Sem resultado, mostra “Nenhum jogo encontrado.”.

#### Scenario: sair cancela a busca pendente

- **DADO** o painel aberto há 300 ms sem enviar pedidos antes da primeira edição
- **DADO** um filtro digitado há 299 ms
- **QUANDO** o painel sai da tela
- **ENTÃO** o servidor simulado não recebe o pedido agendado

#### Scenario: sair cancela o pedido em andamento

- **DADO** um filtro digitado há 300 ms, com o pedido à espera da resposta
- **QUANDO** o painel sai da tela
- **ENTÃO** nenhum pedido fica aberto

#### Scenario: a edição nova cancela o pedido em andamento

- **DADO** a busca FLA digitada há 300 ms, com o pedido à espera da resposta
- **QUANDO** o usuário troca a busca por GRE
- **ENTÃO** nenhum pedido fica aberto, a resposta de FLA não chega à tela, e as quatro linhas ficam até 800 ms após a edição, quando a tabela mostra só GRE × INT

#### Scenario: só a última busca chega à tela

- **QUANDO** o usuário digita FLA e, 200 ms depois, GRE
- **ENTÃO** só um pedido sai, 300 ms após a última edição, e a tabela anterior permanece até a resposta, 500 ms depois, quando mostra só GRE × INT

#### Scenario: o filtro limpa a seleção de um jogo que saiu

- **QUANDO** o usuário seleciona GRE × INT e busca FLA
- **ENTÃO** o painel mostra “Nenhum jogo selecionado.” e os botões ficam desabilitados

#### Scenario: a busca vazia restaura os jogos após uma busca sem resultado

- **QUANDO** o usuário busca XYZ e depois apaga a busca
- **ENTÃO** a mensagem de falta de jogos some e as quatro linhas voltam

#### Scenario: o jogo filtrado continua recebendo placares

- **QUANDO** o usuário digita " fla ", no minuto 0 do FLA × PAL, e chega o lote do minuto 2
- **ENTÃO** a única linha é FLA × PAL e seu placar passa de 0 × 0 a 1 × 0

#### Scenario: o anterior que fica desabilitado passa o foco ao próximo entre dois resultados

- **DADO** a busca C, com COR × SAO e CAM × CRU na tabela, e o CAM × CRU selecionado, com o foco no "Anterior"
- **QUANDO** o usuário clica no "Anterior", e o COR × SAO, o primeiro resultado, fica selecionado
- **ENTÃO** o foco passa ao "Próximo", que estava desabilitado até a seleção mudar
