"""Shared pytest fixtures. All test data is synthetic and created in tmp_path."""

from __future__ import annotations

from pathlib import Path

import pytest

from core.config import AppConfig, ensure_storage_dirs


@pytest.fixture
def app_config(tmp_path: Path) -> AppConfig:
    config = AppConfig(data_dir=tmp_path / "data")
    ensure_storage_dirs(config)
    return config
