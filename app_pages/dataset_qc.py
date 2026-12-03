"""Dataset & QC: bring data in (working), then pairing/metadata review (placeholders)."""

from pathlib import Path

import pandas as pd
import streamlit as st

from core.ingestion import (
    ARCHIVE_EXTENSIONS,
    SUPPORTED_IMAGE_EXTENSIONS,
    IngestionError,
    new_upload_dir,
    safe_extract_zip,
    save_uploaded_file,
    scan_directory,
)
from ui.components import placeholder
from ui.state import ACTIVE_SOURCE_DIR, SCAN_RESULT, get_config

config = get_config()
st.title("📁 Dataset & QC")

# ------------------------------------------------------------------ 1. get data
st.header("1. Add data")
tab_folder, tab_upload = st.tabs(["Use a folder on this computer", "Upload files or a ZIP"])

with tab_folder:
    st.write("Best for large datasets: files are read in place and never modified.")
    folder = st.text_input(
        "Dataset folder",
        value=str(st.session_state.get(ACTIVE_SOURCE_DIR, config.datasets_dir)),
        help="Must be inside one of the allowed dataset roots (see Home → Storage locations).",
    )
    if st.button("Scan folder", type="primary"):
        try:
            scan = scan_directory(folder, config.dataset_roots)
        except IngestionError as exc:
            st.error(str(exc))
        else:
            st.session_state[ACTIVE_SOURCE_DIR] = scan.root
            st.session_state[SCAN_RESULT] = scan

with tab_upload:
    st.write(
        "Files are copied into the app's uploads folder. "
        "Upload a **ZIP** to keep your folder structure (e.g. `raw/exp4/t0/cell01.tif`)."
    )
    accepted = sorted(e.lstrip(".") for e in SUPPORTED_IMAGE_EXTENSIONS | ARCHIVE_EXTENSIONS)
    uploads = st.file_uploader(
        "Images, masks or ZIP archives", type=accepted, accept_multiple_files=True
    )
    if st.button("Import uploaded files", type="primary", disabled=not uploads):
        dest = new_upload_dir(config.uploads_dir)
        try:
            with st.status(f"Importing {len(uploads)} file(s)…") as status:
                for up in uploads:
                    if Path(up.name).suffix.lower() in ARCHIVE_EXTENSIONS:
                        result = safe_extract_zip(
                            up,
                            dest / Path(up.name).stem,
                            max_files=config.max_archive_files,
                            max_total_bytes=config.max_extracted_bytes,
                        )
                        st.write(f"`{up.name}`: extracted {len(result.extracted)} file(s)")
                        for entry, reason in result.skipped:
                            st.write(f"  skipped `{entry}` ({reason})")
                    else:
                        save_uploaded_file(up.name, up.getvalue(), dest)
                status.update(label="Import complete", state="complete")
            scan = scan_directory(dest, config.dataset_roots)
        except IngestionError as exc:
            st.error(f"Import failed: {exc}")
        else:
            st.session_state[ACTIVE_SOURCE_DIR] = scan.root
            st.session_state[SCAN_RESULT] = scan

# ------------------------------------------------------------------ scan summary
scan = st.session_state.get(SCAN_RESULT)
if scan is not None:
    st.success(f"Active dataset: `{scan.root}`")
    c1, c2, c3 = st.columns(3)
    c1.metric("Image files", scan.n_images)
    c2.metric("Unsupported files", len(scan.unsupported_files))
    c3.metric("Skipped symlinks", len(scan.skipped_symlinks))
    if scan.image_files:
        files = pd.DataFrame(
            {
                "relative_path": [str(p) for p in scan.image_files],
                "folder": [str(p.parent) for p in scan.image_files],
                "file_name": [p.name for p in scan.image_files],
            }
        )
        st.dataframe(files, width="stretch", hide_index=True)
    if scan.unsupported_files:
        with st.expander("Unsupported files (ignored)"):
            st.write([str(p) for p in scan.unsupported_files])

# ------------------------------------------------------------------ placeholders
st.header("2. Raw / mask pairing")
st.multiselect(
    "Mask suffixes",
    ["_mask", "_seg", "_label", "_labels", "_segmentation"],
    default=["_mask", "_seg", "_label", "_labels", "_segmentation"],
    disabled=True,
)
st.radio("Mask type", ["Instance labels", "Binary"], horizontal=True, disabled=True)
placeholder("pairing images with masks and reporting unpaired/ambiguous files")

st.header("3. Metadata")
st.dataframe(
    pd.DataFrame(
        {
            "sample_id": ["exp4/t0/cell01", "exp4/t1/cell01", "exp5/t0/cell01"],
            "experiment": ["exp4", "exp4", "exp5"],
            "timepoint": [0, 1, 0],
            "cell_id": ["cell01", "cell01", "cell01"],
        }
    ),
    hide_index=True,
)
st.caption("Example only: the table shape that metadata inference will produce.")
placeholder("metadata inference, editing and parsing templates")

st.header("4. Manifest (optional)")
st.file_uploader("Manifest CSV", type=["csv"], disabled=True)
placeholder("manifest join preview and conflict resolution")

st.header("5. Quality control")
placeholder("image/mask validation and overlay preview")
