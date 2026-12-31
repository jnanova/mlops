"""The lowest of the temperatures typed, up to an empty line. It is right only on cold days."""

# TODO 10.4: For 31, 28.5 and 30 the program prints 0; correct it so that it prints the lowest temperature typed
lowest = 0
text = input("Temperature (empty to stop): ")
while text != "":
    t = float(text)
    if t < lowest:
        lowest = t
    text = input("Temperature (empty to stop): ")
print("Lowest:", lowest)
