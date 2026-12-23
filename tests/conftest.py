import shutil
from pathlib import Path

import pytest

from task_viewer import i18n

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture(autouse=True)
def english(monkeypatch):
    """Testes não dependem do idioma da máquina; quem precisa de outro chama `activate`."""
    monkeypatch.setenv("LANGUAGE", "en")
    i18n.activate("en")
    yield
    i18n.activate("en")


@pytest.fixture
def fixture_backlog() -> Path:
    return FIXTURES / "backlog"


@pytest.fixture
def project(tmp_path: Path, fixture_backlog: Path) -> Path:
    """Cópia descartável de um projeto com backlog/ (sem o arquivo quebrado)."""
    proj = tmp_path / "proj"
    shutil.copytree(fixture_backlog, proj / "backlog")
    (proj / "backlog" / "task-6-quebrada.md").unlink()
    return proj
