#!/bin/sh
# router.sh: a router between two networks, made of network namespaces (given; run it with sudo).
#     sudo sh router.sh up | down
#
#   h1 (192.168.1.10/24) --- eth0 r1 eth1 --- (10.0.0.2/24) h2
#        the inside          192.168.1.1   10.0.0.1              the outside
#
# h1's default route is r1. h2 knows only its own network, 10.0.0.0/24: it has no route back to 192.168.1.0/24,
# as a host on the Internet has none to a private network. r1 starts with forwarding off.
# Where the kernel has IPv6, the inside also gets fd00:1::/64 and the outside fd00:2::/64.
set -e
[ "$(id -u)" -eq 0 ] || { echo "router.sh: run it with sudo" >&2; exit 1; }
case "$1" in
up)
    for n in h1 r1 h2; do ip netns add $n; ip -n $n link set lo up; done
    ip link add veth1 netns h1 type veth peer name eth0 netns r1
    ip link add veth2 netns h2 type veth peer name eth1 netns r1
    ip -n h1 link set veth1 name eth0
    ip -n h2 link set veth2 name eth0
    ip -n h1 addr add 192.168.1.10/24 dev eth0
    ip -n r1 addr add 192.168.1.1/24 dev eth0
    ip -n r1 addr add 10.0.0.1/24 dev eth1
    ip -n h2 addr add 10.0.0.2/24 dev eth0
    for n in h1 h2; do ip -n $n link set eth0 up; done
    ip -n r1 link set eth0 up; ip -n r1 link set eth1 up
    ip -n h1 route add default via 192.168.1.1
    ip netns exec r1 sysctl -qw net.ipv4.ip_forward=0
    if [ -d /proc/sys/net/ipv6 ]; then
        ip -n h1 addr add fd00:1::10/64 dev eth0 nodad
        ip -n r1 addr add fd00:1::1/64 dev eth0 nodad
        ip -n r1 addr add fd00:2::1/64 dev eth1 nodad
        ip -n h2 addr add fd00:2::2/64 dev eth0 nodad
        ip -n h1 route add default via fd00:1::1
        ip -n h2 route add fd00:1::/64 via fd00:2::1
    fi
    ;;
down)
    for n in h1 r1 h2; do ip netns del $n 2>/dev/null || true; done
    ;;
*)
    echo "usage: sudo sh router.sh up | down" >&2; exit 2
    ;;
esac
