:- dynamic penguin/1.
bird(mithu).
bird(pebble).
abnormal(X) :- penguin(X).
flies(X) :- bird(X), \+ abnormal(X).
flies_wrong(X) :- \+ abnormal(X), bird(X).
