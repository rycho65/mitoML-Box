import streamlit as st

from ui.components import placeholder
from ui.state import get_config

st.title("💾 Saved Runs")
st.caption(f"Runs are stored in `{get_config().runs_dir}`")
placeholder("listing, reopening and exporting saved runs")
