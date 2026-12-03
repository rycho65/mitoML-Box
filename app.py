"""mitoML-Box entry point. Run with:  streamlit run app.py"""

from __future__ import annotations

import streamlit as st

st.set_page_config(page_title="mitoML-Box", page_icon="🔬", layout="wide")

pages = {
    "": [st.Page("app_pages/home.py", title="Home", icon="🏠", default=True)],
    "Data": [
        st.Page("app_pages/dataset_qc.py", title="Dataset & QC", icon="📁"),
        st.Page("app_pages/features.py", title="Features", icon="🧮"),
    ],
    "Analysis": [
        st.Page("app_pages/feature_explorer.py", title="Feature Explorer", icon="📊"),
        st.Page("app_pages/pca.py", title="PCA", icon="🧭"),
        st.Page("app_pages/logistic_regression.py", title="Logistic Regression", icon="🎯"),
    ],
    "Results": [st.Page("app_pages/saved_runs.py", title="Saved Runs", icon="💾")],
}

st.navigation(pages).run()
