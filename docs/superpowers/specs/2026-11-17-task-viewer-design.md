# Task Viewer — design

Backlog task: task-1

Data: 2026-11-17. Autor das decisões: Claude (o usuário delegou todas as decisões e aprovou de antemão).

## 1. Intenção

Um visualizador TUI (terminal) para as tasks no formato da skill `managing-backlog-tasks`: uma task por arquivo `backlog/task-N-<slug>.md`, com frontmatter YAML (`id`, `title`, `status`, `priority`, `dependencies`, `child_of`, `related_to`, …) e as seções `## Description`, `## Acceptance Criteria`, `## Implementation Steps` (e, nas recusadas, `## Reason for refusal`).

O usuário trabalha em vários projetos com esse formato e quer **ler** o backlog de qualquer um deles sem sair do terminal, alternando de projeto sem reiniciar o programa, navegando pelo teclado (estilo `less`) e seguindo os vínculos entre tasks.

## 2. Objetivos

1. Escolher pela interface o diretório lido; trocar de projeto sem fechar o app.
2. Aceitar tanto a pasta `backlog/` quanto a pasta do projeto que a contém. Fora disso, alerta: nenhuma estrutura de backlog/tasks encontrada.
3. Quadro em 3 colunas: **To Do**, **In Progress**, **Done** (Refused aparece em Done; Done em cor mais apagada que Refused).
4. Ordenar por nome e por prioridade.
5. Navegar entre as tasks pelo teclado e pelo mouse; Enter/clique abre a janela de detalhes.
6. Janela de detalhes com cabeçalho na ordem: Id, Title, Status, Child of, Dependencies, Related to (os três últimos só se existirem).
7. ↑/↓ rolam o texto (como `less`). TAB / Shift+TAB circulam pelo foco: ID → (Child of) → (Dependencies) → (Related to) → Description → Acceptance Criteria → Implementation Steps → ID. O foco inicial é o ID, **sem destaque**; ao voltar ao ID pelo ciclo, ele aparece destacado. Campo em foco = fundo colorido.
8. Em campos de vínculo, ←/→ escolhem a task vinculada; Enter ou clique a abre **por cima** (pilha). `q`/`Esc` fecham a janela do topo e voltam à anterior.
9. Na tela principal, `q`/`Esc` abrem o pop-up "Deseja realmente sair?" com **Sim** / **Não** clicáveis; teclado: `s`/`y` = Sim, `n`/`Esc` = Não. O `S` e o `N` aparecem sublinhados.
10. Cores do tema Dracula.

## 3. Não-objetivos

- Editar tasks (criar, mudar status, marcar critérios). É um **visualizador**; o arquivo `.md` continua sendo a fonte da verdade, editado pelo agente ou pelo editor.
- Abrir specs/plans (`SP-spec`, `SP-plans`) — mostrados apenas como caminhos.
- Windows/macOS não são alvo de teste (deve funcionar, mas só Linux é verificado).

## 4. Anti-objetivos

- Alterar qualquer arquivo do backlog lido (o app nunca escreve em `backlog/`).
- Travar ou fechar por causa de um arquivo malformado: ele é pulado e contado como aviso.
- Perder o projeto aberto quando o novo diretório escolhido é inválido.

## 5. Abordagens consideradas

| Abordagem | Prós | Contras |
|---|---|---|
| **Python + Textual** (escolhida) | Telas modais com pilha nativa, mouse, CSS, tema `dracula` embutido, `Markdown` widget, testes headless com `App.run_test()`/Pilot | Depende do Python ≥ 3.11 |
| Go + Bubble Tea | Binário único, rápido | Pilha de janelas, scroll e mouse feitos à mão; testes de UI mais trabalhosos |
| Rust + Ratatui | Binário único | Tudo imediato-modo; muito código de UI para o mesmo resultado |

Escolha: **Textual**. A pilha de telas pedida (abrir task sobre task, fechar e voltar) é exatamente o `push_screen`/`pop_screen` do Textual, e o Pilot permite TDD de verdade da interação (teclas, cliques, foco). O usuário já usa Python + `uv` no KubaEq.

## 6. Arquitetura

Pacote `task_viewer` (layout `src/`), gerenciado com `uv`. Lógica pura separada da UI, para ser testada sem terminal:

| Módulo | Responsabilidade |
|---|---|
| `model` | `Task` (dataclass imutável), `Status`, `Priority`, `Column` |
| `parser` | Lê um `.md`: frontmatter (PyYAML `safe_load`) + seções `## ` em ordem. Erros viram `ParseError` com mensagem |
| `loader` | `resolve_backlog_dir(path)`: (1) o próprio diretório tem tasks → ele; (2) `path/backlog` tem tasks → ele; senão `BacklogNotFound`. `load_backlog(path)` → `Backlog(dir, tasks, warnings)` |
| `sorting` | `SortKey` (`ID`, `NAME`, `PRIORITY`) + direção; ordenação estável, nome sem acento e sem caixa, prioridade `high > medium > low > desconhecida`, desempate por id numérico |
| `board` | Agrupa por coluna e guarda a seleção (coluna, linha) com movimentos ←→↑↓, Home/End; preserva a task selecionada entre recargas/reordenações |
| `focus` | `FocusRing`: lista de campos focáveis (só os que existem), índice atual, `highlighted` (falso só no estado inicial), `next/prev`, e o índice da task escolhida dentro de um campo de vínculo (`left/right`) |
| `recent` | Lista de diretórios recentes em `$XDG_CONFIG_HOME/task-viewer/recent.json` (no máximo 10). Falha de I/O é ignorada |
| `ui/` | `TaskViewerApp`, `BoardScreen`, `TaskDetailScreen`, `ConfirmQuitScreen`, `OpenDirScreen`, `AlertScreen`, `HelpScreen`, widgets (`TaskCard`, `LinkChip`), CSS `app.tcss` |

Fluxo: `cli.main(argv)` → `TaskViewerApp(start_path)` → `load_backlog` → `BoardScreen`. Abrir diretório: `OpenDirScreen` devolve um caminho → `load_backlog`; se `BacklogNotFound`, `AlertScreen` e o quadro atual fica como está.

### 6.1 Formato lido

- Arquivo de task: qualquer `*.md` no diretório (exceto `README.md`) cujo frontmatter tenha `id`. Isso aceita tanto `task-4-x.md` quanto nomes fora do padrão.
- Campos ausentes ganham padrão (`status` → To Do, `priority` → medium, listas → vazias). `dependencies`/`related_to` aceitam lista ou string única.
- Status, sem diferenciar maiúsculas: `To Do`, `In Progress`, `Done`, `Refused`. Status desconhecido vai para **To Do** com um selo de aviso.
- Seções: todas as `## ` na ordem do arquivo. As três padrão são focáveis; outras (ex.: `Reason for refusal`) são exibidas, não focáveis.
- Checkboxes `- [ ]` / `- [x]` são renderizados como ☐ / ☑.

## 7. Interface

### 7.1 Quadro (tela principal)

```
 Task Viewer  ~/Projects/KubaEq/backlog                    19 tasks · ordem: prioridade ↓
┌ To Do (11) ──────────────┐┌ In Progress (1) ─────────┐┌ Done (7) ────────────────┐
│ ▌task-9  ● medium        ││ ▌task-12 ▲ high           ││ ▌task-1  ✓ Done           │
│  Fase 2: GUI             ││  Taxa do DSP a 44,1 …     ││  Fase 1: núcleo e CLI     │
│  ☑ 0/6  fase2 gui        ││  ☑ 2/4 ━━━━━──            ││ ▌task-17 ✗ Refused        │
│ ...                      ││                           ││  Relação com o open-auri  │
└──────────────────────────┘└───────────────────────────┘└───────────────────────────┘
 o abrir  s ordenar  r inverter  / filtrar  F5 recarregar  ? ajuda  q sair
```

- Cartão: id, prioridade (▲ high em vermelho/laranja, ● medium amarelo, ▼ low ciano), título, progresso dos critérios (☑ feitos/total), labels.
- Done: cartão inteiro em cinza-azulado (`comment` do Dracula). Refused: borda e selo em vermelho Dracula, título em texto normal riscado — mais chamativo que Done.
- Teclas: ←/→ (ou h/l) trocam de coluna, ↑/↓ (ou k/j) trocam de cartão, Home/End, Enter abre. Clique abre.
- Ordenação: `s` circula **prioridade → nome → id**; `r` inverte a direção; `p` e `n` vão direto para prioridade e nome. O estado aparece no cabeçalho.
- `o` (ou `Ctrl+O`) abre o seletor de diretório; `F5`/`Ctrl+R` recarrega; `/` filtra por texto (id, título, labels); `?` ajuda.
- Recarga automática: a cada 2 s compara os `mtime` dos `.md`; mudou → recarrega mantendo a seleção (útil enquanto o agente edita as tasks).

### 7.2 Seletor de diretório

Modal com um `Input` (caminho, com `~` expandido e autocompletar de diretórios), a lista de **recentes** e uma `DirectoryTree` a partir do diretório atual/home. Enter no input, Enter num recente ou seleção na árvore confirma. `Esc` cancela. Caminho inválido → `AlertScreen` "Nenhuma estrutura de backlog e tasks foi encontrada em <caminho>". O alerta fecha com Enter/Esc/clique em OK.

### 7.3 Detalhes da task

```
╭─ task-9 ───────────────────────────────────────────────────╮
│ ID            task-9                                        │
│ Title         Fase 2: GUI                                   │
│ Status        To Do                                         │
│ Dependencies  [task-3 ✓]                                    │
│ Related to    [task-19 ●]                                   │
│ Priority medium · Labels fase2, gui · Created 2026-11-17   │
│ ─────────────────────────────────────────────────────────── │
│ Description                                                 │
│   A CLI aplica perfis, mas ...                              │
│ Acceptance Criteria                                         │
│   ☐ #1 Mockups ...                                          │
│ Implementation Steps                                        │
│   1. ...                                                    │
╰─ ↑↓ rolar  Tab campos  ←→ vínculos  Enter abrir  q/Esc fechar ╯
```

- Janela interna sobre o quadro (modal com o fundo esmaecido), ocupando ~90% da tela.
- Ordem do cabeçalho exatamente: Id, Title, Status, Child of, Dependencies, Related to. Uma linha secundária (não focável) traz priority, assignee, labels, created, SP-spec/SP-plans.
- Foco: começa no ID sem destaque. TAB/Shift+TAB circulam (ver objetivo 7); o campo focado ganha fundo `current-line`/roxo do Dracula e a rolagem o traz para a vista.
- ↑/↓ rolam uma linha; PgUp/PgDn/espaço/b uma página; Home/End/g/G início/fim — como `less`.
- Vínculos: chips com o status da task vinculada (✓ Done, ✗ Refused, ◐ In Progress, ○ To Do, ? não encontrada). No campo focado, ←/→ movem a seleção entre chips; Enter abre a escolhida por cima. Clique num chip abre direto. Vínculo para task inexistente → aviso (toast), nada abre.
- `q`/`Esc` fecham só a janela do topo.

### 7.4 Confirmar saída

Pop-up centralizado: "Deseja realmente sair?" com os botões `Sim` e `Não` (S e N sublinhados, Não com o foco inicial para evitar saída acidental). `s`/`y` → sai; `n`/`Esc` → fecha o pop-up. Clique nos botões funciona. Enter aciona o botão focado; ←/→ e Tab trocam o botão.

### 7.5 Cores (Dracula)

Background `#282a36`, Current Line `#44475a`, Foreground `#f8f8f2`, Comment `#6272a4`, Cyan `#8be9fd`, Green `#50fa7b`, Orange `#ffb86c`, Pink `#ff79c6`, Purple `#bd93f9`, Red `#ff5555`, Yellow `#f1fa8c`. Usar o tema `dracula` embutido do Textual mais variáveis próprias no `app.tcss`. To Do = cyan, In Progress = orange, Done = green (títulos das colunas), seleção = roxo.

## 8. CLI

`task-viewer [CAMINHO]` — padrão: diretório atual; se ele não tiver backlog, abre o último recente válido; se nada servir, abre o seletor com o alerta. `--version`. Instalação global com `uv tool install -e .`.

## 9. Testes (TDD)

- Unidade: `parser`, `loader`, `sorting`, `board`, `focus`, `recent` com fixtures em `tests/fixtures/` (inclui uma cópia sintética no formato real, task recusada, arquivo malformado, status desconhecido).
- UI com `App.run_test()` + Pilot: abrir task com Enter e clique, ciclo de TAB/Shift+TAB e destaque, ←/→ em vínculos, pilha de janelas, `q`/`Esc`, pop-up de saída com as 4 teclas e os 2 cliques, troca de diretório válida e inválida, ordenação.
- Verificação visual: screenshots SVG convertidos em PNG e inspecionados, e uso real contra `~/Projects/KubaEq`.

## 10. Decisões tomadas pelo Claude (o usuário delegou)

1. Textual + PyYAML; Python ≥ 3.11; `uv`.
2. Ordem do TAB segue a ordem visual (vínculos ficam entre ID e Description), de modo que Implementation Steps → ID continua circular como pedido.
3. "Foco numa task listada" abre com **Enter** (não ao simplesmente focar), para que ←/→ possam percorrer os vínculos sem abrir janelas sem querer.
4. Diretório com `backlog/` vazia conta como "não encontrado" (sem tasks não há o que ler).
5. Extras: filtro `/`, recarga automática, recentes, ajuda `?`, progresso dos critérios, status nos chips de vínculo.
6. Textos da UI em pt-BR; nomes de campos/colunas como no formato (ID, Title, To Do, …).
7. O próprio projeto usa `backlog/` no formato da skill (dogfooding).
