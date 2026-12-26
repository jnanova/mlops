"""The life of a review request: every transition, and events that are not allowed
(Lecture 30)."""

import pytest

from snackcheck.notify import Notifier
from snackcheck.review import (
    FINAL,
    TRANSITIONS,
    InvalidTransition,
    ReviewRequest,
    State,
)


@pytest.mark.parametrize(
    "start, event", sorted(TRANSITIONS, key=lambda k: (k[0].value, k[1]))
)
def test_every_transition(start, event):
    r = ReviewRequest("8901063010031", "it is a drink", state=start)
    assert r.handle(event) is TRANSITIONS[(start, event)]


@pytest.mark.parametrize("state", sorted(FINAL, key=lambda s: s.value))
def test_nothing_happens_to_a_finished_request(state):
    r = ReviewRequest("8901063010031", "it is a drink", state=state)
    with pytest.raises(InvalidTransition):
        r.handle("assign")


def test_a_typical_life():
    r = ReviewRequest("8901063010031", "it is a drink")
    for event in ["assign", "ask", "answer", "change", "close"]:
        r.handle(event)
    assert r.state is State.CLOSED and r.done
    assert [t.event for t in r.history] == [
        "assign",
        "ask",
        "answer",
        "change",
        "close",
    ]


def test_listeners_are_told_of_every_change():
    seen = []  # a spy: it records what it is given
    n = Notifier()
    n.subscribe(seen.append)
    r = ReviewRequest("8901063010031", "it is a drink", notifier=n)
    r.handle("assign")
    r.handle("uphold")
    assert [(t.old, t.new) for t in seen] == [
        (State.OPEN, State.IN_REVIEW),
        (State.IN_REVIEW, State.UPHELD),
    ]
