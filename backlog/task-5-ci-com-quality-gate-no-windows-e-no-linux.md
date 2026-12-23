---
id: task-5
title: CI com quality gate no Windows e no Linux
status: In Progress
assignee: []
created_date: '2026-12-23 02:08'
labels: [ci]
dependencies: []
priority: medium
child_of: ''
related_to: [task-4]
SP-spec: ''
SP-plans: []
---

## Description

Why: hoje nada valida um pull request antes do merge. Os testes que falhavam no Windows (task-4)
passaram despercebidos porque a suíte só era rodada à mão, no Linux. Cada PR aberto deve ser
validado automaticamente no Windows e no Linux, e só pode entrar na `main` se passar por um
quality gate.

## Acceptance Criteria

- [ ] #1 Todo PR aberto ou atualizado dispara a CI automaticamente
- [ ] #2 A suíte de testes roda no Windows e no Linux, na menor e na maior versão de Python suportadas
- [ ] #3 A CI reprova o PR se houver erro de lint, código fora da formatação, lockfile desatualizado ou cobertura abaixo do piso
- [ ] #4 Um único check resume o resultado e pode ser exigido pela proteção da `main`

## Implementation Steps

1. Definir as regras de lint e formatação no próprio repositório e deixar o código em conformidade
2. Medir a cobertura atual e fixar um piso
3. Criar o workflow com os jobs de qualidade e a matriz de testes
4. Adicionar o job final que consolida o resultado
5. Validar a CI num PR real
6. Exigir o check na proteção da `main`
