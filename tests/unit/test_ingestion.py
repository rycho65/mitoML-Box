import io
import stat
import zipfile
from pathlib import Path, PurePosixPath

import pytest

from core.ingestion import (
    IngestionError,
    new_upload_dir,
    safe_extract_zip,
    save_uploaded_file,
    scan_directory,
)


def _touch(path: Path, data: bytes = b"x") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def _zip(entries: dict[str, bytes]) -> io.BytesIO:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        for name, data in entries.items():
            zf.writestr(name, data)
    buf.seek(0)
    return buf


# ------------------------------------------------------------------ scanning


def test_scan_keeps_full_relative_paths_for_repeated_basenames(app_config):
    root = app_config.datasets_dir / "ds"
    for rel in [
        "raw/exp4/t0/cell01.tif",
        "raw/exp4/t1/cell01.tif",
        "raw/exp5/t0/cell01.TIF",
        "masks/exp4/t0/cell01_mask.png",
        "notes.txt",
        ".hidden.tif",
    ]:
        _touch(root / rel)
    scan = scan_directory(root, app_config.dataset_roots)
    assert [str(p) for p in scan.image_files] == [
        "masks/exp4/t0/cell01_mask.png",
        "raw/exp4/t0/cell01.tif",
        "raw/exp4/t1/cell01.tif",
        "raw/exp5/t0/cell01.TIF",
    ]
    assert scan.unsupported_files == [PurePosixPath("notes.txt")]


def test_scan_rejects_folder_outside_roots(app_config, tmp_path):
    outside = tmp_path / "elsewhere"
    outside.mkdir()
    with pytest.raises(IngestionError, match="outside the allowed"):
        scan_directory(outside, app_config.dataset_roots)


def test_scan_rejects_traversal_out_of_root(app_config):
    sneaky = app_config.datasets_dir / ".." / ".."
    with pytest.raises(IngestionError, match="outside the allowed"):
        scan_directory(sneaky, app_config.dataset_roots)


def test_scan_does_not_follow_symlinks(app_config, tmp_path):
    outside = tmp_path / "secret"
    _touch(outside / "img.tif")
    root = app_config.datasets_dir / "ds"
    root.mkdir()
    (root / "link_dir").symlink_to(outside, target_is_directory=True)
    (root / "link.tif").symlink_to(outside / "img.tif")
    scan = scan_directory(root, app_config.dataset_roots)
    assert scan.image_files == []
    assert sorted(map(str, scan.skipped_symlinks)) == ["link.tif", "link_dir"]


def test_scan_missing_folder(app_config):
    with pytest.raises(IngestionError, match="does not exist"):
        scan_directory(app_config.datasets_dir / "nope", app_config.dataset_roots)


# ------------------------------------------------------------------ uploads


def test_save_uploaded_file_rejects_paths_and_duplicates(app_config):
    dest = new_upload_dir(app_config.uploads_dir)
    save_uploaded_file("a.tif", b"1", dest)
    assert (dest / "a.tif").read_bytes() == b"1"
    with pytest.raises(IngestionError, match="Duplicate"):
        save_uploaded_file("a.tif", b"2", dest)
    for bad in ["../a.tif", "sub/a.tif", "..", ".hidden"]:
        with pytest.raises(IngestionError, match="Unsafe"):
            save_uploaded_file(bad, b"", dest)


def test_zip_extracts_nested_structure(app_config):
    dest = app_config.uploads_dir / "batch"
    res = safe_extract_zip(
        _zip(
            {
                "raw/exp4/t0/cell01.tif": b"r",
                "masks/exp4/t0/cell01_mask.tif": b"m",
                "__MACOSX/._x": b"",
            }
        ),
        dest,
        max_files=10,
        max_total_bytes=1000,
    )
    assert (dest / "raw/exp4/t0/cell01.tif").read_bytes() == b"r"
    assert len(res.extracted) == 2
    assert res.skipped == [("__MACOSX/._x", "macOS metadata")]


@pytest.mark.parametrize(
    "name", ["../evil.tif", "a/../../evil.tif", "/abs/evil.tif", "C:/evil.tif", "..\\evil.tif"]
)
def test_zip_rejects_traversal_and_leaves_nothing(app_config, name):
    dest = app_config.uploads_dir / "batch"
    with pytest.raises(IngestionError):
        safe_extract_zip(
            _zip({"ok.tif": b"1", name: b"2"}), dest, max_files=10, max_total_bytes=1000
        )
    assert not dest.exists()
    assert list(app_config.uploads_dir.iterdir()) == []
    assert not (app_config.data_dir / "evil.tif").exists()


def test_zip_rejects_symlink_entry(app_config):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        info = zipfile.ZipInfo("link.tif")
        info.external_attr = (stat.S_IFLNK | 0o777) << 16
        zf.writestr(info, "/etc/passwd")
    buf.seek(0)
    with pytest.raises(IngestionError, match="symlink"):
        safe_extract_zip(buf, app_config.uploads_dir / "b", max_files=10, max_total_bytes=1000)


def test_zip_size_and_count_limits(app_config):
    with pytest.raises(IngestionError, match="size limit"):
        safe_extract_zip(
            _zip({"big.tif": b"0" * 2000}),
            app_config.uploads_dir / "b1",
            max_files=10,
            max_total_bytes=1000,
        )
    with pytest.raises(IngestionError, match="limit is 1"):
        safe_extract_zip(
            _zip({"a.tif": b"", "b.tif": b""}),
            app_config.uploads_dir / "b2",
            max_files=1,
            max_total_bytes=1000,
        )


def test_zip_rejects_corrupt_archive(app_config):
    with pytest.raises(IngestionError, match="Not a valid ZIP"):
        safe_extract_zip(
            io.BytesIO(b"not a zip"),
            app_config.uploads_dir / "b",
            max_files=10,
            max_total_bytes=1000,
        )
