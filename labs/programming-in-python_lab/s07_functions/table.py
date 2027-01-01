"""Uses the functions of functions.py: a table of a neuron that decides whether both of its inputs are 1."""
from functions import neuron

print("x1  x2  output")
for x1 in range(2):
    for x2 in range(2):
        y = neuron(x1, x2, 20, 20, -30)
        print(f" {x1}   {x2}  {y:.4f}")
