"""autodiff.py (Lab 14): reverse-mode automatic differentiation, on single numbers.

In Lab 13 every derivative was worked out by hand. An automatic differentiation engine does it for any program:
each operation records its inputs and how to pass a gradient back to them; backward() visits the operations in
reverse topological order (Data Structures and Algorithm Design) and applies the chain rule once at each. This is what PyTorch does on whole
arrays (Deep Learning).

    Value(data)                    a number that remembers how it was made; .grad is filled in by backward()
      a + b, a * b, a - b, -a, a / b, a ** k (k a number), a.relu(), a.exp(), a.log(), a.sigmoid()
      backward()                   d(this) / d(every Value it depends on), into each one's .grad
    topological_order(v)           the Values that v depends on, each after all of its inputs
    Neuron, Layer, MLP             a network built from Values (given)
    bce(p, y)                      the cross-entropy of one example, as a Value
    train_value_mlp(X, y, ...)     gradient descent with the engine: the losses after every epoch
"""
import math
import random


class Value:
    """A number in a computation graph."""

    def __init__(self, data, parents=(), op=""):
        self.data = float(data)
        self.grad = 0.0
        self._parents = parents
        self._back = lambda: None          # passes self.grad to the parents' grads
        self.op = op

    def __repr__(self):
        return "Value(data=%.6g, grad=%.6g)" % (self.data, self.grad)

    @staticmethod
    def wrap(x):
        return x if isinstance(x, Value) else Value(x)

    def __add__(self, other):
        """Given, as the pattern for the others: the output's gradient flows unchanged to both inputs."""
        other = Value.wrap(other)
        out = Value(self.data + other.data, (self, other), "+")

        def back():
            self.grad += out.grad
            other.grad += out.grad
        out._back = back
        return out

    def __mul__(self, other):
        """d(a b)/da = b, d(a b)/db = a. Accumulate with +=: a Value used twice gets both contributions."""
        # TODO 14.1: Multiplication: the product rule, backwards
        raise NotImplementedError("TODO 14.1")

    def __pow__(self, k):
        """a ** k for a plain number k: d/da = k a^(k-1)."""
        # TODO 14.2: Powers: k a^(k-1)
        raise NotImplementedError("TODO 14.2")

    def exp(self):
        """Given: d/da exp(a) = exp(a). (log, relu and sigmoid below are given too.)"""
        out = Value(math.exp(self.data), (self,), "exp")

        def back():
            self.grad += out.data * out.grad
        out._back = back
        return out

    def log(self):
        """d/da log(a) = 1 / a."""
        out = Value(math.log(self.data), (self,), "log")

        def back():
            self.grad += out.grad / self.data
        out._back = back
        return out

    def relu(self):
        """max(a, 0); the derivative is 1 where a > 0, else 0."""
        out = Value(max(self.data, 0.0), (self,), "relu")

        def back():
            self.grad += (self.data > 0) * out.grad
        out._back = back
        return out

    def sigmoid(self):
        """s = 1 / (1 + exp(-a)), as one operation: d/da = s (1 - s)."""
        s = 1 / (1 + math.exp(-self.data))
        out = Value(s, (self,), "sigmoid")

        def back():
            self.grad += s * (1 - s) * out.grad
        out._back = back
        return out

    def __neg__(self):
        return self * -1

    def __sub__(self, other):
        return self + (-Value.wrap(other))

    def __truediv__(self, other):
        return self * Value.wrap(other) ** -1

    def __radd__(self, other):
        return self + other

    def __rmul__(self, other):
        return self * other

    def __rsub__(self, other):
        return Value.wrap(other) - self

    def __rtruediv__(self, other):
        return Value.wrap(other) / self

    def backward(self):
        """Set self.grad = 1, then call _back() of every Value of topological_order(self), last to first."""
        # TODO 14.4: backward(): the chain rule, in reverse topological order
        raise NotImplementedError("TODO 14.4")


def topological_order(v):
    """A list of every Value that v depends on (v included), each after all of its parents: a depth-first search
    that appends a Value after visiting its parents, visiting each Value once (keep a set of ids)."""
    # TODO 14.3: The order of the graph: a depth-first search
    raise NotImplementedError("TODO 14.3")


class Neuron:
    """Given: sum of w_i x_i + b, then ReLU unless linear=True. Weights uniform in [-1, 1] times sqrt(3 / n_in)."""

    def __init__(self, n_in, rng, linear=False):
        s = math.sqrt(3 / n_in)
        self.w = [Value(rng.uniform(-s, s)) for _ in range(n_in)]
        self.b = Value(0.0)
        self.linear = linear

    def __call__(self, x):
        z = sum((wi * xi for wi, xi in zip(self.w, x)), self.b)
        return z if self.linear else z.relu()

    def parameters(self):
        return self.w + [self.b]


class Layer:
    """Given: a list of neurons."""

    def __init__(self, n_in, n_out, rng, linear=False):
        self.neurons = [Neuron(n_in, rng, linear) for _ in range(n_out)]

    def __call__(self, x):
        return [n(x) for n in self.neurons]

    def parameters(self):
        return [p for n in self.neurons for p in n.parameters()]


class MLP:
    """Given: layers of sizes [n_in, h1, ..., 1]; the last is linear and followed by the sigmoid."""

    def __init__(self, sizes, seed=0):
        rng = random.Random(seed)
        self.layers = [Layer(a, b, rng, linear=(i == len(sizes) - 2)) for i, (a, b) in enumerate(zip(sizes, sizes[1:]))]

    def __call__(self, x):
        for layer in self.layers:
            x = layer(x)
        return x[0].sigmoid()

    def parameters(self):
        return [p for layer in self.layers for p in layer.parameters()]


def bce(p, y):
    """The cross-entropy of one example, -(y log p + (1 - y) log(1 - p)), as a Value."""
    # TODO 14.5: The loss, as a Value
    raise NotImplementedError("TODO 14.5")


def train_value_mlp(X, y, sizes, lr=0.1, epochs=50, seed=0):
    """model = MLP(sizes, seed). Each epoch, over all the rows at once: loss = (sum of bce) / n; set every
    parameter's grad to 0; loss.backward(); p.data -= lr * p.grad for every parameter. Return (model, list of the
    losses, one for each epoch, before its step)."""
    # TODO 14.6: Training a network with the engine
    raise NotImplementedError("TODO 14.6")
