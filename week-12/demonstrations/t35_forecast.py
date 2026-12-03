# T35 demonstration: forecasting the invented consumption of consumption.csv (made by t35_make_data.py).
# Part 1: a mid-term model (additive, with splines, like a generalised additive model), trained on 2022 to 2024.
# Part 2: short-term forecasts: the mid-term forecast corrected with the latest errors (a time-series step).
# Part 3: monitoring in 2025: the error of each month (offline analysis), and an alarm for a rupture.
# Part 4: a simple fallback after the alarm, until there is enough new data to train again.
# Run with the Lab 3 environment, in the folder that contains consumption.csv.
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, SplineTransformer

data = pd.read_csv("consumption.csv", parse_dates=["time"])
data["hour"] = data["time"].dt.hour
data["day_of_year"] = data["time"].dt.dayofyear
data["day_of_week"] = data["time"].dt.dayofweek                        # 0 = Monday, 6 = Sunday
data["holiday"] = data["time"].dt.strftime("%m-%d").isin(["01-26", "08-15", "10-02"]).astype(int)
data["temp_48h"] = data["temperature"].rolling(48, min_periods=1).mean()   # buildings keep heat for days
data["years"] = (data["time"] - data["time"][0]).dt.total_seconds() / (365.25 * 24 * 3600)
INPUTS = ["hour", "day_of_year", "day_of_week", "holiday", "temp_48h", "years"]

model = make_pipeline(
    ColumnTransformer([
        ("hour", SplineTransformer(knots=np.linspace(0, 24, 13).reshape(-1, 1), extrapolation="periodic"),
         ["hour"]),                                         # daily cycle: hour 24 is hour 0 of the next day
        ("day", SplineTransformer(knots=np.linspace(0, 365.25, 13).reshape(-1, 1), extrapolation="periodic"),
         ["day_of_year"]),                                  # yearly cycle: one year is 365.25 days
        ("week", OneHotEncoder(), ["day_of_week"]),                                          # weekly cycle
        ("temp", SplineTransformer(n_knots=15), ["temp_48h"]),                               # effect of heat
        ("other", "passthrough", ["holiday", "years"]),                                      # holidays, growth
    ]),
    Ridge(alpha=1.0),
)
train = data[data["time"] < "2025-01-01"]
test = data[data["time"] >= "2025-01-01"].copy()
model.fit(train[INPUTS], train["consumption_mw"])
test["forecast"] = model.predict(test[INPUTS])
test["error"] = test["consumption_mw"] - test["forecast"]


def mape(actual, forecast):
    """Mean absolute percentage error, in %."""
    return 100 * np.mean(np.abs((actual - forecast) / actual))


first_half = test[test["time"] < "2025-07-01"]
print("Part 1: mid-term model trained on 2022 to 2024, forecasts for January to June 2025 (real temperatures)")
daily = first_half.groupby(first_half["time"].dt.date)[["consumption_mw", "forecast"]].sum()
monthly = first_half.groupby(first_half["time"].dt.month)[["consumption_mw", "forecast"]].sum()
for name, rows in [("hourly values", first_half), ("daily totals", daily), ("monthly totals", monthly)]:
    print(f"  MAPE of the {len(rows):4d} {name + ':':15s} {mape(rows['consumption_mw'], rows['forecast']):.2f}%")
print("  What the model learned for the heat (change in MW, compared with a 48-hour mean of 24 degrees):")
row = test[INPUTS].iloc[[0]]                                       # one hour; only the temperature is changed
at_24 = model.predict(row.assign(temp_48h=24))[0]
for t in [20, 24, 28, 32, 36]:
    change = model.predict(row.assign(temp_48h=t))[0] - at_24
    print(f"    {t} degrees: {change:+7.1f} MW   (the invented data used {30 * max(t - 24, 0):+4d} MW)")
print("  What the model learned for the calendar (change in MW at the same hour; 1 January 2025 was a Wednesday):")
sunday = model.predict(row.assign(day_of_week=6))[0] - model.predict(row)[0]
holiday = model.predict(row.assign(holiday=1))[0] - model.predict(row)[0]
print(f"    a Sunday instead of a Wednesday:     {sunday:+7.1f} MW   (the invented data used  -90 MW)")
print(f"    a holiday instead of a working day:  {holiday:+7.1f} MW   (the invented data used -120 MW)")

print()
print("Part 2: short-term forecasts, made at each hour from 1 January to 30 June 2025")
train_error = (train["consumption_mw"] - model.predict(train[INPUTS])).to_numpy()


def smoothed(errors, alpha=0.1):
    """Exponential smoothing: a running mean that gives most weight to the newest errors."""
    s, out = 0.0, np.empty(len(errors))
    for i, e in enumerate(errors):
        s = alpha * e + (1 - alpha) * s
        out[i] = s
    return out


train_smooth = smoothed(train_error)
all_error = np.concatenate([train_error, test["error"].to_numpy()])
all_smooth = smoothed(all_error)[len(train_error):]                 # smoothed error known at each hour of 2025
actual = test["consumption_mw"].to_numpy()
forecast = test["forecast"].to_numpy()
start, end = 0, len(first_half)                                    # forecasts made in the first half of 2025
print("  hours ahead  how much of the smoothed error remains  MAPE mid-term only  MAPE corrected")
for h in [1, 6, 24, 72, 168]:
    b = np.dot(train_smooth[:-h], train_error[h:]) / np.dot(train_smooth[:-h], train_smooth[:-h])   # least squares
    made = np.arange(start, end - h)                                # hours at which a forecast is made
    corrected = forecast[made + h] + b * all_smooth[made]
    print(f"  {h:11d}  {b:38.3f}  {mape(actual[made + h], forecast[made + h]):17.2f}%  "
          f"{mape(actual[made + h], corrected):13.2f}%")

print()
print("Part 3: monitoring in 2025")
print("  Offline analysis, once a month: MAPE of the hourly forecasts, and the mean error (actual - forecast)")
by_month = test.groupby(test["time"].dt.month)
for month, rows in by_month:
    print(f"    2025-{month:02d}  MAPE {mape(rows['consumption_mw'], rows['forecast']):5.2f}%   "
          f"mean error {rows['error'].mean():+7.1f} MW")
train_daily_error = pd.Series(train_error).groupby(train["time"].dt.date.to_numpy()).mean()
limit = 3 * train_daily_error.rolling(7).mean().std()
test_daily_error = test.groupby(test["time"].dt.date)["error"].mean()
week_error = test_daily_error.rolling(7).mean()
alarms = week_error[week_error.abs() > limit]
print("  Online alarm: the mean error of the last 7 days is beyond 3 standard deviations of the same mean")
print(f"  in the training period, {limit:.1f} MW")
print(f"    first alarm on {alarms.index[0]}: mean error of the last 7 days {alarms.iloc[0]:+.1f} MW; "
      f"{len(alarms)} of {week_error.notna().sum()} days of 2025 beyond the limit")

print()
print("Part 4: fallback from the day after the alarm: add the mean error of the same hour of the day over the")
print("        last 14 days (a simple model of the new level, until there is enough new data to train again)")
alarm_day = pd.Timestamp(alarms.index[0])
recent = test["error"].groupby(test["hour"]).transform(lambda e: e.shift(1).rolling(14).mean())  # days before
after = test["time"] >= alarm_day + pd.Timedelta(days=1)
print(f"  from {(alarm_day + pd.Timedelta(days=1)).date()} to 2025-12-31: MAPE mid-term only "
      f"{mape(test['consumption_mw'][after], test['forecast'][after]):.2f}%, with the fallback correction "
      f"{mape(test['consumption_mw'][after], (test['forecast'] + recent)[after]):.2f}%")
