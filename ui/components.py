"""Small reusable UI pieces."""

from __future__ import annotations

import streamlit as st

from ui.state import SCAN_RESULT


def placeholder(what: str) -> None:
    """Mark a section as not built yet."""
    st.info(f"🚧 **Placeholder** — {what} is not implemented yet.", icon=None)


def dataset_status() -> None:
    """One-line reminder of which dataset is loaded (shown on analysis pages)."""
    scan = st.session_state.get(SCAN_RESULT)
    if scan is None:
        st.warning("No dataset loaded. Go to **Dataset & QC** to add data.")
    else:
        st.caption(f"Active dataset: `{scan.root}` — {scan.n_images} image files found")
