---
id: task-2
title: Reescrita do Task Viewer em Rust
status: To Do
assignee: []
created_date: '2026-11-27 18:45'
labels: [tui, rust]
dependencies: []
priority: high
child_of: ''
related_to: [task-3]
SP-spec: ''
SP-plans: []
---

## Description

Why: o Task Viewer vai acompanhar o plugin `task-trail` do marketplace `ditoro-plugins`, e quem
instala o plugin deveria conseguir usar o quadro sem montar um ambiente Python. Um binário único,
sem dependências, resolve isso. Rust foi a linguagem escolhida.

As duas versões passam a conviver neste repositório: a versão Python continua funcionando como
está, e a versão Rust é escrita ao lado dela. Por ora o código fica duplicado de propósito.

Open: depois da paridade, a versão Python é mantida, congelada ou removida?
Open: como o repositório se organiza para abrigar as duas versões sem uma atrapalhar a outra.

## Acceptance Criteria

- [ ] #1 A versão Rust lê o mesmo formato de task que a versão Python, com a mesma tolerância a arquivos inválidos, ids duplicados, CRLF e BOM
- [ ] #2 Quadro, detalhes com vínculos em pilha, seletor de diretório, filtro, ordenação, recarga automática, recentes, ajuda e confirmação de saída se comportam como na versão Python, com as mesmas teclas
- [ ] #3 A versão Rust gera um único executável que roda sem nenhuma dependência instalada
- [ ] #4 Testes automatizados cobrem a lógica e a interação da versão Rust
- [ ] #5 A versão Python continua instalável e com os testes passando
- [ ] #6 O README explica as duas versões e como instalar e desenvolver cada uma

## Implementation Steps

1. Organizar o repositório para abrigar as duas versões.
2. Portar a leitura e a validação das tasks, com os mesmos casos de teste.
3. Portar o quadro, a ordenação e a navegação.
4. Portar a janela de detalhes, o seletor de diretório e os extras.
5. Verificar contra backlogs reais, lado a lado com a versão Python.
