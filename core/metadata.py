"""Metadata inference from folder names and filename tokens (SPEC.md section 5).

Deterministic regex/token parsing only. Every value keeps its provenance:
``inferred``, ``manifest`` or ``manual``.

Example: ``raw/exp4/t1/cell01.tif`` -> experiment=exp4, timepoint=1, cell_id=cell01.
Note ``24h`` is a time value with a unit, not timepoint index 24.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

import pandas as pd

Provenance = Literal["inferred", "manifest", "manual"]

# Default recognisers: field name -> regex with a named group "value".
DEFAULT_PATTERNS: dict[str, str] = {
    "experiment": r"^(?:exp|experiment)[_-]?(?P<value>\d+)$",
    "timepoint": r"^(?:t|timepoint)[_-]?(?P<value>\d+)$",
    "time_value": r"^(?P<value>\d+(?:\.\d+)?)(?P<unit>h|min|s|d)$",
    "replicate": r"^(?:rep|replicate)[_-]?(?P<value>\d+)$",
    "cell_id": r"^cell[_-]?(?P<value>\d+)$",
    "fov": r"^(?:fov|field)[_-]?(?P<value>\d+)$",
}


@dataclass
class ParsingTemplate:
    """A reusable, user-confirmed set of parsing rules."""

    name: str
    patterns: dict[str, str] = field(default_factory=lambda: dict(DEFAULT_PATTERNS))
    delimiters: str = r"[_\-\s.]"
    directory_levels: dict[int, str] = field(default_factory=dict)  # depth -> field name
    ignored_tokens: list[str] = field(default_factory=list)


def tokenize(rel_path: str, template: ParsingTemplate) -> list[tuple[int, str]]:
    """Split a relative path into (directory depth, token) pairs."""
    raise NotImplementedError


def infer_metadata(keys: list[str], template: ParsingTemplate) -> pd.DataFrame:
    """One row per sample key with inferred fields, raw tokens and warnings."""
    raise NotImplementedError


def find_identity_collisions(metadata: pd.DataFrame, id_columns: list[str]) -> pd.DataFrame:
    """Rows whose normalised identity is not unique."""
    raise NotImplementedError
