# mitoML-Box

Local-first microscopy analysis studio (Streamlit). See `SPEC.md` for the full
requirements and `PLAN.md` for current progress.

**Status:** skeleton. Data intake works (folder scan and file/ZIP upload); all
other pages are static placeholders.

## Setup (Python 3.11, 3.12 or 3.13)

```bash
bash scripts/setup_env.sh
source .venv/bin/activate
```

or manually:

```bash
python3 -m venv .venv   # any Python 3.11-3.13
source .venv/bin/activate
pip install -r requirements-dev.txt
```

On Windows: `py -3.13 -m venv .venv`, then `.venv\Scripts\activate`.

Tested with Python 3.11 and 3.13. Python 3.14+ is not supported yet.

## Run

```bash
streamlit run app.py
```

The app listens on `localhost` only (see `.streamlit/config.toml`). Do not expose
it on a network without institution-approved access controls.

## Where data lives

| Setting | Default | Purpose |
|---|---|---|
| `MITOML_DATA_DIR` | `./data` (git-ignored) | uploads, cache, templates, saved runs |
| `MITOML_DATASET_ROOTS` | *(none)* | extra folders the app may read datasets from (`:`-separated; `;` on Windows) |

Folders the app can read: `data/datasets/`, `data/uploads/`, and anything in
`MITOML_DATASET_ROOTS`. For example:

```bash
MITOML_DATASET_ROOTS=/path/to/my/microscopy streamlit run app.py
```

Source files are never modified.

## Tests and lint

```bash
python -m pytest -q
python -m ruff check .
```

## Layout

```text
app.py              entry point and navigation
app_pages/          one file per screen (UI only; not named pages/ to avoid Streamlit auto-navigation)
ui/                 shared Streamlit helpers and session state
core/               pure logic, no Streamlit imports
  config.py         storage locations and limits          (implemented)
  ingestion.py      folder scan, uploads, safe ZIP        (implemented)
  imageio.py        image/mask reading and validation     (stub)
  pairing.py        raw/mask pairing and QC report        (stub)
  metadata.py       filename/folder metadata inference    (stub)
  manifest.py       manifest CSV joins                    (stub)
  features.py       feature extraction and aggregation    (stub)
  cache.py          on-disk feature cache                 (stub)
  preprocessing.py  filtering and feature diagnostics     (stub)
  exploratory.py    Feature Explorer statistics           (stub)
  pca.py            PCA and component diagnostics         (stub)
  logistic.py       group-aware logistic regression       (stub)
  plotting.py       Plotly/Matplotlib figure builders     (stub)
  exports.py        figure and CSV export                 (stub)
  storage.py        saved runs                            (stub)
tests/unit, tests/integration, tests/fixtures (synthetic only)
scripts/            setup and synthetic data generation
docs/               feature definitions
```
