"""Saved runs and reproducibility records (SPEC.md section 12).

Each explicit analysis run gets a unique ID and a folder containing
``config.json`` (dataset fingerprint, cohort, features, preprocessing, seed,
algorithm settings, package versions) and CSV/Parquet result tables.
Estimator objects are never pickled.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pandas as pd


@dataclass
class RunRecord:
    run_id: str
    analysis: str  # "explorer" | "pca" | "logistic"
    created_utc: str
    config: dict[str, Any]
    path: Path


def new_run_id(analysis: str) -> str:
    raise NotImplementedError


def package_versions() -> dict[str, str]:
    """Versions of the scientific packages used, for the run record."""
    raise NotImplementedError


def save_run(
    runs_dir: Path, analysis: str, config: dict[str, Any], tables: dict[str, pd.DataFrame]
) -> RunRecord:
    raise NotImplementedError


def list_runs(runs_dir: Path) -> list[RunRecord]:
    raise NotImplementedError


def load_run(run_dir: Path) -> tuple[RunRecord, dict[str, pd.DataFrame]]:
    raise NotImplementedError
