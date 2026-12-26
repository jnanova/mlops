#!/bin/sh
# run.sh: the experiment of Lab 8 (given; make run runs it with sudo). Hosts h1 and h2, joined by linkem at 20 Mbit/s
# with 20 ms each way and a queue of 100 frames: the bandwidth-delay product is 20 Mbit/s x 40 ms = 100 kB.
N="ip netns exec"
../common/net2.sh up --rate 20 --delay 20 --queue 100 || exit 1
mkdir -p out
$N h2 ./bulk sink 5001 > out/sink.txt &
sleep 0.3
echo "== a connection opened, 2000 bytes sent, and closed, as tcpdump sees it on h1"
$N h1 tcpdump -i eth0 -nn -t -l -c 10 tcp port 5001 > out/handshake.txt 2>/dev/null &
sleep 0.5
$N h1 ./bulk send 10.0.0.2 5001 2000 -l out/small.csv > /dev/null
sleep 0.5
pkill -x tcpdump
sed -e 's/, options \[/\n      options [/' -e 's/, length/,\n      length/' out/handshake.txt
echo "== 30 MB with each congestion control (TCP_INFO every 10 ms in out/CC.csv)"
for cc in cubic reno bbr; do
    $N h1 ./bulk send 10.0.0.2 5001 30000000 -c $cc -l out/$cc.csv
    sleep 1
done
pkill -x bulk; sleep 0.3
echo "== 2 MB into a receiver whose buffer is set by hand (SO_RCVBUF)"
for rb in 16384 65536 262144; do
    $N h2 ./bulk sink 5001 -r $rb > out/sink.txt &
    sleep 0.3
    $N h1 ./bulk send 10.0.0.2 5001 2000000 -l out/rcvbuf.csv > /dev/null
    sleep 0.3
    pkill -x bulk; sleep 0.2
    cat out/sink.txt
done
echo "== requests written in two pieces, 20 calls each way"
$N h2 ./nagle server 5002 &
sleep 0.3
$N h1 ./nagle client 10.0.0.2 5002 20
pkill -x nagle
../common/net2.sh down
