#!/bin/sh
# run.sh: the experiment of Lab 14 (given; make run runs it with sudo). Four ranks on the fabric of fabric.sh,
# 100 Mbit/s each way on every link: the two all-reduces timed, with 4 ranks and then with 2; then training with
# 4 ranks, and a few steps with the gradient of a model of 1 million parameters, by the ring and by the server.
N="ip netns exec"
H4=10.0.4.1,10.0.4.2,10.0.4.3,10.0.4.4
H2=10.0.4.1,10.0.4.2
ranks() {                                              # ranks SIZE HOSTS PROGRAM ARGS: runs every rank, prints rank 0
    size=$1 hosts=$2 prog=$3
    shift 3
    pids=""
    r=$((size - 1))
    while [ $r -gt 0 ]; do
        $N r$r ./$prog -r $r -n $size -H $hosts "$@" > /dev/null &
        pids="$pids $!"
        r=$((r - 1))
    done
    $N r0 ./$prog -r 0 -n $size -H $hosts "$@"
    for p in $pids; do wait $p; done
}
sh fabric.sh up 4 100 || exit 1
echo "== the round-trip time between two ranks"
$N r0 ping -c 3 -i 0.2 10.0.4.2 | tail -1
echo "== all-reduce, 4 ranks (1 MB/s is 8 Mbit/s: a link carries at most 12.5 MB/s)"
ranks 4 $H4 arbench -m 16
echo "== all-reduce, 2 ranks"
ranks 2 $H2 arbench -m 16
echo "== data-parallel training, 4 ranks, ring"
ranks 4 $H4 dptrain -e 200
echo "== 3 steps with 1,000,000 extra floats (4 MB) in every all-reduce: the ring, then the parameter server"
ranks 4 $H4 dptrain -e 3 -x 1000000 | tail -2
ranks 4 $H4 dptrain -a ps -e 3 -x 1000000 | tail -2
sh fabric.sh down
