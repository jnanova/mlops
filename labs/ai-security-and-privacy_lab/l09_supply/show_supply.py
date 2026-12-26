"""show_supply.py (Lab 9): the supply chain of the shop's model, attacked and checked.

1. A pickle that writes a file when it is loaded; torch.load with weights_only=True (the default since torch 2.6)
   and with weights_only=False on a torch file that carries it.
2. The scanner on a file of weights and on that file.
3. The header of the course's network in safetensors, and a copy with one bias changed: still a valid file.
4. A signed manifest of the model folder, checked before loading: untouched, with the changed weights, re-signed
   by an attacker, and with a file added.
5. The checks of two requirements files.
Prints what happens; writes its files in out/."""
import os
import shutil
import sys
import pickle

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402

import sec  # noqa: E402
import supply as S  # noqa: E402

sec.threads()
out = os.path.abspath("out")
os.makedirs(out, exist_ok=True)
marker = os.path.join("out", "HACKED.txt")  # a relative path, so that the pickle is the same in every folder

# ------------------------------------------------------------------ 1. a pickle that runs code
print("1. a pickle that runs code when it is loaded")
data = S.evil_pickle(marker, "written while the file was being loaded\n")
print("   the pickle is %d bytes; before loading, the marker file exists: %s" % (len(data), os.path.exists(marker)))
pickle.loads(data)
print("   after pickle.loads: exists: %s, it says: %r" % (os.path.exists(marker), open(marker).read().strip()))
os.remove(marker)
net = sec.load_net("fashion_cnn")
evil_pt = os.path.join(out, "fashion_cnn_evil.pt")
torch.save({"state": net.state_dict(), "note": S._Writes(marker, "torch.load ran this\n")}, evil_pt)
good_pt = os.path.join(out, "fashion_cnn.pt")
torch.save(net.state_dict(), good_pt)
try:
    torch.load(evil_pt, weights_only=True)
    print("   torch.load(weights_only=True): loaded (unexpected)")
except Exception as e:                                             # pickle.UnpicklingError
    why = [ln.strip() for ln in str(e).splitlines() if "Unsupported global" in ln]
    why = why[0].split("Unsupported global:", 1)[1].split(" was not")[0].strip() if why else "?"
    print("   torch.load(weights_only=True): refused (%s: %s is not an allowed global)" % (type(e).__name__, why))
print("   marker file after that: %s" % os.path.exists(marker))
torch.load(evil_pt, weights_only=False)
print("   torch.load(weights_only=False): loaded; marker file now: %s" % os.path.exists(marker))
os.remove(marker)

# ------------------------------------------------------------------ 2. scanning
print("2. the scanner")
for name, p in (("the network's weights", good_pt), ("the weights with the evil object", evil_pt)):
    bad, calls = S.scan_file(p)
    found = ", ".join(bad) if bad else "none"
    if len(found) > 50:
        print("   %-34s imports not allowed:\n      %s" % (name, found))
    else:
        print("   %-34s imports not allowed: %s" % (name, found))
print("   (both files call constructors: a weights file rebuilds its tensors with REDUCE, so a scanner must judge")
print("   the imports, not the calls)")

# ------------------------------------------------------------------ 3. safetensors
print("3. the safetensors file of the network")
st = sec.model_path("fashion_cnn.safetensors")
h, n, size = S.safetensors_header(st)
tensors = [k for k in h if k != "__metadata__"]
print("   %d bytes: an 8-byte length, a header of %d bytes, %d tensors; metadata keys: %s"
      % (size, n, len(tensors), ", ".join(sorted(h.get("__metadata__", {})))))
for k in tensors[:3]:
    print("   %-16s %s %s bytes %s" % (k, h[k]["dtype"], h[k]["shape"], h[k]["data_offsets"]))
print("   problems: %s" % (S.check_safetensors(st) or "none"))
folder = os.path.join(out, "shop_model")
if os.path.exists(folder):
    shutil.rmtree(folder)
os.makedirs(folder)
shutil.copy(st, folder)
shutil.copy(sec.model_path(os.path.join("recipes", "fashion_cnn.json")), os.path.join(folder, "recipe.json"))
xt, yt = sec.fashion("test")
X, Y = sec.to_tensor(xt[:2000]), torch.as_tensor(yt[:2000])
from safetensors.torch import load_file, save_file  # noqa: E402
w = load_file(st)
w["head.bias"] = w["head.bias"].clone()
w["head.bias"][8] += 6.0                                          # one number of 206,922: the bias of "Bag"
bad_st = os.path.join(out, "fashion_cnn_changed.safetensors")
from safetensors import safe_open  # noqa: E402
with safe_open(st, framework="pt") as f:
    meta = f.metadata()
save_file(w, bad_st, metadata=meta)
changed = sec.Net(**net.config)
changed.load_state_dict(load_file(bad_st))
changed.eval()
print("   a copy with the bias of Bag raised by 6: problems: %s; accuracy %.1f%% (was %.1f%%); %.1f%% of photos"
      " now Bag" % (S.check_safetensors(bad_st) or "none", 100 * sec.accuracy(changed, X, Y),
                    100 * sec.accuracy(net, X, Y), 100 * (sec.predict(changed, X).argmax(1) == 8).float().mean()))

# ------------------------------------------------------------------ 4. a signed manifest
print("4. a signed manifest of the model folder")
pub_key = S.key_from_seed("AI Security and Privacy Lab 9: the shop's model team")
m = S.manifest(folder)
sig = S.sign(m, pub_key)
public = pub_key.public_key()
print("   manifest of %d files, %d bytes; signature %d bytes" % (len(__import__("json").loads(m)["files"]), len(m),
                                                               len(sig)))
print("   untouched:              ", S.verify_before_load(folder, m, sig, public))
shutil.copy(bad_st, os.path.join(folder, "fashion_cnn.safetensors"))
print("   weights changed:        ", S.verify_before_load(folder, m, sig, public))
m2 = S.manifest(folder)
attacker = S.key_from_seed("someone else")
print("   re-signed by another key:", S.verify_before_load(folder, m2, S.sign(m2, attacker), public))
shutil.copy(st, os.path.join(folder, "fashion_cnn.safetensors"))
open(os.path.join(folder, "load_helper.py"), "w").write("import os\n")
print("   weights back, a file added:", S.verify_before_load(folder, m, sig, public))

# ------------------------------------------------------------------ 5. requirements
print("5. the requirements files")
for f in ("requirements_service.txt", "requirements_locked.txt"):
    pr = S.pin_check(open(f).read())
    print("   %s: %d problems" % (f, len(pr)))
    for p in pr:
        print("     " + p)
