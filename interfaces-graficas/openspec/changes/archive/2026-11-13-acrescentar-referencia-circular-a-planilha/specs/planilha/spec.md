## ADDED Requirements

### Requirement: Referência circular

A Planilha deve gravar a fórmula e marcar com "#CICLO" cada célula que
depende de si, sem avaliá-la. As demais seguem as regras de propagação
e erro. Ao desfazer o ciclo, as células voltam a avaliar na ordem das
dependências. Com uma célula do ciclo selecionada, a região de status
mostra "Referência circular: a fórmula depende do próprio valor. Mude uma das células com #CICLO.".

#### Scenario: ciclo indireto é gravado sem avaliação

- **QUANDO** o usuário aplica "=A7" em A8 na planilha inicial
- **ENTÃO** A7 e A8 mostram "#CICLO" e a barra mostra "=A7"
- **E** o contador de avaliações fica igual
- **E** a região de status anuncia a referência circular

#### Scenario: ciclo direto propaga erro às dependentes

- **QUANDO** o usuário aplica "=A3" em A3 na planilha inicial
- **ENTÃO** A3 mostra "#CICLO" e A6 e A7 mostram "#ERRO"
- **E** o contador de avaliações sobe 2
- **E** ao selecionar A6 aparece a mensagem de erro e ao selecionar A1 ela some

#### Scenario: corrigir a referência volta a avaliar

- **DADO** o ciclo indireto entre A7 e A8
- **QUANDO** o usuário aplica "=A2" em A8
- **ENTÃO** A8 mostra "450,00" e A7 mostra "750,00"
- **E** o contador de avaliações sobe 2 e a mensagem fica vazia

#### Scenario: sair de um ciclo reavalia mesmo se uma referência continua em ciclo

- **DADO** A3 com "=A3+A1", A2 com "=A3" e A1 com "=A2"
- **QUANDO** o usuário aplica "3200" em A1
- **ENTÃO** A1 mostra "3.200,00", A2 mostra "#ERRO" e A3 mostra "#CICLO"
