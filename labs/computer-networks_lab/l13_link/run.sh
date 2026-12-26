#!/bin/sh
# run.sh: the switch part of the experiment of Lab 13 (given; make run runs it with sudo). swd is the switch of
# lan.sh: h1, h2 and h3 are in VLAN 10, h4 in VLAN 20, and the aging time is 5 s. tcpdump listens on h3 and h4.
N="ip netns exec"
sh lan.sh up || exit 1
$N sw ./swd -a 5 p1:10 p2:10 p3:10 p4:20 > out/swd.txt 2>&1 &
swd=$!
$N h3 tcpdump -i eth0 -nn -e -t -l > out/h3.txt 2>/dev/null &
$N h4 tcpdump -i eth0 -nn -e -t -l > out/h4.txt 2>/dev/null &
sleep 1
seen() {                                               # what tcpdump on $1 printed since line $2
    tail -n +"$(($2 + 1))" out/$1.txt | cut -c 1-108 | sed 's/^/    /'
    [ "$(wc -l < out/$1.txt)" -gt "$2" ] || echo "    (nothing)"
}
echo "== h1 pings h2 three times (both in VLAN 10)"
$N h1 ping -c 3 -i 0.2 10.0.1.2 | grep packets
sleep 0.3
echo "   h3 (VLAN 10) saw:"; seen h3 0
echo "   h4 (VLAN 20) saw:"; seen h4 0
kill -USR1 $swd
echo "== h1 pings h4 (VLAN 20): no ARP reply can come back"
a3=$(wc -l < out/h3.txt)
$N h1 ping -c 2 -W 1 10.0.1.4 | grep packets
echo "   h3 saw:"; seen h3 $a3
echo "== h3 asks for the MAC address of h2, with arpq"
$N h3 ./arpq eth0 10.0.1.2 3
echo "== 12 s of quiet: the switch forgets every station (aging 5 s); h1 still has h2 in its ARP cache"
sleep 12
kill -USR1 $swd
sleep 0.3
a3=$(wc -l < out/h3.txt)
$N h1 ping -c 2 -i 0.2 10.0.1.2 | grep packets
sleep 0.3
echo "   h1's first ping went to a MAC address the switch no longer knew: flooded. h3 saw:"; seen h3 $a3
kill $swd
sleep 0.3
pkill -x tcpdump
echo "== what swd printed"
cat out/swd.txt
sh lan.sh down
