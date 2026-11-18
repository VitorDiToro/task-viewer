import shutil
from pathlib import Path

import pytest

FIXTURES = Path(__file__).parent / "fixtures"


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
