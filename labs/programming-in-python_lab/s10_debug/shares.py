"""Shares a bill between people. It stops with an error: find the reason and correct it."""

# TODO 10.1: Correct the program so that it prints what each person pays
total = float(input("Total of the bill in rupees: "))
people = input("Number of people: ")
share = total / people
print(f"Each person pays {share:.2f} rupees.")
