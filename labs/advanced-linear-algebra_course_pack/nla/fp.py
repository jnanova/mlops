"""Floating-point numbers: small systems that can be done by hand, and tools to look inside the real one (Unit 1)."""
import decimal
import math
import struct


class Digits:
    """Arithmetic with t significant decimal digits, as on a pocket calculator that shows t digits.

    fl = Digits(3);  fl(2/3) -> 0.667.  A half is rounded away from zero, as taught at school. Each operation is done
    in double precision and then rounded once, so write one fl for each operation: fl(fl(a*b) + c)."""

    def __init__(self, t):
        self.t = t
        self.u = 0.5 * 10.0 ** (1 - t)         # the unit roundoff: the largest relative error of one rounding

    def __call__(self, x):
        x = float(x)
        if x == 0 or not math.isfinite(x):
            return x
        d = decimal.Decimal(repr(x))
        last = decimal.Decimal(1).scaleb(d.adjusted() - self.t + 1)          # the place of the last digit kept
        return float(d.quantize(last, rounding=decimal.ROUND_HALF_UP))


def toy_numbers(bits=3, emin=-1, emax=2):
    """All positive numbers of a toy binary system: 1.b1b2 x 2^e with `bits` significant bits, emin <= e <= emax."""
    out = []
    for e in range(emin, emax + 1):
        for k in range(2 ** (bits - 1), 2 ** bits):
            out.append(k / 2 ** (bits - 1) * 2.0 ** e)
    return out


def bits_of(x):
    """The 64 bits of a double as 'sign exponent fraction'."""
    s = f"{struct.unpack('>Q', struct.pack('>d', x))[0]:064b}"
    return f"{s[0]} {s[1:12]} {s[12:]}"


def ksum(xs):
    """Compensated (Kahan) summation: carry the rounding error of each addition into the next. See math.fsum."""
    total, c = 0.0, 0.0
    for x in xs:
        y = x - c
        t = total + y
        c = (t - total) - y              # what was lost when y was added
        total = t
    return total
