"""Three models on one question: is a flower versicolor or virginica? Two thirds of the flowers to learn from."""
import random

from flowers import read_flowers
from models import MajorityModel, NearestNeighbour, Perceptron

flowers = [f for f in read_flowers("../data/iris.csv") if f.species != "setosa"]
random.Random(2).shuffle(flowers)
cut = 2 * len(flowers) // 3
train, test = flowers[:cut], flowers[cut:]
print(f"{len(train)} flowers to learn from, {len(test)} to test")

for model in [MajorityModel(), NearestNeighbour(), Perceptron(epochs=100)]:
    model.fit([f.point() for f in train], [f.species for f in train])
    a = model.accuracy([f.point() for f in train], [f.species for f in train])
    b = model.accuracy([f.point() for f in test], [f.species for f in test])
    print(f"{type(model).__name__:17} accuracy on the training part {a:.3f}, on the test part {b:.3f}")
