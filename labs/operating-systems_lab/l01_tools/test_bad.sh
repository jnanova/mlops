#!/bin/sh
# test_bad.sh: gradecount on bad.csv, whose first product is cut short (step 1.4): it must not crash, and it must
# count one bad line and two products.
./gradecount bad.csv > bad.out 2>&1
st=$?
if [ $st -ge 128 ]; then
    echo "test_bad: [1.4 bad lines] gradecount was killed by signal $((st - 128)) on bad.csv; run it under gdb:"
    echo "    gdb --args ./gradecount bad.csv     then: run, bt"
    rm -f bad.out; exit 1
fi
grep -q "2 products, 1 bad lines" bad.out || { cat bad.out; rm -f bad.out; echo "test_bad: [1.4 bad lines] expected \"2 products, 1 bad lines\""; exit 1; }
rm -f bad.out
echo "test_bad: 2 checks passed, 0 failed"
