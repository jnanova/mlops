"""Tests of supply.py (Lab 9). Run: make test (or python3 test_supply.py)."""
import io
import json
import os
import pickle
import shutil
import struct
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402

from labtest import check, check_eq, report, step  # noqa: E402
import supply as S  # noqa: E402

tmp = tempfile.mkdtemp(prefix="lab09_")
marker = os.path.join(tmp, "ran.txt")
with step("9.1"):
    data = S.evil_pickle(marker, "hello")
    check(not os.path.exists(marker), "making the pickle runs nothing")
    pickle.loads(data)
    check(os.path.exists(marker) and open(marker).read() == "hello", "loading it writes the file")
with step("9.2"):
    g = S.pickle_globals(S.evil_pickle(marker, "x"))
    check(len(g) == 2 and g[0][0].startswith("pathlib") and g[0][1] == "Path.write_text", "Path.write_text found")
    check(g[1][0].startswith("pathlib") and g[1][1].endswith("Path"), "and the class of the path (through the memo)")
    check_eq(S.pickle_globals(pickle.dumps({"a": [1, 2.5, "s"]}, protocol=4)), [], "plain data imports nothing")
    p0 = pickle.dumps(io.BytesIO, protocol=0)
    check_eq(S.pickle_globals(p0), [("_io", "BytesIO")], "GLOBAL of protocol 0")
with step("9.3"):
    bad, calls = S.scan_pickle(S.evil_pickle(marker, "x"))
    check(calls and any("write_text" in b for b in bad), "the evil pickle is flagged")
    check_eq(len(bad), len(set(bad)), "no repeats")
    buf = io.BytesIO()
    torch.save({"w": torch.ones(3), "b": torch.zeros(2, dtype=torch.int64)}, buf)
    path = os.path.join(tmp, "ok.pt")
    open(path, "wb").write(buf.getvalue())
    check_eq(S.scan_file(path)[0], [], "a file of weights imports only what is allowed")
    evil = os.path.join(tmp, "evil.pt")
    torch.save({"w": torch.ones(3), "x": S._Writes(marker, "y")}, evil)
    check(S.scan_file(evil)[0] != [], "a torch file that carries the evil object is flagged")
with step("9.4"):
    from safetensors.torch import save_file
    st = os.path.join(tmp, "m.safetensors")
    save_file({"a": torch.ones(2, 3), "b": torch.zeros(4, dtype=torch.int64)}, st, metadata={"k": "v"})
    h, n, size = S.safetensors_header(st)
    check(h["a"]["shape"] == [2, 3] and h["a"]["dtype"] == "F32" and h["__metadata__"] == {"k": "v"}, "the header")
    check_eq(size, 8 + n + 24 + 32, "file size = 8 + header + data")
    check_eq(S.check_safetensors(st), [], "a good file has no problems")
    raw = bytearray(open(st, "rb").read())
    hd = json.loads(raw[8:8 + n])
    hd["b"]["data_offsets"] = [hd["b"]["data_offsets"][0] - 8, hd["b"]["data_offsets"][1] - 8]
    hb = json.dumps(hd).encode()
    bad_st = os.path.join(tmp, "bad.safetensors")
    open(bad_st, "wb").write(struct.pack("<Q", len(hb)) + hb + raw[8 + n:])
    pr = S.check_safetensors(bad_st)
    check(any("overlap" in p for p in pr), "overlapping tensors are reported")
    open(bad_st, "wb").write(struct.pack("<Q", 10 ** 9) + b"{}")
    check(any("larger than the file" in p for p in S.check_safetensors(bad_st)), "a huge header length is reported")
folder = os.path.join(tmp, "model")
os.makedirs(os.path.join(folder, "sub"))
open(os.path.join(folder, "w.bin"), "wb").write(b"\x00" * 10)
open(os.path.join(folder, "sub", "c.json"), "w").write("{}")
with step("9.5"):
    m = S.manifest(folder)
    d = json.loads(m)
    check_eq(sorted(d["files"]), ["sub/c.json", "w.bin"], "relative paths with /")
    check_eq(d["files"]["sub/c.json"], "44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a", "SHA-256")
    check(m == S.manifest(folder) and b" " not in m, "canonical bytes")
key = S.key_from_seed("publisher")
pub = key.public_key()
with step("9.6"):
    m = S.manifest(folder)
    sig = S.sign(m, key)
    check_eq(S.verify_before_load(folder, m, sig, pub), (True, []), "an untouched folder passes")
    open(os.path.join(folder, "w.bin"), "wb").write(b"\x01" * 10)
    open(os.path.join(folder, "extra.py"), "w").write("print(1)")
    os.remove(os.path.join(folder, "sub", "c.json"))
    ok, pr = S.verify_before_load(folder, m, sig, pub)
    check_eq(pr, ["changed: w.bin", "missing: sub/c.json", "added: extra.py"], "what changed")
    m2 = S.manifest(folder)
    ok, pr = S.verify_before_load(folder, m2, S.sign(m2, S.key_from_seed("attacker")), pub)
    check(not ok and pr == ["bad signature"], "a manifest signed by another key fails")
    ok, pr = S.verify_before_load(folder, m2, sig, pub)
    check(not ok and pr == ["bad signature"], "a new manifest with the old signature fails")
with step("9.7"):
    text = "\n".join([
        "# the service", "numpy==2.3.1 --hash=sha256:aaaa", "torch>=2.6", "requests", "",
        "--extra-index-url https://pkgs.example.org/simple", "shop-utils==1.0 \\", "    --hash=sha256:bbbb",
        "git+https://example.org/x.git", "pandas==2.* --hash=sha256:cccc", "scipy==1.18.1  # stats"])
    want = ["line 3: torch is not pinned", "line 3: torch has no hash", "line 4: requests is not pinned",
            "line 4: requests has no hash", "line 6: another index: https://pkgs.example.org/simple",
            "line 9: not from the index", "line 10: pandas is not pinned", "line 11: scipy has no hash"]
    check_eq(S.pin_check(text), want, "the problems")
    check_eq(S.pin_check("numpy==2.3.1 --hash=sha256:aaaa\n"), [], "a pinned, hashed line passes")
shutil.rmtree(tmp)
report("supply")
