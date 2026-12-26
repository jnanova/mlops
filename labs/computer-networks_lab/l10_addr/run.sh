#!/bin/sh
# run.sh: the router part of the experiment of Lab 10 (given; make run runs it with sudo).
N="ip netns exec"
sh router.sh down
sh router.sh up || exit 1
echo "== the forwarding tables (ip route)"
for n in h1 r1 h2; do echo "$n:"; ip -n $n -4 route | sed 's/^/    /'; done
echo "== h1 pings h2, with forwarding off in r1"
$N h1 ping -c 2 -W 1 10.0.0.2 | grep -E "packets|Unreachable|from"
echo "== forwarding on; h1 pings h2 again, while tcpdump listens on h2"
$N r1 sysctl -qw net.ipv4.ip_forward=1
$N h2 tcpdump -i eth0 -nn -t -l icmp > out/h2.txt 2>/dev/null & sleep 0.5
$N h1 ping -c 2 -W 1 10.0.0.2 | grep -E "packets"
sleep 0.3; pkill -x tcpdump; sleep 0.2
echo "   tcpdump on h2:"; grep . out/h2.txt | sed 's/^/    /'
echo "== with the NAT of nat.nft in r1"
$N r1 nft -f nat.nft
$N h2 tcpdump -i eth0 -nn -t -l icmp > out/h2.txt 2>/dev/null & sleep 0.5
$N h1 ping -c 2 -W 1 10.0.0.2 | grep -E "packets"
sleep 0.3; pkill -x tcpdump; sleep 0.2
echo "   tcpdump on h2:"; grep . out/h2.txt | sed 's/^/    /'
echo "   r1's connection tracking: the packet as it came, then the reply it expects"
$N r1 cat /proc/net/nf_conntrack | sed -e 's/^ipv4 *2 *//' -e 's/ mark=.*//' -e 's/ src=10/\n      src=10/' \
    -e 's/^/    /'
echo "== a TTL of 1: r1 sends the packet back as ICMP Time Exceeded"
$N h1 ping -c 1 -W 1 -t 1 10.0.0.2 | grep -E "exceeded|packets"
echo "== traceroute from h1 to h2"
$N h1 traceroute -n -q 1 -w 1 10.0.0.2 | sed 's/^/    /'
sh router.sh down
