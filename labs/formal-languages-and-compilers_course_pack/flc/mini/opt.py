"""Optimisation of three-address code (Lectures 41 and 42).

Local (one basic block): value numbering, which finds common subexpressions, folds constants, simplifies algebra
and propagates copies. Global (the whole flow graph): constant propagation over the flow graph, folding of
branches with constant conditions, removal of unreachable blocks, dead-code elimination with live variables, and
a peephole pass over jumps and labels. optimise() runs them in order until nothing changes.
"""
from .ir import Instr, Function, BINOPS, blocks, from_blocks, _arith, wrap32
from .dataflow import liveness, live_after

COMMUTATIVE = {"+", "*", "==", "!="}


def _is_temp(x):
    return isinstance(x, str) and x[0] == "t" and x[1:].isdigit()


# ---------------------------------------------------------------------- local value numbering
def value_number(code, stats=None):
    """Local value numbering of one basic block (a list of instructions); returns the new list.
    Every value gets a number; a name or constant that holds it is reused instead of computing it again."""
    vn, const_of, holder, table, out = {}, {}, {}, {}, []
    counter = [0]

    def new_vn():
        counter[0] += 1
        return counter[0]

    def num(x):
        if isinstance(x, int):
            key = ("const", x)
            if key not in table:
                table[key] = new_vn()
                const_of[table[key]] = x
            return table[key]
        if x not in vn:
            vn[x] = new_vn()
            holder[vn[x]] = x
        return vn[x]

    def operand(v):
        """The best operand for value number v: a constant, else a name that still holds it."""
        if v in const_of:
            return const_of[v]
        h = holder.get(v)
        if h is not None and vn.get(h) == v:
            return h
        for name, n in vn.items():
            if n == v:
                holder[v] = name
                return name
        return None

    def assign(dst, v):
        vn[dst] = v
        if not (v in holder and vn.get(holder[v]) == v and not _is_temp(dst)):
            holder.setdefault(v, dst)
            if vn.get(holder[v]) != v:
                holder[v] = dst

    def count(k):
        if stats is not None:
            stats[k] = stats.get(k, 0) + 1
    for i in code:
        if i.op == "mov":
            v = num(i.a)
            a = operand(v)
            out.append(i.copy(a=a if a is not None else i.a))
            assign(i.dst, v)
        elif i.op in BINOPS or i.op in ("neg", "not"):
            va = num(i.a)
            vb = num(i.b) if i.op in BINOPS else None
            ca, cb = const_of.get(va), const_of.get(vb) if vb is not None else None
            a, b = operand(va), (operand(vb) if vb is not None else None)
            # constant folding
            if ca is not None and (vb is None or cb is not None) and not (i.op in ("/", "%") and cb == 0):
                r = (wrap32(-ca) if i.op == "neg" else int(ca == 0) if i.op == "not" else wrap32(_arith(i.op, ca, cb)))
                count("folded")
                out.append(Instr("mov", dst=i.dst, a=r))
                assign(i.dst, num(r))
                continue
            # algebraic identities
            simple = None
            if i.op == "+" and cb == 0 or i.op == "-" and cb == 0 or i.op == "*" and cb == 1 or i.op == "/" and cb == 1:
                simple = va
            elif i.op == "+" and ca == 0 or i.op == "*" and ca == 1:
                simple = vb
            elif i.op == "*" and (ca == 0 or cb == 0):
                simple = num(0)
            elif i.op == "-" and va == vb:
                simple = num(0)
            if simple is not None:
                count("simplified")
                out.append(Instr("mov", dst=i.dst, a=operand(simple)))
                assign(i.dst, simple)
                continue
            key = (i.op, va, vb)
            if i.op in COMMUTATIVE and vb is not None:
                key = (i.op, min(va, vb), max(va, vb))
            if key in table and operand(table[key]) is not None:
                count("reused")
                out.append(Instr("mov", dst=i.dst, a=operand(table[key])))
                assign(i.dst, table[key])
                continue
            out.append(i.copy(a=a if a is not None else i.a, b=(b if b is not None else i.b) if vb is not None else i.b))
            v = new_vn()
            table[key] = v
            vn[i.dst] = v
            holder[v] = i.dst
        else:
            # other instructions read operands: replace them by the best holder of their value
            kw = {}
            for f in ("a", "b"):
                x = getattr(i, f)
                if f == "a" and i.op == "call":
                    continue
                if isinstance(x, str) and x in vn:
                    o = operand(vn[x])
                    if o is not None:
                        kw[f] = o
            out.append(i.copy(**kw))
            for d in i.defs():
                vn[d] = new_vn()
                holder[vn[d]] = d
    return out


def local(f, stats=None):
    bs = blocks(f)
    for b in bs:
        b.code = value_number(b.code, stats)
    return from_blocks(f, bs)


# ---------------------------------------------------------------------- global constant propagation
NAC = "NAC"                                       # not a constant (the bottom of the lattice)


def constants(f, stats=None):
    """Global constant propagation: the lattice UNDEF > constant c > NAC for each variable, meet over
    predecessors, iterated to a fixed point; then every use of a variable known to be constant is replaced,
    and branches whose condition is known are folded."""
    bs = blocks(f)
    by = {b.name: b for b in bs}
    IN = {b.name: None for b in bs}               # None: not reached yet (UNDEF everywhere)
    OUT = {b.name: None for b in bs}

    def meet(maps):
        maps = [m for m in maps if m is not None]
        if not maps:
            return None
        r = dict(maps[0])
        for m in maps[1:]:
            for k in set(r) | set(m):
                a, b = r.get(k, "UNDEF"), m.get(k, "UNDEF")
                if a == "UNDEF":
                    r[k] = b
                elif b == "UNDEF" or a == b:
                    r[k] = a
                else:
                    r[k] = NAC
        return r

    def transfer(b, env):
        env = dict(env)
        for i in b.code:
            val = lambda x: x if isinstance(x, int) else env.get(x, NAC if x in f.params else "UNDEF")
            for d in i.defs():
                if i.op == "mov":
                    env[d] = val(i.a)
                elif i.op in BINOPS or i.op in ("neg", "not"):
                    a = val(i.a)
                    b2 = val(i.b) if i.op in BINOPS else 0
                    if isinstance(a, int) and isinstance(b2, int) and not (i.op in ("/", "%") and b2 == 0):
                        env[d] = (wrap32(-a) if i.op == "neg" else int(a == 0) if i.op == "not"
                                  else wrap32(_arith(i.op, a, b2)))
                    elif NAC in (a, b2):
                        env[d] = NAC
                    else:
                        env[d] = "UNDEF"
                else:
                    env[d] = NAC                  # a call's result
        return env
    entry = {p: NAC for p in f.params}
    changed = True
    while changed:
        changed = False
        for b in bs:
            inv = entry if b is bs[0] else meet([OUT[p.name] for p in b.pred])
            if b is bs[0] and b.pred:
                inv = meet([entry] + [OUT[p.name] for p in b.pred])
            if inv is None:
                continue
            outv = transfer(b, inv)
            if inv != IN[b.name] or outv != OUT[b.name]:
                IN[b.name], OUT[b.name] = inv, outv
                changed = True
    # rewrite
    for b in bs:
        env = IN[b.name]
        if env is None:
            continue
        env = dict(env)
        new = []
        for i in b.code:
            kw = {}
            for fld in ("a", "b"):
                x = getattr(i, fld)
                if fld == "a" and i.op == "call":
                    continue
                if isinstance(x, str) and isinstance(env.get(x), int):
                    kw[fld] = env[x]
                    if stats is not None:
                        stats["propagated"] = stats.get("propagated", 0) + 1
            j = i.copy(**kw)
            if j.op == "if" and isinstance(j.a, int) and isinstance(j.b, int):
                if stats is not None:
                    stats["branches folded"] = stats.get("branches folded", 0) + 1
                if _arith(j.rel, j.a, j.b):
                    j = Instr("goto", label=j.label)
                else:
                    j = None
            if j is not None:
                new.append(j)
            env = transfer(type("B", (), {"code": [i]})(), env)
        b.code = new
    return from_blocks(f, bs)


# ---------------------------------------------------------------------- unreachable code, dead code, peephole
def unreachable(f, stats=None):
    bs = blocks(f)
    seen, todo = {bs[0].name}, [bs[0]]
    while todo:
        b = todo.pop()
        for s in b.succ:
            if s.name not in seen:
                seen.add(s.name)
                todo.append(s)
    keep = [b for b in bs if b.name in seen]
    if stats is not None and len(keep) < len(bs):
        stats["unreachable blocks"] = stats.get("unreachable blocks", 0) + len(bs) - len(keep)
    return from_blocks(f, keep)


def dead_code(f, stats=None):
    """Remove assignments whose result is never used (live-variable analysis); calls and prints stay."""
    bs = blocks(f)
    IN, OUT, _ = liveness(bs)
    removed = 0
    for b in bs:
        after = live_after(b, OUT[b.name])
        new = []
        for i, live in zip(b.code, after):
            if i.dst is not None and i.op not in ("call", "label") and i.dst not in live:
                removed += 1
                continue
            new.append(i)
        b.code = new
    if stats is not None and removed:
        stats["dead removed"] = stats.get("dead removed", 0) + removed
    return from_blocks(f, bs)


def peephole(f, stats=None):
    """Jumps to the next instruction, labels nobody jumps to, and code after an unconditional jump up to the
    next label are removed; a jump to a jump goes straight to the final target."""
    code = list(f.code)
    changed = True
    while changed:
        changed = False
        target = {}
        for k, i in enumerate(code):
            if i.op == "label" and k + 1 < len(code) and code[k + 1].op == "goto":
                target[i.label] = code[k + 1].label
        new = []
        skip = False
        for k, i in enumerate(code):
            if skip and i.op != "label":
                changed = True
                continue
            skip = False
            if i.op in ("goto", "if") and i.label in target and target[i.label] != i.label:
                i = i.copy(label=target[i.label])
                changed = True
            if i.op == "goto":
                nxt = next((j for j in code[k + 1:] if j.op == "label"), None)
                rest = code[k + 1:]
                if rest and rest[0].op == "label" and rest[0].label == i.label:
                    changed = True
                    continue
                skip = True
            if i.op == "ret":
                skip = True
            new.append(i)
        used = {i.label for i in new if i.op in ("goto", "if")}
        new2 = [i for i in new if not (i.op == "label" and i.label not in used)]
        if len(new2) != len(new):
            changed = True
        if [str(i) for i in new2] == [str(i) for i in code]:
            changed = False
        code = new2
    return Function(f.name, f.params, code)


def optimise(f, stats=None, passes=("local", "constants", "unreachable", "dead", "peephole")):
    """Run the passes in order, again and again, until the code stops changing (at most 10 rounds)."""
    fn = {"local": local, "constants": constants, "unreachable": unreachable, "dead": dead_code,
          "peephole": peephole}
    for _ in range(10):
        before = [str(i) for i in f.code]
        for p in passes:
            f = fn[p](f, stats)
        if [str(i) for i in f.code] == before:
            break
    return f
