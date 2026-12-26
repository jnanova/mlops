#!/bin/sh
# test_msh.sh: msh as a whole: a script of commands is fed to ./msh, and its output and status are checked.
T=$(mktemp -d)
cat > "$T/script" <<END
echo hello > $T/a.txt
cat < $T/a.txt
echo again >> $T/a.txt
wc -l < $T/a.txt
cd $T
cat a.txt > b.txt
cmp a.txt b.txt
no-such-command-401
cd /no/such/folder
sleep 0.1 &
sort -r < a.txt
exit 4
echo not reached
END
./msh < "$T/script" > "$T/out" 2> "$T/err"
st=$?
fail=0
expect_out="hello
2
hello
again"
got_out=$(grep -v '^\[' "$T/out")
[ "$got_out" = "$expect_out" ] || { echo "test_msh: the output is"; cat "$T/out"; echo "expected"; echo "$expect_out"; fail=1; }
grep -q '^\[[0-9]*\]$' "$T/out" || { echo "test_msh: the background job's [pid] is missing"; fail=1; }
grep -q 'msh: no-such-command-401: command not found' "$T/err" || { echo "test_msh: no 'command not found'"; fail=1; }
grep -q 'cd: /no/such/folder: No such file or directory' "$T/err" || { echo "test_msh: no cd error"; fail=1; }
[ $st -eq 4 ] || { echo "test_msh: exit status $st, expected 4"; fail=1; }
[ -f "$T/b.txt" ] || { echo "test_msh: cd did not change msh's folder"; fail=1; }
rm -rf "$T"
[ $fail -eq 0 ] && echo "test_msh: msh ran the script correctly"
exit $fail
