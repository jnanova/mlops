#!/bin/sh
# run.sh: the experiment of Lab 7 (given; make run runs it).
F=../data/products.bin
one() {                                  # one transfer: one(WINDOW)
    ./rdtrecv 6702 received.bin 0.3 > /tmp/course_rdtrecv.txt & r=$!
    sleep 0.1
    ./rdtsend -w $1 127.0.0.1 6701 $F
    wait $r
    cmp -s $F received.bin && echo "  received.bin is the same as $F" || echo "  received.bin DIFFERS"
}
echo "== a channel of 10 Mbit/s, 5 ms each way, a queue of 50: no losses"
./chan -d 5 -r 10 -q 50 6701 127.0.0.1 6702 & c=$!
sleep 0.2
for w in 1 2 4 8 16 32 64; do one $w; done
kill $c; wait $c 2>/dev/null
echo "== the same channel, with 2% of the datagrams lost each way"
./chan -d 5 -r 10 -q 50 -l 2 -s 7 6701 127.0.0.1 6702 & c=$!
sleep 0.2
for w in 1 8 32; do one $w; done
kill $c; wait $c 2>/dev/null
rm -f received.bin
