# T31 demonstration: user-based collaborative filtering on a very small, invented example
# (five customers of a bank and five products), and a business rule applied after it.
# Run with the Lab 3 environment: python t31_collaborative_filtering.py
import numpy as np

products = ["fixed deposit", "travel card", "personal loan", "insurance", "mutual fund"]
customers = ["A", "B", "C", "D", "E"]
# 1 = the customer has bought the product, 0 = not. Invented numbers, only for the example.
bought = np.array([
    [1, 1, 0, 1, 0],   # A
    [1, 0, 0, 1, 1],   # B
    [0, 1, 1, 0, 0],   # C
    [1, 1, 0, 1, 1],   # D
    [1, 1, 0, 0, 0],   # E: the customer on the phone now
])
current = 4                                   # row of customer E
others = [i for i in range(len(customers)) if i != current]

# Step 1: how similar is each other customer to E? Cosine similarity of the two rows of 0s and 1s:
# (number of products both bought) / sqrt(number bought by one * number bought by the other).
e = bought[current]
similarity = {}
for i in others:
    both = int(np.sum(bought[i] * e))
    similarity[i] = both / np.sqrt(bought[i].sum() * e.sum())
    print(f"similarity of {customers[i]} and E: {both} / sqrt({bought[i].sum()} x {e.sum()}) = {similarity[i]:.3f}")

# Step 2: a score for each product that E does not have yet: the similarities of the customers who
# bought it, added up and divided by the sum of all similarities (so that the score is between 0 and 1).
total = sum(similarity.values())
print(f"sum of the similarities: {total:.3f}")
scores = {}
for j, name in enumerate(products):
    if e[j] == 1:
        continue                              # E has it already: nothing to recommend
    buyers = [i for i in others if bought[i, j] == 1]
    scores[name] = sum(similarity[i] for i in buyers) / total
    print(f"score of {name}: bought by {', '.join(customers[i] for i in buyers)}: {scores[name]:.3f}")

ranking = sorted(scores, key=scores.get, reverse=True)
print("recommendations for E, best first:", ", ".join(ranking))

# Step 3: business rules after the model (example values for this demonstration).
# Rule 1: an offer that the customer refused in the last 90 days is not repeated. E refused insurance 20 days ago.
# Rule 2: no loan is offered when our default model (Labs 3 to 9) gives a probability of default of 0.5 or more.
refused_days_ago = {"insurance": 20}
probability_of_default_e = 0.62
allowed = []
for p in ranking:
    if refused_days_ago.get(p, 999) < 90:
        print(f"rule 1 removes {p} (refused {refused_days_ago[p]} days ago)")
    elif p == "personal loan" and probability_of_default_e >= 0.5:
        print(f"rule 2 removes {p} (probability of default {probability_of_default_e})")
    else:
        allowed.append(p)
print("after the business rules:", ", ".join(allowed))
