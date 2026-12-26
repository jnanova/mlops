"""filters.py (Session 25): the plain Python behind the first app. A Streamlit app runs its script from the top
every time a widget changes, so the work is kept in functions that can be tested without a browser.

    filter_products(p, groups, worst, text)   the products the widgets ask for
    key_numbers(q, p)                         the numbers at the top of the page
    csv_bytes(q, columns)                     the selection as a CSV file, for a download button
"""
import pandas as pd  # noqa: F401  (you may need it)

GRADES = ["a", "b", "c", "d", "e"]


def filter_products(p, groups, worst="e", text=""):
    """The rows of p whose food_group is in groups, whose Nutri-Score grade is known and no worse than worst (a
    to worst), and whose product_name contains text (ignoring case; text is plain text, not a pattern; "" keeps
    every name). The index is kept."""
    # TODO 25.1: The rows the widgets ask for
    raise NotImplementedError("TODO 25.1")


def key_numbers(q, p):
    """A dict with "products" (the number of rows of q), "share" (that number as a share of the rows of p),
    "median_kcal" (the median energy_kcal of q, None if q is empty) and "nova4" (the share of NOVA 4 among the
    rows of q with a known NOVA group, None if there are none)."""
    # TODO 25.2: The numbers at the top of the page
    raise NotImplementedError("TODO 25.2")


def csv_bytes(q, columns):
    """The columns of q as a CSV file without the index, encoded as UTF-8 bytes (the data of
    st.download_button)."""
    # TODO 25.3: A file to download
    raise NotImplementedError("TODO 25.3")
