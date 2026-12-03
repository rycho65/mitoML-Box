"""Shared analysis controls (SPEC.md section 7): unit of analysis, filtering,
feature selection and missing/constant feature handling.

Supervised preprocessing (imputation, scaling) is NOT fitted here on the full
dataset; it belongs inside the logistic regression pipeline.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

import pandas as pd

Unit = Literal["image", "object"]
MissingStrategy = Literal["complete_case", "median_impute"]


@dataclass
class AnalysisSelection:
    """The cohort and features an analysis runs on. Saved with every run."""

    unit: Unit = "image"
    features: list[str] = field(default_factory=list)
    filters: dict[str, list[str]] = field(default_factory=dict)  # column -> kept values
    missing: MissingStrategy = "complete_case"
    standardize: bool = True


@dataclass
class FeatureDiagnostics:
    missing_counts: pd.Series
    nonfinite_counts: pd.Series
    constant_features: list[str]


def apply_filters(table: pd.DataFrame, selection: AnalysisSelection) -> pd.DataFrame:
    """Return the filtered cohort (no rows are modified)."""
    raise NotImplementedError


def diagnose_features(table: pd.DataFrame, features: list[str]) -> FeatureDiagnostics:
    """Count missing/nonfinite values and find constant features."""
    raise NotImplementedError
