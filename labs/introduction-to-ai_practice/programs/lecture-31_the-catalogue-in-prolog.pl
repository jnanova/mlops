prereq(programming, algorithms).
prereq(algorithms, ai).
prereq(logic, ai).
prereq(algorithms, machine_learning).
prereq(probability, machine_learning).
prereq(calculus, probability).
prereq(ai, robotics).
prereq(machine_learning, robotics).
prereq(machine_learning, deep_learning).

before(X, Z) :- prereq(X, Z).
before(X, Z) :- prereq(X, Y), before(Y, Z).
