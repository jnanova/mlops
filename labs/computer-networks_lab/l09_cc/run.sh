#!/bin/sh
# run.sh: the experiment of Lab 9 (given; make run runs it with sudo).
N="ip netns exec"
echo "== two flows on a link of 100, from windows of 5 and 45 (out/aimd_RULE.csv)"
./aimd 300
./codeltrace
probe() {                                # probe(NAME): 100 probes alone, then 300 under a cubic flow
    $N h2 ./echod 7000 & $N h2 ./flood sink 5001 > /dev/null &
    sleep 0.3
    printf "alone:      "; $N h1 ./pinger 10.0.0.2 7000 100 20 -o out/rtt_$1_idle.csv
    $N h1 ./flood send 10.0.0.2 5001 9 cubic > /dev/null & f=$!
    sleep 2
    printf "with a flow: "; $N h1 ./pinger 10.0.0.2 7000 300 20 -o out/rtt_$1_load.csv
    wait $f
    pkill -x echod; pkill -x flood; sleep 0.3
}
echo "== a link of 10 Mbit/s, 10 ms each way, with a queue of 1000 frames (1.2 s of data)"
../common/net2.sh up --rate 10 --delay 10 --queue 1000 > /dev/null || exit 1
probe droptail
../common/net2.sh down
echo "== the same link, with CoDel managing the queue"
../common/net2.sh up --rate 10 --delay 10 --queue 1000 --codel > /dev/null
probe codel
../common/net2.sh down
echo "== two flows at once, 15 s, on 20 Mbit/s with 20 ms each way and a queue of 100 frames"
../common/net2.sh up --rate 20 --delay 20 --queue 100 > /dev/null
$N h2 ./flood sink 5001 > /dev/null &
sleep 0.3
for pair in "cubic cubic" "reno cubic" "cubic bbr"; do
    set -- $pair
    $N h1 ./flood send 10.0.0.2 5001 15 $1 -o out/rate1.txt & f=$!
    $N h1 ./flood send 10.0.0.2 5001 15 $2 -o out/rate2.txt
    wait $f
    sleep 0.5
    ./jainidx $(cat out/rate1.txt) $(cat out/rate2.txt)
    sleep 1
done
pkill -x flood
../common/net2.sh down
