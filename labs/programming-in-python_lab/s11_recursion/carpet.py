"""Prints the carpet of step 11.7 with 27 rows and 27 columns; every point is two characters wide."""
from recursion import in_carpet

for r in range(27):
    for c in range(27):
        if in_carpet(r, c):
            print("##", end="")
        else:
            print("  ", end="")
    print()
