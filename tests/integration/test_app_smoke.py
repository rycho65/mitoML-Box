"""Start every page headlessly with Streamlit's AppTest and check it renders without errors."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

REPO = Path(__file__).resolve().parents[2]
PAGES = sorted((REPO / "app_pages").glob("*.py"))


@pytest.fixture(autouse=True)
def isolated_data_dir(tmp_path, monkeypatch):
    monkeypatch.setenv("MITOML_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.chdir(REPO)


def test_app_entry_runs():
    at = AppTest.from_file(str(REPO / "app.py")).run(timeout=30)
    assert not at.exception


@pytest.mark.parametrize("page", PAGES, ids=lambda p: p.stem)
def test_page_renders(page):
    at = AppTest.from_file(str(page)).run(timeout=30)
    assert not at.exception
