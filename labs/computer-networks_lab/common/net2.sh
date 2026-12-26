#!/bin/sh
# net2.sh: two hosts joined by an emulated link (given; run with sudo).
#
#     sudo ../common/net2.sh up [linkem options]     h1 and h2, each a network namespace, joined through the
#                                                     namespace "wire", where linkem gives the link its rate, delay,
#                                                     queue and loss (default: 10 Mbit/s, 10 ms each way, 100 frames)
#     sudo ../common/net2.sh down                     removes the namespaces (and stops linkem)
#     sudo ../common/net2.sh status                   shows the namespaces, addresses and the linkem command
#
#          h1                          wire                           h2
#     eth0 10.0.0.1/24  ----  ea  [ linkem: rate, delay, queue ]  eb  ----  eth0 10.0.0.2/24
#          fd00::1/64                                                       fd00::2/64
#                                                         (the IPv6 addresses only where the kernel has IPv6)
# A program runs on a host with "sudo ip netns exec h1 PROGRAM ..."; inside h1 the other host is 10.0.0.2 (or
# fd00::2). linkem writes its queue every 10 ms to /tmp/course_linkem.csv and its summary, when it stops, to
# /tmp/course_linkem.txt. The offloads of the interfaces are turned off, so that every frame on the link is a real
# frame of at most 1514 bytes, as on a physical Ethernet link.
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
LINKEM="$HERE/linkem"
PIDF=/tmp/course_linkem.pid
LOG=/tmp/course_linkem.csv
SUM=/tmp/course_linkem.txt

need_root() {
    if [ "$(id -u)" != 0 ]; then
        echo "net2.sh: run it with sudo (it makes network namespaces)" >&2
        exit 1
    fi
}

down() {
    if [ -f "$PIDF" ]; then
        kill "$(cat "$PIDF")" 2>/dev/null || true
        for _ in 1 2 3 4 5 6 7 8 9 10; do kill -0 "$(cat "$PIDF")" 2>/dev/null || break; sleep 0.1; done
        rm -f "$PIDF"
    fi
    for n in h1 h2 wire; do ip netns del "$n" 2>/dev/null || true; done
}

case "$1" in
up)
    need_root
    shift
    ARGS="$*"
    [ -x "$LINKEM" ] || make -s -C "$HERE" linkem
    down
    for n in h1 h2 wire; do ip netns add "$n"; ip -n "$n" link set lo up; done
    # The hosts use CUBIC, the congestion control that Linux uses by default, whatever this computer's own default
    # is, so that a run behaves the same on every computer; a program may still choose another (TCP_CONGESTION, as
    # in Labs 8 and 9).
    for n in h1 h2; do ip netns exec "$n" sysctl -q -w net.ipv4.tcp_congestion_control=cubic 2>/dev/null || true; done
    ip link add eth0 netns h1 type veth peer name ea netns wire
    ip link add eth0 netns h2 type veth peer name eb netns wire
    V6=0; [ -d /proc/sys/net/ipv6 ] && V6=1          # IPv6 only where the kernel has it
    [ $V6 = 1 ] && ip netns exec wire sysctl -q -w net.ipv6.conf.all.disable_ipv6=1
    for p in "h1 eth0" "h2 eth0" "wire ea" "wire eb"; do
        set -- $p
        ip netns exec "$1" ethtool -K "$2" tso off gso off gro off tx off rx off >/dev/null 2>&1 || true
        ip -n "$1" link set "$2" up
    done
    ip -n h1 addr add 10.0.0.1/24 dev eth0
    ip -n h2 addr add 10.0.0.2/24 dev eth0
    if [ $V6 = 1 ]; then
        ip -n h1 addr add fd00::1/64 dev eth0 nodad
        ip -n h2 addr add fd00::2/64 dev eth0 nodad
    fi
    # shellcheck disable=SC2086
    ip netns exec wire "$LINKEM" $ARGS --log "$LOG" ea eb >/dev/null 2>"$SUM" &
    echo $! > "$PIDF"
    sleep 0.3
    head -1 "$SUM"
    ;;
down)
    need_root
    down
    [ -f "$SUM" ] && tail -2 "$SUM" || true
    ;;
status)
    ip netns list
    for n in h1 h2; do ip -n "$n" -br addr show dev eth0 2>/dev/null | sed "s/^/$n: /"; done
    [ -f "$PIDF" ] && kill -0 "$(cat "$PIDF")" 2>/dev/null && head -1 "$SUM"
    ;;
*)
    echo "usage: sudo net2.sh up [--rate MBIT] [--delay MS] [--queue FRAMES] [--loss PCT] [--codel] | down | status" >&2
    exit 2
    ;;
esac
