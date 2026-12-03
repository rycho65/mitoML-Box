# PLAN

Full product requirements: `SPEC.md`. This plan covers the **current phase only**,
as scoped by the owner: a project skeleton to pair-program on.

## Phase 0 — Skeleton (this phase)

- [x] Python virtual environment, 3.11-3.13 supported (tested on 3.11 and 3.13), pinned `requirements.txt` / `requirements-dev.txt`
- [x] `pyproject.toml` with Ruff and pytest configuration
- [x] Configurable storage layout (`core/config.py`, `MITOML_DATA_DIR`, `MITOML_DATASET_ROOTS`)
- [x] **Working data intake**: scan a folder on the host, or upload files / a ZIP
      (`core/ingestion.py`, Dataset & QC page) with path-root restriction and safe ZIP extraction
- [x] Static Streamlit pages for every screen: Dataset & QC, Features, Feature Explorer,
      PCA, Logistic Regression, Saved Runs
- [x] Stub modules with documented interfaces for all future logic
- [x] Tests: ingestion unit tests, app/page smoke tests

## Later phases (not started — to be built together)

1. Image reading/validation (`core/imageio.py`) and raw/mask pairing (`core/pairing.py`)
2. Metadata inference and manifest joins (`core/metadata.py`, `core/manifest.py`)
3. Feature extraction, aggregation and caching (`core/features.py`, `core/cache.py`)
4. Shared filtering (`core/preprocessing.py`) and Feature Explorer (`core/exploratory.py`)
5. PCA and diagnostics (`core/pca.py`)
6. Logistic regression (`core/logistic.py`)
7. Plotting/exports, saved runs (`core/plotting.py`, `core/exports.py`, `core/storage.py`)
8. Synthetic dataset generator, end-to-end test, `HANDOFF.md`

## Assumptions

- Python 3.11-3.13. The owner uses 3.13; SPEC.md section 2 was updated to allow it. Pins are the newest releases that still support 3.11.
- Pages are wired with `st.navigation` from `app.py`; page files live in `app_pages/` (not `pages/`, which Streamlit would auto-list).
- The app may only read folders under the configured dataset roots
  (`data/datasets`, `data/uploads`, plus `MITOML_DATASET_ROOTS`).
