import streamlit as st

from ui.components import dataset_status, placeholder

st.title("🧮 Features")
dataset_status()

st.header("Extraction settings")
c1, c2 = st.columns(2)
c1.radio("Connectivity (binary masks)", ["8-connected", "4-connected"], disabled=True)
c2.number_input("Pixel size (µm) — optional", value=None, disabled=True)
st.button("Extract features", type="primary", disabled=True)
placeholder("feature extraction with caching and progress")

st.header("Feature table")
st.radio("Unit of analysis", ["Image / sample", "Object"], horizontal=True, disabled=True)
placeholder("object-level and image-level feature tables")

st.header("Preview")
placeholder("raw image with mask overlay")

st.button("Download feature table (CSV)", disabled=True)
