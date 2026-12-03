"""PCA and component diagnostics (SPEC.md section 9).

Standardised PCA by default. Signed coefficients, squared-coefficient
contributions and feature-score correlations are reported separately.
One fitted PCA is reused for every group/timepoint being compared; changing
plot colours never refits.
"""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass
class PCAResult:
    scores: pd.DataFrame  # index = sample keys, columns PC1..PCk
    coefficients: pd.DataFrame  # signed pca.components_, rows = PCs, cols = features
    explained_variance: pd.Series
    explained_variance_ratio: pd.Series
    feature_means: pd.Series
    feature_scales: pd.Series | None


def fit_pca(
    table: pd.DataFrame, features: list[str], n_components: int | None, standardize: bool = True
) -> PCAResult:
    """Fit PCA after explicit preprocessing; validates rank and variance."""
    raise NotImplementedError


def squared_contributions(result: PCAResult) -> pd.DataFrame:
    """100 * w_j^2 / sum(w^2) per component (each row sums to 100)."""
    raise NotImplementedError


def feature_score_correlations(
    table: pd.DataFrame, features: list[str], result: PCAResult
) -> pd.DataFrame:
    """Pearson correlation of each original feature with each component's scores."""
    raise NotImplementedError
