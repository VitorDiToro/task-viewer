---
id: task-10
title: Interface em inglês, português e espanhol
status: To Do
assignee: []
created_date: '2026-12-23 17:30'
labels: [tui, i18n]
dependencies: []
priority: medium
child_of: ''
related_to: []
SP-spec: docs/superpowers/specs/2026-12-23-i18n-design.md
SP-plans: [docs/superpowers/plans/2026-12-23-i18n.md]
---

## Description

Why: a interface só existe em português, com os textos direto no código, o que deixa de fora quem
não lê o idioma. Ela passa a seguir o idioma do sistema, com inglês, português do Brasil e espanhol,
e volta ao inglês quando o idioma não é suportado ou falta uma tradução.

## Acceptance Criteria

- [ ] #1 A interface e o `--help` aparecem em inglês, português do Brasil ou espanhol, conforme o idioma do sistema, no Linux e no Windows
- [ ] #2 Com o sistema em outro idioma, a interface aparece em inglês; uma frase sem tradução também
- [ ] #3 Os termos do formato das tasks (colunas, status, prioridades, campos e seções) e as teclas são os mesmos nos três idiomas
- [ ] #4 A CI reprova um PR com tradução faltando, sobrando ou não compilada
- [ ] #5 Os READMEs explicam como o idioma é escolhido e como atualizar as traduções

## Implementation Steps

1. Detectar o idioma do sistema e carregar as traduções
2. Passar os textos do código para inglês e marcá-los para tradução
3. Traduzir para português do Brasil e espanhol
4. Verificar as traduções nos testes e conferir as telas nos três idiomas
5. Atualizar os READMEs
