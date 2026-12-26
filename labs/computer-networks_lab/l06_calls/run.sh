#!/bin/sh
# run.sh: the experiment of Lab 6 (given; make run runs it).
./tailsrv 7001 -r 1 & p1=$!
./tailsrv 7002 -r 2 & p2=$!
sleep 0.5
for mode in plain timeout retry hedge; do
    ./caller -n 2000 -c 8 $mode 127.0.0.1:7001 127.0.0.1:7002
done
kill $p1 $p2
