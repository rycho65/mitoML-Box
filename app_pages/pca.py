import streamlit as st

from ui.components import dataset_status, placeholder

st.title("🧭 PCA")
dataset_status()

with st.sidebar:
    st.subheader("PCA settings")
    st.multiselect("Features", [], disabled=True)
    st.checkbox("Standardize features", value=True, disabled=True)
    st.number_input("Number of components", value=2, disabled=True)
    st.selectbox("Color by", [], disabled=True)
    st.button("Fit PCA", type="primary", disabled=True)

tabs = st.tabs(
    ["Scores", "Scree", "Coefficients", "Contributions", "Feature–PC correlations", "Feature vs PC"]
)
for tab, name in zip(
    tabs,
    [
        "PC1 vs PC2 scatter",
        "scree plot",
        "signed coefficients",
        "squared-coefficient contributions",
        "feature–PC correlation heatmap",
        "feature vs component scatter",
    ],
    strict=True,
):
    with tab:
        placeholder(name)

st.button("Export results", disabled=True)
