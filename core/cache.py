"""On-disk feature cache (SPEC.md section 6).

Cache key = fingerprint of raw + mask file contents + extraction settings +
feature extraction version. Changing any of these invalidates the entry;
changing a manifest or plot setting does not.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd


def file_fingerprint(path: Path) -> str:
    """Content hash of one file (e.g. SHA-256)."""
    raise NotImplementedError


def cache_key(raw_path: Path, mask_path: Path, settings: object, version: str) -> str:
    """Combine source fingerprints and settings into one key."""
    raise NotImplementedError


def load_cached(cache_dir: Path, key: str) -> pd.DataFrame | None:
    """Return the cached table, or None if absent."""
    raise NotImplementedError


def save_cached(cache_dir: Path, key: str, table: pd.DataFrame) -> Path:
    """Store a table as Parquet under its key."""
    raise NotImplementedError
