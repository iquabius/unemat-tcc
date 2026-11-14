## ADDED Requirements

### Requirement: Bolão

O bolão deve permitir editar os gols do palpite de cada jogo. A pontuação deve usar o último placar recebido: três pontos pelo placar exato, um pelo vencedor ou empate correto e zero nos demais casos ou antes do primeiro lote. O total soma os pontos dos quatro jogos.

#### Scenario: editar o palpite recalcula os pontos e o total

- **QUANDO** com o segundo lote na tela, o usuário muda para 1 os gols do PAL no bolão
- **ENTÃO** o jogo FLA × PAL mostra 0 pontos e o total cai de 5 para 2 pontos
- **E** o palpite da linha mostra "1 × 1" e a linha perde o destaque
- **E** ao trocar o valor por -1, o campo e a linha mostram 0 gol do PAL e o total volta a 5 pontos
