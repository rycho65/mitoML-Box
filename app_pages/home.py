import streamlit as st

from ui.state import get_config

st.title("🔬 mitoML-Box")
st.write(
    "Local microscopy analysis: load raw images and segmentation masks, extract features, "
    "then explore them with plots, PCA and logistic regression."
)

st.subheader("Workflow")
st.markdown(
    """
1. **Dataset & QC** — add images and masks, review pairs and metadata.
2. **Features** — extract and inspect the feature table.
3. **Feature Explorer** — plot features against grades or other metadata.
4. **PCA** — principal components and how each feature relates to them.
5. **Logistic Regression** — group-aware predictive modelling.
6. **Saved Runs** — reopen and export previous analyses.
"""
)

config = get_config()
with st.expander("Storage locations"):
    st.write("App data folder:", f"`{config.data_dir}`")
    st.write("Folders datasets may be read from:")
    for root in config.dataset_roots:
        st.write(f"- `{root}`")
