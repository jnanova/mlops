"""app.py (Session 26): a dashboard on Release 1. Run it with  streamlit run app.py  (or make app).

The sidebar chooses the products (filters.py, from Session 25); three tabs show them: a chart, a table, and what
the data is."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
import streamlit as st  # noqa: E402

import dash  # noqa: E402
import filters  # noqa: E402
import labdata  # noqa: E402

COLUMNS = ["code", "product_name", "brand", "food_group", "food_subgroup", "nutriscore_grade", "nova_group",
           "energy_kcal", "sugars", "salt"]
ABOUT = """Open Food Facts, packaged foods sold in India: a snapshot of 28 November 2026, prepared in the course
(Release 1). Anyone can add or edit a product, so the data set is not a census of the market: popular brands and
recent products are over-represented. Nutrients are per 100 g (per 100 ml for drinks), as printed on the label.
Data: Open Database Licence (ODbL); product contents: Database Contents Licence (DbCL)."""


@st.cache_data
def load():
    return labdata.load_release()


def sidebar(p):
    """(As in Session 25.)"""
    all_groups = sorted(p["food_group"].dropna().astype(str).unique())
    groups = st.sidebar.multiselect("Food groups", all_groups, default=["Sugary snacks", "Salty snacks"])
    worst = st.sidebar.select_slider("Worst Nutri-Score grade", options=filters.GRADES, value="e")
    text = st.sidebar.text_input("Name contains", "")
    return groups, worst, text


def chart_tab(q, p):
    """Two selectboxes side by side, "x" (default "carbohydrates") and "y" (default "fat"), over dash.NUTRIENTS;
    the scatter chart of the two (full width); then a selectbox "Compare with all products" (default "sugars")
    and the ECDF chart of that nutrient."""
    # TODO 26.5: The chart tab
    raise NotImplementedError("TODO 26.5")


def table_tab(q):
    """The subgroup table (st.dataframe, two decimals), the rows of the selection (st.dataframe of COLUMNS, no
    index), and a download button "Download these rows (CSV)" with the file name "selection.csv"."""
    # TODO 26.6: The table tab
    raise NotImplementedError("TODO 26.6")


st.set_page_config(page_title="Packaged foods in India", layout="wide")
st.title("Packaged foods in India")
p = load()
groups, worst, text = sidebar(p)
q = filters.filter_products(p, groups, worst, text)
k = filters.key_numbers(q, p)
st.caption("%d products selected (%.1f%% of the data set)" % (k["products"], 100 * k["share"]))
t1, t2, t3 = st.tabs(["Chart", "Table", "About the data"])
with t1:
    chart_tab(q, p)
with t2:
    table_tab(q)
with t3:
    st.markdown(ABOUT)
