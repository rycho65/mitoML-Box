"""Session-state keys shared between pages, in one place."""

from __future__ import annotations

import streamlit as st

from core.config import AppConfig, ensure_storage_dirs, load_config

# Keys stored in st.session_state
ACTIVE_SOURCE_DIR = "active_source_dir"  # Path of the dataset folder being used
SCAN_RESULT = "scan_result"  # core.ingestion.ScanResult of that folder


@st.cache_resource
def get_config() -> AppConfig:
    """Load configuration once per server process and create storage folders."""
    config = load_config()
    ensure_storage_dirs(config)
    return config
