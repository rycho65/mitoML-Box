"""Feature Explorer computations (SPEC.md section 8). Descriptive only:
no hypothesis tests or causal claims."""

from __future__ import annotations

import pandas as pd


def group_summary(table: pd.DataFrame, feature: str, group: str) -> pd.DataFrame:
    """n, mean, median, std and IQR of ``feature`` per ``group`` value."""
    raise NotImplementedError


def correlation_with_numeric(table: pd.DataFrame, feature: str, other: str) -> dict[str, float]:
    """Pearson and Spearman correlation plus n, over complete pairs."""
    raise NotImplementedError


def feature_correlation_matrix(table: pd.DataFrame, features: list[str]) -> pd.DataFrame:
    """Feature-by-feature correlation matrix."""
    raise NotImplementedError
