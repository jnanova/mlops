# T35: invent four years of hourly electricity consumption for an invented region, and write consumption.csv.
# The numbers are NOT the consumption of any real region. They are made with known parts, so that we can see what a
# forecasting model learns: a growth of 3% a year, a daily cycle, lower consumption on Sundays and on three holidays,
# air conditioning when the last two days were hot, a factory of 100 MW (08:00 to 20:00 every day) that closes on
# 1 July 2025, and random variation (a slow part that lasts for days, and a fast part that changes every hour).
# Run with the Lab 3 environment.
import numpy as np
import pandas as pd

rng = np.random.default_rng(7)
time = pd.date_range("2022-01-01 00:00", "2025-12-31 23:00", freq="h")   # India has no daylight saving time
n = len(time)
hour = time.hour.to_numpy()
day_of_year = time.dayofyear.to_numpy()
years = (time - time[0]).total_seconds().to_numpy() / (365.25 * 24 * 3600)

# Temperature (degrees Celsius): yearly cycle (hottest in June), daily cycle (hottest at 15:00), weather that lasts days
weather = np.zeros(n)
for t in range(1, n):
    weather[t] = 0.995 * weather[t - 1] + rng.normal(0, 0.25)
temperature = (26 + 7 * np.sin(2 * np.pi * (day_of_year - 80) / 365.25)
               + 4 * np.sin(2 * np.pi * (hour - 9) / 24) + weather)
mean_48h = pd.Series(temperature).rolling(48, min_periods=1).mean().to_numpy()   # the last two days

daily_cycle = 80 * np.sin(2 * np.pi * (hour - 6) / 24) + 50 * np.sin(4 * np.pi * (hour - 15) / 24)
sunday = time.dayofweek.to_numpy() == 6
holiday = np.isin(time.strftime("%m-%d"), ["01-26", "08-15", "10-02"])          # three national holidays
factory = np.where((hour >= 8) & (hour < 20) & (time < "2025-07-01"), 100.0, 0.0)
cooling = 30 * np.maximum(mean_48h - 24, 0)                                       # MW per degree above 24
slow = np.zeros(n)
for t in range(1, n):
    slow[t] = 0.98 * slow[t - 1] + rng.normal(0, 4)                                # lasts for days
fast = rng.normal(0, 20, n)                                                       # changes every hour

consumption = (1000 * 1.03 ** years + daily_cycle - 90 * sunday - 120 * holiday + cooling + factory + slow + fast)
pd.DataFrame({"time": time, "temperature": temperature.round(2), "consumption_mw": consumption.round(1)}).to_csv(
    "consumption.csv", index=False)
print(f"written consumption.csv: {n} hours, from {time[0]} to {time[-1]}")
print(f"consumption: mean {consumption.mean():.1f} MW, lowest {consumption.min():.1f} MW, "
      f"highest {consumption.max():.1f} MW")
print(f"temperature: lowest {temperature.min():.1f}, highest {temperature.max():.1f} degrees Celsius")
