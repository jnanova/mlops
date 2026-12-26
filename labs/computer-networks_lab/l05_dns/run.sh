#!/bin/sh
# run.sh: the experiment of Lab 5 (given; make run runs it).
python3 dnsd.py 127.0.0.11 5300 zones/root.zone & p1=$!
python3 dnsd.py 127.0.0.12 5300 zones/test.zone & p2=$!
python3 dnsd.py 127.0.0.13 5300 zones/food.zone & p3=$!
sleep 1
echo "== the root server, asked for www.food.test: a referral"
./dnsq -x 127.0.0.11 5300 www.food.test
echo
echo "== the food.test server, asked the same: the answer (see c0 0c, a pointer back to offset 12)"
./dnsq -x 127.0.0.13 5300 www.food.test
echo
echo "== resolving, from the root down, with one cache"
./resolve -p 5300 www.food.test www.food.test food.test/MX api.food.test/AAAA nothere.food.test \
    www.nowhere.test big.food.test/TXT
kill $p1 $p2 $p3
