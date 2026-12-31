#!/usr/bin/env python3
"""check.py: compiles and tests the programs of a session folder. Students run it as ./check in that folder.

    ./check              every program of the folder that has tests
    ./check average      only average.c
    ./check -c average   only compile it, with all warnings and the sanitizers

The tests of average.c are in tests/average.txt (what the program must print for some inputs) and in
tests/test_average.c (what its functions must return). Both can be read. A step counts as not written yet as long
as its comment TODO stands in the program: delete the comment when you write the step.
"""
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile

COMMON = os.path.dirname(os.path.abspath(__file__))
FLAGS = ["-std=c11", "-Wall", "-Wextra", "-g", "-fsanitize=address,undefined", "-fno-sanitize-recover=all",
         "-I", COMMON]
LIMIT_S = 5
LIMIT_OUT = 200000
SECTION = re.compile(r"^(case|args|in|out|err|status|build|make|touch|file [^:\s]+):\s?(.*)$")
TODO = re.compile(r"TODO (\d+\.\d+[a-z]?):")
MAKE = {"make": [], "touch": []}                 # what the test file being read says about make
ENV = dict(os.environ, LC_ALL="C", ASAN_OPTIONS="exitcode=99:detect_leaks=1:color=never",
           UBSAN_OPTIONS="exitcode=99:print_stacktrace=0:color=never")


def read_cases(path):
    """([source files], [case]) of a test file; a case is a dict with name, args, in, out, err, status, files."""
    cases, build, cur, key = [], None, None, None
    MAKE.update(make=[], touch=[])
    for line in open(path, encoding="utf-8").read().split("\n"):
        m = SECTION.match(line)
        if m:
            key, rest = m.group(1), m.group(2)
            if key == "build":
                build = rest.split()
            elif key == "make":
                MAKE["make"].append(rest.split())
            elif key == "touch":
                MAKE["touch"].append(rest)
            elif key == "case":
                cur = {"name": rest, "args": "", "in": None, "out": [], "err": [], "status": 0, "files": {}}
                cases.append(cur)
            elif key == "args":
                cur["args"] = rest
            elif key == "status":
                cur["status"] = int(rest)
            elif key.startswith("file "):
                cur["files"][key[5:]] = []
            else:
                cur[key] = []
        elif line.startswith("  ") and cur is not None and key:
            (cur["files"][key[5:]] if key.startswith("file ") else cur[key]).append(line[2:])
        elif not line.strip() and key in ("in", "out"):
            cur[key].append("")
    for c in cases:
        for k in ("in", "out"):
            while c[k] and c[k][-1] == "":
                c[k].pop()
    return build, cases


def tidy(text):
    lines = [l.rstrip() for l in text.split("\n")]
    while lines and not lines[-1]:
        lines.pop()
    return lines


def compile_(files, out, extra=()):
    cmd = ["gcc"] + FLAGS + list(extra) + list(files) + ["-o", out, "-lm"]
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return p.returncode, p.stdout.decode("utf-8", "replace").rstrip()


def make_program(folder, tmp, args):
    """Builds the program with make in a copy of the folder: (status, what make printed, program or None)."""
    here = os.path.join(tmp, "made", "here")
    shutil.rmtree(here, ignore_errors=True)
    os.makedirs(here)
    for f in os.listdir(folder):
        p = os.path.join(folder, f)
        if os.path.isfile(p) and f != "check" and not f.endswith(".o") and not os.access(p, os.X_OK):
            shutil.copy(p, here)
    p = subprocess.run(["make"] + args, cwd=here, env=ENV, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    exe = os.path.join(here, args[-1])
    return p.returncode, p.stdout.decode("utf-8", "replace").rstrip(), exe if os.path.exists(exe) else None


def make_rebuilds(tmp, args):
    """What is wrong with the choice of the files that make compiles again."""
    here, bad = os.path.join(tmp, "made", "here"), []

    def compiled():
        p = subprocess.run(["make", "-n"] + args, cwd=here, env=ENV, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        text = p.stdout.decode("utf-8", "replace")
        return {f for f in os.listdir(here) if f.endswith(".c") and re.search(r"(^|\s)%s(\s|$)" % re.escape(f), text, re.M)}
    if compiled():
        bad.append("make compiles %s a second time although nothing has changed" % ", ".join(sorted(compiled())))
    for t in MAKE["touch"]:
        name, _, want = t.partition("=")
        name, want = name.strip(), set(want.split())
        p = os.path.join(here, name)
        old = os.stat(p).st_mtime
        os.utime(p, (old + 100, old + 100))
        got = compiled()
        os.utime(p, (old, old))
        if got != want:
            bad.append("after a change of %s, make should compile %s, but it compiles %s"
                       % (name, " and ".join(sorted(want)), " and ".join(sorted(got)) or "nothing"))
    return bad


def show(text, indent="    ", most=24):
    lines = text.split("\n")
    for l in lines[:most]:
        print(indent + l)
    if len(lines) > most:
        print(indent + "... (%d more lines)" % (len(lines) - most))


def sanitizer_report(text, src_dir):
    """The two or three lines of a sanitizer's report that a reader needs."""
    text = re.sub(r"=+\n==\d+==", "", text)
    m = re.search(r"^(\S+?:\d+):\d+: runtime error: (.*)$", text, re.M)
    if m:
        return ["%s: %s" % (os.path.basename(m.group(1)), m.group(2))]
    out = []
    m = re.search(r"ERROR: (AddressSanitizer|LeakSanitizer): (.*)$", text, re.M)
    if not m:
        return []
    what = re.sub(r" on (unknown )?address 0x.*$", "", m.group(2))
    what = re.sub(r" 0x\w+", "", what)
    if what.startswith("requested allocation size"):
        what = "a block of an impossible size was asked for; was a negative number used as a size?"
    out.append("%s: %s" % (m.group(1), what))
    for f in re.finditer(r"^\s+#\d+ 0x\w+ in (\S+) (\S+?):(\d+)", text, re.M):
        if os.path.abspath(f.group(2)).startswith(src_dir):
            out.append("in %s, %s line %s" % (f.group(1), os.path.basename(f.group(2)), f.group(3)))
            break
    return out


def run(cmd, data, cwd, extra_env=None):
    """(status or None if stopped, output, errors)"""
    env = dict(ENV, **(extra_env or {}))
    p = subprocess.Popen(cmd, cwd=cwd, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE, start_new_session=True)
    try:
        o, e = p.communicate(data.encode("utf-8"), timeout=LIMIT_S)
        st = p.returncode
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, signal.SIGKILL)
        o, e = p.communicate()
        st = None
    return st, o[:LIMIT_OUT].decode("utf-8", "replace"), e.decode("utf-8", "replace")


def first_difference(want, got):
    for i in range(max(len(want), len(got))):
        w = want[i] if i < len(want) else None
        g = got[i] if i < len(got) else None
        if w != g:
            return i, w, g
    return None


def run_case(exe, case, folder, tmp):
    """[] if the case passes, otherwise the lines that say what is wrong."""
    work = os.path.join(tmp, "work")
    if os.path.exists(work):
        shutil.rmtree(work)
    os.makedirs(os.path.join(work, "here"))
    data = os.path.join(folder, "..", "data")
    if os.path.isdir(data):
        os.symlink(os.path.abspath(data), os.path.join(work, "data"))
    for f in os.listdir(folder):
        if os.path.isfile(os.path.join(folder, f)):
            os.symlink(os.path.join(folder, f), os.path.join(work, "here", f))
    here = os.path.join(work, "here")
    for name in case["files"]:
        if os.path.islink(os.path.join(here, name)):
            os.unlink(os.path.join(here, name))
    link = os.path.join(here, os.path.basename(exe))
    if os.path.lexists(link):
        os.unlink(link)
    os.symlink(exe, link)
    text = "\n".join(case["in"]) + "\n" if case["in"] else ""
    st, out, err = run(["./" + os.path.basename(exe)] + shlex.split(case["args"]), text, here)
    bad = []
    if st is None:
        return ["it was still running after %d seconds and was stopped: is there a loop that never ends," % LIMIT_S,
                "or does the program wait for more input than the test gives?"]
    if st == 99:
        return sanitizer_report(err, folder) or ["it stopped with an error:"] + err.strip().split("\n")[:6]
    d = first_difference(case["out"], tidy(out))
    if d:
        i, w, g = d
        bad.append("line %d of the output" % (i + 1) if len(case["out"]) > 1 else "the output")
        bad.append("  expected: " + ("(nothing more)" if w is None else w))
        bad.append("  yours:    " + ("(nothing more)" if g is None else g))
    if st < 0:
        bad.append("it was stopped by the signal " + signal.Signals(-st).name)
    elif st != case["status"]:
        bad.append("its exit status is %d, expected %d" % (st, case["status"]))
    for e in case["err"]:
        if e not in err:
            bad.append("its error output should contain: " + e)
    for name, want in case["files"].items():
        p = os.path.join(here, name)
        if not os.path.exists(p):
            bad.append("it did not write the file " + name)
            continue
        d = first_difference(want, tidy(open(p, encoding="utf-8", errors="replace").read()))
        if d:
            i, w, g = d
            bad += ["line %d of the file %s" % (i + 1, name), "  expected: " + ("(nothing more)" if w is None else w),
                    "  yours:    " + ("(nothing more)" if g is None else g)]
    return bad


def todo_in(files):
    left = []
    for f in files:
        for m in TODO.finditer(open(f, encoding="utf-8", errors="replace").read()):
            if m.group(1) not in left:
                left.append(m.group(1))
    return sorted(left, key=lambda i: [int(x) for x in re.findall(r"\d+", i)])


def steps_text(left):
    return ("step " if len(left) == 1 else "steps ") + ", ".join(left)


def check(prog, folder, only_compile):
    """True if everything of this program passes."""
    cases_file = os.path.join(folder, "tests", prog + ".txt")
    unit = os.path.join(folder, "tests", "test_" + prog + ".c")
    build, cases = read_cases(cases_file) if os.path.exists(cases_file) else (None, [])
    everything = [os.path.join(folder, f) for f in (build or [prog + ".c"])]
    src = [f for f in everything if f.endswith(".c")]
    missing = [os.path.basename(f) for f in everything if not os.path.exists(f)]
    if missing:
        print("%s: there is no file %s here yet" % (prog, ", ".join(missing)))
        return False
    left = todo_in(everything)
    with tempfile.TemporaryDirectory(prefix="check_") as tmp:
        exe = os.path.join(tmp, prog)
        rc, msg = compile_(src, exe)
        msg = msg.replace(folder + "/", "")
        if rc:
            print("%s: does not compile yet; read the first message first" % prog)
            show(msg)
            if left and len(everything) > 1:
                print("%s: still to write: %s" % (prog, steps_text(left)))
            return False
        if msg and not left:
            print("%s: compiles, with warnings; most warnings are mistakes" % prog)
            show(msg)
        elif only_compile:
            print("%s: compiles without a warning" % prog)
        if only_compile:
            return not msg
        ok = not msg or bool(left)
        if os.path.exists(unit):
            texe = os.path.join(tmp, "test_" + prog)
            objs = []
            for f in src:
                o = os.path.join(tmp, os.path.basename(f)[:-2] + ".o")
                subprocess.run(["gcc"] + FLAGS + ["-w", "-Dmain=main_of_the_program", "-c", f, "-o", o])
                objs.append(o)
            rc, msg = compile_([unit] + objs, texe, ["-I", folder])
            if rc and left and len(everything) > 1:
                print("%s: still to write: %s" % (prog, steps_text(left)))
                return False
            if rc:
                print("%s: the tests of its functions do not compile; is every function named as in the notes?" % prog)
                show(msg.replace(folder + "/", ""), most=12)
                return False
            print("%s: functions" % prog)
            st, out, err = run([texe], "", folder, {"LAB_TODO": " " + " ".join(left) + " "})
            for l in tidy(out):
                print("  " + l)
            if st is None:
                print("  this step was still running after %d seconds: a loop or a recursion that never ends?" % LIMIT_S)
            elif st == 99:
                for l in sanitizer_report(err, folder) or err.strip().split("\n")[:6]:
                    print("  " + l)
            elif st < 0:
                print("  stopped by the signal " + signal.Signals(-st).name)
            ok = ok and st == 0 and not left
        for args in MAKE["make"] if not left else []:
            name = " ".join(["make"] + args)
            rc, msg, made = make_program(folder, tmp, args)
            if rc or not made:
                print("%s: %s does not build the program" % (prog, name))
                show(msg)
                return False
            bad = make_rebuilds(tmp, args)
            for l in bad:
                print("%s: %s: %s" % (prog, name, l))
            if not bad:
                print("%s: %s builds the program, and later only what has changed" % (prog, name))
            ok = ok and not bad
            exe = made
        if cases and left:
            print("%s: still to write: %s" % (prog, steps_text(left)))
            return False
        failed = 0
        for i, c in enumerate(cases, 1):
            bad = run_case(exe, c, folder, tmp)
            if bad:
                failed += 1
                if failed == 1:
                    print("%s: test %d fails: %s" % (prog, i, c["name"]))
                    if c["args"]:
                        print("    command:    ./%s %s" % (prog, c["args"]))
                    if c["in"]:
                        shown = c["in"][:6]
                        print("    input:      " + shown[0])
                        for l in shown[1:]:
                            print("                " + l)
                        if len(c["in"]) > 6:
                            print("                ... (%d lines; see tests/%s.txt)" % (len(c["in"]), prog))
                    for l in bad:
                        print("    " + l)
        if cases:
            print("%s: %d of %d tests passed" % (prog, len(cases) - failed, len(cases)))
        return ok and not failed


def main():
    args = sys.argv[1:]
    only_compile = "-c" in args
    names = [os.path.splitext(os.path.basename(a))[0] for a in args if a != "-c"]
    folder = os.path.abspath(os.getcwd())
    have = []
    tests = os.path.join(folder, "tests")
    if os.path.isdir(tests):
        have = sorted({re.sub(r"^test_", "", os.path.splitext(f)[0]) for f in os.listdir(tests)})
    order = os.path.join(tests, "ORDER")
    if os.path.exists(order):
        have = open(order).read().split()
    for n in names:
        if n not in have:
            print("There are no tests for %s here. Programs with tests: %s" % (n, ", ".join(have) or "none"))
            return 1
    good = [check(p, folder, only_compile) for p in names or have]
    if len(good) > 1:
        print("\n%d of %d programs are finished" % (sum(good), len(good)))
    return 0 if all(good) else 1


if __name__ == "__main__":
    sys.exit(main())
