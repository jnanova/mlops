"""Names the species of a flower that was not seen before: the species of the most similar known flower."""
from tuples_sets import distance, nearest

known = [(5.1, 3.5, 1.4, 0.2), (4.9, 3.0, 1.4, 0.2), (7.0, 3.2, 4.7, 1.4), (6.4, 3.2, 4.5, 1.5), (6.3, 3.3, 6.0, 2.5), (5.8, 2.7, 5.1, 1.9)]
species = ["setosa", "setosa", "versicolor", "versicolor", "virginica", "virginica"]

new = (6.0, 2.9, 4.5, 1.5)
for flower, name in zip(known, species):
    print(f"{flower}  {name:10}  distance {distance(new, flower):.2f}")
i = nearest(new, known)
print("nearest:", species[i])
