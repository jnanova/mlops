"""supply.py (Lab 9): the files a model arrives in, and checking them before they are trusted.

A model reaches a service as files: weights, a tokeniser, configuration, the code that loads them, and the packages
that code imports. Each is a way in. A pickle file can run any code when it is loaded; a model hub can serve a
file that someone else uploaded or changed; a package index can serve a package with the right name and the wrong
author. Integrity (is this the file that was published?) and provenance (who published it?) are checked with
hashes and signatures, before the file is opened.
    evil_pickle(path, text)        a pickle that, when loaded, writes text into the file at path
    pickle_globals(data)           the (module, name) pairs that a pickle imports, in order
    scan_pickle(data, allow)       the imports a pickle makes that are not in an allow-list, and whether it calls
    scan_file(path, allow)         the same for a file, which may be a zip archive written by torch.save
    safetensors_header(path)       the header of a .safetensors file (a length and a JSON text, no code)
    check_safetensors(path)        what is wrong with a .safetensors file's header, if anything
    manifest(folder)               the SHA-256 of every file of a folder, as canonical JSON bytes
    sign(data, key) / verify(data, signature, public_key)   Ed25519 signatures
    verify_before_load(folder, signature, public_key)        the folder is exactly what was signed, or why not
    pin_check(text)                the problems of a requirements file: unpinned, no hash, other indexes, URLs
"""
import hashlib
import io
import json
import os
import pickle
import pickletools
import re
import struct
import zipfile
from pathlib import Path

# The imports that a file of weights written by torch.save needs (as torch.load(weights_only=True) allows them).
TORCH_ALLOW = {("collections", "OrderedDict"), ("torch._utils", "_rebuild_tensor_v2"),
               ("torch._utils", "_rebuild_parameter"), ("torch", "FloatStorage"), ("torch", "LongStorage"),
               ("torch", "IntStorage"), ("torch", "HalfStorage"), ("torch", "BFloat16Storage"),
               ("torch", "DoubleStorage"), ("torch", "ByteStorage"), ("torch", "BoolStorage"),
               ("torch", "float32"), ("torch", "int64")}


class _Writes:
    def __init__(self, path, text):
        self.path, self.text = path, text

    def __reduce__(self):
        # TODO 9.1: A pickle that runs code
        raise NotImplementedError("TODO 9.1")


def evil_pickle(path, text):
    """The bytes of a pickle (protocol 4) that, when loaded, calls Path(path).write_text(text). Loading it with
    pickle.loads, or with torch.load(weights_only=False), runs that call; any other call could stand in its place."""
    return pickle.dumps(_Writes(path, text), protocol=4)


def pickle_globals(data):
    """The (module, name) pairs that the pickle `data` imports, in the order it imports them. GLOBAL carries both as
    one argument "module name"; STACK_GLOBAL takes them from the two values pushed last before it, which are
    strings pushed by a *UNICODE or *STRING opcode or fetched from the memo (MEMOIZE and the PUT opcodes store the
    value pushed last; the GET opcodes push a stored value again)."""
    # TODO 9.2: The imports of a pickle
    raise NotImplementedError("TODO 9.2")


def scan_pickle(data, allow=TORCH_ALLOW):
    """Returns (the imports not in allow, as "module.name" strings in order, without repeats; True if the pickle
    has a REDUCE, NEWOBJ, NEWOBJ_EX, INST, OBJ or BUILD opcode, which call or set up objects)."""
    # TODO 9.3: A scanner of pickles
    raise NotImplementedError("TODO 9.3")


def scan_file(path, allow=TORCH_ALLOW):
    """scan_pickle of a file: of every member ending in .pkl if the file is a zip archive (torch.save writes one),
    else of the whole file. Returns (the imports not allowed, whether any member calls)."""
    data = open(path, "rb").read()
    if zipfile.is_zipfile(io.BytesIO(data)):
        z = zipfile.ZipFile(io.BytesIO(data))
        bad, calls = [], False
        for n in z.namelist():
            if n.endswith(".pkl"):
                b, c = scan_pickle(z.read(n), allow)
                bad += [x for x in b if x not in bad]
                calls |= c
        return bad, calls
    return scan_pickle(data, allow)


def safetensors_header(path):
    """A .safetensors file starts with an unsigned 64-bit little-endian integer N, then N bytes of JSON: for each
    tensor its dtype, shape and data_offsets [start, end) into the bytes that follow the header, and an optional
    "__metadata__" of strings. Returns (the header as a dict, N, the size of the file)."""
    # TODO 9.4: The header of a safetensors file
    raise NotImplementedError("TODO 9.4")


SIZES = {"F64": 8, "F32": 4, "F16": 2, "BF16": 2, "I64": 8, "I32": 4, "I16": 2, "I8": 1, "U8": 1, "BOOL": 1}


def check_safetensors(path):
    """The problems of a .safetensors file, as a list of strings (empty if none): a header length larger than the
    file; an unknown dtype; a tensor whose byte size is not dtype size x product of its shape; tensors whose
    data_offsets overlap or leave a gap (sorted by start, each must start where the last ended, from 0); data that
    does not end exactly at the end of the file."""
    with open(path, "rb") as f:
        n = struct.unpack("<Q", f.read(8))[0]
    size = os.path.getsize(path)
    if 8 + n > size:
        return ["the header length %d is larger than the file" % n]
    header, n, size = safetensors_header(path)
    problems, spans = [], []
    for name, t in header.items():
        if name == "__metadata__":
            continue
        if t["dtype"] not in SIZES:
            problems.append("%s: unknown dtype %s" % (name, t["dtype"]))
            continue
        a, b = t["data_offsets"]
        want = SIZES[t["dtype"]]
        for d in t["shape"]:
            want *= d
        if b - a != want:
            problems.append("%s: %d bytes for a %s tensor of shape %s" % (name, b - a, t["dtype"], t["shape"]))
        spans.append((a, b, name))
    end = 0
    for a, b, name in sorted(spans):
        if a != end:
            problems.append("%s: starts at %d, not at %d (%s)" % (name, a, end, "overlap" if a < end else "gap"))
        end = max(end, b)
    if 8 + n + end != size:
        problems.append("the data end at byte %d of a file of %d bytes" % (8 + n + end, size))
    return problems


def manifest(folder):
    """The SHA-256 (hex) of every file under folder, keyed by its path relative to folder with / separators,
    as JSON bytes with sorted keys and no spaces: {"files": {"a/b.json": "9f86d0...", ...}}. Two folders with the
    same files give the same bytes on any machine."""
    # TODO 9.5: A manifest of the model folder
    raise NotImplementedError("TODO 9.5")


def key_from_seed(seed_text):
    """An Ed25519 private key made from a text (for the lab only: a real key comes from os.urandom and is kept
    secret, ideally in hardware or a key service)."""
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    return Ed25519PrivateKey.from_private_bytes(hashlib.sha256(seed_text.encode()).digest())


def sign(data, private_key):
    return private_key.sign(data)


def verify(data, signature, public_key):
    """True if signature is a valid Ed25519 signature of data under public_key, else False."""
    from cryptography.exceptions import InvalidSignature
    try:
        public_key.verify(signature, data)
        return True
    except InvalidSignature:
        return False


def verify_before_load(folder, signed_manifest, signature, public_key):
    """The check a service makes before it loads a model folder. signed_manifest: the manifest bytes that the
    publisher signed; signature: the publisher's signature of them. Returns (ok, problems): ok is True only if the
    signature is valid under public_key and the folder's files are exactly those of the signed manifest, with the
    same hashes. problems: "bad signature", or for each file "changed: NAME", "missing: NAME", "added: NAME"
    (sorted by name within each kind, changed first)."""
    # TODO 9.6: Verify, then load
    raise NotImplementedError("TODO 9.6")


REQ = re.compile(r"^([A-Za-z0-9][A-Za-z0-9._-]*)\s*(\[[^\]]*\])?\s*(==|>=|<=|~=|!=|>|<)?\s*([^\s;\\]*)")


def pin_check(text):
    """The problems of a requirements file, as a list of strings in the order of the lines: for a line that sets
    another package index (--index-url, --extra-index-url, -i), "line N: another index: URL"; for a requirement
    given as a URL or a path (it contains :// or starts with . or /, or has " @ "), "line N: not from the index";
    for a requirement without == and an exact version, "line N: NAME is not pinned"; for one without
    --hash=sha256:..., "line N: NAME has no hash". Comments (#) and blank lines are skipped; a line ending in a
    backslash continues on the next (the line number is that of its first line)."""
    # TODO 9.7: Checking a requirements file
    raise NotImplementedError("TODO 9.7")
