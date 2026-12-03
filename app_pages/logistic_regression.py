import streamlit as st

from ui.components import dataset_status, placeholder

st.title("🎯 Logistic Regression")
dataset_status()

with st.sidebar:
    st.subheader("Model settings")
    st.multiselect("Features", [], disabled=True)
    st.selectbox("Target", [], disabled=True)
    st.selectbox("Group column (biological unit)", [], disabled=True)
    st.slider("Test fraction", 0.1, 0.5, 0.25, disabled=True)
    st.number_input("CV folds", value=5, disabled=True)
    st.number_input("Regularization C", value=1.0, disabled=True)
    st.number_input("Random seed", value=0, disabled=True)
    st.button("Train & evaluate", type="primary", disabled=True)

st.header("Evaluation design")
placeholder("class/group counts, split sizes and feasibility checks")

tabs = st.tabs(["Metrics", "Confusion matrix", "ROC / PR", "Coefficients", "Predictions"])
for tab, name in zip(
    tabs,
    [
        "held-out and CV metrics",
        "confusion matrix",
        "ROC and PR curves",
        "coefficient plot",
        "per-sample predicted probabilities",
    ],
    strict=True,
):
    with tab:
        placeholder(name)
