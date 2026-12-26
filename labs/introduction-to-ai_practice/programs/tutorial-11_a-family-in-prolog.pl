parent(raghu, suresh).    parent(lakshmi, suresh).
parent(raghu, kavitha).   parent(lakshmi, kavitha).
parent(suresh, arjun).    parent(meena, arjun).
parent(suresh, divya).    parent(meena, divya).
parent(kavitha, kiran).   parent(ramesh, kiran).
female(lakshmi). female(kavitha). female(meena). female(divya).

grandparent(G, C) :- parent(G, P), parent(P, C).
sibling(X, Y) :- parent(P, X), parent(P, Y), X \= Y.
mother(M, C) :- parent(M, C), female(M).
ancestor(A, D) :- parent(A, D).
ancestor(A, D) :- parent(A, P), ancestor(P, D).
