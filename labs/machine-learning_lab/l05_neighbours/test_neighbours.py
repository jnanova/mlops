"""Tests of neighbours.py (Lab 5). Run: make test (or python3 test_neighbours.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
from sklearn.model_selection import train_test_split  # noqa: E402
from sklearn.neighbors import KNeighborsClassifier  # noqa: E402

import labdata  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import neighbours as N  # noqa: E402

p = labdata.load_release()
Xtr, ytr, Xte, yte = N.frames(p)
check_eq(len(Xtr), 3874, "training products with NOVA and the seven features")
Xa, Xv, ya, yv = train_test_split(Xtr, ytr, test_size=0.25, stratify=ytr, random_state=0)

# 5.1
A = np.array([[0.0, 0], [3, 4], [1, 1]])
check(np.allclose(N.distances(A, [0, 0]), [0, 5, np.sqrt(2)]), "distances to the origin")
check(np.allclose(N.distances(Xa.to_numpy()[:50], Xv.to_numpy()[0]),
                  np.linalg.norm(Xa.to_numpy()[:50] - Xv.to_numpy()[0], axis=1)), "as np.linalg.norm")

# 5.2
toy_X = np.array([[0.0], [1], [2], [10], [11], [12]])
toy_y = np.array([0, 0, 0, 1, 1, 1])
check(np.array_equal(N.knn_vote(toy_X, toy_y, np.array([[1.4], [10.6], [5.0]]), 3), [0, 1, 0]), "a toy case")
mine = N.knn_vote(Xa, ya, Xv[:200], 5)
lib = KNeighborsClassifier(5, algorithm="brute").fit(Xa, ya).predict(Xv[:200])
check((mine == lib).mean() >= 0.99, "agrees with KNeighborsClassifier")

# 5.3
raw, scaled = N.raw_and_scaled(Xa, ya, Xv, yv, k=5)
check(scaled > raw, "scaling helps: energy (0 to 900) no longer swamps salt (0 to 5)")
check(scaled > 0.78, "about four in five right")

# 5.4
acc = N.accuracy_by_k(Xa, ya, Xv, yv, [1, 5, 15, 51])
check_eq(list(acc.index), [1, 5, 15, 51], "one value per k")
check(acc[51] < acc[5], "too many neighbours blur the classes")
check(acc.max() > 1 - yv.mean() + 0.1, "well above always saying 'NOVA 4'")

# 5.5
cols = ["energy_kcal", "fat", "carbohydrates", "sugars", "protein", "salt"]
r = labdata.complete(labdata.split(p)[0], cols + ["saturated_fat"])
ra, rv = train_test_split(r, test_size=0.25, random_state=0)
e = N.sat_fat_regressors(ra, rv, cols, k=15)
check_eq(sorted(e), ["distance", "uniform"], "two kinds of weights")
check(e["distance"] < e["uniform"] < 7, "distance weights do better here")

# 5.6
s = N.similar_products(p, "8901719100956", 5)              # Parle G
check_eq(len(s), 5, "five products")
check("8901719100956" not in set(s["code"]), "not the product itself")
check((s["food_group"].astype(str) == "Sugary snacks").sum() >= 3, "mostly other sweet biscuits")
report("test_neighbours")
