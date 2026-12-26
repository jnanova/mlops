#!/usr/bin/env python3
"""cusim.py PROG.cu > PROG_sim.cpp: turn a CUDA source file into C++ for cudasim, the CPU emulator (cudasim.h).

Two rewrites are needed, because they are not C++:
  kernel<<<grid, block[, shared[, stream]]>>>(args)   ->  cudasim::launch(kernel, cudasim::cfg(grid, block, ...), args)
  extern __shared__ T name[];                          ->  T *name = (T *)cudasim::dyn_smem();
local headers that hold kernels (#include "name.cuh", found next to PROG.cu) are copied in and rewritten too;
and the CUDA headers are replaced by cudasim's (cuda_runtime.h, cuda_fp16.h, cublas_v2.h, mma.h are in this folder,
so they are found first with -I). Everything else is left as it is. Line numbers are kept, so that the messages of
g++ and of the sanitizers point to the right line of PROG.cu.
"""
import os
import re
import sys


def split_top(s):
    """Split 'a, f(b, c), d' at the commas that are not inside brackets."""
    out, depth, cur = [], 0, ""
    for ch in s:
        if ch in "([{<":
            depth += 1
        elif ch in ")]}>":
            depth -= 1
        if ch == "," and depth == 0:
            out.append(cur.strip()); cur = ""
        else:
            cur += ch
    if cur.strip():
        out.append(cur.strip())
    return out


LAUNCH = re.compile(r"([A-Za-z_][\w:]*(?:\s*<[^<>;()]*>)?)\s*<<<(.*?)>>>\s*\(", re.S)


def rewrite(src):
    # g++ does not know "#pragma unroll"; the line is kept empty, so that the line numbers stay the same
    src = re.sub(r"^[ \t]*#[ \t]*pragma[ \t]+unroll\b.*$", "", src, flags=re.M)
    src = re.sub(r"^\s*extern\s+__shared__\s+(?:__align__\(\d+\)\s+)?([\w:]+)\s+(\w+)\s*\[\s*\]\s*;",
                 lambda m: "%s *%s = (%s *)cudasim::dyn_smem();" % (m.group(1), m.group(2), m.group(1)), src, flags=re.M)
    out, pos = [], 0
    for m in LAUNCH.finditer(src):
        out.append(src[pos:m.start()])
        cfg = ", ".join(split_top(m.group(2)))
        # are the arguments empty?  look at the next non-blank character after '('
        rest = src[m.end():]
        empty = rest.lstrip().startswith(")")
        out.append("cudasim::launch(%s, cudasim::cfg(%s)%s" % (m.group(1).strip(), cfg, "" if empty else ", "))
        pos = m.end()
    out.append(src[pos:])
    s = "".join(out)
    return s


def inline_cuh(path, seen):
    """The text of path, with each local #include "x.cuh" replaced by the text of x.cuh (once), keeping line numbers."""
    folder, out = os.path.dirname(path), []
    for n, line in enumerate(open(path, encoding="utf-8").read().split("\n"), 1):
        m = re.match(r'\s*#\s*include\s+"([^"]+\.cuh)"', line)
        inc = os.path.join(folder, m.group(1)) if m else None
        if inc and os.path.exists(inc):
            if os.path.abspath(inc) not in seen:
                seen.add(os.path.abspath(inc))
                out.append('#line 1 "%s"' % inc)
                out.append(inline_cuh(inc, seen).replace("#pragma once", ""))
            out.append('#line %d "%s"' % (n + 1, path))
        else:
            out.append(line)
    return "\n".join(out)


if __name__ == "__main__":
    path = sys.argv[1]
    text = inline_cuh(path, set())
    # the emulator first; then #line, so that the messages of g++ name the lines of the .cu file
    sys.stdout.write('#include "cudasim.h"\n#line 1 "%s"\n' % path + rewrite(text))
