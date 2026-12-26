"""A review request: the canteen manager asks a person to look again at a verdict.

The life of a request is a state machine, written as a table of transitions: (state,
event) -> next state. Any other event in a state is an error. Every change is published
to the notifier (if any), so that other parts of the program (an e-mail, a log, a
dashboard) can react without the request knowing about them.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum

from snackcheck.notify import Notifier


class State(Enum):
    OPEN = "open"
    IN_REVIEW = "in review"
    WAITING = "waiting for information"
    UPHELD = "upheld"
    CHANGED = "changed"
    WITHDRAWN = "withdrawn"
    CLOSED = "closed"


TRANSITIONS: dict[tuple[State, str], State] = {
    (State.OPEN, "assign"): State.IN_REVIEW,
    (State.OPEN, "withdraw"): State.WITHDRAWN,
    (State.IN_REVIEW, "ask"): State.WAITING,
    (State.WAITING, "answer"): State.IN_REVIEW,
    (State.WAITING, "expire"): State.WITHDRAWN,
    (State.IN_REVIEW, "uphold"): State.UPHELD,
    (State.IN_REVIEW, "change"): State.CHANGED,
    (State.UPHELD, "close"): State.CLOSED,
    (State.CHANGED, "close"): State.CLOSED,
}
FINAL = frozenset({State.WITHDRAWN, State.CLOSED})


class InvalidTransition(Exception):
    pass


@dataclass(frozen=True)
class Transition:
    code: str
    old: State
    event: str
    new: State


@dataclass
class ReviewRequest:
    code: str
    reason: str
    state: State = State.OPEN
    notifier: Notifier | None = None
    history: list[Transition] = field(default_factory=list)

    def handle(self, event: str) -> State:
        try:
            new = TRANSITIONS[(self.state, event)]
        except KeyError:
            raise InvalidTransition(
                f"cannot {event!r} a request that is {self.state.value}"
            ) from None
        t = Transition(self.code, self.state, event, new)
        self.state = new
        self.history.append(t)
        if self.notifier is not None:
            self.notifier.publish(t)
        return new

    @property
    def done(self) -> bool:
        return self.state in FINAL
