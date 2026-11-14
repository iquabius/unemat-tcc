## ADDED Requirements

### Requirement: Reconexão após queda

Após a queda do servidor simulado, o painel deve mostrar "Reconectando…",
manter o último lote e aguardar a reconexão do EventSource. O próximo
lote encerra o aviso e os gols novos contam desde o último lote mostrado.
Pausar ou sair da tela cancela a tentativa pendente.

#### Scenario: queda mantém o último lote enquanto reconecta

- **DADO** o painel aberto com lotes na tabela
- **QUANDO** o servidor interrompe a conexão aos 12,5 s
- **ENTÃO** a situação mostra "Reconectando…" e mantém o último lote

#### Scenario: o primeiro lote da reconexão encerra o aviso

- **DADO** o painel reconectando com frequência de 1 s
- **QUANDO** chegam o fim da espera de 2 s e o lote 1 s depois
- **ENTÃO** a situação fica vazia e permanece uma conexão aberta

#### Scenario: a pausa cancela a tentativa de reconexão

- **DADO** o painel reconectando
- **QUANDO** o usuário pausa e espera 3 s
- **ENTÃO** a situação mostra "Pausado." e nenhuma conexão fica aberta

#### Scenario: sair cancela a tentativa de reconexão

- **DADO** o painel reconectando
- **QUANDO** a página vai à rota "#/" e passam 3 s
- **ENTÃO** nenhuma conexão nem relógio fica aberto
