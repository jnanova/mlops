(:action move
  :parameters (?r - robot ?x ?y - town)
  :precondition (and (at ?r ?x) (road ?x ?y))
  :effect (and (not (at ?r ?x)) (at ?r ?y)))
(:action load
  :parameters (?p - parcel ?r - robot ?x - town)
  :precondition (and (at ?p ?x) (at ?r ?x))
  :effect (and (not (at ?p ?x)) (in ?p ?r)))
(:action unload
  :parameters (?p - parcel ?r - robot ?x - town)
  :precondition (and (in ?p ?r) (at ?r ?x))
  :effect (and (not (in ?p ?r)) (at ?p ?x)))
