"""Raw-image to mask pairing and quality control (SPEC.md section 4.2).

Pairing uses the full relative path (never the basename alone) after removing
recognised mask suffixes. Ambiguous or duplicate matches are reported and
blocked, not guessed.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import PurePosixPath

DEFAULT_MASK_SUFFIXES = ("_mask", "_seg", "_label", "_labels", "_segmentation")


@dataclass(frozen=True)
class ImageMaskPair:
    """One confirmed raw/mask pair, identified by a canonical relative key."""

    key: str
    raw_path: PurePosixPath
    mask_path: PurePosixPath


@dataclass
class PairingReport:
    """Everything the Dataset & QC page needs to show before analysis is allowed."""

    pairs: list[ImageMaskPair] = field(default_factory=list)
    unpaired_raw: list[PurePosixPath] = field(default_factory=list)
    unpaired_masks: list[PurePosixPath] = field(default_factory=list)
    ambiguous: dict[str, list[PurePosixPath]] = field(default_factory=dict)
    excluded: dict[str, str] = field(default_factory=dict)  # key -> logged reason

    @property
    def is_resolved(self) -> bool:
        return not (self.unpaired_raw or self.unpaired_masks or self.ambiguous)


def canonical_key(
    rel_path: PurePosixPath, suffixes: tuple[str, ...] = DEFAULT_MASK_SUFFIXES
) -> str:
    """Relative path without extension and without a trailing mask/raw suffix."""
    raise NotImplementedError


def pair_mirrored_roots(
    raw_files: list[PurePosixPath],
    mask_files: list[PurePosixPath],
    suffixes: tuple[str, ...] = DEFAULT_MASK_SUFFIXES,
) -> PairingReport:
    """Pair files from separate raw/ and masks/ trees with mirrored layouts."""
    raise NotImplementedError


def pair_combined_directory(
    files: list[PurePosixPath],
    suffixes: tuple[str, ...] = DEFAULT_MASK_SUFFIXES,
) -> PairingReport:
    """Pair raw images and masks that live side by side in one tree."""
    raise NotImplementedError
