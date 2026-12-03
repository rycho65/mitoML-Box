import streamlit as st

from ui.components import dataset_status, placeholder

st.title("📊 Feature Explorer")
dataset_status()

with st.sidebar:
    st.subheader("Explorer settings")
    st.multiselect("Features", [], disabled=True)
    st.selectbox("Group / x-axis", [], disabled=True)
    st.selectbox("Plot type", ["Box + points", "Violin", "Scatter"], disabled=True)
    st.button("Run", type="primary", disabled=True)

tabs = st.tabs(["Feature vs metadata", "Distributions", "Correlation heatmap", "Group statistics"])
for tab, name in zip(
    tabs,
    [
        "feature vs metadata plots",
        "histograms",
        "feature correlation heatmap",
        "group descriptive statistics",
    ],
    strict=True,
):
    with tab:
        placeholder(name)

st.button("Export figure + data", disabled=True)
