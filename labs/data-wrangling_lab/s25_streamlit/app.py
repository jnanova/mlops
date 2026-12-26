"""app.py (Session 25): a first Streamlit app on Release 1. Run it with

    streamlit run app.py

and open the address it prints. Streamlit runs this script from the top each time a widget changes; the data is
read once, because load() is cached.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
import streamlit as st  # noqa: E402

import filters  # noqa: E402
import labdata  # noqa: E402

COLUMNS = ["code", "product_name", "brand", "food_group", "food_subgroup", "nutriscore_grade", "nova_group",
           "energy_kcal", "sugars", "salt"]
FORMATS = {"energy_kcal": st.column_config.NumberColumn(format="%.0f"),   # numbers as a reader wants them
           "sugars": st.column_config.NumberColumn(format="%.1f"), "salt": st.column_config.NumberColumn(format="%.2f")}


@st.cache_data
def load():
    """Release 1, read once and kept by Streamlit for every later run of the script (st.cache_data)."""
    return labdata.load_release()


def sidebar(p):
    """The widgets, in the sidebar: a multiselect "Food groups" of the groups of p (sorted; the default
    "Sugary snacks" and "Salty snacks"), a select_slider "Worst Nutri-Score grade" over a to e (default "e"),
    and a text_input "Name contains" (default ""). Returns (groups, worst, text)."""
    # TODO 25.4: Widgets in the sidebar
    raise NotImplementedError("TODO 25.4")


def numbers_row(k):
    """Three st.metric in three columns: "Products" (the count, and the share of all as the help text, "%.1f%% of
    the data set"), "Median energy" ("%.0f kcal per 100 g", or "-") and "NOVA 4" ("%.0f%%", or "-")."""
    # TODO 25.5: A row of numbers
    raise NotImplementedError("TODO 25.5")


st.set_page_config(page_title="Packaged foods in India", layout="wide")
st.title("Packaged foods in India")
st.caption("Open Food Facts, products sold in India (Release 1 of the course data set). Values per 100 g or 100 ml.")
p = load()
groups, worst, text = sidebar(p)
q = filters.filter_products(p, groups, worst, text)
numbers_row(filters.key_numbers(q, p))
st.dataframe(q[COLUMNS], hide_index=True, column_config=FORMATS)
st.download_button("Download these rows (CSV)", filters.csv_bytes(q, COLUMNS), file_name="selection.csv",
                   mime="text/csv")
