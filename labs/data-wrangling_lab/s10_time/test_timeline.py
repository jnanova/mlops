"""Tests of timeline.py (Session 10). Run: make test (or python3 test_timeline.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import labdata  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import timeline as T  # noqa: E402

p = labdata.load_release()
toy = pd.DataFrame({"created": pd.to_datetime(["2024-01-05 20:00", "2024-03-31 23:59", "2024-01-20 10:00",
                                               "2024-04-01 00:00"]),
                    "last_modified": pd.to_datetime(["2024-02-01", "2024-04-02 12:00", "2024-01-21", "2024-04-01"],
                                                    format="ISO8601"),
                    "food_group": pd.Categorical(["A", "B", "A", None])})

# 10.1
m = T.added_per_month(toy)
check_eq(m.tolist(), [2, 0, 1, 1], "January to April, February empty")
check_eq(str(m.index[0].date()), "2024-01-01", "indexed by the first day of the month")
mp = T.added_per_month(p)
check_eq(len(mp), 174, "months from the first product to the snapshot")
check_eq(int(mp.sum()), len(p), "every product in one month")
check_eq(int(mp.loc["2026-11-01"]), 271, "products added in November 2026")

# 10.2 and 10.3
check_eq(T.running_total(m).tolist(), [2, 2, 3, 4], "running total")
sm = T.smooth(m, 3)
check(np.isnan(sm.iloc[0]) and np.isnan(sm.iloc[1]) and sm.iloc[2] == 1.0, "the mean of three months")
check_eq(int(T.running_total(mp).iloc[-1]), len(p), "the last running total is the size of the release")

# 10.4
gs = T.group_shares_by_year(toy, 2024)
check_eq(gs.loc[2024].to_dict(), {"A": 2 / 3, "B": 1 / 3}, "shares of the year (products with a group)")
gp = T.group_shares_by_year(p)
check_eq(gp.index.tolist(), list(range(2019, 2027)), "the years from 2019")
check(np.allclose(gp.sum(axis=1), 1), "rows sum to 1")

# 10.5 and 10.6
ist = T.in_india_time(toy)
check_eq(str(ist.iloc[1]), "2024-04-01 05:29:00+05:30", "23:59 UTC is 05:29 the next day in India")
wh = T.weekday_hour(toy)
check_eq(wh.shape, (7, 24), "seven days, 24 hours")
check_eq(int(wh.loc["Saturday", 1]), 1, "5 January 2024, 20:00 UTC is a Saturday, 01:30 IST")
whp = T.weekday_hour(p)
check_eq(int(whp.to_numpy().sum()), len(p), "every product counted once")
check_eq(int(whp.sum(axis=0).idxmax()), 19, "the busiest hour in India")

# 10.7
d = T.days_since_change(toy, pd.Timestamp("2024-04-03"))
check_eq(d.tolist(), [62, 0, 73, 2], "whole days since the last change")
dp = T.days_since_change(p, T.SNAPSHOT)
check(int(dp.min()) >= 0, "nothing changed after the snapshot")
check_eq(int(dp.median()), 70, "median days since the last change")
report("test_timeline")
