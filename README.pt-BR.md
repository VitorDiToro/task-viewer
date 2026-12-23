# Task Viewer

[English](README.md) | **Português (Brasil)**

[![CI](https://github.com/VitorDiToro/task-viewer/actions/workflows/ci.yml/badge.svg)](https://github.com/VitorDiToro/task-viewer/actions/workflows/ci.yml)

Visualizador TUI (terminal) para backlogs no formato da skill **managing-backlog-tasks**: uma task por arquivo `backlog/task-N-<slug>.md`, com frontmatter YAML e as seções *Description*, *Acceptance Criteria* e *Implementation Steps*. Tema inspirado no [Dracula](https://draculatheme.com/).

O app só **lê**: nunca altera os arquivos do backlog.

## Instalação

```bash
uv tool install -e ~/Projects/Task_viewer   # instala o comando `task-viewer`
```

## Uso

```bash
task-viewer                             # diretório atual (ou o último backlog aberto)
task-viewer ~/Projects/KubaEq           # pasta do projeto…
task-viewer ~/Projects/KubaEq/backlog   # …ou a própria pasta backlog/
```

Dentro do app, `o` troca de projeto sem fechar: digite o caminho (com `→` para completar), escolha um recente ou navegue pela árvore (pastas com backlog aparecem com `◆`). Se o diretório não tiver backlog nem tasks, um alerta avisa e o quadro atual continua aberto.

## Idioma

A interface segue o idioma de exibição do sistema: **inglês**, **português do Brasil** ou **espanhol**. Qualquer outro idioma cai no inglês. Para usar outro idioma só numa execução:

```bash
LANGUAGE=pt_BR task-viewer   # ou es, en
```

No Linux e no macOS, o idioma vem de `LANGUAGE`, `LC_ALL`, `LC_MESSAGES` ou `LANG`, nesta ordem; no Windows, do idioma de exibição do Windows, quando nenhuma delas está definida. Os termos do formato das tasks (colunas, status, prioridades, campos e seções) não são traduzidos, e as teclas são as mesmas em todos os idiomas.

## Quadro

Três colunas: **To Do**, **In Progress** e **Done**. Tasks *Refused* ficam em Done, em vermelho, mais destacadas que as Done (apagadas). Status desconhecidos (ex.: `Blocked`) vão para To Do com `⚠`. Cada cartão mostra id, prioridade, título, progresso dos critérios e labels.

| Tecla | Ação |
|---|---|
| `← → ↑ ↓` / `h l k j` | navegar (cada coluna lembra a posição) |
| `Home` `End` `PgUp` `PgDn` | primeira, última, pular 5 |
| `Enter` / clique | abrir a task |
| `s` | alternar a ordem: prioridade → nome → id |
| `p` / `n` | ordenar por prioridade / por nome |
| `r` | inverter a ordem |
| `/` | filtrar por id, título, label ou assignee (`Enter` mantém, `Esc` limpa) |
| `o` / `Ctrl+O` | abrir outro diretório |
| `F5` / `Ctrl+R` | recarregar (o app também recarrega sozinho quando um `.md` muda) |
| `?` | ajuda |
| `q` / `Esc` | sair — pede confirmação: `s`/`y` = Sim, `n`/`Esc` = Não (ou clique) |

## Detalhes da task

Abre numa janela interna sobre o quadro. Cabeçalho na ordem: **ID, Title, Status, Child of, Dependencies, Related to** (os três últimos só quando existem), seguido de prioridade, labels, datas e `SP-spec`/`SP-plans`, e das seções da task.

| Tecla | Ação |
|---|---|
| `↑ ↓` / `k j` | rolar o texto (como no `less`) |
| `PgUp PgDn` / `b Espaço`, `Home End` / `g G` | página, início, fim |
| `Tab` / `Shift+Tab` | percorrer os campos, de forma circular: ID → Child of → Dependencies → Related to → Description → Acceptance Criteria → Implementation Steps → ID. O foco começa no ID sem destaque; o campo focado fica com fundo colorido |
| `← →` | num campo de vínculo, escolher a task vinculada |
| `Enter` / clique no vínculo | abrir a task vinculada por cima (pilha de janelas) |
| `q` / `Esc` | fechar a janela do topo e voltar à anterior |

Vínculos mostram o status da task de destino (`✓` Done, `✗` Refused, `◐` In Progress, `○` To Do) e `?` quando a task não existe no backlog. Se a task aberta for editada no disco, a janela se atualiza mantendo o foco e a rolagem.

## Robustez

- Arquivos com YAML inválido ou sem `id` são ignorados e listados num aviso (o topo mostra quantos).
- Ids duplicados: fica o arquivo mais antigo; os outros entram no aviso.
- `README.md` da pasta backlog é ignorado; CRLF e BOM são aceitos.
- Os diretórios recentes ficam em `$XDG_CONFIG_HOME/task-viewer/recent.json`.

## Desenvolvimento

```bash
uv sync
uv run pytest -q -n auto      # testes (lógica + interface via Textual Pilot)
uv run ruff check .           # lint
uv run ruff format .          # formatação
uv run task-viewer tests/fixtures/backlog
```

A CI (GitHub Actions) roda a cada pull request e a cada push na `main`: lint e formatação com Ruff, `uv.lock` em dia, e a suíte de testes com cobertura mínima de 93% no Linux e no Windows, em Python 3.11 e 3.14. O check **CI OK** resume o resultado e é o quality gate para o merge.

Arquitetura: a lógica pura (`model`, `parser`, `loader`, `sorting`, `board`, `focus`, `recent`, `i18n`) é independente da interface; `ui/` contém as telas Textual. Design em `docs/superpowers/specs/`, plano em `docs/superpowers/plans/`, tarefas em `backlog/`.

### Traduções

O texto-fonte é o inglês, no código, dentro de `_()` ou `ngettext()`. As traduções ficam em `src/task_viewer/locale/<idioma>/LC_MESSAGES/task_viewer.po`. Depois de mudar um texto:

```bash
uv run pybabel extract --add-location=file --sort-by-file -o messages.pot src/task_viewer
uv run pybabel update -i messages.pot -d src/task_viewer/locale -D task_viewer --no-fuzzy-matching --ignore-obsolete --width 100
# traduza as entradas novas nos .po e depois:
uv run pybabel compile -d src/task_viewer/locale -D task_viewer
```

Faça commit dos arquivos `.po` e `.mo`. Os testes falham se uma tradução estiver faltando, sobrando ou não compilada.

## Licença

Distribuído sob a licença [MIT](LICENSE).
