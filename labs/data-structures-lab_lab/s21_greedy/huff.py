"""huff.py: Huffman codes of the bytes of a text, built with the heap of Session 14 (Session 21), as huff.c. The
nodes are lists [freq, left, right, sym], kept in the same order as in C (the leaves in increasing order of the
byte, then the internal nodes as they are made), and the heap holds pairs (freq, node), so ties are broken as in C
and the two programs build the same tree. A codeword is a string of the characters 0 and 1."""
import heap


class Huff:
    """The fields of Huff in huff.h; code maps a byte to its codeword."""

    def __init__(self):
        self.node, self.root, self.code, self.compares = [], -1, {}, 0


def huff_count(text):
    """How often each byte occurs in text (a bytes object): a list of 256 counts."""
    freq = [0] * 256
    for b in text:
        freq[b] += 1
    return freq


def huff_build(freq):
    """The Huffman tree of the frequencies freq[0..255], with a min-heap of the trees keyed by (freq, node)."""
    h, q = Huff(), heap.Heap()
    for c in range(256):
        if freq[c] > 0:
            h.node.append([freq[c], -1, -1, c])
            heap.heap_push(q, (freq[c], len(h.node) - 1))
    if not q.a:
        return h
    # TODO 21.6: While two or more trees are left: pop the two smallest; append a node with them as children and their total; push it
    raise NotImplementedError("TODO 21.6")
    h.root = heap.heap_pop(q)[1]
    h.compares = q.compares
    return h


def walk(h, v, bits):
    """Gives every leaf below v its codeword; bits is the path from the root to v."""
    # TODO 21.7: At a leaf, store the codeword; else walk left with "0" added and right with "1"
    raise NotImplementedError("TODO 21.7")


def huff_codes(h):
    h.code = {}
    if h.root < 0:
        return
    if h.node[h.root][3] >= 0:                  # one distinct byte: the codeword 0
        h.code[h.node[h.root][3]] = "0"
        return
    walk(h, h.root, "")


def huff_bits(h, freq):
    """The length of the encoded text in bits."""
    return sum(freq[c] * len(w) for c, w in h.code.items())


def huff_encode(h, text):
    """The codewords of text, one after another, as a string of 0s and 1s."""
    return "".join([h.code[b] for b in text])


def pack_bits(bits):
    """The string of 0s and 1s packed 8 to a byte, first bit highest, as huff_encode in C writes them."""
    bits += "0" * (-len(bits) % 8)
    return int(bits, 2).to_bytes(len(bits) // 8, "big") if bits else b""


def huff_decode(h, bits):
    """The bytes that the string of 0s and 1s bits encodes."""
    out = bytearray()
    if h.root < 0:
        return bytes(out)
    # TODO 21.8: From the root, go left on "0" and right on "1"; at a leaf, append its byte and go back to the root
    raise NotImplementedError("TODO 21.8")
    return bytes(out)
