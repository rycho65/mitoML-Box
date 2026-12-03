import os
from pathlib import Path

from core.config import load_config


def test_defaults_and_extra_roots(tmp_path: Path):
    a, b = tmp_path / "a", tmp_path / "b"
    cfg = load_config(
        {"MITOML_DATA_DIR": str(tmp_path / "d"), "MITOML_DATASET_ROOTS": f"{a}{os.pathsep}{b}"}
    )
    assert cfg.data_dir == (tmp_path / "d").resolve()
    assert cfg.dataset_roots == (cfg.datasets_dir, cfg.uploads_dir, a.resolve(), b.resolve())
