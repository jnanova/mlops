"""mkpcap.py: writes sample.pcap, the frames that Lab 12 takes apart (given; Python's standard library only).

    python3 mkpcap.py sample.pcap

Every frame is built here, field by field, with correct checksums (but one): a TCP connection over IPv4 (handshake,
a request, the reply, the close), a DNS query and its answer over UDP, a ping and its reply, a UDP datagram with a
VLAN tag, a TCP connection over IPv6, a UDP datagram and a ping over IPv6, an ARP request, a TCP segment whose
checksum was damaged on the way, and a frame of which only the first 96 bytes were kept. The kernel of the
machine where the notes were made has no IPv6, so its frames are made here rather than captured.
"""
import struct
import sys

T0 = 1764547200.0               # 1 December 2025, 00:00 UTC: the time of the first frame
MAC = {"h1": bytes.fromhex("020000000001"), "h2": bytes.fromhex("020000000002"),
       "all": b"\xff" * 6}


def csum(b):
    if len(b) % 2:
        b += b"\0"
    s = sum(struct.unpack("!%dH" % (len(b) // 2), b))
    while s >> 16:
        s = (s & 0xFFFF) + (s >> 16)
    return ~s & 0xFFFF


def ip4(src, dst):
    return bytes(map(int, src.split("."))), bytes(map(int, dst.split(".")))


def ip6(s):
    import ipaddress
    return ipaddress.IPv6Address(s).packed


def tcp(sport, dport, seq, ack, flags, data=b"", win=64240, opts=b""):
    off = (20 + len(opts)) // 4
    return struct.pack("!HHIIBBHHH", sport, dport, seq, ack, off << 4, flags, win, 0, 0) + opts + data


def udp(sport, dport, data):
    return struct.pack("!HHHH", sport, dport, 8 + len(data), 0) + data


def l4_fix(proto, seg, pseudo):
    """the checksum of a TCP, UDP or ICMPv6 segment, written into it (offset 16, 6 or 2)"""
    at = {6: 16, 17: 6, 58: 2}[proto]
    c = csum(pseudo + seg)
    if proto == 17 and c == 0:
        c = 0xFFFF
    return seg[:at] + struct.pack("!H", c) + seg[at + 2:]


def v4(src, dst, proto, seg, ttl=64, ident=1, tos=0):
    s, d = ip4(src, dst)
    if proto in (6, 17):
        seg = l4_fix(proto, seg, s + d + struct.pack("!BBH", 0, proto, len(seg)))
    elif proto == 1:
        seg = seg[:2] + struct.pack("!H", csum(seg)) + seg[4:]
    h = struct.pack("!BBHHHBBH4s4s", 0x45, tos, 20 + len(seg), ident, 0x4000, ttl, proto, 0, s, d)
    h = h[:10] + struct.pack("!H", csum(h)) + h[12:]
    return h + seg


def v6(src, dst, proto, seg, hlim=64):
    s, d = ip6(src), ip6(dst)
    seg = l4_fix(proto, seg, s + d + struct.pack("!IxxxB", len(seg), proto))
    return struct.pack("!IHBB", 6 << 28, len(seg), proto, hlim) + s + d + seg


def eth(src, dst, etype, payload, vlan=None):
    tag = struct.pack("!HH", 0x8100, vlan) if vlan is not None else b""
    f = MAC[dst] + MAC[src] + tag + struct.pack("!H", etype) + payload
    return f + b"\0" * max(0, 60 - len(f))       # padded to the least Ethernet frame (60 bytes without the FCS)


def frames():
    a, b = "10.0.0.1", "10.0.0.2"
    mss = b"\x02\x04\x05\xb4"                      # the MSS option: 1460
    req = b"GET /api/product/8901058000290 HTTP/1.1\r\nHost: 10.0.0.2\r\n\r\n"
    rep = b'HTTP/1.1 200 OK\r\nContent-Length: 17\r\n\r\n{"name": "maggi"}'
    out = [
        eth("h1", "h2", 0x0800, v4(a, b, 6, tcp(40000, 8080, 1000, 0, 0x02, opts=mss))),
        eth("h2", "h1", 0x0800, v4(b, a, 6, tcp(8080, 40000, 5000, 1001, 0x12, opts=mss))),
        eth("h1", "h2", 0x0800, v4(a, b, 6, tcp(40000, 8080, 1001, 5001, 0x10))),
        eth("h1", "h2", 0x0800, v4(a, b, 6, tcp(40000, 8080, 1001, 5001, 0x18, req))),
        eth("h2", "h1", 0x0800, v4(b, a, 6, tcp(8080, 40000, 5001, 1001 + len(req), 0x18, rep))),
        eth("h1", "h2", 0x0800, v4(a, b, 6, tcp(40000, 8080, 1001 + len(req), 5001 + len(rep), 0x11))),
        eth("h2", "h1", 0x0800, v4(b, a, 6, tcp(8080, 40000, 5001 + len(rep), 1002 + len(req), 0x11))),
        eth("h1", "h2", 0x0800, v4(a, b, 6, tcp(40000, 8080, 1002 + len(req), 5002 + len(rep), 0x10))),
    ]
    q = struct.pack("!HHHHHH", 0x1234, 0x0100, 1, 0, 0, 0) + b"\x03www\x04food\x04test\x00" + struct.pack("!HH", 1, 1)
    r = (struct.pack("!HHHHHH", 0x1234, 0x8580, 1, 1, 0, 0) + q[12:] +
         struct.pack("!HHHIH4s", 0xC00C, 1, 1, 60, 4, bytes([10, 0, 0, 3])))
    out += [eth("h1", "h2", 0x0800, v4(a, b, 17, udp(53000, 53, q))),
            eth("h2", "h1", 0x0800, v4(b, a, 17, udp(53, 53000, r)))]
    ping = struct.pack("!BBHHH", 8, 0, 0, 0x4242, 1) + bytes(range(32))
    pong = struct.pack("!BBHHH", 0, 0, 0, 0x4242, 1) + bytes(range(32))
    out += [eth("h1", "h2", 0x0800, v4(a, b, 1, ping)), eth("h2", "h1", 0x0800, v4(b, a, 1, pong, ttl=63))]
    out += [eth("h1", "h2", 0x0800, v4("10.0.20.1", "10.0.20.2", 17, udp(5000, 5001, b"telemetry 42")), vlan=20)]
    s6, d6 = "fd00::1", "fd00::2"
    out += [eth("h1", "h2", 0x86DD, v6(s6, d6, 6, tcp(40001, 443, 7000, 0, 0x02, opts=mss))),
            eth("h2", "h1", 0x86DD, v6(d6, s6, 6, tcp(443, 40001, 9000, 7001, 0x12, opts=mss))),
            eth("h1", "h2", 0x86DD, v6(s6, d6, 6, tcp(40001, 443, 7001, 9001, 0x10))),
            eth("h1", "h2", 0x86DD, v6(s6, d6, 17, udp(53001, 53, q))),
            eth("h1", "h2", 0x86DD, v6(s6, d6, 58, struct.pack("!BBHHH", 128, 0, 0, 7, 1) + b"ping over IPv6"))]
    arp = struct.pack("!HHBBH6s4s6s4s", 1, 0x0800, 6, 4, 1, MAC["h1"], bytes([10, 0, 0, 1]), b"\0" * 6,
                      bytes([10, 0, 0, 2]))
    out += [eth("h1", "all", 0x0806, arp)]
    bad = bytearray(eth("h1", "h2", 0x0800, v4(a, b, 6, tcp(40002, 8080, 1, 1, 0x18, b"one bit flips"))))
    bad[54] ^= 0x01                                # a bit of the data flipped after the checksum was computed
    out += [bytes(bad)]
    big = eth("h2", "h1", 0x0800, v4(b, a, 6, tcp(8080, 40003, 6000, 1100, 0x10, b"x" * 1400)))
    out += [big]                                   # kept only in part: see main
    return out


def main(path):
    fr = frames()
    with open(path, "wb") as f:
        f.write(struct.pack("<IHHiIII", 0xA1B2C3D4, 2, 4, 0, 0, 65535, 1))
        for i, b in enumerate(fr):
            t = T0 + i * 0.000250
            keep = b[:96] if i == len(fr) - 1 else b
            f.write(struct.pack("<IIII", int(t), round((t - int(t)) * 1e6), len(keep), len(b)) + keep)
    print("wrote %s: %d frames" % (path, len(fr)))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "sample.pcap")
