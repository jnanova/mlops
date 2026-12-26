#!/bin/sh
# fabric.sh: N ranks on one switch, every link limited to RATE Mbit/s in each direction (given; run with sudo).
#
#     sudo sh fabric.sh up [N] [RATE]     the namespaces r0 .. r(N-1) and fab (default N 4, RATE 100)
#     sudo sh fabric.sh down
#
#     r0  10.0.4.1  eth0 ---- p0 \
#     r1  10.0.4.2  eth0 ---- p1  \  fab: the bridge br0, a switch in the kernel
#     ...                         /
#     rK  10.0.4.K+1 eth0 --- pK /
#
# An HTB queue on both ends of every veth pair limits what each may send: eth0 in rK sends towards the switch, pK
# sends from the switch towards rK. So each rank has a link of RATE Mbit/s each way, as a server in a cluster has
# one NIC, and rank 0's link is the only way in and out of rank 0.
down() {
    for i in $(seq 0 15); do ip netns del r$i 2>/dev/null; done
    ip netns del fab 2>/dev/null
    return 0
}

shape() {                                              # shape NS DEV RATE
    ip netns exec "$1" tc qdisc add dev "$2" root handle 1: htb default 10 r2q 1000
    ip netns exec "$1" tc class add dev "$2" parent 1: classid 1:10 htb rate "$3"mbit ceil "$3"mbit burst 32k \
        quantum 1514
}

case "$1" in
up)
    N=${2:-4}
    RATE=${3:-100}
    down
    ip netns add fab
    ip -n fab link set lo up
    ip -n fab link add br0 type bridge
    ip -n fab link set br0 up
    i=0
    while [ $i -lt "$N" ]; do
        ip netns add r$i
        ip -n r$i link set lo up
        ip netns exec r$i sysctl -q -w net.ipv4.tcp_congestion_control=cubic 2>/dev/null || true   # as net2.sh
        ip link add eth0 netns r$i type veth peer name p$i netns fab
        for e in "r$i eth0" "fab p$i"; do
            set -- $e
            ip netns exec "$1" ethtool -K "$2" tso off gso off gro off tx off rx off >/dev/null 2>&1
            ip -n "$1" link set "$2" up
        done
        ip -n fab link set p$i master br0
        ip -n r$i addr add 10.0.4.$((i + 1))/24 dev eth0
        shape r$i eth0 "$RATE"
        shape fab p$i "$RATE"
        i=$((i + 1))
    done
    echo "fabric: $N ranks, 10.0.4.1 to 10.0.4.$N, on one switch; every link $RATE Mbit/s each way"
    ;;
down)
    down
    ;;
*)
    echo "usage: sudo sh fabric.sh up [N] [RATE] | down" >&2
    exit 2
    ;;
esac
