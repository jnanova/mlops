"""The year 2022 of one city. Run:  python3 city.py "New Delhi" """
import sys

from weather import hottest, mean_known, monthly_means, read_weather, write_summary

city = sys.argv[1]
try:
    days = read_weather("../data/weather_2022.csv", city)
except ValueError as error:
    print("Error:", error)
    sys.exit(1)
known = sum(d["tmax"] is not None for d in days)
print(f"{city}: {len(days)} days, {known} with a highest temperature")
print(f"mean of the highest temperatures: {mean_known([d['tmax'] for d in days]):.1f} degrees C")
top = hottest(days)
print(f"hottest day: {top['date']}, {top['tmax']} degrees C")
means = monthly_means(days)
for month, mean in means.items():
    print(f"{month:2} {mean:5.1f} " + "*" * round(mean))
write_summary("summary.csv", means)
