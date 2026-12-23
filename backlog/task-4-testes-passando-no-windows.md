---
id: task-4
title: Testes passando no Windows
status: Done
assignee: []
created_date: '2026-12-23 01:21'
labels: [tests]
dependencies: []
priority: medium
child_of: ''
related_to: [task-5]
SP-spec: ''
SP-plans: []
---

## Description

Why: no Windows, 7 dos 126 testes falham, embora o app funcione. Os testes gravam e leem arquivos
sem informar a codificação (o Windows usa cp1252 por padrão e quebra nos acentos), esperam caminhos
com `/` em vez de `\` e dependem de como o `~` é expandido, que no Windows usa `USERPROFILE` e não
só `HOME`.

## Acceptance Criteria

- [x] #1 A suíte completa passa no Windows
- [x] #2 A suíte continua passando no Linux
- [x] #3 Nenhuma mudança no comportamento do app só para satisfazer os testes

## Implementation Steps

1. Ler e gravar os arquivos dos testes sempre em UTF-8
2. Comparar caminhos de forma independente do separador do sistema
3. Simular a pasta do usuário de um jeito que valha também no Windows
4. Rodar a suíte no Windows e no Linux
