"""Getting data into the app: scanning host folders and importing uploads.

Implemented now:
- :func:`scan_directory` lists image files under an allowed folder.
- :func:`save_uploaded_file` and :func:`safe_extract_zip` copy browser uploads
  into the app's uploads folder, rejecting unsafe names and archive entries.

Not implemented yet (see SPEC.md section 4): reading/validating image contents,
raw/mask pairing and QC. Those live in :mod:`core.pairing` and
:mod:`core.imageio`.

Source data is never modified: scanning only reads, and uploads are copied.
"""

from __future__ import annotations

import os
import shutil
import stat
import uuid
import zipfile
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path, PurePosixPath
from typing import BinaryIO

SUPPORTED_IMAGE_EXTENSIONS = frozenset({".tif", ".tiff", ".png"})
ARCHIVE_EXTENSIONS = frozenset({".zip"})
_COPY_CHUNK = 1024 * 1024


class IngestionError(ValueError):
    """Raised when input data cannot be accepted. The message is shown to the user."""


@dataclass
class ScanResult:
    """Files found under one dataset folder. All paths are relative to ``root``."""

    root: Path
    image_files: list[PurePosixPath] = field(default_factory=list)
    unsupported_files: list[PurePosixPath] = field(default_factory=list)
    skipped_symlinks: list[PurePosixPath] = field(default_factory=list)

    @property
    def n_images(self) -> int:
        return len(self.image_files)


@dataclass
class ExtractResult:
    """Outcome of extracting one archive."""

    destination: Path
    extracted: list[PurePosixPath] = field(default_factory=list)
    skipped: list[tuple[str, str]] = field(default_factory=list)  # (entry name, reason)


# --------------------------------------------------------------------------- paths


def resolve_within_roots(path: str | Path, allowed_roots: tuple[Path, ...]) -> Path:
    """Resolve ``path`` and check that it is an existing folder inside an allowed root.

    Raises :class:`IngestionError` with an actionable message otherwise.
    """
    if not str(path).strip():
        raise IngestionError("Enter a folder path.")
    resolved = Path(path).expanduser().resolve()
    roots = [Path(r).expanduser().resolve() for r in allowed_roots]
    if not any(resolved == r or resolved.is_relative_to(r) for r in roots):
        allowed = "\n".join(f"  - {r}" for r in roots) or "  (none configured)"
        raise IngestionError(
            f"Folder is outside the allowed dataset roots:\n  {resolved}\n"
            f"Allowed roots:\n{allowed}\n"
            "Add a root with the MITOML_DATASET_ROOTS environment variable and restart the app."
        )
    if not resolved.exists():
        raise IngestionError(f"Folder does not exist: {resolved}")
    if not resolved.is_dir():
        raise IngestionError(f"Not a folder: {resolved}")
    return resolved


def scan_directory(path: str | Path, allowed_roots: tuple[Path, ...]) -> ScanResult:
    """List supported image files under ``path`` (recursively), without reading them.

    Symlinks are never followed; they are reported in ``skipped_symlinks``.
    Hidden files and folders (names starting with ``.``) are ignored.
    """
    root = resolve_within_roots(path, allowed_roots)
    result = ScanResult(root=root)
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        here = Path(dirpath)
        kept_dirs = []
        for d in sorted(dirnames):
            if d.startswith("."):
                continue
            if (here / d).is_symlink():
                result.skipped_symlinks.append(PurePosixPath((here / d).relative_to(root)))
                continue
            kept_dirs.append(d)
        dirnames[:] = kept_dirs
        for name in sorted(filenames):
            if name.startswith("."):
                continue
            full = here / name
            rel = PurePosixPath(full.relative_to(root).as_posix())
            if full.is_symlink():
                result.skipped_symlinks.append(rel)
            elif full.suffix.lower() in SUPPORTED_IMAGE_EXTENSIONS:
                result.image_files.append(rel)
            else:
                result.unsupported_files.append(rel)
    return result


# --------------------------------------------------------------------------- uploads


def new_upload_dir(uploads_dir: Path) -> Path:
    """Create a fresh, uniquely named folder for one upload batch."""
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    target = uploads_dir / f"{stamp}_{uuid.uuid4().hex[:8]}"
    target.mkdir(parents=True, exist_ok=False)
    return target


def _safe_filename(name: str) -> str:
    """Accept a plain file name only (no folders, no traversal, no hidden files)."""
    if not name or name != Path(name).name or "/" in name or "\\" in name:
        raise IngestionError(f"Unsafe file name: {name!r}")
    if name in {".", ".."} or name.startswith("."):
        raise IngestionError(f"Unsafe file name: {name!r}")
    return name


def save_uploaded_file(name: str, data: bytes, dest_dir: Path) -> Path:
    """Write one uploaded file into ``dest_dir``. Refuses to overwrite."""
    target = dest_dir / _safe_filename(name)
    if target.exists():
        raise IngestionError(f"Duplicate file name in upload: {name!r}")
    target.write_bytes(data)
    return target


def _safe_member_path(raw_name: str) -> PurePosixPath:
    """Validate an archive entry name and return it as a safe relative path."""
    name = raw_name.replace("\\", "/")
    p = PurePosixPath(name)
    if p.is_absolute() or (p.parts and ":" in p.parts[0]):
        raise IngestionError(f"Archive entry has an absolute path: {raw_name!r}")
    if any(part in {"..", ""} for part in p.parts) or not p.parts:
        raise IngestionError(f"Archive entry escapes the extraction folder: {raw_name!r}")
    return p


def safe_extract_zip(
    source: Path | BinaryIO,
    dest_dir: Path,
    *,
    max_files: int,
    max_total_bytes: int,
) -> ExtractResult:
    """Extract a ZIP archive into ``dest_dir`` safely.

    Rejects the whole archive (nothing is left behind) if any entry is a
    symlink, has an absolute or ``..`` path, is duplicated, or if file-count or
    decompressed-size limits are exceeded. macOS metadata entries
    (``__MACOSX/``, ``._*``, ``.DS_Store``) are skipped and reported.
    """
    if dest_dir.exists():
        raise IngestionError(f"Extraction folder already exists: {dest_dir}")
    staging = dest_dir.with_name(dest_dir.name + ".partial")
    staging.mkdir(parents=True, exist_ok=False)
    result = ExtractResult(destination=dest_dir)
    try:
        try:
            zf = zipfile.ZipFile(source)
        except zipfile.BadZipFile as exc:
            raise IngestionError(f"Not a valid ZIP archive: {exc}") from exc
        with zf:
            members = [m for m in zf.infolist() if not m.is_dir()]
            if len(members) > max_files:
                raise IngestionError(f"Archive has {len(members)} files; the limit is {max_files}.")
            seen: set[PurePosixPath] = set()
            total = 0
            for info in members:
                rel = _safe_member_path(info.filename)
                if (
                    rel.parts[0] == "__MACOSX"
                    or rel.name.startswith("._")
                    or rel.name == ".DS_Store"
                ):
                    result.skipped.append((info.filename, "macOS metadata"))
                    continue
                if stat.S_ISLNK(info.external_attr >> 16):
                    raise IngestionError(f"Archive contains a symlink: {info.filename!r}")
                if rel in seen:
                    raise IngestionError(f"Archive contains a duplicate entry: {info.filename!r}")
                seen.add(rel)
                target = staging.joinpath(*rel.parts)
                if not target.resolve().is_relative_to(staging.resolve()):
                    raise IngestionError(
                        f"Archive entry escapes the extraction folder: {info.filename!r}"
                    )
                target.parent.mkdir(parents=True, exist_ok=True)
                # Count real decompressed bytes: header sizes can lie (zip bombs).
                with zf.open(info) as src, open(target, "wb") as dst:
                    while chunk := src.read(_COPY_CHUNK):
                        total += len(chunk)
                        if total > max_total_bytes:
                            raise IngestionError(
                                "Archive exceeds the decompressed size limit of "
                                f"{max_total_bytes / 1024**3:.1f} GiB."
                            )
                        dst.write(chunk)
                result.extracted.append(rel)
        staging.rename(dest_dir)
    except BaseException:
        shutil.rmtree(staging, ignore_errors=True)
        raise
    return result
