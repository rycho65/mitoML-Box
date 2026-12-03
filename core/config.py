"""Application configuration: storage locations and ingestion limits.

Settings come from environment variables so nothing machine-specific is
hard-coded:

- ``MITOML_DATA_DIR``: where the app writes uploads, caches, templates and runs
  (default: ``<repo>/data``, which Git ignores).
- ``MITOML_DATASET_ROOTS``: extra folders on this machine that the app may read
  datasets from, separated by ``os.pathsep`` (``:`` on macOS/Linux, ``;`` on
  Windows). The app refuses to read folders outside these roots.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class AppConfig:
    """Resolved application settings."""

    data_dir: Path
    extra_dataset_roots: tuple[Path, ...] = ()
    max_archive_files: int = 20_000
    max_extracted_bytes: int = 4 * 1024**3  # 4 GiB per archive

    @property
    def datasets_dir(self) -> Path:
        """Default folder for datasets copied onto this machine by hand."""
        return self.data_dir / "datasets"

    @property
    def uploads_dir(self) -> Path:
        """Browser uploads are copied here, one subfolder per import."""
        return self.data_dir / "uploads"

    @property
    def cache_dir(self) -> Path:
        """Cached feature tables (keyed by source fingerprint and settings)."""
        return self.data_dir / "cache"

    @property
    def templates_dir(self) -> Path:
        """Saved filename-parsing templates."""
        return self.data_dir / "templates"

    @property
    def runs_dir(self) -> Path:
        """Saved analysis runs (JSON config + CSV/Parquet tables)."""
        return self.data_dir / "runs"

    @property
    def dataset_roots(self) -> tuple[Path, ...]:
        """Every folder the app is allowed to read datasets from."""
        return (self.datasets_dir, self.uploads_dir, *self.extra_dataset_roots)


def load_config(env: dict[str, str] | None = None) -> AppConfig:
    """Build an :class:`AppConfig` from environment variables."""
    env = dict(os.environ) if env is None else env
    data_dir = Path(env.get("MITOML_DATA_DIR") or REPO_ROOT / "data").expanduser().resolve()
    raw_roots = env.get("MITOML_DATASET_ROOTS", "")
    extra = tuple(Path(p).expanduser().resolve() for p in raw_roots.split(os.pathsep) if p.strip())
    return AppConfig(data_dir=data_dir, extra_dataset_roots=extra)


def ensure_storage_dirs(config: AppConfig) -> None:
    """Create the app's own storage folders if they do not exist yet."""
    for d in (
        config.datasets_dir,
        config.uploads_dir,
        config.cache_dir,
        config.templates_dir,
        config.runs_dir,
    ):
        d.mkdir(parents=True, exist_ok=True)
