"""app.py: the Streamlit page of the project. Run it with  streamlit run app.py

The example below shows the form; replace it with your own page (use the dashboard of Session 27 as a model)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "common"))
import streamlit as st  # noqa: E402

import labdata  # noqa: E402


@st.cache_data
def load():
    return labdata.load_release()


p = load()
st.title("(Your title)")
group = st.selectbox("Food group", sorted(p["food_group"].dropna().astype(str).unique()))
st.metric("Products", int((p["food_group"] == group).sum()))
