"""Reading and validating 2D images and masks (SPEC.md section 4.1).

Axis convention: arrays are indexed ``[row, col]`` (y, x), origin top-left.
Only 2D grayscale TIFF/PNG (8- or 16-bit) is accepted; multi-page, RGB,
z-stack and time-stack files are rejected, never flattened.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import numpy as np

MaskKind = Literal["binary", "instance"]


@dataclass(frozen=True)
class ImageInfo:
    """Header information about one image file, read without loading pixels."""

    path: Path
    shape: tuple[int, ...]
    dtype: str
    n_pages: int


def read_image_info(path: Path) -> ImageInfo:
    """Read shape/dtype/page count without loading pixel data."""
    raise NotImplementedError("TODO: implement with tifffile / Pillow")


def load_raw_image(path: Path) -> np.ndarray:
    """Load a 2D grayscale raw image, preserving its original dtype and values."""
    raise NotImplementedError


def load_mask(path: Path, kind: MaskKind, connectivity: int = 2) -> np.ndarray:
    """Load a mask as an integer label image (0 = background).

    Binary masks are labelled into connected components with ``connectivity``;
    instance masks keep their label values.
    """
    raise NotImplementedError
