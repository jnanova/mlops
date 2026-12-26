#!/bin/sh
# lan.sh: four hosts on one switch (given; run with sudo).
#
#     sudo sh lan.sh up        the namespaces h1 to h4, and sw; eth0 of hN is joined to port pN of sw by a veth pair
#     sudo sh lan.sh down      removes them
#
#     h1  10.0.1.1  02:00:00:00:01:01  eth0 ---- p1 \
#     h2  10.0.1.2  02:00:00:00:01:02  eth0 ---- p2  \  sw: the ports have no addresses; swd, run there,
#     h3  10.0.1.3  02:00:00:00:01:03  eth0 ---- p3  /  is the switch
#     h4  10.0.1.4  02:00:00:00:01:04  eth0 ---- p4 /
#
# All four hosts are in one IPv4 subnet, 10.0.1.0/24: whether they can reach one another is up to the switch. The
# offloads are turned off, so that every frame is a real frame of at most 1514 bytes, untagged as it arrives.
down() {
    for n in h1 h2 h3 h4 sw wire; do ip netns del "$n" 2>/dev/null; done
    return 0
}

case "$1" in
up)
    down
    ip netns add sw
    ip -n sw link set lo up
    for i in 1 2 3 4; do
        ip netns add h$i
        ip -n h$i link set lo up
        ip link add eth0 netns h$i address 02:00:00:00:01:0$i type veth peer name p$i netns sw
        for e in "h$i eth0" "sw p$i"; do
            set -- $e
            ip netns exec "$1" ethtool -K "$2" tso off gso off gro off tx off rx off rxvlan off txvlan off \
                >/dev/null 2>&1
            ip -n "$1" link set "$2" up
        done
        ip -n h$i addr add 10.0.1.$i/24 dev eth0
    done
    ;;
down)
    down
    ;;
*)
    echo "usage: sudo sh lan.sh up|down" >&2
    exit 2
    ;;
esac
