#!/usr/bin/env python3
"""dnsd.py: a small authoritative DNS server for the lab (given; Python's standard library only).

    python3 dnsd.py ADDRESS PORT ZONEFILE       for example: python3 dnsd.py 127.0.0.11 5300 zones/root.zone

It answers over UDP and TCP (RFC 1035) for the zone in ZONEFILE and never recurses: for a name it owns it gives the
answer (AA set), or NXDOMAIN with the zone's SOA; for a name in a zone it has delegated it gives a referral (the NS
records in the authority section and their addresses, the glue, in the additional section). A CNAME is followed
inside the zone. An answer over UDP longer than 512 bytes is truncated (TC set, no records), as a server does for a
client without EDNS(0), so that the client asks again over TCP. Names in an answer are compressed, as real servers
do. The zone files have one record a line: NAME TTL TYPE DATA, with the types A, AAAA, NS, CNAME, MX, TXT and SOA.
"""
import socket
import socketserver
import struct
import sys
import threading

TYPES = {"A": 1, "NS": 2, "CNAME": 5, "SOA": 6, "MX": 15, "TXT": 16, "AAAA": 28}


class Writer:
    """Builds a message, compressing names (RFC 1035 4.1.4): a name, or the end of one, that is already in the
    message is written as a pointer, two bytes 11xxxxxx xxxxxxxx holding the offset where it was written."""

    def __init__(self):
        self.buf, self.seen = bytearray(), {}

    def name(self, name):
        labels = [x for x in name.rstrip(".").split(".") if x]
        for i in range(len(labels)):
            suffix = ".".join(labels[i:]).lower()
            if suffix in self.seen:
                self.buf += struct.pack("!H", 0xC000 | self.seen[suffix])
                return
            if len(self.buf) < 0x4000:
                self.seen[suffix] = len(self.buf)
            self.buf += bytes([len(labels[i])]) + labels[i].encode()
        self.buf += b"\0"

    def rdata(self, t, data):
        if t == 1:
            self.buf += socket.inet_aton(data)
        elif t == 28:
            self.buf += socket.inet_pton(socket.AF_INET6, data)
        elif t in (2, 5):
            self.name(data)
        elif t == 15:
            pref, host = data.split()
            self.buf += struct.pack("!H", int(pref))
            self.name(host)
        elif t == 16:
            s = data.strip('"').encode()
            self.buf += bytes([len(s)]) + s
        elif t == 6:
            m, r, *nums = data.split()
            self.name(m)
            self.name(r)
            self.buf += struct.pack("!5I", *map(int, nums))
        else:
            raise ValueError(t)

    def rr(self, rec):
        name, ttl, t, data = rec
        self.name(name)
        self.buf += struct.pack("!HHI", t, 1, ttl)
        at = len(self.buf)
        self.buf += b"\0\0"                         # RDLENGTH, filled in when the data is written
        self.rdata(t, data)
        struct.pack_into("!H", self.buf, at, len(self.buf) - at - 2)


def load(path):
    recs = []
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith(";"):
            continue
        name, ttl, typ, data = line.split(None, 3)
        recs.append((name.lower(), int(ttl), TYPES[typ], data))
    soa = next(r for r in recs if r[2] == 6)
    return soa[0], recs


def in_zone(name, zone):
    return zone == "." or name == zone or name.endswith("." + zone)


def answer(query, origin, recs):
    qid, flags, qd = struct.unpack("!HHH", query[:6])
    i, labels = 12, []
    while query[i]:
        labels.append(query[i + 1:i + 1 + query[i]].decode().lower())
        i += 1 + query[i]
    qname = ".".join(labels) + "." if labels else "."
    qtype, = struct.unpack("!H", query[i + 1:i + 3])
    question = query[12:i + 5]
    an, ns, ar, rcode, aa = [], [], [], 0, 1
    # a delegation below the zone that covers qname: the deepest NS set that is not the zone itself
    cut = None
    for r in recs:
        if r[2] == 2 and r[0] != origin and in_zone(qname, r[0]) and (cut is None or len(r[0]) > len(cut)):
            cut = r[0]
    if cut:
        aa = 0
        ns = [r for r in recs if r[0] == cut and r[2] == 2]
        hosts = {r[3].lower() for r in ns}
        ar = [r for r in recs if r[0] in hosts and r[2] in (1, 28)]
    elif not in_zone(qname, origin):
        rcode = 5                                     # REFUSED: not ours
    else:
        name = qname
        for _ in range(8):
            here = [r for r in recs if r[0] == name]
            match = [r for r in here if r[2] == qtype]
            cname = [r for r in here if r[2] == 5]
            if match:
                an += match
                break
            if cname and qtype != 5:
                an += cname
                name = cname[0][3].lower()
                if not in_zone(name, origin):
                    break
                continue
            if not here and not an:
                rcode = 3                             # NXDOMAIN
            ns = [r for r in recs if r[2] == 6]       # the SOA: how long to remember that there is nothing
            break
    flags = 0x8000 | (aa << 10) | (flags & 0x0100) | rcode
    head = struct.pack("!HHHHHH", qid, flags, 1, len(an), len(ns), len(ar))
    w = Writer()
    w.buf += head
    w.name(qname)
    w.buf += struct.pack("!HH", qtype, 1)
    question = bytes(w.buf[12:])
    for r in an + ns + ar:
        w.rr(r)
    return bytes(w.buf), head, question


class UDP(socketserver.BaseRequestHandler):
    def handle(self):
        data, sock = self.request
        full, head, question = answer(data, *self.server.zone)
        if len(full) > 512:                          # too long for UDP without EDNS(0): truncated, no records
            qid, flags = struct.unpack("!HH", head[:4])
            full = struct.pack("!HHHHHH", qid, flags | 0x0200, 1, 0, 0, 0) + question
        sock.sendto(full, self.client_address)


class TCP(socketserver.BaseRequestHandler):
    def handle(self):
        while True:
            n = self.request.recv(2)
            if len(n) < 2:
                return
            want, data = struct.unpack("!H", n)[0], b""
            while len(data) < want:
                part = self.request.recv(want - len(data))
                if not part:
                    return
                data += part
            full = answer(data, *self.server.zone)[0]
            self.request.sendall(struct.pack("!H", len(full)) + full)


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    addr, port, path = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    zone = load(path)
    socketserver.ThreadingUDPServer.allow_reuse_address = True
    socketserver.ThreadingTCPServer.allow_reuse_address = True
    u = socketserver.ThreadingUDPServer((addr, port), UDP)
    t = socketserver.ThreadingTCPServer((addr, port), TCP)
    u.zone = t.zone = zone
    threading.Thread(target=t.serve_forever, daemon=True).start()
    u.serve_forever()


if __name__ == "__main__":
    main()
