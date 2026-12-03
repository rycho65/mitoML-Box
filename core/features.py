"""Feature extraction (SPEC.md section 6).

Object-level features are measured on raw intensities inside each labelled
object. Units are pixels unless a calibration is supplied. Formulas are
documented in docs/feature_definitions.md.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

FEATURE_EXTRACTION_VERSION = "0.0.0"

MORPHOLOGY_FEATURES = (
    "area",
    "perimeter",
    "major_axis_length",
    "minor_axis_length",
    "eccentricity",
    "solidity",
    "extent",
    "equivalent_diameter",
    "aspect_ratio",
    "circularity",
    "orientation",
)
INTENSITY_FEATURES = (
    "mean_intensity",
    "median_intensity",
    "std_intensity",
    "min_intensity",
    "max_intensity",
)


@dataclass(frozen=True)
class ExtractionSettings:
    """Settings that change feature values; part of the cache key."""

    mask_kind: str = "instance"  # "binary" or "instance"
    connectivity: int = 2
    pixel_size_um: float | None = None


def extract_object_features(
    raw: np.ndarray, labels: np.ndarray, settings: ExtractionSettings
) -> pd.DataFrame:
    """One row per labelled object (``object_id`` = label value)."""
    raise NotImplementedError


def aggregate_to_image(objects: pd.DataFrame, labels: np.ndarray) -> pd.DataFrame:
    """Image-level row: object count, total mask area, mean/median of object features."""
    raise NotImplementedError
