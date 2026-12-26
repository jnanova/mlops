"""app.py (Session 27): the dashboard of Session 26, made honest about itself. Run it with  streamlit run app.py
(or make app). New here: the selection said in words above every chart, warnings that the selection calls for,
and medians given with their intervals and counts."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
import streamlit as st  # noqa: E402

import dash  # noqa: E402
import design  # noqa: E402
import filters  # noqa: E402
import labdata  # noqa: E402

COLUMNS = ["code", "product_name", "brand", "food_group", "food_subgroup", "nutriscore_grade", "nova_group",
           "energy_kcal", "sugars", "salt"]
ABOUT = """**The data.** Open Food Facts, packaged foods sold in India: a snapshot of 28 November 2026, prepared in
the course (Release 1). Data: Open Database Licence (ODbL); product contents: Database Contents Licence (DbCL).

**What this page does not show.** Anyone can add or edit a product, so the data set is not a census of the market:
popular brands and recent products are over-represented, and a product's share here is not its share of sales.
Products without a Nutri-Score grade are left out of every selection. Nutrients are per 100 g (100 ml for drinks),
as printed on the label: a serving can be much more or much less."""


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


def notes_panel(q, col):
    """Each caveat of design.caveats(q, col) as an st.warning, in order; if there are none, one st.success
    "No warnings for this selection.\""""
    # TODO 27.4: A panel of notes
    raise NotImplementedError("TODO 27.4")


def chart_tab(q, p, said):
    """As in Session 26, with the selection said (st.markdown "**Selection:** <said>") above the charts, the notes
    panel for the y nutrient before the scatter chart, and, under the ECDF chart, an st.caption with
    design.median_with_interval for the selection (unit "kcal" for energy_kcal, else "g")."""
    # TODO 27.5: The chart tab, with its context
    raise NotImplementedError("TODO 27.5")


def table_tab(q):
    """(As in Session 26.)"""
    st.dataframe(dash.subgroup_table(q).round(2))
    st.dataframe(q[COLUMNS], hide_index=True)
    st.download_button("Download these rows (CSV)", filters.csv_bytes(q, COLUMNS), file_name="selection.csv",
                       mime="text/csv")


st.set_page_config(page_title="Packaged foods in India", layout="wide")
st.title("Packaged foods in India")
p = load()
groups, worst, text = sidebar(p)
q = filters.filter_products(p, groups, worst, text)
k = filters.key_numbers(q, p)
st.caption("%d products selected (%.1f%% of the data set)" % (k["products"], 100 * k["share"]))
t1, t2, t3 = st.tabs(["Chart", "Table", "About the data"])
with t1:
    chart_tab(q, p, design.describe(groups, worst, text))
with t2:
    table_tab(q)
with t3:
    st.markdown(ABOUT)
