"""labtest.py: the small test library of the lab (Python standard library only).

    check(cond, what)        one check: counts it, and prints what failed
    check_eq(got, want, what)  got must equal want; prints both if they differ
    raises(exc, f, *args)    f(*args) must raise exc
    report(name)             prints "name: 12 checks passed, 0 failed" and exits with 1 if any check failed
    with step("2"): ...      the checks of one step of a test paper: if the step is not written yet, or raises an
                             error, that counts as one failed check and the checks of the next step still run

A function of the starter files whose step is not written yet raises NotImplementedError("TODO 5.7"). Importing
labtest makes such an error end the test with one line that names the step, instead of a traceback.
"""
import os
import sys

_pass = 0
_fail = 0


def check(cond, what="check"):
    global _pass, _fail
    if cond:
        _pass += 1
    else:
        _fail += 1
        print("CHECK failed:", what, file=sys.stderr)


def check_eq(got, want, what="value"):
    global _pass, _fail
    if got == want:
        _pass += 1
    else:
        _fail += 1
        print("%s is %r, expected %r" % (what, got, want), file=sys.stderr)


def raises(exc, f, *args):
    try:
        f(*args)
    except exc:
        check(True)
        return
    except Exception as e:                     # another exception: a failure, with its name
        check(False, "%s raised %s, expected %s" % (f.__name__, type(e).__name__, exc.__name__))
        return
    check(False, "%s did not raise %s" % (f.__name__, exc.__name__))


def _stop_at_todo(kind, value, tb):
    if issubclass(kind, NotImplementedError):
        name = os.path.basename(sys.argv[0])
        print("%s: stopped at %s, which is not written yet (%d checks passed, %d failed before it)"
              % (name, value, _pass, _fail))
        sys.exit(1)
    sys.__excepthook__(kind, value, tb)


sys.excepthook = _stop_at_todo


class step:
    """with step("2"): the checks of step 2. A step that is not written yet (TODO), or that raises an error, is one
    failed check, and the test goes on to the next step, so that every step earns its marks on its own."""

    def __init__(self, name):
        self.name = name

    def __enter__(self):
        return self

    def __exit__(self, kind, value, tb):
        global _fail
        if kind is None:
            return False
        if issubclass(kind, NotImplementedError):
            print("step %s: not written yet (%s)" % (self.name, value), file=sys.stderr)
        elif issubclass(kind, Exception):
            print("step %s: raised %s: %s" % (self.name, kind.__name__, value), file=sys.stderr)
        else:
            return False
        _fail += 1
        return True


def report(name):
    print("%s: %d checks passed, %d failed" % (name, _pass, _fail))
    sys.exit(1 if _fail else 0)
