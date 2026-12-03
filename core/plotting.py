"""Figure builders (SPEC.md section 11).

Each figure has a Plotly version (interactive, in the app) and a Matplotlib
version (static PNG/SVG/PDF export) built from the SAME data frame, which is
also what gets exported as CSV.
"""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass
class FigureStyle:
    title: str = ""
    x_label: str | None = None
    y_label: str | None = None
    palette: str = "colorblind"
    marker_size: float = 6.0
    opacity: float = 0.8
    width_in: float = 6.0
    height_in: float = 4.5
    dpi: int = 300
    show_legend: bool = True


def plot_data_box(table: pd.DataFrame, feature: str, group: str) -> pd.DataFrame:
    """The exact rows a feature-vs-group plot will draw."""
    raise NotImplementedError


def plotly_box(data: pd.DataFrame, feature: str, group: str, style: FigureStyle):
    raise NotImplementedError


def matplotlib_box(data: pd.DataFrame, feature: str, group: str, style: FigureStyle):
    raise NotImplementedError


def plotly_pca_scatter(scores: pd.DataFrame, x: str, y: str, color: str | None, style: FigureStyle):
    raise NotImplementedError


def plotly_scree(explained_variance_ratio: pd.Series, style: FigureStyle):
    raise NotImplementedError
