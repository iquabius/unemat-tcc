# Contador

## Purpose

O *Counter* de Kiss (2014, §3.3, p. 17) fornece o contador único da
primeira rodada, preservado em `versoes/base.md`. A segunda rodada
acrescenta a coleção com total.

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
