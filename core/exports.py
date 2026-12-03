"""Exporting figures (PNG 300 DPI / SVG / PDF) and their data (CSV)."""

from __future__ import annotations

from typing import Literal

import pandas as pd

FigureFormat = Literal["png", "svg", "pdf"]


def figure_bytes(fig, fmt: FigureFormat, dpi: int = 300) -> bytes:
    """Render a Matplotlib figure to bytes for download."""
    raise NotImplementedError


def table_csv_bytes(table: pd.DataFrame) -> bytes:
    """CSV bytes for download (UTF-8, index included only if meaningful)."""
    raise NotImplementedError


def export_filename(run_id: str, kind: str, ext: str) -> str:
    """Sensible, filesystem-safe download name."""
    raise NotImplementedError
