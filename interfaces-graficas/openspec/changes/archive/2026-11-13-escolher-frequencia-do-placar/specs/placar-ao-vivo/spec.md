## ADDED Requirements

### Requirement: Frequência dos lotes

A lista Frequência deve oferecer 1, 5 e 10 s, inicialmente 1 s. A escolha deve chegar ao servidor simulado por um pedido separado e reagendar os lotes na mesma conexão, contando o intervalo novo desde o pedido.

#### Scenario: a nova frequência mantém a conexão e adia o lote

- **QUANDO** o usuário escolhe 5 s com o segundo lote na tela
- **ENTÃO** durante 4 s a tabela fica igual, no quinto segundo o lote muda e a conexão continua aberta
