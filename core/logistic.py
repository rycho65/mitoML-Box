"""Logistic regression with leakage-safe, group-aware evaluation (SPEC.md section 10).

Test data is held out before any preprocessing is fitted. Imputation and
scaling live inside a scikit-learn Pipeline. When a grouping column is given,
splits and CV folds keep groups disjoint; if that is infeasible the run is
blocked, never silently replaced by random row splitting.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd


@dataclass
class LogisticConfig:
    features: list[str]
    target: str
    group_column: str | None = None
    class_mapping: dict[str, str] | None = None
    positive_class: str | None = None
    test_fraction: float = 0.25
    cv_folds: int = 5
    C: float = 1.0
    class_weight: str | None = None
    standardize: bool = True
    impute_median: bool = False
    seed: int = 0


@dataclass
class LogisticResult:
    predictions: pd.DataFrame  # ids, split, fold, true class, probabilities
    heldout_metrics: dict[str, float]
    cv_metrics: pd.DataFrame
    coefficients: pd.DataFrame
    warnings: list[str] = field(default_factory=list)


class InfeasibleEvaluationError(ValueError):
    """Raised when classes/groups are insufficient for a valid evaluation."""


def check_feasibility(table: pd.DataFrame, config: LogisticConfig) -> list[str]:
    """Return blocking problems (empty list = OK to run)."""
    raise NotImplementedError


def run_logistic_regression(table: pd.DataFrame, config: LogisticConfig) -> LogisticResult:
    """Split, cross-validate on the training set, fit, evaluate on held-out data."""
    raise NotImplementedError
