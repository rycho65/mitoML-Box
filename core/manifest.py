"""Optional CSV manifest loading and joining (SPEC.md section 5.3).

CSV contents are untrusted data. Joins are explicit: the user picks the key
columns and the manifest granularity, and sees cardinality, unmatched keys,
duplicates and conflicts before accepting.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

import pandas as pd

Granularity = Literal["experiment", "replicate", "cell", "image"]


@dataclass
class JoinPreview:
    """What would happen if the join were accepted."""

    cardinality: str  # e.g. "many-to-one"
    unmatched_left: pd.DataFrame
    unmatched_right: pd.DataFrame
    duplicate_keys: pd.DataFrame
    conflicts: pd.DataFrame
    warnings: list[str] = field(default_factory=list)


def read_manifest(path: Path) -> pd.DataFrame:
    """Read a manifest CSV as strings (no silent type coercion)."""
    raise NotImplementedError


def preview_join(
    metadata: pd.DataFrame,
    manifest: pd.DataFrame,
    keys: list[str],
    granularity: Granularity,
) -> JoinPreview:
    """Compute a join preview without changing either table."""
    raise NotImplementedError


def apply_join(metadata: pd.DataFrame, manifest: pd.DataFrame, keys: list[str]) -> pd.DataFrame:
    """Apply an accepted join; manifest columns are marked with provenance 'manifest'."""
    raise NotImplementedError
