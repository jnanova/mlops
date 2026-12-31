"""The highest temperatures of fourteen days in Jodhpur (1 to 14 May 2022), with the functions of lists.py."""
from lists import largest_index, mean, moving_average

temps = [44.4, 44.4, 42.0, 40.0, 41.4, 41.4, 43.2, 44.0, 44.5, 45.2, 45.6, 46.0, 46.3, 46.3]

print(f"mean of the 14 days: {mean(temps):.1f} degrees C")
print(f"hottest day: {largest_index(temps) + 1} May, {temps[largest_index(temps)]} degrees C")
for m in moving_average(temps, 7):
    print(f"{m:5.1f} " + "*" * round(4 * (m - 40)))
