"""The rules of the quiz: which card is asked, and whether an answer is right. Nothing is read or printed here."""


def check_answer(card, answer):
    """True if the answer is the back of the card; capital letters and spaces at the ends do not matter. Counts the
    question in card["asked"], and a right answer in card["right"]."""
    # TODO 21.3: Compare strip().lower() of both; then change the two counts of the card
    raise NotImplementedError("TODO 21.3")


def weight(card):
    """How urgently a card should be asked: (wrong answers + 1) / (questions + 1). It is 1 for a new card and falls with
    every right answer."""
    # TODO 21.4: Wrong answers are asked - right
    raise NotImplementedError("TODO 21.4")


def choose(cards, rng):
    """One card of the list, drawn at random; the chance of a card is proportional to its weight."""
    # TODO 21.5: rng.choices(cards, weights) returns a list with one card
    raise NotImplementedError("TODO 21.5")
