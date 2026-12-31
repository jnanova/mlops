"""A wallet that cannot be overspent."""


class Wallet:
    """Money of one owner, in whole rupees. The balance is never negative."""

    # TODO 22.1: Write __init__(self, owner, balance=0): keep the owner and the balance, and an empty list history
    def __init__(self, owner, balance=0):
        raise NotImplementedError("TODO 22.1")

    def receive(self, amount):
        """Adds an amount to the balance and ("in", amount) to the history. ValueError if the amount is not positive."""
        # TODO 22.2: First refuse a wrong amount, then change the wallet
        raise NotImplementedError("TODO 22.2")

    def pay(self, amount):
        """Takes an amount from the balance and adds ("out", amount) to the history. ValueError if the amount is not
        positive or larger than the balance; the wallet is then unchanged."""
        # TODO 22.3: Two reasons to refuse
        raise NotImplementedError("TODO 22.3")

    def __repr__(self):
        """Such as Wallet('Asha', 250)."""
        # TODO 22.4: Return the text, with !r for the owner
        raise NotImplementedError("TODO 22.4")

    def send(self, other, amount):
        """Moves an amount from this wallet to another one. If it cannot be paid, both stay as they are."""
        # TODO 22.5: Use pay and receive, in the right order
        raise NotImplementedError("TODO 22.5")
