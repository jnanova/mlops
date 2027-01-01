"""The mean of typed numbers, with functions that call each other. For an empty input it stops with an error."""


def mean(total, count):
    return total / count


# TODO 10.2: When no number is typed, print "No numbers were typed." instead of stopping with an error
def report(total, count):
    print(f"Mean of {count} numbers: {mean(total, count):.2f}")


def read_and_report():
    total = 0.0
    count = 0
    text = input("Number (empty to stop): ")
    while text != "":
        total = total + float(text)
        count = count + 1
        text = input("Number (empty to stop): ")
    report(total, count)


read_and_report()
