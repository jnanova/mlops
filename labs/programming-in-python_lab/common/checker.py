"""checker.py: the checks of the lab (Python standard library only). You do not need to read or change this file.

Each folder of the lab has a file check.py. It runs your programs and compares what they do with what they should do:

    python3 check.py          checks every step of the folder
    python3 check.py 1.3      checks step 1.3 only

For the writer of a check.py:

    @step("1.1", "hello.py")      the next function holds the checks of step 1.1, whose code is in hello.py
    run(file, typed, lines=..., shows=..., hides=...)      runs a program with typed input and looks at its output
    equal(got, want, what)        the two must be equal, and of the same kind (2 and 2.0 count as equal)
    close(got, want, what)        two numbers must agree to about 9 digits (or to tol)
    true(condition, message)      the condition must hold
    raises(kind, f, *args)        f(*args) must raise an error of this kind
    main()                        the last line of a check.py
"""
import importlib
import json
import math
import os
import re
import subprocess
import sys

HERE = os.getcwd()
_steps = []


class Wrong(Exception):
    """A check that did not hold. Its text says what was expected and what was found."""


def step(number, file):
    def keep(function):
        _steps.append((number, file, function))
        return function
    return keep


def show(value, limit=300):
    text = repr(value)
    return text if len(text) <= limit else text[:limit] + " ... (%d characters in all)" % len(text)


def true(condition, message):
    if not condition:
        raise Wrong(message)


def equal(got, want, what="the result"):
    same = got == want
    try:
        same = bool(same)
    except ValueError:                       # arrays
        same = got.shape == want.shape and bool((got == want).all())
    if same and isinstance(want, bool) != isinstance(got, bool) and got is not None:
        same = False
    if not same:
        if got is None and want is not None:
            raise Wrong("%s is None: does the function end without return?" % what)
        raise Wrong("%s\n    expected: %s\n    got:      %s" % (what, show(want), show(got)))


def close(got, want, what="the result", tol=1e-9):
    if got is None:
        raise Wrong("%s is None: does the function end without return?" % what)
    if isinstance(want, (list, tuple)):
        if not hasattr(got, "__len__") or len(got) != len(want):
            raise Wrong("%s\n    expected: %s\n    got:      %s" % (what, show(want), show(got)))
        for k, (g, w) in enumerate(zip(got, want)):
            close(g, w, "%s, element %d" % (what, k), tol)
        return
    if isinstance(got, str) or not math.isclose(got, want, rel_tol=tol, abs_tol=tol):
        raise Wrong("%s\n    expected: %s\n    got:      %s" % (what, show(want), show(got)))


def raises(kind, function, *args):
    name = getattr(function, "__name__", "the function")
    call = "%s(%s)" % (name, ", ".join(show(a, 60) for a in args))
    try:
        result = function(*args)
    except kind as error:
        return str(error)
    except NotImplementedError:
        raise
    except Exception as error:
        raise Wrong("%s raised %s, but it should raise %s" % (call, type(error).__name__, kind.__name__))
    raise Wrong("%s should raise %s, but it returned %s" % (call, kind.__name__, show(result, 80)))


def run(file, typed=(), args=(), lines=None, shows=(), hides=(), count=None):
    """Runs the program file with the lines typed as its input, and returns what it printed.
    lines: the exact lines of the output; shows: texts that must be in the output, in this order (a decimal
    number: a number close to it); hides: texts that must not be there; count: how many lines the program must print."""
    if not os.path.exists(file):
        raise Wrong("there is no file %s in this folder" % file)
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1", NO_COLOR="1",
               PYTHONPATH=os.pathsep.join([HERE, os.environ.get("PYTHONPATH", "")]))
    try:
        p = subprocess.run([sys.executable, file, *map(str, args)], input="".join("%s\n" % t for t in typed),
                           capture_output=True, text=True, encoding="utf-8", timeout=20, env=env)
    except subprocess.TimeoutExpired:
        raise Wrong("%s did not stop within 20 seconds: does it have a loop that never ends?" % file)
    how = file + (", with %s typed" % ", ".join(str(t) for t in typed) if typed else "")
    if p.returncode != 0:
        error = p.stderr.strip().split("\n")
        if "EOFError" in error[-1]:
            raise Wrong("%s: the program asks for more input than it should" % how)
        place = [l.strip() for l in error if l.strip().startswith("File ")]
        raise Wrong("%s stopped with an error\n    %s\n    %s" % (how, place[-1] if place else "", error[-1]))
    out = p.stdout.replace("\r\n", "\n")
    got = [l.rstrip() for l in out.rstrip("\n").split("\n")]
    if lines is not None:
        want = [l.rstrip() for l in lines]
        for k in range(max(len(got), len(want))):
            g = got[k] if k < len(got) else None
            w = want[k] if k < len(want) else None
            if g != w:
                raise Wrong("%s: line %d of the output\n    expected: %s\n    got:      %s"
                            % (how, k + 1, "(no more lines)" if w is None else w, "(no more lines)" if g is None else g))
    place = 0
    for text in shows:
        at = _near(out, text, place) if isinstance(text, float) else _find(out, str(text), place)
        if at < 0:
            raise Wrong("%s: the output should show %s\n    it printed: %s" % (how, text, " / ".join(got)[:400]))
        place = at
    for text in hides:
        if _find(out, str(text), 0) >= 0:
            raise Wrong("%s: the output should not show %s\n    it printed: %s" % (how, text, " / ".join(got)[:400]))
    if count is not None and len(got) != count:
        raise Wrong("%s: the output should have %d lines, but it has %d" % (how, count, len(got)))
    return out


def _find(out, text, start):
    """Where text ends in out, from start on; a number must stand alone (12 is not found in 120, in 12.5 or in -12)."""
    if re.fullmatch(r"-?[\d.,]+", text):
        for m in re.compile(r"(?<![\d.])" + re.escape(text) + r"(?![\d]|\.\d)").finditer(out, start):
            if not re.search(r"(?:^|[\s(:=])-$", out[max(0, m.start() - 2):m.start()]):
                return m.end()
        return -1
    m = re.compile(re.escape(text), re.IGNORECASE).search(out, start)
    return m.end() if m else -1


def _near(out, value, start):
    """Where a number close to value (to 4 significant digits) ends in out, from start on."""
    for m in re.compile(r"-?\d+(?:\.\d+)?(?:e[-+]?\d+)?").finditer(out, start):
        if math.isclose(float(m.group()), value, rel_tol=2e-4, abs_tol=2e-4):
            return m.end()
    return -1


def load(module):
    """Imports a file of this folder by its name, such as load("primes")."""
    if HERE not in sys.path:
        sys.path.insert(0, HERE)
    return importlib.import_module(module)


def judge(test_file, module, wrong=(), extra=()):
    """Judges a test file: its tests must pass with the module as it is, and at least one of them must fail with each
    wrong version. wrong is a list of (old text, new text, what is wrong); extra: other files that the tests need."""
    import shutil
    import tempfile
    if subprocess.run([sys.executable, "-m", "pytest", "--version"], capture_output=True).returncode != 0:
        raise Wrong("pytest is not installed for this Python: python3 -m pip install pytest")
    right = source(module)
    if "TODO" in right and "NotImplementedError" in right:
        raise NotImplementedError("first finish " + module)
    versions = [(right, None)]
    for old, new, what in wrong:
        if old not in right:
            raise Wrong("%s was changed: the check needs the line  %s" % (module, old.strip()))
        versions.append((right.replace(old, new), what))
    for text, what in versions:
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, module), "w", encoding="utf-8") as f:
                f.write(text)
            for name in (test_file, *extra):
                shutil.copy(name, d)
            env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", NO_COLOR="1", PYTHONPATH=d)
            try:
                p = subprocess.run([sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", test_file], cwd=d,
                                   env=env, capture_output=True, text=True, timeout=60)
            except subprocess.TimeoutExpired:
                raise Wrong("%s did not finish within 60 seconds" % test_file)
        if p.returncode == 5:
            raise Wrong("%s holds no tests yet: a test is a function whose name starts with test_" % test_file)
        if what is None and p.returncode != 0:
            last = [l for l in p.stdout.split("\n") if l.startswith(("E ", "FAILED", "ERROR"))]
            raise Wrong("your tests fail with a program that is right\n    %s" % "\n    ".join(last[:3]))
        if what is not None and p.returncode == 0:
            raise Wrong("your tests do not notice a program with this error: %s" % what)


def source(file):
    with open(file, encoding="utf-8") as f:
        return f.read()


def _not_begun(number, file):
    """Does the step still stand in the file as it was at the start?"""
    try:
        with open(os.path.join(HERE, "..", "common", "starters.json"), encoding="utf-8") as f:
            text = json.load(f)[os.path.basename(HERE) + "/" + file.replace(os.sep, "/")][number]
        return text in source(file).rstrip() + "\n\0"
    except (OSError, KeyError, ValueError):
        return False


def main():
    chosen = sys.argv[1:]
    steps = [s for s in _steps if not chosen or s[0] in chosen]
    if not steps:
        print("There is no step %s here. The steps are: %s" % (" ".join(chosen), ", ".join(s[0] for s in _steps)))
        sys.exit(2)
    right = 0
    sys.dont_write_bytecode = True
    for number, file, function in steps:
        try:
            function()
        except NotImplementedError as error:
            text = str(error)
            print("%-5s not written yet (%s)" % (number, text + " in " + file if text.startswith("TODO") else text))
        except Wrong as error:
            if _not_begun(number, file):
                print("%-5s not written yet (TODO %s in %s)" % (number, number, file))
            else:
                print("%-5s NOT RIGHT YET  %s" % (number, error))
        except SyntaxError as error:
            print("%-5s NOT RIGHT YET  %s has an error in its form\n    line %s: %s"
                  % (number, os.path.basename(error.filename or file), error.lineno, error.msg))
        except ImportError as error:
            print("%-5s NOT RIGHT YET  %s" % (number, error))
        except Exception as error:
            if _not_begun(number, file):
                print("%-5s not written yet (TODO %s in %s)" % (number, number, file))
                continue
            print("%-5s NOT RIGHT YET  %s stopped with an error\n    %s: %s"
                  % (number, file, type(error).__name__, error))
        else:
            right += 1
            print("%-5s ok" % number)
    print("%d of %d %s right." % (right, len(steps), "step is" if len(steps) == 1 else "steps are"))
    sys.exit(0 if right == len(steps) else 1)
