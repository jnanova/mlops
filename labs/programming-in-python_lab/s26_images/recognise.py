"""Reads handwritten digits: learns from 1500 images and names 297 new ones."""
import numpy as np

from images import confusion, mean_images, nearest_mean, nearest_neighbours, read_digits

images, digits = read_digits("../data/digits.csv")
known, new = images[:1500], images[1500:]
known_digits, new_digits = digits[:1500], digits[1500:]

means = mean_images(known, known_digits)
by_mean = np.array([nearest_mean(image, means) for image in new])
by_neighbours = np.array([nearest_neighbours(image, known, known_digits) for image in new])

print(f"{len(known)} images to learn from, {len(new)} to test")
print(f"nearest mean:         {(by_mean == new_digits).mean():.3f} right")
print(f"3 nearest neighbours: {(by_neighbours == new_digits).mean():.3f} right")
print("rows: the digit; columns: the answer of the nearest mean")
print(confusion(new_digits, by_mean))
