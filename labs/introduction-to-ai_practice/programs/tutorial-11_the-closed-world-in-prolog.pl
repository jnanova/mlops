:- dynamic passed/2.
course(C) :- member(C, [programming, algorithms, logic, ai, machine_learning,
                        probability, calculus, robotics, deep_learning]).
passed(asha, programming).
passed(asha, algorithms).
passed(asha, logic).
% S may take C if S has not passed C and has passed every prerequisite of C.
can_take(S, C) :- course(C), \+ passed(S, C), \+ (prereq(P, C), \+ passed(S, P)).
