#!/bin/sh
# run.sh: the live part of the experiment of Lab 12 (given; make run runs it with sudo). livecap captures on eth0 of
# h1 while h1 pings h2, fetches a page from a web server on h2, and sends a datagram to a port of h2 where nothing
# listens. Then tcpdump reads the file that livecap wrote, and flows counts its flows.
N="ip netns exec"
../common/net2.sh down >/dev/null 2>&1
../common/net2.sh up --rate 10 --delay 5 --queue 100 >/dev/null || exit 1
echo "hello from h2" > out/www/hello.txt
$N h2 python3 -m http.server 8080 --bind 10.0.0.2 --directory out/www >/dev/null 2>&1 &
web=$!
sleep 1
$N h1 ./livecap eth0 -t 4 -w out/h1.pcap > out/live.txt 2> out/livecap.txt &
cap=$!
sleep 0.5
echo "== h1 pings h2, fetches http://10.0.0.2:8080/hello.txt, and sends a datagram to port 5001 of h2"
$N h1 ping -c 2 -i 0.2 10.0.0.2 | grep packets
$N h1 curl -s http://10.0.0.2:8080/hello.txt
echo "telemetry 42" | $N h1 nc -u -w 1 10.0.0.2 5001
wait $cap
kill $web 2>/dev/null
echo "== what livecap saw on eth0 of h1"
cat out/live.txt out/livecap.txt
echo "== tcpdump -r out/h1.pcap: the file that livecap wrote, read by tcpdump"
tcpdump -r out/h1.pcap -nn -t 2>/dev/null | cut -c 1-110
echo "== ./flows out/h1.pcap"
./flows out/h1.pcap
../common/net2.sh down
