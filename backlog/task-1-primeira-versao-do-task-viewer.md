---
id: task-1
title: Primeira versão do Task Viewer
status: In Progress
assignee: []
created_date: '2026-11-17 20:39'
labels: [tui]
dependencies: []
priority: high
child_of: ''
related_to: []
SP-spec: docs/superpowers/specs/2026-11-17-task-viewer-design.md
SP-plans: [docs/superpowers/plans/2026-11-17-task-viewer.md]
---

## Description

Why: as tasks da skill `managing-backlog-tasks` ficam em arquivos `.md` soltos; lê-las em vários projetos pede abrir arquivo por arquivo. Um visualizador TUI mostra o backlog de qualquer projeto em quadro, segue os vínculos entre tasks e troca de projeto sem reiniciar.

## Acceptance Criteria

- [ ] #1 Escolher o diretório pela interface, aceitando a pasta `backlog/` ou a do projeto; alerta quando nenhuma estrutura é encontrada
- [ ] #2 Quadro To Do / In Progress / Done, com Refused em Done e mais destacada que Done
- [ ] #3 Ordenação por nome e por prioridade
- [ ] #4 Navegação por teclado e mouse; Enter/clique abre os detalhes
- [ ] #5 Detalhes com cabeçalho Id, Title, Status, Child of, Dependencies, Related to; ↑↓ rolam; TAB/Shift+TAB circulares com destaque
- [ ] #6 ←→ nos vínculos e abertura em pilha; q/Esc fecham a janela do topo
- [ ] #7 Pop-up de saída com Sim/Não clicáveis e as teclas s, y, n, Esc
- [ ] #8 Tema Dracula; testes automatizados cobrindo a lógica e a interação

## Implementation Steps

1. Ler e validar o formato das tasks.
2. Montar o quadro com ordenação e navegação.
3. Janela de detalhes com foco circular e vínculos em pilha.
4. Seletor de diretório, alertas e confirmação de saída.
5. Extras: filtro, recarga automática, recentes, ajuda.
6. Verificar contra backlogs reais e instalar o comando.
